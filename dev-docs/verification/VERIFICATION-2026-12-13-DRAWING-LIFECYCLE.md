# Drawing lifecycle and R1 reference limits

The Linux ARM64 checkpoint for [#209](https://github.com/gonz0w/fvwm-x/issues/209)
and [#210](https://github.com/gonz0w/fvwm-x/issues/210) adds a second
pending-resource workload. Six traced runs and both direct fixture modes
passed. All nine drawing counts matched across the three controls and
three candidates. No product code, default service or dependency changed.

## Foundation handoff

The [reference manifest](R1-BUDGETS-2026-12-13.json) binds each workload
to its baseline receipt by SHA-256. It uses the [existing profile policy](../decisions/R1-REFERENCE-PROFILES-2026-10-26.md)
and keeps the original precision. Read each limit in the units and scope
of its named receipt. Compare only matching contexts. An observation above
a reference needs investigation before adoption. Do not raise the limit
using the candidate or interpret a missing threshold as zero.

| Workload | Numeric rows | Remaining limits |
| --- | ---: | --- |
| [Instrumented core](R1-BASELINE-2026-10-26-MINIMAL.json) | 15 | The desktop-feature build measures core CPU, lifetime HWM and command/timer latency. It cannot establish reduced-build or whole-session limits. |
| [Desktop](R1-BASELINE-2026-10-26-DESKTOP.json) | 3 | Readiness and synthetic key/Echo only. Partial RSS, PSS and CPU and unavailable true wakeups and charged peak remain null. |
| [Drawing control](R1-DRAWING-2026-12-13-CONTROL.json) | 9 | One fixed-font lifecycle on Xvfb. These limits apply only to the three module connections below. |

Reuse the [PR256 and PR261 identities and six PR262 runs](VERIFICATION-2026-10-26-R1-REFERENCE-PROFILES.md)
and the [accepted component handoff](../decisions/R1-REFERENCE-PROFILES-2026-10-26.json).
M1–M4, settings, IPC and browser subsets support the named consumers.
The [release plan](../decisions/RELEASE-PLAN-2026-10-26.md) retains R2
ownership and optimization work and R3 tooling retirement. None is a
prerequisite for this comparison.

Before RC, #209 still needs complete numeric coverage and reviewed
dispositions. #29 owns complete process accounting, true wakeups,
core-only startup, geometry and wider redraw measurements. #226 owns
reduced and opt-in profile builds and incremental and complete costs.
The measured common prefix (61,114,438 file bytes and 63,469,736 bytes
in the resolved library union) cannot supply a per-feature increment.
Keep new default residents or mandatory dependencies behind their
applicable budgets. Physical input and display checks remain with #5/#79.

## Pending-resource behavior

The new [fixture](../../tests/live_x/image_colorsets_live.py) uses
`--lifecycle` with both consumers. While the worker holds the replacement
tile, each enlarged window must still show the red tile and white text.
Iconification must leave an existing unmapped window. Form remaps and
paints red before destruction. A snapshot confirms the original Colorset
is still published. Buttons stays unmapped across publication, then
remaps on the same window and paints blue. A freshly launched Form must
also paint blue. Destruction is observed before reopening, so reuse of an
XID is valid. The [original case](VERIFICATION-2026-12-01-DRAWING-PENDING-COLORSET.md)
retains Form and destroys Buttons.

| Direct lifecycle run | Initial size | Enlarged size | Red background / white text after resize | Blue background / white text after publication |
| --- | --- | --- | --- | --- |
| Form | 164×28 | 212×52 | 1081 / 39 | 393 / 39 on reopened Form |
| Buttons | 220×44 | 268×68 | 1891 / 45 | 1891 / 45 after remap |

These are sampled pixels. The direct lifecycle observer recorded one
expected retired-window read and no unexpected X errors. All traced
fixtures met the same color and state assertions. No pixel-perfect
convergence or end-to-end paint time is inferred.

## Matched wire observations

Base `e8a138fdd44132680048a71671be17a9ffddef35` has the same runtime
sources as [PR431 and the PR432 control](VERIFICATION-2026-12-01-DRAWING-WIRE-COUNTS.md).
Only the control reverses the G1 Form and Buttons caller edits. The
fixture, core, worker, module protocol and X server are shared. The
[candidate receipt](R1-DRAWING-2026-12-13-CANDIDATE.json) and control
receipt include both module hashes, fixture and observer hashes and a
trace digest per run.

Use the private Ubuntu 24.04 Linux ARM64 lab with 2 CPUs and 3 GiB,
GCC 13.3.0 and one fresh 800×600×24 Xvfb per run. Start xtrace with
`-n -s` between the fixture display and Xvfb. Run control, candidate,
candidate, control, control, candidate. Identify the first and second
HeldColorForm connections in WM_NAME order and the single HeldColorButtons
connection. Count numbered outgoing requests only. Count opcode 74
PolyText8 separately. Match replies by connection and sequence, counting
multi-packet ListFontsWithInfo once per request.

| Connection | All requests | PolyText8 | Requests with replies | Reply packets |
| --- | ---: | ---: | ---: | ---: |
| Original Form | 218 | 115 | 70 | 108 |
| Reopened Form | 120 | 23 | 68 | 106 |
| Buttons | 272 | 150 | 64 | 102 |

Each of the first three columns has zero observed range and one request
of counter resolution. The control maximum plus that one request gives
the reference limit. Reply packet totals are descriptive only. An initial
host cross-check included the unnumbered X setup handshake. A separate
recount expected padding before every packet size. Matching numbered
requests and accepting unpadded sizes reconciled all six original traces
without another run. Use [PR433](VERIFICATION-2026-12-01-DRAWING-WAIT-TIMING.md) for
its separate wait and timing observations.

Recompute the comparison from the repository root with the existing tool.

```sh
python3 tools/maintenance/profile_report.py \
    dev-docs/verification/R1-DRAWING-2026-12-13-CANDIDATE.json \
    --baseline dev-docs/verification/R1-DRAWING-2026-12-13-CONTROL.json
```

Both fixture modes ran directly with the retained binaries. Meson's
parser accepted the updated registration. No fresh build or Meson
reconfiguration ran. The stopped drawing lab and local
`builddir/r1-drawing-lifecycle-20261213/receipts` retain the driver,
hash manifest, direct results and traces. The exported `counts.json`
SHA-256 is `d5af93e6c605dea755e5c86866daa6b50d67f6689e3b04a4bfc624d5776c2f49`.

## Remaining drawing acceptance

Reuse [G1 ownership, latency, CPU and memory](VERIFICATION-2026-11-03-DRAWING-GLYPHS.md),
[fallback clipping](VERIFICATION-2026-12-01-DRAWING-CORE-FALLBACK.md),
[per-operation costs](VERIFICATION-2026-12-01-DRAWING-REQUEST-COUNTS.md)
and [cell painting](VERIFICATION-2026-11-07-NATIVE-LAYOUT-CLOSEOUT.md).
The [viewport evidence](VERIFICATION-2026-10-27-VIEWPORT-SCALE.md)
covers specific Form and browser behavior. It cannot establish both
current consumers' mixed-scale drawing. Keep #210 open for that coverage,
matched redraw latency and idle repaint evidence, reconciliation of
representative theme captures and outstanding support profiles.
