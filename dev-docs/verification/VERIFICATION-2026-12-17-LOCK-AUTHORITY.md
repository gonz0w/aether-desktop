# Independent lock holder trial, December 17, 2026

**One holder can die without returning the desktop. Losing the last
holder returns it without authentication.** Do not ship this as a
lock authority. The [15 observations](VERIFICATION-2026-12-17-LOCK-AUTHORITY.json)
demonstrate why both the lifetime of the X connection and the cause of
return matter for [#225](https://github.com/gonz0w/fvwm-x/issues/225).

## What the trial distinguishes

The [driver](../../tests/live_x/lock_authority_live.py) creates one
private Linux ARM64 Xvfb server, one persistent test window and separate
process groups for the [native holders](../../tests/lock_authority_trial.c).
The test window initially receives a synthetic button press. The owner
maps an opaque 800 × 600 window, takes keyboard and pointer grabs and
synchronizes before transferring a reference to the open X connection.
A failed grab aborts acquisition. The driver passes the descriptor to
the keeper and closes its own copy before testing. Neither holder issues
further X requests. During the single-owner control the driver simply
closes its copy.

The separate observer requires both grab attempts to return AlreadyGrabbed
before and after a synthetic click. It checks four root corners and the
point over the original window for the cover color, then checks that the
window got no button press. Return requires both grabs available, the
original window still present under the same root, its own color visible
and a delivered press. Acknowledgment or child exit alone cannot satisfy
these observations.

The driver is also the **synthetic verifier**. It creates a separate
private sequenced socket pair for each holder. Linux supplies the
[peer and per-message credentials](https://man7.org/linux/man-pages/man7/unix.7.html).
Each holder requires the launching peer, the current random attempt
identifier, then a positive reply with its own fresh 16-byte challenge.
Each receive waits up to 1.5 seconds. An invalid or missing reply parks
that holder without retry. An accepted holder acknowledges once and
exits. In the two-holder success case the driver checks that the first
exit leaves the cover and grabs in place before approving the second.

This checks message origin under the fixture's trust assumptions. The
test driver has no login or seat authority. It checks no password,
biometric or user identity. No output can assert authenticated unlock.
The driver controls the handoff, verification and observation, so this
is not independent security assurance.

## Failure and return observations

| Case | Observed result |
| --- | --- |
| Single owner killed with SIGKILL | The test desktop returned without any approval. |
| Competing grabs held at admission | The owner refused and exited 3. After the observer released its grabs the test window was usable. |
| Both holders approved | Distinct challenges. The desktop returned after both acknowledgments and exits. |
| Owner killed, keeper alive | Cover and grabs held. A fresh synthetic approval to the survivor allowed observed return. |
| Keeper killed, owner alive | The same checks passed with roles reversed. |
| Owner then keeper killed | Still held after the first death. The last death exposed the desktop without approval. |
| Premature success, previous attempt, wrong challenge, denial, short or oversized verdict | Each surviving keeper parked. Cover and grabs remained until forced test teardown. |
| Exact reply from a different process with the same UID and inherited socket | Rejected. The keeper parked and held. |
| Verifier channel closed or verdict expired | Each keeper parked and held. |

All 15 cases reached the expected observation. The two unapproved
returns are **failures of protection**. They cannot be counted as
successful unlocks. In the nine rejection cases the harness deliberately
killed the parked keeper to clean up. Each process also has a 20-second
lab escape alarm that could itself expose this private desktop. No such
timer is suitable for a real lock.

## Reproduce in an isolated Linux guest

Use a disposable, unprivileged account with no display environment,
the repository test tree, Python 3.12, Xvfb, XTest and Xlib development
files. The driver creates its own local display with TCP disabled.
The native client rejects root and an ambient DISPLAY and checks the
explicit display, geometry and trial marker before acquiring grabs.
The marker is an accidental-use check. The experiment must never run
on a real session.

```sh
set -eu
umask 077
ulimit -c 0
unset DISPLAY XAUTHORITY WAYLAND_DISPLAY
mkdir out
printf '%s\n' '#define _GNU_SOURCE 1' >out/config.h
timeout 120 cc -Iout -std=c11 -Wall -Wextra -Werror -O2 \
    tests/lock_authority_trial.c -lX11 -o out/authority
timeout --kill-after=4 120 python3 -B \
    tests/live_x/lock_authority_live.py out/authority
```

Ubuntu ARM64, UID 65534, GCC 13.3.0, Python 3.12.3, Xvfb
`2:21.1.12-1ubuntu1.9`, libX11 `2:1.8.7-1ubuntu0.1`, libXtst
`2:1.2.3-1.1ubuntu0.1`. The executable occupied 71,712 bytes.
The archived manifest matched all 231 sources and the guest binary
hash matched after the run. No test processes remained or PID limit
hits occurred. The lab returned to stopped. The [tracker](../PROJECT-TRACKER.md#r1-independent-lock-authority-trial--225)
records artifact limits and retention.

## What stays open

The two deaths were sequential. The checks sample a static root with
no WM. They do not prove uninterrupted coverage, keyboard isolation,
hotplug safety, survival under input load, server failure handling,
trusted credential entry, physical seat control or authenticated return.
The quiescent connection has no event reader or topology recovery.
The fixture has no restart protocol, loss reporter, atomic joint release
or protection against a compromised peer or other trusted X clients.
No installed session, Linux AMD64, BSD, hardware, sleep or resume test
ran. See the [authority decision](../decisions/NATIVE-SAVER-AND-LOCK-2026-12-17.md#independent-holder-and-return-decision)
for the next acceptance boundary.
