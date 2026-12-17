# Native screensaver trial, December 17, 2026

**Keep server blanking as the default.** On two private Linux ARM64
displays, the [native client](../../tests/native_saver_trial.c) supplied
a consistent solid color and reported how activation started. Both
server blanking and the client returned to the desktop on motion.
For ordinary blanking, the server needs no extra client. Keep the
prototype uninstalled until there's a reason to customize presentation.

This covers the display experiment in the [#225 proposal](../decisions/NATIVE-SAVER-AND-LOCK-2026-12-17.md#proposed-next-experiment).
**Anyone can dismiss this saver.** It never grabs input, handles
credentials, reports protection or requests power changes. The next
lock decision still needs an independent provider that can demonstrate
continuous enforcement, report loss and attest an authenticated
return for the same attempt. Automatic locking and installed clipboard
capture stay off. Coordinated suspend remains unavailable.

## What ran

The [driver](../../tests/live_x/native_saver_live.py) creates a private
FVWM session per group with the existing provider fixtures. Only the
driver temporarily changes the private server timeout. The client
refuses an ambient DISPLAY and requires an explicit local display and
a matching trial marker. The marker prevents accidental use and offers
no authentication. The client claims external saver attributes while
inactive and waits for saver and root events. It resizes the active
server window and refreshes the next mapping on wake. The trial stops
at 16 roots maximum, 1,024 events or a 90-second alarm. Each server
here had one root.

[Compact observations and SHA-256 identities](VERIFICATION-2026-12-17-NATIVE-SAVER.json)
cover both failures and both corrected groups. The same corrected
71,936-byte executable ran in both groups. A wrong marker exited 2,
a second claimant exited 3 with BadAccess and the original claimant
still worked. The four server settings matched their original values
`[600, 600, 1, 1]` at cleanup in each group.

### Idle and manual Lock on Xvfb

| 1440 × 1000 | Activation observed (ms) | Motion to off (ms) |
| --- | ---: | ---: |
| Server, one-second idle | 1037.850 | 0.235 |
| Native, one-second idle | 1020.422 | 0.531 |
| Server, forced | 0.087 | 0.198 |
| Native, forced | 8.818 | 0.601 |

Idle counters reached 1038 and 1021 ms respectively. Native notifications
distinguished timeout from forced activation. XTest pointer motion woke
each case. All 15 root pixel reads matched `#142130` across initial and
settled idle and forced activation. The client took 51.686 ms to be
observed ready. Across a quiet half second, RSS stayed at 2,380 KiB,
scheduled time at 1,040,291 ns and voluntary/involuntary context switches
at 23/0. Switch counts are only a wakeup proxy. No hardware wakeups or
server resource deltas were measured. These single observations include
request and observer overhead, including 50 ms polling where applicable.
They cannot establish a performance advantage.

Forced presentation alone started no locker. Explicit Lock during
presentation started exactly one harmless xlock stand-in. The same
generation remained running with protection unconfirmed after motion
and again after killing the active renderer. Suspend returned unavailable
both before Lock and after renderer loss. The fixture recorded start
and release, then disappeared. The outer subreaper recorded one adopted
xlock. No power tool ran.

### Active output changes on dummy Xorg

| Layout | Root | Primary | First matching sample (ms) | Reads including repeat |
| --- | --- | --- | ---: | ---: |
| Initial | 1920 × 1080 | DUMMY0 | 26.197 | 10 |
| Add DUMMY1 at 1920,0 | 3200 × 1080 | DUMMY0 | 54.711 | 20 |
| Switch primary | 3200 × 1080 | DUMMY1 | 31.009 | 20 |
| Remove DUMMY1 | 1920 × 1080 | DUMMY0 | 47.101 | 10 |

DUMMY1 measured 1280 × 1024. Each check read the mapped window's
override flag and root-sized geometry, then the four corners and center
of every active monitor on the root. All 60 reads matched, with no
incomplete sample after RandR confirmed each layout or 250 ms later.
Times include the layout command when used and the RandR query. Changes
between observations could go unseen. Both groups reported saver on,
kind blanked, after SIGKILL of the active client and then woke on motion.
No locker started in the layout group.

## Retained failures and correction

The original Xvfb run (a) reached external idle and expired at the
combined geometry and color check. It did not isolate the discrepancy.
With no WM, a forced Xvfb control using the same client matched all five
points on both root and saver. The first dummy Xorg run (b) added
diagnostics. Under FVWM it found a full-size mapped window with both
upper corners showing the panel color `#202a31`. The other three points
matched. Both groups stopped before completing their remaining cases.

For the one correction per group (c), request override-redirect explicitly
and replace the background pixel with a one-pixel pixmap retained per
screen until disconnect. Check the actual override flag and repeat the
settled reads. The color expectation stayed fixed. These runs do not
separate the effects of the two changes.

## Reproduction and limits

Use a disposable Linux lab with Xvfb, dummy Xorg, RandR tools, XTest,
Xlib and Xss development files, Python 3 and a matching private
[PR488 installation](VERIFICATION-2026-12-14-LOCKER-RETRY.md) at `P`.
Use a fresh scratch directory containing the test tree and FVWM default
inputs. Keep assertions enabled. The config stub is for this isolated
compile only. Never replace a configured build header.

```sh
set -eu
umask 077
ulimit -c 0
unset DISPLAY XAUTHORITY WAYLAND_DISPLAY
export LD_LIBRARY_PATH="$P"
printf '%s\n' '#pragma once' > config.h
timeout 120 cc -I. -std=c11 -O2 -Wall -Wextra -Werror \
    tests/native_saver_trial.c -lX11 -lXss -o native-saver
run_saver_group() {
    output=$1
    shift
    timeout 120 python3 -B tests/live_x/native_saver_live.py \
        --saver "$PWD/native-saver" --session "$P/bin/fvwm-session" \
        --fvwm "$P/bin/fvwm3" --modules-dir "$P/libexec/fvwm3/1.1.6" \
        --data-root "$P/share/fvwm3/default-config" \
        --artifacts-dir "$PWD/$output" "$@"
}
run_saver_group idle
run_saver_group outputs --topology
```

The lab used GCC 13.3.0 and the existing Linux subreaper wrapper around
each driver. It used the extracted Ubuntu ARM64 libxss-dev
`1:1.2.3-1build3` header with `-I../dev/usr/include` and the installed
runtime with `-l:libXss.so.1`. Package SHA-256 was
`a6c8eb18ffb110de1c942588aab20b3c2419320e62f2eb51ad2db4f2c96cd9b3`.
No package installation or product dependency change. Verified installed
hashes and the 232 final source inputs. No remaining test processes or
PID limit hits. Returned the lab to stopped with under 4 MiB of local
trial artifacts and 19 MiB in the guest at shutdown. See the
[tracker](../PROJECT-TRACKER.md#r1-native-screensaver-trial--225) for retention.

No Linux AMD64, BSD, physical output, multiple-root, compositor, theme,
real authentication, suspend or resume qualification. No installed
behavior or release gate changes. [#225](https://github.com/gonz0w/fvwm-x/issues/225)
remains open.
