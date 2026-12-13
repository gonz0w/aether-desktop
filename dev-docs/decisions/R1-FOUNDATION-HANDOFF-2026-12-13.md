# R1 foundation and native drawing handoff

Cam's decision of December 13, 2026 accepts the measured variability
for development. Close #209 and #210 on integration. This replaces
earlier instructions to keep them open pending final cost and support
qualification. The [revised contracts](RELEASE-CONTRACTS-2026-10-26.json)
keep those checks in R1 release testing. No limit changes, new default
service, mandatory dependency or release approval follow from this decision.

## Four observations to revisit at release testing

| Reference | Workload | Observed | Original comparison limit |
| --- | --- | ---: | ---: |
| [PR437](../verification/VERIFICATION-2026-12-13-DRAWING-REPAINT.md) | Development Buttons peak | 7348 KiB | 7344 KiB |
| PR437 | Buttons slowest 1× redraw | 605458 ns | 511168 ns |
| [PR449](../verification/VERIFICATION-2026-12-13-BACKGROUND-BUTTONS.md) | Meson release Buttons peak | 6392 KiB | 6384 KiB |
| PR449 | Form highest 1.25× redraw median | 280042 ns | 253876 ns |

The [development investigation](../verification/VERIFICATION-2026-12-13-BUTTONS-ATTRIBUTION.md)
found a layout-sensitive mapping difference. The [release investigation](../verification/VERIFICATION-2026-12-13-RELEASE-ATTRIBUTION.md)
found locale and heap variation at first map and paint-order sensitivity
on the same server. The original peaks lack simultaneous mapping records.
The original elapsed times cannot separate observer and server costs.
Accept this uncertainty for feature work only. Keep the four observations
as exceptions. Do not average builds together, substitute the instrumented
runs, widen the baselines or infer a renderer defect.

## #209 evidence and scope

- [PR256](../verification/VERIFICATION-2026-10-26-M5-MODULE-LIFECYCLE.md)
  merged as `b263edf8fdf744fe545fa9af6d9685cf2b705375`, tree
  `4f2f1bcfedbd449e7e2173a25b35b8c741027325`. Accept its Pager,
  Animate and Event lifetimes. Retain the [M1 runtime baseline](../verification/VERIFICATION-2026-10-23-M1-RUNTIME-BASELINE.md),
  [M2 native checks](../verification/VERIFICATION-2026-10-25-M2-NATIVE-ACCEPTANCE.md),
  [M3 linkage](../verification/VERIFICATION-2026-10-25-M3-CLOSURE.md),
  [M4 SVG consolidation](../verification/VERIFICATION-2026-10-25-M4-SVG.md),
  [settings](../verification/VERIFICATION-2026-10-31-SETTINGS-COMPLETION.md),
  [IPC](../verification/VERIFICATION-2026-10-22-IPC-SETTINGS.md) and
  [browser](../verification/VERIFICATION-2026-11-29-R1-NATIVE-BROWSER-PLATFORMS.md)
  at their recorded scopes. No further common foundation blocker was
  identified. Individual features retain their own prerequisites.
- [Reference profiles](R1-REFERENCE-PROFILES-2026-10-26.json) and
  [source and artifact identities](../verification/VERIFICATION-2026-10-26-R1-REFERENCE-PROFILES.md)
  define the populations and workloads. The [budget manifest](../verification/R1-BUDGETS-2026-12-13.json)
  has 48 numeric entries and five null desktop entries. Use the
  [comparison policy](R1-REFERENCE-PROFILES-2026-10-26.md) only for matching
  contexts. New default residents and mandatory dependencies still require
  applicable accepted budgets before adoption.
- Reuse [idle](../verification/VERIFICATION-2026-12-13-SESSION-IDLE.md),
  [Pager and IconMan](../verification/VERIFICATION-2026-12-13-SESSION-FEATURES.md),
  [reduced and optional builds](../verification/VERIFICATION-2026-12-13-REDUCED-COSTS.md),
  [active services](../verification/VERIFICATION-2026-12-13-ACTIVE-SERVICES.md)
  and [whole-session accounting](../verification/VERIFICATION-2026-12-13-WHOLE-SESSION.md).
  PR447 measured a missing background. PR449 established functional
  recovery. It did not replace the cost series.
- The [release plan](RELEASE-PLAN-2026-10-26.md) retains R2 maintenance,
  ownership and optional tuning and R3 tooling retirement. Continue
  focused checks by batch and one combined release checkpoint. Keep
  known regressions with the affected consumer.

## #210 evidence and scope

- [G1](../verification/VERIFICATION-2026-11-03-DRAWING-GLYPHS.md)
  consolidates only the paired GC and Xft clipping lifetime for fixed
  Form labels and Buttons titles. Callers keep geometry, image leases,
  generations and deferred retirement. Preserve error barriers, the
  Render-disabled path and [core font fallback](../verification/VERIFICATION-2026-12-01-DRAWING-CORE-FALLBACK.md).
- [Pending Colorset](../verification/VERIFICATION-2026-12-01-DRAWING-PENDING-COLORSET.md)
  and [complementary lifecycle runs](../verification/VERIFICATION-2026-12-13-DRAWING-LIFECYCLE.md)
  cover both consumers across resize, withdrawal, remap, destruction
  and pending resource replacement. PR437 covers mixed scale, idle
  crops, CPU, memory and redraw. Retain [request counts](../verification/VERIFICATION-2026-12-01-DRAWING-REQUEST-COUNTS.md),
  [wire comparisons](../verification/VERIFICATION-2026-12-01-DRAWING-WIRE-COUNTS.md)
  and [reply timing](../verification/VERIFICATION-2026-12-01-DRAWING-WAIT-TIMING.md)
  at the stated observation boundaries.
- [Theme, input and ARM64 support evidence](../verification/VERIFICATION-2026-12-13-DRAWING-SUPPORT.md)
  covers Slate dark, Dune light, enlarged Classic and focused Linux
  and BSD checks. Preserve the resized Classic viewport limitation
  and the separate physical and native execution gaps.

## Release owners

| Issue | Required result |
| --- | --- |
| #29 | Recheck all four rows on matching builds and workloads. Preserve original limits and use mapping and equal-read controls for diagnosis. Complete desktop CPU, RSS, PSS, true wakeups, charged peak and remaining latency coverage. Keep missing counters unavailable. |
| #226 | Bind final installed minimal, desktop and optional profiles to exact artifacts. Compare incremental and complete costs with the restored background, actual installed layout, dependencies and enabled services. |
| #5 | Combine affected support, native execution, sanitizer, install and default-server gates. Keep emulated results distinct. Carry AMD64 to finishing checks and physical docking under #222. |
| #79 | Require the release results and explicit disposition of any outstanding gap. Development acceptance expires at this checkpoint. Return reproduced defects to their owners and rerun affected checks. |

The next evaluations are #182 and #46. Keep #43 and #80 parked
until the shipped interfaces stabilize.
