# FreeBSD session identity, recovery terminal and final receiver loss

**The original desktop returned after fresh authentication. Losing
every receiver ended the desktop and kept VT10 locked.** These are
two different outcomes. Ending a session loses unsaved work.

[LOCK-01 #225](https://github.com/gonz0w/fvwm-x/issues/225) remains open.
This experiment uses a disposable FreeBSD 15.1-RELEASE-p4 ARM64 guest
under HVF. See the [receipts](VERIFICATION-2026-12-18-FREEBSD-ANCHOR.json)
and [adoption limits](../decisions/NATIVE-SAVER-AND-LOCK-2026-12-17.md#binding-resume-to-the-session-leader).

## What changed at resume

In the [previous experiment](VERIFICATION-2026-12-18-FREEBSD-STRANDED.md)
the login and the X server were separate processes. Checking the login
and then signaling the X server left a window for replacement.

Here the [supervisor](../../tests/freebsd_seat_trial.c) authenticates
the test account with system PAM. It uses pdfork without PD_DAEMON.
The child starts a session, sets its login name, acquires VT9 and
executes root Xorg with `-keeptty`. The [client](../../tests/freebsd_seat_client.c)
and FVWM run as the unprivileged test user in that session. Neither
inherits the process descriptor. The client checks the leader, its
own parent, controlling terminal, login name and living FVWM child.

The supervisor checks the private channel, stopped server, parent,
session ID, terminal device, root UID and switch refusal. It then
uses pdkill with SIGCONT. In FreeBSD 15.1 the kernel
[looks up the process by descriptor](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/kern/sys_procdesc.c#L111-L139)
and [signals it under the process lock](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/kern/kern_sig.c#L1862-L1879).
Only the identity of the session leader and the signal are coupled
this way. Other checks remain separate. In particular this does not
make terminal ownership, client liveness, account policy or device
routing atomic with resume.

After the last successful destination validation the trial deliberately
ended FVWM and reaped the original server. A new login under the same
UID acquired the same controlling terminal and answered its own
challenge. With that replacement stopped, the original descriptor
returned ESRCH on SIGCONT. The replacement stayed stopped. This used
distinct process IDs and a replacement responder, without a second
graphical server or forced PID reuse.

## Independent recovery terminal

With VT9 active and the original Xorg stopped, the supervisor opens
a fresh system PAM transaction for each attempt. It checks the
foreground process group, a root-owned PTY, matching input and output
devices and no access for other users outside the terminal group.
The conversation permits one hidden prompt with a 40-second timeout.
A success also requires account management and the expected name and
UID. The desktop has its own controlling VT and no operator terminal
on its standard streams. Trust in the host terminal and pinned SSH
connection is an explicit prerequisite.

In automation a separate guest PTY exercised the same conversation.
The first verifier died with echo off. A fresh attempt rejected a
wrong response and the next accepted a guest-generated response.
The observer never captured the PTY. The first test driver waited
for echo suppression without consuming the pending prompt. FreeBSD
[drains output](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/kern/tty.c#L1675-L1681)
during the terminal change. The corrected driver consumes and
discards output while waiting and still checks that echo is off
before writing. The test guest was reset after the first failure.
A preflight then refused display 98 because the previous server had
left a lock. The lead verified the old PID, file ownership, boot
change and absence of live holders and retained the inactive lock
under a separate name in the guest.

The full operator command also passed in a separate automated SSH
session with a pinned host key and forced PTY. The test supplied a
new random disposable response to passwd and sign-in, waited for the
stopped VT9 message, then observed refusal, retry, successful return,
final receiver loss and account removal. It kept only stage labels.
This path checks the client and repaint request without injecting
desktop input or sampling the framebuffer. The display and fresh
input checks below came from the two QMP runs.

**Human verification remains pending.** The private operator launcher
recorded no start during the walkthrough window. No human observation
of the prompt, rejection or completion is claimed.

## Observations across both runs

| Check | Result |
| --- | --- |
| Successful returns | Session leaders 2972 and 2927 each resumed their own managed window. It repainted 159,888 pixels in a new color before the devices were released. |
| Device controls | Each run delivered one key pair, one button pair, two motions and six core events both before isolation and after return. The continuous watch detected no deferred events. Four guarded samples per run counted zero. |
| Replacement | Leader 2972 was gone. Session 2980 stayed stopped after the descriptor refused resume. Neither desktop marker appeared. |
| Supervisor loss | Owner 2923 died. Xorg 2927 remained stopped, another tablet grab failed with EBUSY and the keyboard mask stayed at 4. VT10 refused activation of VT9. |
| Last receiver loss | Receiver 2935 died. Xorg disappeared, no descendants remained and VT10 still refused activation. The guard frame matched before and after the final death. |

The loss run created a passive receiver with the only remaining
references to the process descriptor, tablet and client channel.
The laboratory observer existed before those resources were created.
It received only two process IDs and waited for the supervisor to
die before killing the last receiver. The kernel's
[last-close rule](https://github.com/freebsd/freebsd-src/blob/releng/15.1/lib/libsys/pdfork.2#L173-L185)
ended the stopped server. The observer checked for exit, repeated
the activation test and restored keyboard routing after sampling.
It had no server descriptor or responsibility for keeping Xorg stopped.

The final loss was on guarded VT10. The grab goes away when the last
holder dies. This test establishes neither continuous grab ownership
after that point nor recovery of the terminated desktop. It does
not cover simultaneous loss during VT switching, an already resumed
server, physical devices, hotplug, suspension or other platforms.
The independent terminal trial starts with a stopped desktop under
a live supervisor. Combining it with takeover by a new supervisor
remains separate work.

## Reproduction and recovery

**Use only an isolated disposable seat.** The trial changes guest-wide
input routing, stops and kills test processes and can leave VTs locked.
Keep a separate administrative recovery connection. On an uncertain
result preserve diagnostics and shut down the guest. Never continue
an unidentified session or remove an unknown display lock.

1. Use the [return setup](VERIFICATION-2026-12-18-FREEBSD-RETURN.md#reproduce-and-recover)
   with core base `7aec14cf313ce690bd71f70de619d97776a96d85`, the
   same private modules, event3 and event4, mask 12, VT9 and VT10.
   Stage these fixtures with the [guest driver](../../tests/freebsd_seat_graphics.sh)
   in the private trial directory. Start each scenario with a clean
   boot, free display 98 and no test account or device holders.
2. Use the [host observer](../../tests/freebsd_seat_display.py) and
   pinned guest alias. Allow 180 seconds per group. Run once with
   `mode=anchor` for replacement and separately with `mode=loss` for
   final receiver loss.

   ```sh
   python3 -B tests/freebsd_seat_display.py "--$mode-test" "$private/qmp" \
       "$private/$mode.jsonl" -- ssh -T "$guest" \
       "cd /root/r1-seat-input-20261218/trial && exec sh freebsd_seat_graphics.sh --disposable-$mode"
   ```

3. For the separate operator trial use a private local terminal and
   the verified SSH host key. Disable logging and input automation.

   ```sh
   ssh -tt "$guest" \
       'cd /root/r1-seat-input-20261218/trial && exec sh freebsd_seat_graphics.sh --disposable-operator'
   ```

   Set a unique disposable password twice for the new seat225 account.
   Sign in, wait for the stopped desktop message, try a wrong response,
   then the correct one. Expect a refusal, a retry and confirmation
   of return. The test then deliberately ends the recovered desktop.
   Keep only the outcome. Never share a password or transcript.
4. Check account removal, absence of graphical processes, mask 12
   and no device holders. Shut down and verify the child and its
   backing chain.

The lead checked 2,769 frozen files, five fixtures, three offline
packages, linked binary hashes and default C syntax. The guest
restored mask 12 and had no test user or device holders at shutdown.
QEMU exited zero. After image, identity, reference and open-file
checks the lead retired the child disk. Seven backing images stayed
unchanged. Keep 26 MiB of evidence in
`builddir/r1-seat-anchor-20261218` through review.
