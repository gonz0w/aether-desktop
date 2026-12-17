# KEYSTORE-01 interruption during Argon2id and controller failure

December 17, 2026 · [#74](https://github.com/gonz0w/fvwm-x/issues/74) ·
[Guest records](VERIFICATION-2026-12-17-KEYSTORE-ACTIVE.json) ·
[Keystore design](../decisions/KEYSTORE-01-2026-12-16.md)

**Both OpenBSD 8.0 guests passed one unmodified baseline and nine
instrumented cases each.** No interrupted case authorized publication.
A surviving worker cleared the request after losing the controller.
A killed worker left the public marker in the shared page. The separate
test harness reclaimed that page after both children stopped.

| Guest | Cases | Instrumented KDF returns | Forced worker exits | Controller deaths | Pages reclaimed |
| --- | ---: | ---: | ---: | ---: | ---: |
| ARM64, QEMU HVF | 10/10 | 6 | 3 | 4 | 10 |
| AMD64, QEMU TCG emulation | 10/10 | 6 | 3 | 4 | 10 |

The dual-loss case counts in both exit columns. Each unmodified
baseline returned separately. The 12 instrumented returns verified
the public input copy, 768 BLAKE2b context wipes, 156 encoding-buffer
wipes, 48 paired checks on Argon2 buffers and 12 internal matrix wipes.
These totals exclude partial work in terminated workers.

## Where interruption occurred

The [previous trial](VERIFICATION-2026-12-17-KEYSTORE-LIFETIME.md)
paused after derivation. This [fixture](../../tests/keystore_active_trial.c)
puts a barrier inside the block loop. In zero-based coordinates, the
first stop is pass 0, slice 1, block 8,192 and the second is pass 1,
slice 2, block 8,192. Each follows the update of the current block.
The hook checks the pass order, current block address inside the
matrix and nonzero contents of the current and temporary blocks. No
final or matrix wipe has occurred at either barrier.

One harness starts two direct children per case. The controller starts
before the request page exists and owns the only write end of the
worker's authority pipe. The worker has a separate status pipe. The
harness supplies a fixed public marker, changes its own page view to
read-only and sends only control bytes through the pipes. The
[OpenBSD memory checks](VERIFICATION-2026-12-16-KEYSTORE-OPENBSD.md)
run before handoff. The worker retains the 64 MiB matrix, two passes
and one lane. The observed lock limits were unchanged.

| Case on each guest | Expected and observed result |
| --- | --- |
| Unmodified baseline and observed completion | Both matched the prior public reference and allowed the success decision after cleanup. |
| Cancel during either pass | The worker recorded revocation inside the loop, finished the synchronous calculation, cleared the output and acknowledged cancellation. No success decision. |
| Terminate the worker during either pass | No completion acknowledgment. The harness found the marker in the shared page and blocked reuse. |
| Terminate the controller during either pass | The worker detected EOF at the barrier, finished and wiped, and reported lost authority. No success or reuse. |
| Terminate the controller after preparation | The worker received EOF instead of the required final authorization. A prepared result did not confer access. |
| Terminate both during pass two | The harness requested worker termination first, then controller termination. Both died by signal. The marker remained until reclamation. |

The harness checked [child status](https://man.openbsd.org/waitpid.2)
for each PID and required SIGKILL for each intended forced exit. It
reclaimed the request page only after reaping both children. The
[region helper](../../tests/keystore_test_region.h) wiped and scanned
the page before release. Only the three cases per guest with a dead
worker retained input. No dead worker's private memory was inspected.
Neither an already clear input page nor worker cleanup alone permits
reuse after controller loss.

The observed publication and reuse fields are test decisions. There
is no persistent service or store. A surviving harness owns a cleanup
alias in this experiment. A production design still needs an authorized
cleanup owner, proof of exclusive handoff and a defined response if
that owner is also lost. The controller tests cover disappearance of a
real process with the sole authority writer. They do not model every
event in #225 or a loss after the final authorization has been sent.

## What the internal checks establish

The [generator](../../tests/keystore_argon2_hooks.py) rejects any
source other than the pinned Monocypher 4.0.3 implementation. It adds
[observation calls](../../tests/keystore_argon2_hooks.h) to a separate
lab copy, preserving upstream calculations and wipe statements. The
original library and observed library run in separate binaries. The
hook never prints input bytes, addresses, key material or intermediate
values. Its only input comparison uses the fixed public marker.

For each observed derivation that returned, the test verified these
properties while the named objects were still alive.

- The public marker was present in the first BLAKE2b input buffer,
  following six parameter words and the length word. The same context
  was zero immediately after its wipe. The test checked 64 context
  wipes in total and 13 four-byte encoding-buffer wipes per return.
- The 72-byte initial hash, 1,024-byte initial block buffer, temporary
  mixing block and serialized final block each contained nonzero data
  before wiping. Each same-address scan was zero afterward. The
  [stack check](../../tests/keystore_openbsd_memory.c) required the
  full range to fit within the wired active stack.
- The work area was nonzero before its internal wipe and zero afterward.
  The caller independently scanned the entire matrix before its own
  cleanup. This checks the [Argon2 work-area contract](https://monocypher.org/manual/argon2)
  for the tested paths. The caller cleared the input page and output
  separately. Both builds checked the [public vector](VERIFICATION-2026-12-16-KEYSTORE-ARGON2.json).

These checks do not cover every internal value. The indexing block,
compression temporaries, compiler spills, registers, full stack and
other primitives such as authenticated encryption remain outside the
observed set. Instrumentation changes timing and may change storage
choices. Matching output does not prove identical memory behavior
in an unmodified build. There is no mid-call cancellation API in
the pinned test path. Revocation suppresses publication while a
surviving worker drains. Forced termination interrupts execution
without proof of private cleanup. Do not infer prompt cancellation
latency, production guarantees or native AMD64 coverage.

## Reproduction

Use the [pinned source inputs](VERIFICATION-2026-12-16-KEYSTORE-ARGON2.md#reproduction)
and the six repository files named in the JSON, including the
[memory interface](../../tests/keystore_openbsd_memory.h). Stage them
in a new private directory with monocypher.c and monocypher.h. Run
the generator once with Python 3 on the build host. Verify the output
hash before transferring the sources to the offline guest. No installed
dependency or upstream file is changed.

```sh
python3 keystore_argon2_hooks.py
```

Use an OpenBSD 8.0 guest with a 600-second external job limit.
Run with noninteractive standard descriptors. The lab harness compiled
in the guest and dropped to nobody before executing either binary.

```sh
set -eu
ulimit -c 0
unset DISPLAY XAUTHORITY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS
echo '#pragma once' >config.h
flags="-std=c11 -O2 -I."
cc $flags -c monocypher.c observed.c
flags="$flags -Wall -Wextra -Werror"
cc $flags keystore_active_trial.c keystore_openbsd_memory.c \
  monocypher.o -o baseline
cc $flags -DOBSERVED keystore_active_trial.c keystore_openbsd_memory.c \
  observed.o -o trial
./baseline
./trial
```

Require both zero exits and every recorded checkpoint, child status,
cleanup and decision. The worker, controller and harness have separate
30-, 35- and 240-second alarms. The fixed checkpoints exercise specific
orders only. No live session, production credential or user record was
used. Physical trusted entry, recovery display and storage remain open.
