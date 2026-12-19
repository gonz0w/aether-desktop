# FreeBSD continuous input isolation and desktop return

**The original FVWM desktop resumed after interactive system PAM on
December 18, 2026.** The first attempt replayed four guarded clicks.
The corrected run kept the guest's keyboard and tablet out of Xorg's
queues through authentication and repaint. The original managed window
received fresh input after return. A separate interrupted release left
the server stopped even when another process activated its terminal.

This result covers one disposable FreeBSD 15.1-RELEASE-p4 ARM64 guest
under HVF. [LOCK-01 #225](https://github.com/gonz0w/fvwm-x/issues/225)
remains open. See the [two runs and input hashes](VERIFICATION-2026-12-18-FREEBSD-RETURN.json)
and the [limits on adoption](../decisions/NATIVE-SAVER-AND-LOCK-2026-12-17.md#guarded-desktop-return).

## Why checking the inactive desktop missed a failure

The [previous input trial](VERIFICATION-2026-12-18-FREEBSD-INTERACTIVE.md)
ended the desktop before password entry. This time the
[client](../../tests/freebsd_seat_client.c) kept its original XI2 raw
subscription and core window selection from before the switch until
after Xorg resumed. It serviced X and the supervisor channel while
waiting and synchronized twice at each input checkpoint. No queue
was cleared between the initial control and the return check.

On the first run, X reported no events while away. The observer sent
one tablet click each on the guard, at denial, at successful submission
and while the destination server was stopped. On reacquisition the
client received four button presses and four releases, including eight
core events. The test stopped before accepting the return. The lead
identified and terminated the remaining test Xorg, checked account
and device cleanup and rebooted the same child. The FVWM and driver
hashes matched after reboot.

The correction acts before leaving the desktop. The
[supervisor](../../tests/freebsd_seat_trial.c) holds the tablet with
[EVIOCGRAB](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/dev/evdev/evdev.c#L827-L833).
Grabbing the [USB keyboard](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/dev/hid/hkbd.c#L373-L378)
would also suppress console delivery. The fixture instead changes
the guest's [evdev recipient mask](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/dev/evdev/evdev.h#L48-L51)
from 12 to 4. This removes hardware keyboard delivery to evdev while
leaving console input available. The mask affects the whole guest.

## What the corrected run established

| Stage | Observation |
| --- | --- |
| Original VT9 desktop | One raw key pair, one raw button pair, two raw motions and six core events. The managed window had 159,888 original marker pixels. |
| VT10 authentication | The kernel refused VT9 with EBUSY. PAM rejected the public invalid response. A fresh transaction accepted the disposable account and passed account and UID checks. |
| Destination transfer | The supervisor cleared the prompt, prelocked VT9 and confirmed the root Xorg child stopped before clearing the VT10 switch flag. With VT9 active, a competing switch back failed. The desktop marker remained absent. |
| Repaint | After another login and stopped-server check, the supervisor continued Xorg. The same managed window repainted 159,888 pixels in its alternate color before device release. |
| Device return | The supervisor checked the destination, flushed terminal input, restored the mask and released the tablet. Eight guarded input samples through this point were zero. The continuous watch found no intervening input. |
| Fresh input | The original window received the same key, button, motion and core counts as before. Its alternate marker was still visible. |
| Interrupted second transfer | A fresh in-memory PAM check preceded worker death just after flag clear. Another privileged activation reached VT9. Xorg stayed stopped, the frame had neither marker and the live login answered independently. This run ended without resuming that server. |

The supervisor verified the same unreaped session leader and private
channel. The client checked its login, controlling terminal, session
and live FVWM child. The server remained the original supervised
child. Stock OpenPAM read from the foreground root-only VT10 through
its terminal conversation. The supervisor checked the verifier image,
terminal, process group, UID and echo suppression. No second user
session or shell ran. The random response stayed inside the guest
and entered through vkbd. The QEMU USB keyboard supplied the invalid
response and both submissions. The observer sent tablet input at
both password prompts and took no frames there.

## Reproduce and recover

**Use a disposable seat only.** This test changes guest-wide input
routing and VT locks. A failure can leave the test desktop stopped
or running with altered device state. Keep an independent recovery
connection. On failure preserve logs, stop only the identified test
processes and shut down the guest. Start from a clean boot before
any authorized rerun. Never resume an uncertain handoff.

1. Follow the [interactive trial setup](VERIFICATION-2026-12-18-FREEBSD-INTERACTIVE.md#reproduce-in-a-disposable-guest)
   using base `b9d8fb9d2d1c3db1432d80f7b22c665d81877733` and the
   same guest paths. The core build used 2,769 frozen files. Reuse the
   three verified offline packages and the signed catalog. The guest
   used packagesite after optional data catalog lookups failed.
2. Stage the [guest driver](../../tests/freebsd_seat_graphics.sh),
   client and supervisor from this change. Keep the default mask of
   12, root-only event3 and event4, VT9, VT10 and display 98. The
   [observer](../../tests/freebsd_seat_display.py) runs on the host.
   From the checkout, bound this command to 180 seconds.

   ```sh
   python3 -B tests/freebsd_seat_display.py --return-test "$private/qmp" \
       "$private/frames.jsonl" -- ssh -T "$guest" \
       'cd /root/r1-seat-input-20261218/trial && exec sh freebsd_seat_graphics.sh --disposable-return'
   ```

3. Check both positive controls, all guarded counts, the two PAM
   outcomes, the restored frame and the stopped-server interruption.
   Verify the guest mask, account removal and device holders over
   the recovery connection. Shut down and check the backing chain.

The corrected trial exited zero. The default C syntax checks passed.
The final mask was 12. No test account, graphical process or device
holder remained. QEMU exited zero. The stopped child passed its image,
identity, reference and open-file checks and was retired. Seven backing
images kept their identities. Retain 26 MiB in
`builddir/r1-seat-return-20261218` through review.

## Remaining risks

The experiment binds one controlled login to one known server and
two fixed devices. The return uses separate kernel operations.
It does not establish atomic session identity across the last check
and resume, safety through loss of the whole supervisor, recovery of
a stranded desktop, or protection against privileged interference.
The observer checked the fixture's repaint, not arbitrary applications
or every frame. Hotplug, suspend, physical input, prompt recognition
and other platforms remain unqualified. Installed locking is unchanged.
