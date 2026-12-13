# Whole-session costs of the private bus and desktop services

December 13, 2026 · Linux ARM64 · #209, #210, #29 and #226

**The broker, Notify and direct settings portal together added a
median 13,620 KiB of sampled idle RSS and 3,719 KiB of PSS** over
the same desktop without a broker. All 15 sessions completed the
workload and logged out. These numbers describe ready services on
a staged desktop with a background failure. They cannot establish
the cost of a fully rendered release session.

## Three matched blocks

Subtract within each block, then take the median of those three
differences. Each memory observation is the maximum sum in one idle
poll. CPU here is lifetime usage collected at exit. Times are in ms.

| Added to the comparison desktop | RSS differences (KiB) | PSS differences (KiB) | CPU differences (ms) |
| --- | --- | --- | --- |
| Broker over desktop | +6780, +4580, +4656 | +4018, +1851, +1923 | +22.923, +40.046, −17.378 |
| Notify over broker | +3400, +3464, +5536 | −825, −752, +1309 | +35.875, +84.122, −29.048 |
| Portal over broker | +1368, +3456, +3528 | −1483, +584, +641 | +43.058, +39.523, +59.956 |
| Both over broker | +6892, +6800, +8964 | −241, −294, +1796 | +90.315, +6.239, +17.446 |
| All three over desktop | +13672, +11380, +13620 | +3777, +1557, +3719 | +113.238, +46.285, +0.068 |

RSS counts shared pages repeatedly. PSS apportions them. Negative
PSS differences do not establish savings. In the first block alone,
FvwmDesktop ended at 14,044 KiB PSS with the broker and 11,978 KiB
with both services. That swing exceeds the combined difference.
The paired CPU increments also vary substantially.

The links open normalized receipts. Each row spans three launches.
All runs reported zero major faults and zero input blocks.

| Profile | Residents | Idle polls | Idle CPU (ms) | Waited CPU (ms) | Voluntary switches | Involuntary switches | Minor faults | Output blocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Desktop](R1-2026-12-13-STACK-PARENT.json) | 7 | 649 | 0–10 | 414.921–510.053 | 18493–18586 | 0–1 | 14429–14775 | 16–24 |
| [Broker](R1-2026-12-13-STACK-BROKER.json) | 8 | 654 | 0–10 | 437.844–492.675 | 18525–18581 | 0–2 | 14745–15019 | 24–32 |
| [Broker + Notify](R1-2026-12-13-STACK-NOTIFY.json) | 9 | 655 | 0–10 | 463.627–569.141 | 18918–18942 | 0 | 15232–15497 | 24–32 |
| [Broker + portal](R1-2026-12-13-STACK-PORTAL.json) | 9 | 657 | 10–20 | 480.902–552.631 | 18919–19162 | 0–2 | 15047–15091 | 24–32 |
| [Broker + both](R1-2026-12-13-STACK-BOTH.json) | 10 | 643 | 10 | 491.258–528.159 | 19370–19431 | 0–2 | 15379–15952 | 24–32 |

All 3,258 idle polls retained the required resident identities and
memory counters. The longest within-idle gap was under 70 ms. Two
other PIDs disappeared during block two, 1449 in the desktop case
and 1164 with Notify. Keep two partial polls and seven partial
intervals for wider tree and thread observations.

Every core and all 109 adopted children returned zero. One adopted
PID per launch was outside the fixed resident set and absent from
the process samples. Keep its usage in the session total without
assigning it to a service. Twelve brokers exited zero and six direct
backends retired on SIGTERM. No unexpected observer X errors or
cleanup failures occurred. The final process listing showed no
session children. The lab is stopped.

Every launch logged early misses for the compiled-in MFL and defaults
paths. The staged configuration and explicit MFL launch supplied
the measured desktop. MonitorUI retained module scale and the private
SVG background failed pixmap preparation on all five profiles.
Preserve this common limitation for #210. These runs do not qualify
wallpaper, scale behavior or the installed release layout.

## What ran

Use the [PR444 portal build](VERIFICATION-2026-12-13-REDUCED-COSTS.md)
for **every** profile. All 114 staged files and 67 library inputs
were checked before and after, along with the two overlaid test
scripts and the retained source manifest. The build has session
D-Bus and the settings portal enabled. The no-broker session uses
the same binaries. This isolates runtime choices. Reuse the PR444
link and install costs, [PR443 Pager and IconMan runs](VERIFICATION-2026-12-13-SESSION-FEATURES.md)
and [PR445 active service runs](VERIFICATION-2026-12-13-ACTIVE-SERVICES.md)
at their original scopes. Their runs do not supply any of these pairs.

The [session driver](../../tests/live_x/desktop_session_live.py)
starts a fresh 1440×900×24 Xvfb and private home per launch. Each
desktop contains the core, Backer, Desktop, Buttons, two Event
processes and MFL. The four bus cases add a private dbus-daemon
with an empty service directory. Notify starts through StartFunction.
The driver launches the direct portal backend. Before idle and again
after activity it checks service ownership, executable identities,
absence of disabled owners and the typed portal reply where applicable.
All six portal sessions returned uint32 zero for reduced motion.
The fixture supplied no animation transitions. Public frontend
activation and busy service traffic are outside this workload.

Readiness includes broker setup, the desktop settings reply, SlateBar
title and bus probes, excluding Xvfb launch. It does not establish
first paint. After 500 ms settling, the fixture observes 12 seconds
idle, then exercises three settings editor cycles, twelve settings
queries, eight discovery/search/files rounds, twelve F12 samples and
normal logout. The observer checks PID and start ticks for each
resident, verifies the parent and executable, then sums RSS and PSS
within each poll. The private broker and backend have the driver as
parent. One CPU tick represents 10 ms. A zero tick delta can include
work below that resolution.

## Kernel accounting

Collect additive usage across three disjoint sets of waits.

1. Take the difference in child usage across the core wait, including
   usage propagated by children it reaped.
2. After the last D-Bus query, wait for the directly owned broker and
   backend and measure that separate difference. Notify belongs to
   the desktop tree. The broker's own handling of probes counts.
3. After harness teardown, collect remaining adopted children with
   `wait4` until the subreaper has no children. Fail on a regressing
   counter, timeout or process limit.

This captures lifetime user and system CPU, voluntary and involuntary
switches, minor and major faults and input/output blocks reported
through waits. The driver, Xvfb, screenshot programs and dbus-send
clients are excluded. It cannot recover usage that Linux never
propagated to a wait. Per-process maximum RSS is never added or
subtracted. The cgroup-v2 mount was read-only, with no delegated
subtree or mounted private trace instances. The kernel also omitted
`/proc/self/sched`. No controller, mount or privilege changes were
made. Keep charged peak and scheduler wakeups unavailable in each
receipt. Context switches measure a different event. Any later use
of the driver's optional trace or cgroup arguments covers the core
tree only. Counting a separate broker and backend there will require
explicit inclusion.

## Repeat and review

Use the existing offline Ubuntu ARM64 LinuxKit setup with two CPUs,
3 GiB, the retained libpng path and PR444's `stage-por/usr/local`
as absolute `prefix`. Run from this tree with a fresh absolute
`out` directory. Keep the driver exclusive and bound each launch
to 45 seconds.

```sh
for block in 1 2 3; do
    set -- parent broker notify portal both
    if [ "$block" = 2 ]; then set -- both portal notify broker parent; fi
    for profile do
        python3 -B tests/live_x/desktop_session_live.py --prefix "$prefix" \
            --version 1.1.6 --observe-only --workload-observe \
            --cost-profile "$profile" --artifacts-dir "$out/$block-$profile" || exit 1
    done
done
```

The [measurement record](VERIFICATION-2026-12-13-WHOLE-SESSION.json)
includes identities, partial coverage, terminal counters, waits and
all paired differences. Local raw evidence and the verified export
manifest are retained under `builddir/r1-whole-session-20261213`.
Use the [profile helper](../../tools/maintenance/profile_report.py)
on each profile separately. Twelve proposals per profile use the
maximum plus the larger of range or quantum. Keep the 60 proposals
separate from the [existing limits](R1-BUDGETS-2026-12-13.json).
No release decision or installed behavior changes here.

Keep #209/#29/#226 open for the missing counters, reviewed limits
and wider qualification. These polls cannot settle the two
[#210 Buttons exceptions](VERIFICATION-2026-12-13-BUTTONS-ATTRIBUTION.md).
The uninstrumented 1× redraw and release-layout peak still require
their own dispositions. Physical docking stays flagged under #222,
AMD64 stays deferred and #43/#80 stay parked.
