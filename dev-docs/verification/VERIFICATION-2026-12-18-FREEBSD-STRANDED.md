# FreeBSD supervisor failure and stranded desktop recovery

**The original FVWM desktop returned after two successive supervisor
deaths in the FreeBSD ARM64 guest.** A second transfer refused to
resume Xorg after a new login took the same terminal with the same
user ID. The [receipts](VERIFICATION-2026-12-18-FREEBSD-STRANDED.json)
record the process identities, event counts and display observations.

[LOCK-01 #225](https://github.com/gonz0w/fvwm-x/issues/225) remains open.
This is a controlled recovery test. A passive recovery launcher
survived each failure. The final PAM response came from a guest test
fixture. There is no installed recovery service or user-operated
prompt on the stranded display. See the
[decision and remaining requirements](../decisions/NATIVE-SAVER-AND-LOCK-2026-12-17.md#recovering-a-stranded-desktop).

## What survived each death

The [previous trial](VERIFICATION-2026-12-18-FREEBSD-RETURN.md) killed
a release worker while the supervisor still owned the tablet grab and
the session channel. This time the [trial](../../tests/freebsd_seat_trial.c)
killed the entire active supervisor with SIGKILL at each of two
barriers. Each launcher waited for its child to die before acting.

The guest used two nested [FreeBSD process reapers](https://github.com/freebsd/freebsd-src/blob/releng/15.1/lib/libsys/procctl.2#L253-L274)
to retain child ownership across the two deaths. Each supervisor
queued the original login channel and grabbed tablet descriptor on
a private [Unix socket](https://github.com/freebsd/freebsd-src/blob/releng/15.1/share/man/man4/unix.4#L132-L156)
before it could die at the selected barrier. The only accompanying
data were the login and Xorg process IDs. Each receiver existed before
the sender generated a disposable password. No prior authorization
result crossed that channel.

After reaping the supervisor, the launcher verified that competing
VT activation and a second [tablet grab](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/dev/evdev/evdev.c#L1020-L1029)
both failed with EBUSY. The guest keyboard mask remained 4. The
observer checked the display and sent virtual keyboard and tablet
input before the launcher received the queued descriptors. After
receipt the launcher verified the stopped root Xorg child and
challenged the original session over its live channel.

| Step | Observed result |
| --- | --- |
| First supervisor 3509 died after PAM on guarded VT10 | VT10 stayed locked. The first launcher adopted login 3513 and stopped Xorg 3514. |
| First recovery | Fresh interactive system PAM on root-only VT10 rejected the invalid response and accepted the new guest credential. Only then did the supervisor activate prelocked VT9. |
| Second supervisor 3508 died on VT9 before continuing Xorg | VT9 stayed locked. The second launcher adopted the same two children. Neither desktop marker appeared. |
| Second recovery | A new in-memory system PAM transaction rejected the invalid response. The server stayed stopped. A fresh successful transaction and original session checks allowed return. |
| Live desktop | The same window repainted 159,888 pixels in its alternate color. Before and after recovery it received one key pair, one button pair, two motions and six core events. |
| Replacement after another PAM success and destination check | The trial ended the test WM and original login. Session 3526 acquired VT9 under UID 1001 and answered its own challenge. The same release function refused the lost original. Xorg remained stopped through teardown. |

The [client](../../tests/freebsd_seat_client.c) retained the raw and
core event subscriptions across both deaths. It answered session
challenges without a round trip to the stopped X server. The
continuous watch found no input. The synchronized checks before the
stop, on reacquisition and after restoring device routing all counted
zero. A fourth zero sample preceded the replacement. The test does
not infer X responsiveness while the server was stopped.

The interactive check used the guest virtual keyboard for the random
response and the emulated USB keyboard for submission. No framebuffer
was taken at either hidden prompt. Once stranded on VT9 there was
no trusted prompt. The independent fixture provisioned a new random
guest-only password and supplied it directly to stock system PAM.
This checks rejection, account validation and the recovery sequence.
It does not establish that a person can authenticate from that state.

## Reproduce in the disposable lab

**This test changes guest-wide input routing, kills test supervisors
and replaces a test login.** Reserve the isolated guest and keep its
independent SSH recovery connection. Never run it on a working seat.
On failure preserve the diagnostics and shut down the guest through
the recovery connection. Do not signal an uncertain session to resume.

1. Use the [return trial setup](VERIFICATION-2026-12-18-FREEBSD-RETURN.md#reproduce-and-recover)
   with base `3e8c8fc971fa79d48c39850141adc2aeadaa960e`. Reuse the
   pinned guest, private drivers, VT9 and VT10, fixed event3 and
   event4 devices, mask 12 and display 98. Stage the current
   [guest driver](../../tests/freebsd_seat_graphics.sh), supervisor
   and client in the private trial directory.
2. From the checkout run the [host observer](../../tests/freebsd_seat_display.py)
   with the private QMP socket and pinned non-PTY guest alias.
   Bound the command to 180 seconds.

   ```sh
   python3 -B tests/freebsd_seat_display.py --strand-test "$private/qmp" \
       "$private/frames.jsonl" -- ssh -T "$guest" \
       'cd /root/r1-seat-input-20261218/trial && exec sh freebsd_seat_graphics.sh --disposable-strand'
   ```

3. Compare the ordered stages and both child identities through
   recovery. Require a distinct replacement, refusal before resume,
   mask restoration, account removal and no device holders. Shut
   down and verify the stopped image and backing chain.

The first run passed on FreeBSD 15.1-RELEASE-p4 ARM64 under HVF.
The lead checked 2,769 frozen inputs, five transferred fixtures,
three offline packages, the linked programs and default C syntax.
The guest restored mask 12. No test account, graphical process or
device holder remained. QEMU exited zero. The stopped child passed
image, identity, reference and open-file checks and was retired.
Seven backing images kept their identities. Retain 26 MiB in
`builddir/r1-seat-strand-20261218` through review.

## Limits

Both failures followed successful descriptor queuing. Losing every
launcher or its receive socket can lose the queued references. The
run did not kill the supervisor during the separate flag-clear and
activation calls or after Xorg resumed. The original login check
and SIGCONT remain separate. Replacement at the tested barrier was
refused, but a change after the final check remains unproven.
The replacement was a real controlling-terminal session with a
test responder, without a second graphical server. Physical devices,
hotplug, suspension and other platforms require their own evidence.
