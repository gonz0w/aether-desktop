# KEYSTORE-01 native Monocypher prototype and entry refusal

December 16, 2026 · [#74](https://github.com/gonz0w/fvwm-x/issues/74) ·
[Guest records](VERIFICATION-2026-12-16-KEYSTORE-MONOCYPHER.json) ·
[Design](../decisions/KEYSTORE-01-2026-12-16.md)

**The in-memory prototype passed 132 scripted transactions across
six profiles. No trusted entry path qualified.** Keep optional storage
disabled. No passphrase prompt, production dependency, saved clipboard
item or third-party credential application was introduced.

| Guest | Transactions | Whole worker lock | Private PTY query | Denial cases | Trusted entry |
| --- | ---: | --- | --- | ---: | --- |
| Linux ARM64 | 22/22 | Accepted | VT_GETSTATE | 8/8 | Unqualified |
| Linux AMD64 | 22/22 | Accepted | VT_GETSTATE | 8/8 | Unqualified |
| FreeBSD ARM64 | 22/22 | Accepted | VT_GETACTIVE | 8/8 | Unqualified |
| FreeBSD AMD64 | 22/22 | Accepted | VT_GETACTIVE | 8/8 | Unqualified |
| OpenBSD ARM64 | 22/22 | Refused (12) | WSDISPLAYIO_GTYPE | 8/8 | Unqualified |
| OpenBSD AMD64 | 22/22 | Refused (12) | WSDISPLAYIO_GTYPE | 8/8 | Unqualified |

All six private PTY queries returned −1 with errno 25. All six
workers locked the individual regions. The two OpenBSD workers
reported [errno 12](https://man.openbsd.org/errno.2) when requesting
the additional whole-process lock. [OpenBSD mlockall](https://man.openbsd.org/mlockall.2)
describes this as exceeding a per-process or system lock limit. The
trial does not distinguish those limits. The earlier successful matrix
test therefore leaves an important gap. Before handling any secrets,
measure the remaining mappings and evaluate a smaller isolated worker
or independently protected stack and scratch space without weakening
the KDF, raising privileges or silently accepting pageable memory.

Linux ran Ubuntu 24.04.5 inside LinuxKit. FreeBSD 15.1-RELEASE-p4
and OpenBSD 8.0 ran under QEMU with HVF for ARM64 and TCG for AMD64.
All AMD64 execution was emulated. These are guest checks only.

## What the prototype established

The [worker](../../tests/keystore_monocypher.c) has no X connection,
persistent file or public command surface. The [private types](../../tests/keystore_monocypher.h)
describe in-memory objects only. Setup requires a blank store. The
worker generates a disposable 32-byte data key with getentropy. It
uses [Argon2id](https://monocypher.org/manual/argon2) with a fresh
16-byte salt, 65,536 KiB, two passes and one lane, then wraps the
data key using [XChaCha20-Poly1305](https://monocypher.org/manual/aead)
with a fresh 24-byte nonce. Suite 1 fixes those test parameters.
Authenticated data binds the protocol label, version, suite, consumer,
store, role and enrollment flag. A separate optional recovery wrapping
uses a fixed public 32-byte test key. There is no issuance or display
of a real recovery key.

The [driver](../../tests/keystore_monocypher_trial.c) starts a worker
before filling any slots. It plays both the scripted authority and
entry writer. Only one request is pending. Each request has a separate
inherited page, locked in both processes. The writer unmaps its own
alias before sending the sequence byte. The worker checks the sequence,
generation, consumer, store and expected operation. The pipes carry
control bytes only. New state stays private until a matching completion
arrives within the worker deadline. The trial verifies these outcomes.

- Setup, change and recovery verify the new wrapping and leave the
  store locked. The same encrypted marker opens after each new
  passphrase succeeds. Old credentials fail. Even an open store
  requires the current passphrase to make a normal change.
- Mismatched confirmation, repeated setup, wrong consumer, store,
  operation or generation, wrong credentials and modified authentication
  tags fail. A store created without recovery rejects recovery unchanged.
- Revocation discards a prepared change and a prepared unlock. The
  original passphrase still works after the cancelled change. Loss of
  the command channel discards the final prepared unlock.
- Controls reject empty, 1,025-byte, embedded NUL and malformed UTF-8
  inputs, accept 1,024 bytes including a multibyte character and reject
  a matrix one byte too short. A separate process verifies its soft
  memory lock limit is zero and observes a refused first page before
  starting a worker. The hard limit stays unchanged.

The [region helper](../../tests/keystore_test_region.h) requires a
successful lock and regional dump exclusion for slots, state and
the 64 MiB matrix. Release wipes, scans the full region, unlocks
and unmaps. The trial also requests MCL_CURRENT and MCL_FUTURE in
the worker to cover memory beyond the mapped regions, including
stack use. See the [Linux](https://man7.org/linux/man-pages/man2/mlockall.2.html),
[FreeBSD](https://man.freebsd.org/cgi/man.cgi?query=mlockall&sektion=2)
and [OpenBSD](https://man.openbsd.org/mlockall.2) interfaces.
A successful call records API acceptance. It does not prove absence
of temporary copies, complete stack erasure or dump exclusion for
every allocation. The core limit was zero. No dump was collected.
Only fixed public inputs may proceed after a whole-process lock
failure in this fixture. Missing protection must prevent real entry.

## Why the entry gate stays closed

The [seat probe](../../tests/keystore_seat_probe.c) allocates its own
pipe and pseudoterminal. The pipe failed isatty and never reached the
platform query. The slave passed isatty. The test asks only for VT state,
the active VT number or the display type on that private descriptor.
It never opens a physical console, reads input or switches sessions.
Even an assumed successful console query alone denies entry. Eight
synthetic cases individually omit or invalidate a terminal, console,
trusted user action, exclusive I/O, authenticated session, verified
return, nonzero request generation or matching session generation.

No profile supplied a trusted seat. These results cannot establish
whether a physical platform can support the proposed entry mode.
The next decision requires a platform-controlled transition that
the user can recognize independently of X11. Before any prompt,
establish exclusive input, rendering and accessible non-secret
feedback. Before accepting a result, verify return to the same
unlocked session under [#225](https://github.com/gonz0w/fvwm-x/issues/225).
Any unknown state must cancel the request. Use the
[physical checklist](../decisions/KEYSTORE-ENTRY-2026-12-16.md#physical-qualification-still-required)
on both architectures for each OS, including recovery display and
confirmation. Do not substitute a terminal or masked X11 dialog.

## Remaining worker and integration limits

The test preallocates one shared page for each of 22 script steps
to isolate their lifetimes. It does not meet the proposed production
slot budget. Production needs a bounded per-request allocation,
separate recovery phase and verified endpoint and alias ownership.
The test controls both ends. It cannot prove another process has
no alias or that cancellation interrupts an active derivation.
A revocation is decided after the start signal and checked before
publication. This schedule does not guarantee the instant the
worker was computing. A 30-second monotonic check bounds acceptance
and alarms bound the processes. No timeout, crash cleanup, full
entry deadline or real #225 transition was exercised here.

Before adoption, review total charged memory, stack and library
copies, disruption and teardown, dependency maintenance, the
recovery format and issuance, replay and durable commit semantics
under STORE-01. Test store-specific reset separately. No changes
to installed dependencies, WM behavior or clipboard history.

### Build corrections and evidence

OpenBSD AMD64 initially stopped at two compiler errors. The 32-byte
public marker had no room for the string terminator. The corrected
worker uses one complete string, asserts its length at compile time
and authenticates exactly 32 bytes. OpenBSD ARM64 then exposed the
missing time definition required before the wscons header. Both
OpenBSD runs stopped during compilation and retain their diagnostics.
Each OpenBSD guest used its one corrected run. Linux and FreeBSD
rechecked the corrected worker. Their seat probe differed from the
final source only by the later time header inside the OpenBSD branch.
The JSON identifies those source hashes separately. All six used
the same corrected worker, driver and upstream source.

Storage preflight declined an OpenBSD AMD64 launch before guest
creation. After separate review of both preserved compiler failures,
shutdown, backing, handle and cache checks, the lead retired only
those two disposable disks and duplicate compressed inputs. The
corrected launch used the original 384 GiB budget.

## Reproduction

Use a private, offline guest with no display or login session and
a 600-second job limit. Reuse the [prior source pins](VERIFICATION-2026-12-16-KEYSTORE-ARGON2.md#reproduction)
for [Monocypher 4.0.3](https://monocypher.org/download/monocypher-4.0.3.tar.gz).
Copy unmodified src/monocypher.c and src/monocypher.h alongside the
five linked test files. The JSON records the archive and file hashes,
compiler, guest identity, output digest and binary measurements.
No new upstream signature check is claimed. Run the probes as a
non-root test user with noninteractive standard descriptors. Linux
had no effective capabilities. BSD dropped privileges to nobody.

```sh
set -eu
ulimit -c 0
unset DISPLAY XAUTHORITY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS
echo '#pragma once' >config.h
flags="-std=c11 -O2"
if test "$(uname -s)" = Linux; then flags="$flags -D_GNU_SOURCE"; fi
cc $flags -c monocypher.c
flags="$flags -Wall -Wextra -Werror"
cc $flags -I. keystore_monocypher.c keystore_monocypher_trial.c \
  monocypher.o -o trial
cc $flags keystore_seat_probe.c -lutil -o seat
./seat
./trial --deny-lock
./trial
```

Require each exit to be zero and check each observed control and
the whole-process lock result separately. A probe exit alone cannot
qualify trusted entry or authorize persistence.
