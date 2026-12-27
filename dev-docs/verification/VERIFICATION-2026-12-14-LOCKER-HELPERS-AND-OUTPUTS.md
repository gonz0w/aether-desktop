# Locker helper cost and output changes, 2026-12-14

[Issue #225](https://github.com/gonz0w/fvwm-x/issues/225) on PR485
(`0bdd48d81bd77249a17144230dd0116ab9e3b39f`). The 867 adopted
children in the [prior run](VERIFICATION-2026-12-14-LOCKER-PROVIDERS.md)
came from a fixture that could not run the packaged blank saver normally.
The installed FVWM binaries are unchanged. The corrected fixture also
observed the same locker through four Xorg dummy layouts.

## Isolating the repeated exits

Ubuntu 24.04 ARM64, XSecureLock 1.9.0-1build1. The installed
`/usr/libexec/xsecurelock/saver_blank` shell script runs `exec sleep 86400`.
The fixture's private PATH omitted sleep. The saver exited 127 and was
restarted repeatedly. Startup acknowledgment and both grabs still worked,
so the earlier assertions alone could miss this failure.

Ran the packaged locker directly on a private 1440×1000 Xvfb without
FVWM. Set XSECURELOCK_SAVER to saver_blank. Varied only the sleep
symlink in the private command directory. Held the observation for five
100 ms intervals after seeing both grabs. Terminated only the owned
direct child and verified both grabs were available again. A test-only
Linux child subreaper counted adopted exits by reading each waitable
child's comm before collecting it. CPU seconds include the test driver,
X server and descendants collected by the supervisor.

| Direct sample | Missing sleep diagnostics | Adopted process-group placeholders | Total adopted exits | CPU seconds |
| --- | ---: | ---: | ---: | ---: |
| Original private PATH | 1,001 | 1,002 | 1,005 | 0.9693 |
| Added /usr/bin/sleep only | 0 | 2 | 4 | 0.1246 |

In a separate two-second corrected sample, the same locker, saver
multiplexer, sleep and two placeholders were present at both readings.
Their respective RSS values were 3,844, 2,536, 1,632, 884 and 880 KiB.
RSS includes shared pages. These short observations isolate the defect.
They cannot establish representative desktop CPU or memory budgets.

The [driver](../../tests/live_x/session_locker_live.py) now provides only
the additional sleep utility and checks for a stable, nonempty set of
sleep PIDs and birth times beneath the verified locker across rediscovery
and refusal checks. It still keeps real power tools out of PATH. The
installed Xvfb run collected ten adopted exits including six FVWM module
exits, with two placeholders and no task-limit hits. Both installed runs
passed competing ownership, retry, startup, busy and suspend refusal,
provider death, stand-in success and missing-program failure.

## Output changes on the installed session

The [topology probe](../../tests/live_x/session_locker_topology.py) uses
the [private dummy configuration](../../tests/live_x/xorg-dummy.conf).
Xorg core 2:21.1.12-1ubuntu1.9, dummy 1:0.4.0-1build1 and libXcomposite
1:0.4.5-1build3. A direct inspection showed only the inset obscurer in
the ordinary root tree. The direct run also logged overlap and raise
diagnostics during layout changes. The installed probe borrows the
Composite overlay while the child is live, checks its named background
and saver descendants and releases the reference before provider teardown.
See the [provider window hierarchy](https://github.com/google/xsecurelock/blob/v1.9.0/main.c#L865-L887)
and [resize handling](https://github.com/google/xsecurelock/blob/v1.9.0/main.c#L1174-L1188).

| Sample | Active outputs | Primary | Root, viewable overlay, background and saver |
| --- | --- | --- | --- |
| Initial | DUMMY0 | DUMMY0 | 1920×1080 |
| Extend to the right | DUMMY0 and 1280×1024 DUMMY1 at +1920+0 | DUMMY0 | 3200×1080 |
| Change primary | DUMMY0 and DUMMY1 | DUMMY1 | 3200×1080 |
| Disable new primary | DUMMY0 | DUMMY0 | 1920×1080 |

At each sample Xlib and RandR agreed on the root. All three mapped
rectangles began at 0,0 in their respective parents. The direct child,
locker generation, startup report and window IDs remained the same.
Independent keyboard and pointer grab attempts both returned AlreadyGrabbed.
No unexpected observer X errors. Thirteen adopted exits including five
placeholders and six FVWM modules, zero task-limit hits.

These samples do not prove continuous pixel coverage, input ownership
between samples, physical hotplug, authenticated unlock or secure readiness.
No credentials, authentication attempt, host display, suspend or power
action. Keep suspend refused and installed capture off. Idle and display
power coordination, authentication failure, BSD runtime profiles, physical
and resume checks, independent security and full provider costs remain open.

## Reproduce the installed checks

Use an isolated Linux guest with a reaping init, procfs, pidfds, the
packages above, Xvfb, xrandr and Python 3. Use the verified
[PR485 installation](VERIFICATION-2026-12-14-LOCKER-PROVIDERS.md#receipts-and-remaining-work)
or rebuild a coherent prefix. From the source root set P to the prefix,
M to its versioned module directory and OUT to a fresh output path.
For the staged prefix include P in LD_LIBRARY_PATH for its matching libpng.

```sh
for mode in xvfb dummy
do
    set --
    if test "$mode" = dummy
    then
        set -- --topology
    fi
    timeout 105 python3 -B tests/live_x/session_locker_live.py "$@" \
        --session "$P/bin/fvwm-session" --fvwm "$P/bin/fvwm3" \
        --modules-dir "$M" --data-root "$P/share/fvwm3/default-config" \
        --artifacts-dir "$OUT/$mode" || exit 1
done
```

The Xvfb run preceded the optional Xorg entry point. The Xorg run used the
final driver including the shared assertions. Both used the same checked
installation. The lead retains the local subreaper, controls, diagnostics,
manifests and results in `builddir/r1-locker-cost-20261214` through review.
The guest returned to stopped with no live fixture clients.

| SHA-256 receipt | Digest |
| --- | --- |
| Direct controls and Xvfb manifest | `40516d22d16252dd1269f78a3da13cf37511d2442ba7830f4b465258245fe089` |
| Xorg controls and session manifest | `267508a08d264d3226091dfa62cb424ba027e84e5918a9e8573249998dadb81f` |
| Xvfb session | `766bc1aee22099cd57c556d5e89cbbe261298e24adab4313636fcb66f5317c47` |
| Xorg session | `ca2c0dbdcac8bc30d0d989f486cfad3dc1dfa30fdfebea8538b4854d57a12103` |
