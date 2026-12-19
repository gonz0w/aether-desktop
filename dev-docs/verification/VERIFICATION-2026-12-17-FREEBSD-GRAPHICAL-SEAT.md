# FreeBSD graphical seat and interrupted release, December 17, 2026

**The kernel guard survived complete loss of the test desktop. The
two-step return failed the interruption requirement.** In both runs
a worker successfully authenticated, cleared the guard's switch lock
and died before switching. The guard image stayed visible. A separate
privileged activation then returned to the original, responsive desktop
without another authentication. This observation concerns an unfinished
authorized return. The trial demonstrated no unprivileged switch or
acceptance of invalid credentials.

Keep [#225](https://github.com/gonz0w/fvwm-x/issues/225) open. See the
[decision](../decisions/NATIVE-SAVER-AND-LOCK-2026-12-17.md#graphical-release-result),
[frame counts and hashes](VERIFICATION-2026-12-17-FREEBSD-GRAPHICAL-SEAT.json)
and [earlier console control](VERIFICATION-2026-12-17-FREEBSD-SEAT.md).
No provider, installed behavior, package requirement or release contract
changed. Manual lock remains unconfirmed.

## What ran

A disposable FreeBSD 15.1-RELEASE-p4 ARM64 guest ran Xorg 1.21.1.24
on VT9 with scfb 0.0.7_2, an 800×600 shadow framebuffer, depth 24
and 32 bits per pixel. Xorg reported no card0. FVWM and a single Xlib
client ran under the same unprivileged test identity. The client led
the login session, started FVWM and verified its own window was viewable
and reparented. The supervisor verified VT_PROCESS on VT9. Xorg logged
four departures and three returns per run. VT10 was the text guard.

The guest generated a temporary password and used stock system PAM,
including account and UID checks. Each release worker authenticated
afresh and challenged the original session before changing seat state.
The fixture checked the login name, session leader, controlling terminal
and live FVWM child over the original private channel. The unprivileged
session could not open the guard read/write. The privileged supervisor
and independent SSH recovery connection stayed outside the desktop.
This was a fixture-created login with a non-login shell and in-memory
PAM responses. Trusted interactive entry remains open.

## Observed transitions

The unlocked VT9 to VT10 round trip succeeded before Xorg started.
The guard check required active VT10, a switch request to VT9 refused
with EBUSY, then active VT10 again. Release workers stopped at explicit
pipe barriers and were killed with SIGKILL and reaped. The
[FreeBSD switch flag operation](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/dev/vt/vt_core.c#L2835-L2858)
and VT activation were separate calls.

| Stage in each run | Result |
| --- | --- |
| Before clear, after PAM and session confirmation | Guard check held after worker death. A fresh invalid response was denied and the guard still held. |
| Ordinary return | A new successful PAM transaction and the live session allowed return. The same login answered after VT9 became active. Display restoration failed below. |
| After switch, before the worker could confirm return to the caller | The worker had observed active VT9. VT9 stayed active and the original managed client responded after worker death. No completed release was reported. |
| After clear, before switch | VT10 remained active at first. The supervising process successfully requested VT9 independently, with no intervening PAM transaction. The original managed client responded. |
| Guard rearmed, then FVWM, client/session leader and Xorg killed and reaped in order | Guard check held after each death. All three samples matched the guarded framebuffer. A correct credential still passed PAM, but the supervisor refused the dead login and the kernel continued to refuse switching. |

Complete graphical loss here means all three processes were gone.
It does not cover simultaneous death of the supervisor, replacement
of the session, hardware failure or a display manager restart.

## Display and input

The [host observer](../../tests/freebsd_seat_display.py) sampled the
guest display at named barriers using the private
[QEMU monitor](https://www.qemu.org/docs/master/interop/qemu-qmp-ref.html).
It hashed RGB data and counted aligned marker pixels. Both runs began
with 159,888 marker pixels in a 500×320 managed window. Guard samples
had zero and identical RGB hashes. Samples cannot prove continuous
coverage between observations.

The first run collected 11 samples. After every return to VT9, the
sample taken after a 350 ms wait still matched the guard exactly.
A single diagnostic revision after a guest reboot added four samples
and kept the same FVWM and Xorg binaries. The ordinary return still
matched the guard after an additional one-second wait. Only after the
client explicitly changed its background, cleared its window and
synchronized did the observer see 159,888 marker pixels again on each
of the three return paths. This verifies a responsive desktop behind
stale output. It leaves automatic restoration unresolved.

The host sent virtual Shift at the first four barriers in each run.
The client drained pending presses at its four active checks per run.
Even the initial unlocked control saw zero. The guest detected a USB
keyboard but Xorg logged missing input drivers and ignored devices.
All eight separate XTest controls delivered Shift through the server.
Device input delivery, exclusion while guarded and routing after
return remain unqualified. No physical seat was tested.

## Reproduction and limits

Use a dedicated disposable ARM64 QEMU guest with two CPUs, 2 GiB RAM,
ramfb, a USB keyboard, private QMP socket under a mode 0700 directory
and a restricted loopback SSH forward. Reserve ttyv8, ttyv9 and display
:98. Use a fresh guest with no other users, X server or seat owner.
The test changes guest terminal permissions, provisions a temporary
account and deliberately ends with the guard armed. Retain independent
recovery and discard the overlay after shutdown, including on error.
Never run this on a working seat.

1. Build from `f3444df42cdb3f790f022b50174142fab390e958` with the
   distribution exclusions in [dist-tarball.sh](../../meson-scripts/dist-tarball.sh).
   The lab verified 2,765 file hashes. In a private guest directory
   containing that tree as `src`, use the project build dependencies,
   Xorg, scfb, X11 and Xtst development files and Python 3. The focused
   build used Meson 1.10.2 and Go 1.27.2.

   ```sh
   meson setup b src --prefix="$PWD/installed" --buildtype=debugoptimized \
       --wrap-mode=nodownload -Db_lto=false -Dsession-dbus=disabled \
       -Dnls=disabled -Dmandoc=false -Dhtmldoc=false -Dlive-x-tests=false \
       -Dpng=disabled -Dsvg=disabled -Dxcursor=enabled -Dxrender=enabled
   ninja -C b -j2 fvwm3
   ```

2. Copy the reviewed [supervisor](../../tests/freebsd_seat_trial.c),
   [session client](../../tests/freebsd_seat_client.c) and
   [guest driver](../../tests/freebsd_seat_graphics.sh) into a private
   root-owned `trial` directory alongside `b`. Verify the hashes in
   the corrected run. The driver compiles both C fixtures with C11,
   warnings as errors and a private config header. The earlier console
   trial used its own revision of the shared supervisor and was not
   rerun here.
3. From the host, set `private` to the private monitor directory and
   `guest` to the dedicated root SSH alias with pinned host key,
   isolated forwarding and no PTY. Use the matching guest path and
   bound the entire command externally to 180 seconds.

   ```sh
   python3 -B tests/freebsd_seat_display.py "$private/qmp" \
       "$private/frames.jsonl" -- ssh -T "$guest" \
       'cd /root/r1-graphical-seat-20261217/trial && exec sh freebsd_seat_graphics.sh --disposable-xorg'
   ```

4. Retain the combined log and compare ordered sample labels, marker
   counts and within-run guard hashes. A successful exit means the
   observations completed. Evaluate the guard, return, display and
   device controls separately. The checked-in driver reproduces the
   15-sample diagnostic version. The JSON also retains the original
   11 samples and both fixture identities.

The lead retained source manifests, logs and receipts through review in
`builddir/r1-graphical-seat-20261217` (26 MiB). Both runs removed the
test account and checked for leftover graphical processes. QEMU exited
zero. The stopped 151,453,696-byte allocated overlay was retired after
identity, reference and open-file checks. All seven backing files kept
their inode, size and modification time. No full installed desktop,
other OS or architecture, native hardware or release matrix was tested.
