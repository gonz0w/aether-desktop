# Desktop idle accounting for seven resident processes

December 13, 2026 · #209, #29 and #226

The [session observer](../../tests/live_x/session_observer.py) now stops
polling exited children. Three Linux ARM64 sessions identified all seven
expected residents at every idle poll. These measurements establish a
separate reference for that population. The [original manifest](R1-BUDGETS-2026-12-13.json)
still has 48 numeric rows and five missing desktop measurements.

## What made 415 samples partial

In the [PR262 desktop runs](VERIFICATION-2026-10-26-R1-REFERENCE-PROFILES.md),
startup child 407 in run two and 556 in run three vanished before idle.
The observer retained every discovered identity in its preferred scan
list. It tried the same absent PID on all 208 and 207 subsequent idle
polls. Run one had 206 complete idle samples. Preserve the original
results, including those failures.

The observer keeps a disappearance poll partial. On a missing stat
record it checks whether the PID directory itself has gone. Only then,
or on seeing a different start tick, does it retire the descendant
identity. A missing stat in a present directory retains the identity
for later polls. The root remains pinned. Reused PIDs require fresh
ancestry checks. The [fixtures](../../tests/test_session_observer.py)
reproduced both persistent partial coverage and exhausted identity
slots before the fix. They also cover reparenting and unreadable or
changing executable links.

## Repeat and separate resident observations

The first three sessions repeated the original desktop workload with
the identity repair. Two had complete idle sampling. In the first,
PID 258 disappeared mid-poll and four tasks joined during a different
interval. One of 209 samples and three intervals were partial. The
other runs had 211 and 214 samples. No tree limit follows.

Before the second series we fixed the resident list from the archived
desktop startup configuration and the fixture's MFL launch. The observer
now reads each selected process's Linux `exe` link during idle, checks
it again before the final stat and records a missing or changed link
as partial. Link targets are sampled paths. They cannot rule out an
intervening exec that returns to the same path.

Across 641 samples and 638 within-idle intervals, each run retained one
core and six direct children with stable PID, start ticks and exact
staged executable paths. All RSS and PSS counters were readable and
all process CPU counters were monotonic. One scan in the first run
missed PID 668 and two tasks joined in another interval. The full
observer therefore retains one partial sample and three partial
intervals. PID 668 was outside the seven verified PIDs. Task counts
affect switch accounting. CPU comes from the process stat, including
its threads. No process or interval was discarded from the resident
series.

| Resident | Last RSS range (KiB) | Last PSS range (KiB) |
| --- | ---: | ---: |
| fvwm3 | 7,624–7,628 | 4,131–4,135 |
| FvwmBacker | 3,588–3,596 | 1,391–1,395 |
| FvwmDesktop | 9,432–9,908 | 9,428–9,904 |
| FvwmButtons | 6,308–6,320 | 2,940–2,941 |
| FvwmEvent, both instances together | 2,864–2,872 | 454–457 |
| FvwmMFL | 1,920 | 676 |

These are process footprints. Removing a feature could also change
shared pages and work in other processes. Incremental costs require
matched parent and feature runs.

| Seven residents | Run 1 | Run 2 | Run 3 | Proposed limit |
| --- | ---: | ---: | ---: | ---: |
| Idle samples | 212 | 215 | 214 | — |
| Sampled RSS peak (KiB) | 31,740 | 32,216 | 32,244 | 32,748 |
| Last RSS (KiB) | 31,740 | 32,216 | 32,244 | 32,748 |
| Sampled PSS peak (KiB) | 19,023 | 19,489 | 19,507 | 19,991 |
| Last PSS (KiB) | 19,023 | 19,489 | 19,507 | 19,991 |
| Observed CPU (ms) | 20 | 10 | 0 | 40 |

Sum the seven counter records per poll, then take the
maximum and the last sum separately. Here they happened to coincide.
RSS can double-count shared pages. PSS apportions them. Neither is
a continuous peak. Sum each process's last minus first idle ticks
and multiply by 10 ms. Zero means no tick advanced between samples.
The requested interval was 50 ms plus collection time. The largest
observed gap within idle was 61.5 ms rounded up.

The [normalized receipt](R1-RESIDENTS-2026-12-13.json) uses the
[existing proposal rule](../decisions/R1-REFERENCE-PROFILES-2026-10-26.md)
with 4 KiB RSS, 1 KiB PSS and 10 ms CPU quanta. The helper refuses a
comparison to the original desktop context. These proposals have no
release disposition. Keep both [Buttons exceptions](VERIFICATION-2026-12-13-BUTTONS-ATTRIBUTION.md)
open. An idle RSS sample cannot clear a lifetime high-water or redraw
exception.

## Reproduction and limits

Use the [run records](VERIFICATION-2026-12-13-SESSION-IDLE.json) for
the per-process counters, partial intervals and input hashes.
Local evidence is in `builddir/r1-session-idle-20261213` under
`runs/` and `resident/`. The offline Ubuntu 24.04.5 ARM64 lab used
LinuxKit 6.12.76, two CPUs, 3 GiB and private 1440×900×24 Xvfb.
All 157 inventory entries in the retained PR262 archive matched.
The 100 installed files and 14 driver files matched their expected
hashes before and after each series. Only the observer differed from
the archived source. No binaries were rebuilt.

For the resident series, take the PR262 measurement prefix and the
13 unchanged Python driver inputs from revision
`1748e2f41199d996c97f47f84e047249fdec3394`, then use this revision's
observer. Set `prefix` to the staged usr/local directory and `out` to
a fresh private output directory. From the prepared driver tree run

```sh
for n in 1 2 3; do
    python3 -B tests/live_x/desktop_session_live.py --prefix "$prefix" \
        --version 1.1.6 --observe-only --workload-observe \
        --artifacts-dir "$out/desktop-$n" || exit 1
done
```

Each run covers 12 seconds idle, three editor cycles, twelve settings
queries, eight workload rounds and twelve synthetic input samples.
The original staged fixture logs the early missing /usr/local MFL
and defaults paths on both labs. It supplies its own ModulePath,
configuration and MFL launch. All six runs reached readiness and quit
with zero core exit status, no unexpected observer X errors and empty
cleanup error lists. After export, only exited module children awaiting
reaping by the container's sleep process remained. The lab was stopped.

The current lab resolved Ubuntu libpng 1.6.43. The original lab used
private 1.6.59. No backport assertion or supported-build qualification
is made. The kernel, library environment and observation order differ.
Keep the startup times in the raw records separate from October's
reference. The lab offered neither a writable cgroup parent nor trace
instances. True wakeups and charged peak remain unavailable. Whole-tree
accounting, paired feature costs, release layout and uninstrumented
timing remain open.

The platform and instrumentation digest inputs are in the run records.
The compiler, artifact and configuration inputs remain in the
[PR262 report](VERIFICATION-2026-10-26-R1-REFERENCE-PROFILES.json).
Use its canonicalization and run the helper from this checkout

```sh
python3 tools/maintenance/profile_report.py \
    dev-docs/verification/R1-RESIDENTS-2026-12-13.json
```
