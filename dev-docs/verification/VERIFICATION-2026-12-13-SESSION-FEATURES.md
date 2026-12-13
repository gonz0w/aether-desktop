# Paired desktop costs for FvwmPager and FvwmIconMan

December 13, 2026 · #209, #29, #226 and the #210 handoff

Launching Pager increased the median paired resident RSS sum by
6,296 KiB. IconMan increased it by 4,260 KiB. Both modules already
ship in this reference install and both used the same set of resolved
libraries as the parent desktop. All nine sessions passed the fixed
workload and normal logout. The [run records](VERIFICATION-2026-12-13-SESSION-FEATURES.json)
include each paired difference, resident identity, last memory counters,
exit accounting and proposed limits.

## Results

Each column covers three independent launches. The links open normalized
receipts for the [profile helper](../../tools/maintenance/profile_report.py).
All times below are milliseconds.

| Observation | [Parent](R1-SESSION-2026-12-13-PARENT.json) | [Pager](R1-SESSION-2026-12-13-PAGER.json) | [IconMan](R1-SESSION-2026-12-13-ICONMAN.json) |
| --- | ---: | ---: | ---: |
| Idle residents | 7 | 8 | 8 |
| Idle polls | 645 | 639 | 640 |
| Sampled RSS peak (KiB) | 32,204–34,264 | 38,500–40,524 | 36,760–36,844 |
| Sampled PSS peak (KiB) | 19,497–21,559 | 21,130–23,164 | 20,636–20,708 |
| Idle resident CPU | 0 | 0–10 | 0 |
| CPU collected on exit | 672.904–755.432 | 675.441–707.256 | 656.536–782.732 |
| Settings and bar ready | 170.835–205.391 | 165.887–235.239 | 142.977–230.060 |
| Median key to Echo | 0.170–0.256 | 0.191–0.284 | 0.225–0.350 |

For each block subtract its parent from the corresponding extra.
The last idle RSS and PSS sums matched their respective sampled peaks
in each session. No individual process high-water marks were summed.

| Change | Block 1 | Block 2 | Block 3 |
| --- | ---: | ---: | ---: |
| Pager RSS (KiB) | +8,008 | +4,240 | +6,296 |
| Pager PSS (KiB) | +3,359 | −429 | +1,651 |
| Pager CPU on exit (ms) | +2.537 | −67.030 | −21.792 |
| IconMan RSS (KiB) | +4,260 | +2,496 | +4,640 |
| IconMan PSS (KiB) | +831 | −914 | +1,211 |
| IconMan CPU on exit (ms) | +109.828 | −98.896 | −9.894 |

RSS counts shared pages in each process. PSS apportions them. In
block two alone, the parent's FvwmDesktop ended at 11,952 KiB PSS,
versus 9,880 and 9,904 KiB alongside Pager and IconMan. That difference
exceeds either negative group delta. The modules' own last PSS was
2,523–2,533 KiB for Pager and 1,610–1,617 KiB for IconMan.
The pairs do not establish CPU or memory savings.

### File costs

| Resident executable set | Distinct executable bytes | Additional executable bytes | Resolved library bytes |
| --- | ---: | ---: | ---: |
| Parent | 14,060,513 | 0 | 8,787,328 |
| With Pager | 15,698,281 | 1,637,768 | 8,787,328 |
| With IconMan | 15,833,825 | 1,773,312 | 8,787,328 |

The common [PR262 measurement prefix](VERIFICATION-2026-10-26-R1-REFERENCE-PROFILES.md)
contains 100 files and 61,114,438 content bytes. Enabling either
module adds zero files to it. Count each selected executable once,
including the single FvwmEvent file behind two processes. Resolve
dynamic executables with `ldd` under the measured library path and
deduplicate canonical absolute paths including the loader. The 29
resolved files exclude virtual kernel mappings, dynamically opened
plugins, build tools and programs outside the resident set. They
describe loader resolution, not actual page residency or package size.

The initial dependency check stopped before launching a session because
`ldd` rejected FvwmDesktop. The optional `file` utility was absent.
`readelf -lW` showed load segments and no interpreter or dynamic segment
on the static Go binary. The corrected preflight checked those headers
before using `ldd` on dynamically linked executables.

## What the observer counted

The [fixture](../../tests/live_x/desktop_session_live.py) uses the
existing child subreaper in a fresh Linux driver. The resident set is
the core, Backer, Desktop, Buttons, two Event processes and MFL, plus
only the selected extra. The extra starts through the generated
StartFunction. The fixture records bar readiness, waits 500 ms on
every side and samples 12 seconds idle. It then runs three editor
cycles, twelve settings queries, eight discovery/search/files rounds,
twelve synthetic key samples and logout. Readiness measures the
settings reply and SlateBar title. It does not time the first paint
or interaction with the optional module.

All 1,924 idle polls retained the expected paths, PID/start identities,
direct parentage and both memory counters. The longest within-idle
gap was under 67 ms. CPU deltas use 100 Hz process ticks. A zero
delta means no tick advanced between the first and last idle samples.
In block one, a new thread made one parent interval partial. In block
three PID 1151 disappeared during a Pager poll, leaving one partial
sample and two partial intervals. It was outside the fixed resident
set. Preserve these gaps for full-tree accounting.

The driver takes the difference in user plus system CPU for waited
children across the core wait. Capture helpers have already finished
and Xvfb remains live across this window. The wait returns accumulated
lifetime CPU, including usage propagated by children the core reaped.
After harness teardown the driver collects each remaining adopted
child with `wait4`, stopping at an empty child set, two seconds or
the observer's process bound. Only an empty child set yields a total.
All 59 adopted children returned zero. The exported records matched
their resident PIDs. An independent process listing found no residual
session processes. All core exits were zero, with no unexpected X
errors or observer cleanup errors.

This measure excludes Xvfb, the driver and the two menu captures.
It cannot recover usage the kernel never passed through waits or
separate idle CPU from activity. Neither existing ARM64 lab exposed
a writable cgroup parent or private tracing instances. The AppleHV
guest needed a single command to keep its VM alive during inspection.
Both labs are stopped. No mounts, privilege or controller changes
were made. True wakeups and charged peak remain unavailable.

## Reproduction and decision

Use the verified [PR442 payload](VERIFICATION-2026-12-13-SESSION-IDLE.md)
with the PR262 measurement prefix. Replace the desktop driver and add
`tests/live_x/settings_snapshot.py` from this revision. Retain the
PR442 observer and the other twelve original Python inputs. Verify all
115 hashes before and after. The archived fixture logs missing early
/usr/local defaults and MFL paths as before. The staged configuration,
explicit ModulePath and MFL launch supply the measured session.

Run in a dedicated Ubuntu ARM64 LinuxKit lab with two CPUs, 3 GiB,
a private 1440×900×24 Xvfb per launch and the retained libpng 1.6.59
directory first in `LD_LIBRARY_PATH`. The distribution library used
for PR442 was different. Set `prefix` to the absolute staged usr/local
path and `out` to a new private directory. From the prepared tree run

```sh
for block in 1 2 3; do
    set -- parent pager iconman
    if [ "$block" = 2 ]; then set -- iconman pager parent; fi
    for profile do
        python3 -B tests/live_x/desktop_session_live.py --prefix "$prefix" \
            --version 1.1.6 --observe-only --workload-observe \
            --cost-profile "$profile" --artifacts-dir "$out/$block-$profile" || exit 1
    done
done
```

Local receipts and diagnostics live in
`builddir/r1-session-features-20261213`. The nine runs took about
160 seconds. The shared parent in each block supplies both paired
comparisons. The machine record provides platform and instrumentation
digest inputs. Use the PR262 report's canonicalization and its
compiler, artifact and configuration inputs.

The [existing reference policy](../decisions/R1-REFERENCE-PROFILES-2026-10-26.md)
gives eight empirical proposals per population. Compare only like
contexts. The helper rejected comparisons between different populations.
Keep these observations separate from the [original 48 limits and five
missing rows](R1-BUDGETS-2026-12-13.json) and PR442's resident series.
Keep both [#210 exceptions](VERIFICATION-2026-12-13-BUTTONS-ATTRIBUTION.md)
open. These desktop runs cannot determine release-layout high-water
memory or isolated 1× redraw time. Complete session counters, reduced
build and remaining optional profiles, current release binaries and
physical qualification still need their own evidence.
