# KEYSTORE-01 worker interruption and memory pressure

December 17, 2026 · [#74](https://github.com/gonz0w/fvwm-x/issues/74) ·
[OpenBSD guest records](VERIFICATION-2026-12-17-KEYSTORE-LIFETIME.json) ·
[Keystore design](../decisions/KEYSTORE-01-2026-12-16.md)

**Both OpenBSD 8.0 guests passed all eight scripted cases.** Forced
exit just after key derivation left nonzero public input in the shared
page. The controller reclaimed and erased it after reaping. It denied
reuse because private cleanup was unconfirmed. No trusted entry or
production erasure guarantee follows. Keep encrypted storage off.

| Guest | Cases | Named stack wipes checked | Matrix wipes checked | Shared pages reclaimed | Sessions blocked |
| --- | ---: | ---: | ---: | ---: | ---: |
| ARM64, QEMU HVF | 8/8 | 38 | 6 | 8 | 2 |
| AMD64, QEMU TCG emulation | 8/8 | 38 | 6 | 8 | 2 |

## What happens when a worker stops

The [public test](../../tests/keystore_lifetime_trial.c) starts each
case with a fresh native controller state and one disposable child.
It replaces the earlier 22-page script with a single page for one
setup request. The controller and worker separately lock the page.
Only the worker maps its private state, 64 MiB Argon2id matrix and
map-query buffer. The worker must pass the [OpenBSD coverage checks](VERIFICATION-2026-12-16-KEYSTORE-OPENBSD.md)
before requesting input. Only fixed public bytes are supplied.
Control pipes carry one-byte status and permission messages.

The controller makes its own view [read-only](https://man.openbsd.org/mprotect.2)
before releasing the request to the child. It cannot accept another
request while busy. A prepared response alone never grants success.
The controller requires a matching completion, cleanup acknowledgment,
pipe closure, [verified child exit](https://man.openbsd.org/waitpid.2)
and successful reclamation of the shared page. The reported publication
is a Boolean decision in the fixture. No result, working key, clipboard
item or persistent record is exported.

| Case | Observed behavior on each architecture |
| --- | --- |
| Normal setup | The controller accepted success only after cleanup. |
| Confirmation mismatch | The worker rejected setup and cleared its buffers. |
| Cancellation | After derivation the child paused before its first named wipe. The controller revoked authority and let the child finish. The prepared result stayed unpublished. |
| Channel loss | Closing the command pipe after preparation cancelled publication. The child returned a cleanup acknowledgment through the separate reply pipe. |
| Forced exit | The controller terminated its child at the same post-derivation pause. The parent found nonzero public bytes in the shared page after reaping. It wiped and released the page and blocked reuse. |
| Withheld completion | The child waited after preparation and input clearing. A 200 ms test timeout expired. The controller revoked the request and terminated the child. The page was already zero. Reuse remained blocked. |
| 8 MiB extra locked | The worker admitted setup with the original matrix size and passed coverage and cleanup. |
| 24 MiB extra locked | The matrix lock failed with EAGAIN before readiness. No input or derivation followed. |

For both forced exits, the controller checked SIGKILL as the termination
cause. Only after reaping did it check the shared page, restore write
access and use the [region helper](../../tests/keystore_test_region.h)
to erase, scan, unlock and unmap it. The child could no longer change
that page. A second admission check rejected the blocked session even
when the page was already clear. Other cases verified eligibility for
a fresh request without retaining the previous outcome.

A surviving read-only alias can still expose bytes to its owner.
The trial places that alias inside the synthetic native controller.
This is a test of cleanup ownership. It does not qualify a separate
entry process, prove exclusive handoff or authorize any alias in the
WM, supervisor or clipboard. The [entry requirements](../decisions/KEYSTORE-ENTRY-2026-12-16.md#request-and-secret-lifetime)
remain in force.

## What was actually erased

Only the [prototype wrapper](../../tests/keystore_monocypher.c)
was compiled with its wipe calls redirected through a test function.
Each call invoked the original Monocypher wipe and immediately scanned
the live object through volatile reads. The observer checked the order
and sizes of the named buffers. The [map helper](../../tests/keystore_openbsd_memory.c)
required each stack range to fit wholly inside the currently wired
stack while all writable mappings passed their coverage check.
The matrix was checked by address and full length separately.

Five cases per guest reached all seven stack checks. These covered the
Argon2 input descriptor, two authenticated-data buffers, verification
buffer, data key, derived key and candidate store. Invalid confirmation
reached only the last three checks. The counts include objects which
could already be zero. Each of those six cases also verified a zeroed
matrix and input page. The forced exit at the first wipe established
no private wipe evidence. The exhausted case never derived a key.

The test build changes call boundaries and timing. It cannot certify
complete stack or register erasure, compiler spills, internal library
copies, dead-child memory, or cleanup after controller death. The child
was interrupted after the synchronous KDF returned, outside its internal
rounds. A successful page check cannot substitute for a missing cleanup
acknowledgment. No core dump or live credential was collected.

## Pressure and limits

Pressure was confined to the disposable worker. It locked and filled
a separate region before reserving the matrix. The observed
[lock limit](https://man.openbsd.org/mlock.2) remained 89,478,485 bytes
soft and 268,435,456 hard. The failure path required an actual refused
lock after successful mapping. Neither the KDF nor the limits were
adjusted. These cases do not simulate system-wide exhaustion, swapping
or an operating-system out-of-memory kill. The 200 ms timeout is a
fixture barrier. It does not qualify the intended user deadline.

Next, account for internal copies and interruption during active work.
Verify production teardown and session recovery across the supported
platforms. Physical trusted entry, recovery display, #225 continuity,
durable storage and dependency adoption remain open. No production
change or Linux, FreeBSD, native AMD64 or release qualification follows.

## Reproduction

Use a disposable offline OpenBSD 8.0 guest and the six test files in
the [receipt](VERIFICATION-2026-12-17-KEYSTORE-LIFETIME.json), including
the [worker types](../../tests/keystore_monocypher.h) and
[memory interface](../../tests/keystore_openbsd_memory.h). Copy the
same pinned [Monocypher 4.0.3 sources](VERIFICATION-2026-12-16-KEYSTORE-ARGON2.md#reproduction)
into the working directory. Verify all hashes. Use an unprivileged
test identity with noninteractive descriptors, no display and an
external 600-second job limit. The guest harness dropped to nobody
before execution.

```sh
set -eu
ulimit -c 0
unset DISPLAY XAUTHORITY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS
echo '#pragma once' >config.h
flags="-std=c11 -O2"
cc $flags -c monocypher.c
flags="$flags -Wall -Wextra -Werror -I."
cc $flags -Dcrypto_wipe=trial_wipe -c keystore_monocypher.c
cc $flags keystore_lifetime_trial.c keystore_openbsd_memory.c \
  keystore_monocypher.o monocypher.o -o trial
./trial
```

Require a zero exit and all eight case outcomes, including both blocked
sessions. Check each wipe count and the matrix refusal independently.
No missing cleanup acknowledgment can count as successful cleanup.
