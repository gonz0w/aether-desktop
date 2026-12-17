# KEYSTORE-01 sealed handoff and simultaneous process failure

December 17, 2026 · [#74](https://github.com/gonz0w/fvwm-x/issues/74) ·
[Guest records](VERIFICATION-2026-12-17-KEYSTORE-HANDOFF.json) ·
[Keystore design](../decisions/KEYSTORE-01-2026-12-16.md)

**Both OpenBSD 8.0 guests passed all 14 cases.** The sender cleared
its named private state before delivery. Only the worker derived
the key. All ten dual losses denied publication without a surviving
plaintext alias. In those cases, no one could verify a final wipe.

| Guest | Cases | Matched derivations | Dual losses | Clean publications |
| --- | ---: | ---: | ---: | ---: |
| ARM64, QEMU HVF | 14/14 | 6 | 5 | 1 |
| AMD64, QEMU TCG emulation | 14/14 | 6 | 5 | 1 |

All 56 children were reaped. There were 28 forced deaths and 28
successful endpoint cleanup reports. None of the 26 negative cases
permitted publication. This qualifies the observed test behavior
only. Encrypted storage remains disabled.

## What crosses the boundary

The [earlier fixture](VERIFICATION-2026-12-17-KEYSTORE-ACTIVE.md)
required a third process to retain and reclaim a shared input page.
A read-only alias still exposes input. Simply changing that view to
`PROT_NONE` also leaves a question about continuous locking. The
[OpenBSD VM implementation](https://github.com/openbsd/src/blob/master/sys/uvm/uvm_map.c)
clears the wiring count in a protection transition to no access.
That source motivated the experiment. We did not measure the transition
on the two guest kernels.

The [new fixture](../../tests/keystore_handoff_trial.c) creates an
[unnamed socket pair](https://man.openbsd.org/socketpair.2) and two
separate lab channels before forking. The parent closes both ends of
the transfer stream before the worker generates its ephemeral key.
The parent schedules barriers and observes status. It has no mapping
of the request and cannot read the transfer stream at admission.

Each child creates its own anonymous, concealed, private mappings
after fork. Each checks that they start zero, sets
[no inheritance](https://man.openbsd.org/minherit.2), and applies
the [writable memory checks](VERIFICATION-2026-12-16-KEYSTORE-OPENBSD.md)
before handling input. No child forks again. The worker reserves the
64 MiB matrix before entry begins. No lock limit changes. The scope
is one operation per pair with a fixed public input and a public
[Argon2id reference](VERIFICATION-2026-12-16-KEYSTORE-ARGON2.json).

1. The worker sends its ephemeral public key. Both endpoints use
   private randomness and the [Monocypher X25519 construction](https://monocypher.org/manual/x25519).
   Reject a zero shared secret. Hash the shared value, sender public
   key and receiver public key in that order with BLAKE2b. Clear and
   check the ephemeral scalar and transcript after use.
2. The entry child models the controller. It seals the fixed input with
   [XChaCha20-Poly1305](https://monocypher.org/manual/aead), a fresh
   24-byte nonce and a fixed clipboard unlock purpose. It erases and
   scans its full private state page before sending any part of the
   packet. Only the public keys, nonce, tag, ciphertext and control
   bytes can cross the private stream. Raw transport secrets, input
   and derived output stay out of the protocol.
3. The worker requires a single framed submission, authenticates it,
   wipes and checks the transport key and derives locally. It checks
   the reference, cleared input and zero matrix with the derived key
   still live. A grant needs a separate sender cleanup byte and clean
   stream closure. Each surviving endpoint wipes, scans and releases
   its named regions before reporting completion.
4. The harness checks both lab channels for EOF and reaps both exact
   PIDs with [waitpid](https://man.openbsd.org/waitpid.2). Only the
   two required success codes and two clean exits permit a simulated
   publication. No result leaves the worker as key material. Each case
   retires the channels and processes, including after a clean run.

## Reading the guest records

The stages are E for live input, S for verified sender state wipe,
T for a queued packet, K for the verified live derivation result and
F for a queued grant before the separate cleanup byte. For each dual
loss the harness stops both children and checks both stop statuses
before sending either SIGKILL. Both must die from that signal, with
no completion from either. This holds the same pair of states across
the two signals. It does not assume simultaneous signal delivery.

| Case | Required observation |
| --- | --- |
| Complete | Entry D and worker Z. Both finish cleanup and exit successfully. |
| Bad tag or changed purpose | Worker I. Authentication fails with a zero input buffer. |
| Duplicate | Worker B. A second packet header in place of the submit marker ends the request before derivation. |
| Entry dies at S, K or F | Worker N, L or U respectively. No packet, missing grant or missing cleanup receipt. |
| Worker dies at K | Entry X. Retire without authorizing the operation. |
| Both die at E, S, T, K or F | Two signal exits, two closed lab channels, no cleanup claim and no publication. |
| Fresh pair after dual loss | Worker R. A final grant presented as the first command cannot unlock a new worker. |

A dash in an endpoint column indicates forced death. X means the
entry child completed an abort. D also covers the sender of the stale
command. Its status alone never permits success.

## Cleanup contract and limits

A live owner must wipe and check its own accessible regions before
acknowledging cleanup. When both owners die, no third process can
scan or wipe those private pages. Reaping establishes endpoint death,
and [process exit closes descriptors](https://man.openbsd.org/_exit.2).
Retire the transaction permanently and record cleanup as unconfirmed.
Never use closure to authorize a result, restore a grant or clear an
uncertain cleanup condition. A fresh negative control does not establish
that a production service may resume admission.

The experiment checks exclusive custody of the named plaintext buffers
under cooperating code. Its transfer key is shared by design. The
public marker and reference are compiled into the test. No physical
credential, device or genuine user prompt is involved. The inherited
endpoints provide the test pairing. There is no independent peer
authentication, defense against a compromised endpoint or proof of
erasure of registers, stack copies, library temporaries, kernel buffers
or physical frames after forced exit. The experiment does not exercise
service restart policy, interruption inside this sealed path's KDF,
post-commit failure or session changes under #225. The earlier
in-derivation interruption result belongs to its original shared-page
fixture. Full erasure and production adoption remain open.

## Reproduction

Stage the four repository files named in the guest records from
`tests/` and the [pinned Monocypher 4.0.3 sources](VERIFICATION-2026-12-16-KEYSTORE-ARGON2.md#reproduction)
in a private scratch directory. Compare the recorded SHA-256 digests.
Use OpenBSD 8.0 with noninteractive standard descriptors. The isolated
lab compiled in each guest and dropped to nobody before execution.
Use an unprivileged account for the trial and keep the existing lock
limits. The fixture refuses root. Its child and harness alarms are
30 and 240 seconds. The outer run limit is 600 seconds.

```sh
set -eu
ulimit -c 0
unset DISPLAY XAUTHORITY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS
echo '#pragma once' >config.h
flags="-std=c11 -O2 -I."
cc $flags -c monocypher.c
cc $flags -Wall -Wextra -Werror keystore_handoff_trial.c \
  keystore_openbsd_memory.c monocypher.o -o trial
./trial
```

Require a zero exit, every expected trace and terminal code, two
protected memory reports per case and the final `handoff-complete`.
A host syntax check on macOS was inapplicable because the OpenBSD
memory constants and explicit wipe API were unavailable there.
