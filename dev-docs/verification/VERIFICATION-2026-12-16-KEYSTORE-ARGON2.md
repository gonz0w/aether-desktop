# KEYSTORE-01 caller-owned Argon2 memory and trusted entry

December 16, 2026 · [#74](https://github.com/gonz0w/fvwm-x/issues/74) ·
[Entry design](../decisions/KEYSTORE-ENTRY-2026-12-16.md) ·
[Six guest records](VERIFICATION-2026-12-16-KEYSTORE-ARGON2.json)

**Both native implementations passed the workspace comparison.
Trusted passphrase entry qualified on zero of six profiles.** The
noninteractive guests supplied no independently authenticated seat or
desktop grant. Keep optional storage off. No application, cryptographic
dependency or prompt is installed by this trial.

## What the two implementations control

The [public C fixture](../../tests/keystore_argon2_probe.c) derived
the same 32 bytes in all 36 fresh processes. The comparison used
Argon2id v1.3 with two passes, 65,536 KiB and one lane. An offline
copy of the [prior Go fixture](../../tests/keystore_crypto_probe.go)
reported the public intermediate vector and reproduced the
[earlier primary wrapping](VERIFICATION-2026-12-16-KEYSTORE-CRYPTO.md).
The JSON retains that public reference. The reference used Go 1.27.0
with x/crypto v0.57.0. No secret or user input was used. These costs
remain test parameters.

| Candidate | How the caller controls memory | Constraint |
| --- | --- | --- |
| [PHC libargon2 20190702](https://github.com/P-H-C/phc-winner-argon2/blob/20190702/include/argon2.h) | The context supplies allocation and release callbacks. The library requested exactly 67,108,864 bytes once and returned the same pointer and length. | The callback has no operation context. This single-request probe uses private static state. In [core.c](https://github.com/P-H-C/phc-winner-argon2/blob/20190702/src/core.c) allocation failure is detected through the output pointer. Set it to NULL before any refusal. |
| [Monocypher 4.0.3](https://monocypher.org/manual/argon2) | The caller reserves the aligned work area before invoking the library. The call completes synchronously. | The API returns void. The caller must validate all parameters, memory size, alignment and arithmetic before invocation. No invocation follows a refused allocation. |

**Prefer Monocypher for a further bounded prototype** because the
work area belongs to one operation without callback state. Keep
libargon2 as the alternative with an explicit derivation status.
Do not select either for production yet. Both need a review of
stack temporaries, input, output, auxiliary state, interrupted work,
cleanup and complete dependency costs. For example, PHC uses local
finalization blocks and Monocypher uses local initial and final hash
buffers. Protecting the matrix does not cover those objects.

### Memory and refusal evidence

The [test region helper](../../tests/keystore_test_region.h) requires
regional dump policy and a successful lock before giving the caller
a writable workspace. The guest applied MADV_DONTDUMP on Linux,
MAP_NOCORE and MADV_NOCORE on FreeBSD and MAP_CONCEAL on OpenBSD. Each
successful trial filled the matrix with nonzero bytes first. A full
volatile scan found it zero before the caller's own explicit wipe,
second scan, unlock and unmap. The scan observed both implementations
at their release boundaries. It cannot prove the lifetime of every
intermediate copy. No core was collected. The [earlier dump test](VERIFICATION-2026-12-15-CLIPBOARD-REGIONS.md)
covered other mappings.

Each normal run separately injected an allocation denial and verified
the output sentinel remained unchanged. PHC entered its API and failed
through the callback. Monocypher stopped before the call. In 12 further
processes the probe reduced only its own soft lock limit to zero,
verified the hard limit was unchanged and observed a failed mlock after
successful mapping and dump setup. This control tested the shared
allocator directly. It did not invoke either KDF under a reduced limit.

## Results by profile

Three samples each in the order PHC/Mono, Mono/PHC, PHC/Mono. Times
are medians of whole processes including startup, refusal, prefill,
derivation, both full scans, cleanup and exit. CPU sums child user and
system time. The receipt includes raw wait4 peak RSS, executable sizes,
limits, hashes and individual measurements. Small differences do not
determine the recommendation.

| Guest | Wall ms PHC / Mono | CPU ms PHC / Mono | Synthetic handoffs | Trusted entry |
| --- | ---: | ---: | ---: | --- |
| Linux ARM64 | 85.8 / 84.2 | 85.7 / 84.1 | 9/9 | Unavailable |
| Linux AMD64 | 126.1 / 123.4 | 125.7 / 123.2 | 9/9 | Unavailable |
| FreeBSD ARM64 | 86.8 / 85.0 | 86.7 / 85.0 | 9/9 | Unavailable |
| FreeBSD AMD64 | 1,108.4 / 1,145.4 | 1,106.8 / 1,143.9 | 9/9 | Unavailable |
| OpenBSD ARM64 | 216.8 / 190.8 | 210.0 / 200.0 | 9/9 | Unavailable |
| OpenBSD AMD64 | 1,095.6 / 1,159.2 | 1,080.0 / 1,160.0 | 9/9 | Unavailable |

Linux ran Ubuntu 24.04.5 containers in a LinuxKit VM. FreeBSD
15.1-RELEASE-p4 and OpenBSD 8.0 used QEMU with HVF on ARM64 and TCG
on AMD64. All AMD64 results used emulation. No physical desktop,
native AMD64 or release performance qualification follows.

## Why entry remains unavailable

The [entry probe](../../tests/keystore_entry_probe.c) used a fresh,
keyless parent and one child per case. Both applied protection to the
same anonymous shared page, including a separate lock in the child.
Pipes carried readiness and permission to proceed. The successful writer
unlocked and unmapped its only alias and exited before the parent read
the public marker. The parent verified exit status, consumed at most
once, wiped the slot, checked it and released the mapping.

Each guest rejected admission with missing input trust, missing display
trust, unknown state, locked state or another pending request. Of nine
child cases per guest only the matching handoff succeeded. Wrong store,
request or generation, cancellation, relock followed by unlock, loss of
known state, an oversized length and a controlled nonzero child exit
all prevented acceptance. A duplicate submission was refused. The
script supplied the trust flags. No session, device or prompt was
authenticated and no actual keystore was forked.

The jobs had no terminal on their standard streams. The launcher checked
one header and the presence and access mode of one conventional console
node per OS under the test identity. It did not open the device or
change its permissions. These are observations of the lab environment.
They do not establish availability for a desktop user.

| OS, both architectures | Evidence | Missing proof |
| --- | --- | --- |
| Linux | [VT_GETSTATE](https://man7.org/linux/man-pages/man2/ioctl_vt.2.html) was declared. The containers lacked /dev/tty0. | A VT state query cannot identify a genuine prompt to the user. There was no physical seat to test. |
| FreeBSD | VT_GETACTIVE was declared. /dev/ttyv0 was present without combined read/write access. | [Virtual terminal switching](https://man.freebsd.org/cgi/man.cgi?query=vt&sektion=4) does not establish who controls the destination. |
| OpenBSD | The wscons header exposed WSDISPLAYIO_GTYPE. /dev/ttyC0 was present without combined read/write access. | [wsdisplay focus](https://man.openbsd.org/wsdisplay.4) selects the screen receiving keyboard input. No trusted application identity or verified return was demonstrated. |

Every target still needs an independently recognizable user-initiated
transition, exclusive input and output, protected recovery display and
verified return to the same unlocked session under [#225](https://github.com/gonz0w/fvwm-x/issues/225).
A device node, accessible console or a masked field on a shared X11
display does not satisfy these gates. Stop before asking for input.
Use the [physical checklist](../decisions/KEYSTORE-ENTRY-2026-12-16.md#physical-qualification-still-required)
with public markers after a platform path is approved.

## Reproduction

Use [PHC 20190702](https://github.com/P-H-C/phc-winner-argon2/releases/tag/20190702)
and [Monocypher 4.0.3](https://monocypher.org/download/monocypher-4.0.3.tar.gz).
The source archives matched the FreeBSD ports checksums for
[libargon2](https://github.com/freebsd/freebsd-ports/blob/main/security/libargon2/distinfo)
and [Monocypher](https://github.com/freebsd/freebsd-ports/blob/main/security/monocypher/distinfo).
The receipt pins archive and source hashes. No upstream signature
verification is claimed. Sources stayed in the lab. PHC offers CC0 or
Apache 2.0 and Monocypher offers BSD-2-Clause or CC0.

Stage the unmodified trees as phc and mono. Copy both probes and the
test region header to the build directory. Use a standalone config.h
containing only `#pragma once`. Reuse the [timer](../../tests/keystore_crypto_measure.c)
with only the two executable names changed. Run the binaries as an
unprivileged test identity in a disposable guest with an external
600-second limit. The BSD launcher dropped to nobody before measurement.
Linux ran with no effective capabilities.

```sh
set -eu
ulimit -c 0
flags="-std=c11 -O2"
if test "$(uname -s)" = Linux; then flags="$flags -D_GNU_SOURCE"; fi
cc $flags -DARGON2_NO_THREADS -Iphc/include -Iphc/src -c \
  phc/src/argon2.c phc/src/core.c phc/src/encoding.c phc/src/ref.c \
  phc/src/blake2/blake2b.c
cc $flags -Imono/src -c mono/src/monocypher.c
flags="$flags -Wall -Wextra -Werror"
cc $flags -DTRIAL_PHC -Iphc/include keystore_argon2_probe.c \
  argon2.o core.o encoding.o ref.o blake2b.o -o phc-probe
cc $flags -DTRIAL_MONO -Imono/src keystore_argon2_probe.c \
  monocypher.o -o mono-probe
cc $flags keystore_entry_probe.c -o entry-probe
sed 's/sodium-probe/phc-probe/g;s/go-probe/mono-probe/g' \
  keystore_crypto_measure.c >measure.c
cc $flags measure.c -o measure
./entry-probe
./measure
./phc-probe --deny-lock
./mono-probe --deny-lock
```

Require zero exits from the four commands and every per-case result. Compare each derived value
against the fixed public reference. An unavailable denial, missing entry
result or incomplete cleanup leaves the corresponding check open.
