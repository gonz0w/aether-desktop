# FreeBSD guarded console recovery, December 17, 2026

**The kernel refused every tested switch back to VT9 under guard.** On
FreeBSD ARM64, the guard survived the death of the authenticated
controller, all three graphical processes and two interrupted console
logins. A new unprivileged test session could use VT10 while a
separate session under the same UID was denied access. The corrected
run completed all 14 [observations](VERIFICATION-2026-12-17-FREEBSD-GUARD-RECOVERY.json).

[LOCK-01 #225](https://github.com/gonz0w/fvwm-x/issues/225) asks whether
the OS can retain control through recovery. The [previous graphical
trial](VERIFICATION-2026-12-17-FREEBSD-GRAPHICAL-SEAT.md) showed why a
worker must never clear the guard in anticipation of a later switch.
This experiment kept the guard active and used its own terminal for
recovery. No installed behavior changed.

## What counts as recovery

The [FreeBSD 15.1 vt driver](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/dev/vt/vt_core.c#L462-L490)
rejects a switch while the current terminal is locked. The
[activation and lock operations](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/dev/vt/vt_core.c#L2835-L2858)
are separate. We found no way with those operations to commit a
same-session switch while keeping the guard held. This test refused
graphical return even after successful authentication.

Once guarded, the [supervisor](../../tests/freebsd_seat_trial.c) required
active VT10 before and after each privileged request to activate VT9.
The request had to fail with `EBUSY`. The test sampled that condition
at the following boundaries.

1. The unlocked control switched VT9 → VT10 → VT9. Xorg then owned VT9
   in process mode. The [unprivileged client](../../tests/freebsd_seat_client.c)
   checked its FVWM frame, login and controlling terminal.
2. A separate child armed VT10, switched to it and checked a denial
   and a fresh successful system PAM decision. The supervisor killed
   and reaped that child after it confirmed the original live session.
   The session still responded. The supervisor checked the guard after
   each subsequent loss of FVWM, the client and Xorg.
3. The supervisor started stock `getty` on VT10 twice. It checked
   the child's UID, executable, session, foreground process group and
   terminal device. The device was root-owned with no group or other
   permissions. Only then did the observer send the public fixture
   name and Return using the guest's USB keyboard. The same child
   became `/usr/bin/login` with echo off. The supervisor killed and
   reaped it at that point both times. No password was typed.
4. A separate fixture created a new session on VT10, obtained a new
   stock system PAM decision, checked account and UID, set the login
   name and dropped privileges. This checks a fixture session only.
   It never completes the interactive login or starts a shell.

## First run and correction

The first run stopped after 13 samples. The fresh session used the
original desktop's assertion that opening VT10 must fail with
`EACCES`. The assertion and the parent barrier failed. The reported
errno alone cannot identify the result of a successful open.
[FreeBSD devfs](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/fs/devfs/devfs_vnops.c#L627-L655)
explicitly permits access to a process's controlling terminal.

The correction requires two observations while the new session is
alive. Its unprivileged leader must reopen VT10 and confirm its own
session ID on both descriptors. A separate session with the same UID
and groups must receive `EACCES` opening VT10. The original desktop
access check remains in place.

Both checks passed. The supervisor killed and reaped the fixture
and confirmed switch refusal again. Both runs removed the temporary
account. Only the completed run reached the final checks for no
remaining graphical processes and no open VT10 handles.

## What the display established

Both runs started with 159,888 marker pixels. No later sample contained
either desktop marker color. Frames from guard activation through
Xorg death matched. Each username submission changed the framebuffer
and reached the expected OS process. After login was killed, its last
image persisted. The fresh session's sample still matched the second
login image. A visible prompt alone cannot identify a live process.

The X client saw zero device keypresses on the unlocked desktop in
both runs. The separate XTest control worked. Xorg reported missing
input drivers. Console input therefore establishes no graphical input
isolation. Sampling cannot prove continuous coverage. The privileged
test supervisor and SSH recovery path survived. No physical hardware,
interactive password entry, session restoration or production lock
was qualified. See the [decision](../decisions/NATIVE-SAVER-AND-LOCK-2026-12-17.md#guarded-console-recovery).

## Guest and evidence

The lead reused one restricted HVF overlay and verified 2,768 frozen
base files plus separate fixture archives. Each boot used the same
FVWM, Xorg and scfb hashes. The host measured 135,462,912 bytes
after the build against 151,453,696 recorded at shutdown. After the
first scenario it measured 142,213,120 against 152,240,128 bytes.
One host admission stopped before boot. The image checks were clean.
The corrected launches pinned the stopped disk digest and metadata.

A guest admission then stopped before compilation with zero samples.
The previous Xorg process had left a root-owned `.X98-lock` predating
boot. With no running X server or live display socket, the lead moved
the stale file into private guest scratch. The same corrected fixture
then passed the original admission checks. The VM exited cleanly.
The lead retired the stopped child (159,055,872 allocated bytes)
after digest, identity, reference and open-file checks. All seven
backing files retained their inode, size and modification time.
Keep the archives, logs, failed admissions and receipts (26 MiB) under
`builddir/r1-guard-recovery-20261217` through review.

## Reproduction

Use only a disposable FreeBSD 15.1-RELEASE-p4 ARM64 guest with the
[graphical trial prerequisites and build recipe](VERIFICATION-2026-12-17-FREEBSD-GRAPHICAL-SEAT.md#reproduction-and-limits).
Build the core from `3aadc01bd953eb878354fc885970b244ed1343db`
under `/root/r1-guard-recovery-20261217`. Use a new private subdirectory
`trial` alongside `b` for the two C fixtures and the
[guest driver](../../tests/freebsd_seat_graphics.sh). Use the matching
[host observer](../../tests/freebsd_seat_display.py) from the checkout.
Verify the fixture hashes against the run being reproduced.

**Keep separate SSH recovery.** This test creates a temporary account,
changes guest terminal permissions, kills its own desktop and leaves
VT10 locked. Never use a working seat. From the checkout root with
the private QMP directory and pinned non-PTY SSH alias set as in the
linked recipe, bound the command to 180 seconds.

```sh
python3 -B tests/freebsd_seat_display.py --recovery "$private/qmp" \
    "$private/frames.jsonl" -- ssh -T "$guest" \
    'cd /root/r1-guard-recovery-20261217/trial && exec sh freebsd_seat_graphics.sh --disposable-recovery'
```

Compare the ordered sample names, marker counts and within-run hashes
with the guest log. Check the exit status, account removal, remaining
processes and terminal handles separately. Shut down the guest through
the independent channel even on failure. Preserve the failure log.
