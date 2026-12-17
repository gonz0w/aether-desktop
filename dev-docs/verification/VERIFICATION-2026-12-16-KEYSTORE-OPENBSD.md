# KEYSTORE-01 OpenBSD worker memory protection

December 16, 2026 · [#74](https://github.com/gonz0w/fvwm-x/issues/74) ·
[Guest records and rejected attempt](VERIFICATION-2026-12-16-KEYSTORE-OPENBSD.json) ·
[Keystore design](../decisions/KEYSTORE-01-2026-12-16.md)

**Both OpenBSD 8.0 guests passed the writable-memory checks.** The
worker locked its full active stack, scratch, state, request pages
and unchanged Argon2id matrix before admitting the public script.
The original whole-process call still fails. Production protection
and trusted entry remain open. No real credentials were used.

## Scripted worker results

All sizes are bytes. Each row uses the normal worker's initial map
and its first verified coverage check. The writable total includes
the stack. The inaccessible column counts non-hole mappings with
no access permissions. Zero unwired writable bytes were required at
each subsequent checkpoint.

| Guest | Mapped | Inaccessible | Writable | Stack | Unwired writable after locking | Transactions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ARM64 | 103,514,112 | 26,415,104 | 75,866,112 | 8,388,608 | 0 | 22/22 |
| AMD64 | 103,268,352 | 26,234,880 | 75,800,576 | 8,388,608 | 0 | 22/22 |

The soft lock limit was 89,478,485 bytes and the hard limit was
268,435,456 bytes on both guests. No increase or additional privilege
was needed. OpenBSD ARM64 used QEMU with HVF. AMD64 used TCG emulation.
The script exercised setup, unlock, change, optional recovery, refusal,
revocation, channel loss, marker continuity and normal cleanup.

## Why the original call failed

A separate process repeated the [previous prototype](VERIFICATION-2026-12-16-KEYSTORE-MONOCYPHER.md)
request for MCL_CURRENT and MCL_FUTURE after protecting the individual
regions. Both guests again returned ENOMEM. The worker did no key
work in that process. The observed totals include inaccessible
reservations. The [OpenBSD VM implementation](https://github.com/openbsd/src/blob/master/sys/uvm/uvm_map.c)
counts non-hole entries still to be wired, plus existing wired pages,
when testing the process limit. The sum can exceed that limit even
when the writable subset fits. Removing the inaccessible bytes from
the measured totals was sufficient to fall below the soft limit.
This explains the refusal without assuming a system-wide shortage.
The source link explains the mechanism. The guest observations apply
to OpenBSD 8.0.

## What changed in the worker

The test-only [memory checks](../../tests/keystore_openbsd_memory.c)
and [interface](../../tests/keystore_openbsd_memory.h) operate in the
single-threaded child of the [existing driver](../../tests/keystore_monocypher_trial.c).
The OpenBSD test build uses a separate strategy from the original
public comparison. It never continues after a failed protection
check. It takes these steps before signaling readiness.

1. Keep the [protected regions](../../tests/keystore_test_region.h)
   for 22 one-shot input pages, one page for state and scratch and
   the 64 MiB Argon2id matrix. Add 40,960 bytes for the map query.
   Use [MAP_CONCEAL](https://man.openbsd.org/mmap.2) and explicit
   locks. Lower both core limits to zero. Preserve both lock limits
   on the normal path. Only the negative controls lower a lock limit.
2. Request only the worker's own [KERN_PROC_VMMAP](https://man.openbsd.org/sysctl.2)
   entries. Reject query failure, truncation, 512 or more entries,
   malformed ranges or missing active stack identity. Check each of
   the 25 regions for writable, wired and concealed coverage. Do not
   print addresses or contents.
3. Use [mlock](https://man.openbsd.org/mlock.2) for each remaining
   writable mapping, including the existing stack. Enable
   [MCL_FUTURE](https://man.openbsd.org/mlockall.2) and check a new
   writable test page arrives wired without an explicit page lock.
   Only the test page is removed at this step.
4. Require a wired stack and zero unwired writable bytes after the
   setup controls, before each operation, at completion before
   publication, after the script and after releasing the state and
   matrix. Wipe and scan the input, state, matrix and query regions
   before unlocking and unmapping them. Keep the stack locked until
   the child exits. The parent checks exit status.

## Failure controls and correction

- A zero soft lock limit prevented the first page lock before fork.
- A limit of 67,244,032 bytes covered the dedicated regions only.
  The actual stack lock failed with errno 35. No request was admitted.
- Removing the lock on one empty 4,096-byte test page caused the
  normal coverage predicate to reject the map. A second snapshot
  confirmed exactly one page missing. Removing that page restored
  coverage. This process never handled a request.
- The first ARM64 attempt queried the map into a stack buffer. The
  observation showed a wired 45,056-byte stack fragment before
  explicit stack locking. The stack-denial and lost-page controls
  failed. Discard that run as protection evidence even though the
  22 operations completed. Moving the query to a dedicated locked
  region separated the observer from the stack. The corrected run
  measured the full 8 MiB stack before and after locking. The JSON
  retains the failed run and the two accepted runs.

## Limits and next work

These are snapshots of one controlled process. They cannot establish
continuous protection across arbitrary mapping or permission changes.
The query buffer has its own checked lock. Its self-observation is
not independent proof of that lock. No dump was collected. The
zero core limits apply to the worker, and the stack does not have
a separately verified concealment flag. Process exit ends the
stack's lifetime. Complete stack erasure, register and library
copies, crash cleanup and memory pressure still need qualification.

The test keeps the original 22-page script and uses public inputs.
Qualify the bounded production slot budget and actual entry process
separately. [Trusted passphrase entry](../decisions/KEYSTORE-ENTRY-2026-12-16.md#physical-qualification-still-required),
recovery display, session continuity under #225, durable storage and
dependency adoption remain open. Keep clipboard history session-only.
No Linux, FreeBSD, native AMD64 hardware, installed product or release
qualification is claimed here.

## Reproduction

Use a fresh offline OpenBSD 8.0 guest, a noninteractive unprivileged
test identity and a 600-second external job limit. Copy the six
keystore test sources and headers named in the JSON into one directory.
Use the same [Monocypher 4.0.3 inputs](VERIFICATION-2026-12-16-KEYSTORE-ARGON2.md#reproduction)
and unchanged [worker](../../tests/keystore_monocypher.c) and
[request types](../../tests/keystore_monocypher.h). Verify the pinned
source digests before compilation. The guest launcher built the
binaries, cleared display variables and dropped to nobody before
executing the probes.

```sh
set -eu
ulimit -c 0
unset DISPLAY XAUTHORITY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS
echo '#pragma once' >config.h
flags="-std=c11 -O2"
cc $flags -c monocypher.c
flags="$flags -Wall -Wextra -Werror"
cc $flags -I. -DKEYSTORE_OPENBSD_MEMORY keystore_monocypher.c \
  keystore_monocypher_trial.c keystore_openbsd_memory.c monocypher.o -o trial
cc $flags -I. -fsyntax-only keystore_monocypher_trial.c
./trial --observe-all
./trial --deny-lock
./trial --deny-stack
./trial --lose-page
./trial
```

Each process must exit zero. Compare the controls, limit values,
map coverage and transaction outcomes with the guest records.
A different memory layout can change the totals. A missing result
or unexplained denial requires review before accepting that profile.
