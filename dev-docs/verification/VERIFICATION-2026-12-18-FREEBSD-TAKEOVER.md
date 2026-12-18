# FreeBSD recovery after supervisor takeover

**A new supervisor restored the original FVWM desktop after the
previous supervisor died on VT9.** It refused three stale decisions
and accepted a fresh one. The [receipts](VERIFICATION-2026-12-18-FREEBSD-TAKEOVER.json)
cover a restricted FreeBSD 15.1-RELEASE-p4 ARM64 HVF guest.
[LOCK-01 #225](https://github.com/gonz0w/fvwm-x/issues/225) stays
open. See the [decision](../decisions/NATIVE-SAVER-AND-LOCK-2026-12-17.md#recovery-after-takeover)
for the limits on release.

## What survived the takeover

The [previous test](VERIFICATION-2026-12-18-FREEBSD-ANCHOR.md) kept
the supervisor alive during authentication. Here the recovery parent
existed before sign-in. The [supervisor](../../tests/freebsd_seat_trial.c)
queued the client channel, tablet grab and process descriptor on a
private socket. It transferred no credential or PAM result. It moved
to prelocked VT9 with Xorg stopped and died by SIGKILL.

The launcher reaped supervisor 3501 before receiving the handles.
A competing tablet grab failed and keyboard routing stayed off.
The display still showed the guard. Supervisor 3500 adopted the
same session leader and Xorg, process 3505. It checked the process
descriptor target, stopped root child, live session channel, active
locked VT and device isolation. The original client continued to
check its own parent, terminal, session and living FVWM child.

The automated trial rotated the disposable response in the successor.
One verifier died while the prompt had echo disabled. A new verifier
rejected a wrong response. Each subsequent attempt used fresh system
PAM. Before an attempt the launcher records the two VT nodes, both
device nodes, master password file, secure account database and
system PAM policy file. It compares device identity, ownership and
mode, plus change times for the regular files. It also tests the
tablet handle and competing grab and checks the recipient mask.

| Change after PAM and a successful initial check | Result |
| --- | --- |
| Reduced guest evdev mask from 4 to 0 | Refused. Restoring 4 did not permit reuse of that approval. |
| Restricted guard terminal from mode 0600 to 0400 | Refused. Restoring 0600 did not permit reuse either. |
| Changed the temporary account password | Refused. A repeat with the same approval also failed. |
| Fresh authentication with stable observed state | The original managed window repainted 159,888 pixels in the alternate color before device release. |

All three refusals used the same commit function as the successful
return. Each consumed the decision before validation. Xorg remained
stopped and the switch restriction held. Ten guarded frames matched
exactly across the 13 observations. The continuous watch and four
guarded samples detected no deferred input. Positive controls before
and after recovery each delivered a key pair, a button pair, two
motions and six core events. On the final VT10 guard, supervisor
3500 and last receiver 3522 died. The stopped server disappeared
and VT10 remained locked. This destructive teardown loses the
desktop and must stay in the lab.

## Atomicity boundary

A change that persists until its comparison is detectable. A change
and restoration between observations may be missed. An EBUSY probe
alone cannot identify the grab holder. A successful check can also
become stale before SIGCONT. For example, the keyboard mask could
change after its last read. FreeBSD's
[signal operation](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/kern/kern_sig.c#L1862-L1880)
checks and signals the process under its lock. It does not test the
[VT switch flag](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/dev/vt/vt_core.c#L2850-L2865),
[evdev grab](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/dev/evdev/cdev.c#L511-L520)
or [keyboard routing](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/dev/hid/hkbd.c#L373-L378).
Neither the account checks nor the later restoration of input and
VT switching share the signal operation. Full seat atomicity remains
unmet. No installed setting or readiness claim changes.

## Operator walkthrough

Use a private terminal with recording disabled. Trust in the host
and pinned administrative SSH connection is a prerequisite. Only
use this deliberately destructive test in the disposable guest.
The desktop has its own VT and no access to the operator's standard
streams. The recovery parent discards pending input before asking
for authentication. The prompt checks the foreground group, PTY
ownership and device, and the SSH terminal name. Each attempt uses
stock system PAM, an echo-off conversation and account checks.

In the original local checkout the lead prepared a private, one-use
launcher. It starts the stopped, hash-checked guest with
[temporary disk writes](https://www.qemu.org/docs/master/system/invocation.html)
and checks the disk and parents again after shutdown. The launcher
and image are local evidence assets outside the source distribution.
From that checkout run

```sh
python3 -B builddir/r1-seat-takeover-20261218/walk.py
```

1. Press Return to start. Allow about two minutes for the guest to
   boot. Wait for the temporary seat225 account setup prompt.
2. Choose a unique throwaway password. Enter it twice and then sign
   in with it. Never use a personal password.
3. Wait for “Recovery supervisor verified the original desktop” and
   the stopped VT9 message. Enter one incorrect response at the
   password prompt. Expect “Authentication failed. The desktop
   remains unavailable.” Retry with the correct response. Each
   prompt allows 40 seconds within the overall trial deadline.
4. Look for “Original desktop resumed.” The test then ends that
   desktop, removes the account and shuts down the guest. Confirm
   the observed steps in Terminal only after “Walkthrough complete.”
   Report only the result or stopping step. Never share a password
   or transcript.

The same launcher completed a separate automated SSH run from cold
boot. The driver observed takeover, rejection, retry, return and
cleanup. It retained only stage labels. The automated operator run
does not capture the display or supply the desktop input controls.
Those come from the QMP run above. **Human confirmation is pending.**

## Reproducing the guest checks

Follow the [anchor setup](VERIFICATION-2026-12-18-FREEBSD-ANCHOR.md#reproduction-and-recovery)
with base `e239aaede195d5390cea3197846650a8eb1e291c`. Stage the
current client, supervisor and [driver](../../tests/freebsd_seat_graphics.sh)
on the guest. Use the [observer](../../tests/freebsd_seat_display.py)
on the host. Reserve the private guest, a separate recovery connection
and 180 seconds per scenario. Start each with a clean boot, unused
display 98, free devices and no seat225 account.

```sh
python3 -B tests/freebsd_seat_display.py --takeover-test "$private/qmp" \
    "$private/frames.jsonl" -- ssh -T "$guest" \
    'cd /root/r1-seat-input-20261218/trial && exec sh freebsd_seat_graphics.sh --disposable-takeover'
```

For a separate operator run from another checkout use the same
verified guest setup with a pinned key and forced terminal.

```sh
ssh -tt "$guest" \
    'cd /root/r1-seat-input-20261218/trial && exec sh freebsd_seat_graphics.sh --disposable-operator'
```

On failure keep the diagnostics and shut down the disposable guest.
Never resume an uncertain session. On success verify no account,
graphical processes or device holders remain and the mask is 12.

The first takeover run passed. The lead verified 2,769 frozen inputs,
five fixtures, three offline packages, linked hashes and default C
syntax. After reboot the previous display lock was verified inactive
and set aside. Both guest runs exited zero. The stopped image passed
its image check. The automated walkthrough left its digest and the
seven parent identities unchanged. Retain the 323 MiB local job
through review and human verification. Retire the stopped image only
after checking references, open files and the recorded identity.
Physical seats, hotplug, suspend and other platforms remain untested.
