# R1 SVG renderer decision

December 13, 2026 · [#46](https://github.com/gonz0w/fvwm-x/issues/46)

**Keep librsvg/Cairo and defer LunaSVG.** Cam accepted the recommendation
on December 13, 2026. The isolated LunaSVG 3.5.0 sample lost visible
content on all three ARM64 guests. No production switch is proposed.
The current configuration syntax, worker limits, raster fallback
and disabled profile stay in effect.

## Evidence and limits

| Target | Outcome |
| --- | --- |
| Linux ARM64 | [Measured](../verification/VERIFICATION-2026-12-13-SVG-COMPARISON.md). Lower sample CPU and RSS for two inputs. Missing offset effect, empty relative image from a different directory, rejected SVGZ and incorrect aspect ratio. |
| FreeBSD ARM64 | [Measured](../verification/VERIFICATION-2026-12-13-SVG-BSD.md). Same gaps plus invisible text. Added a thread library to the sample link. Peak readings were unreliable. |
| OpenBSD ARM64 | [Measured](../verification/VERIFICATION-2026-12-13-SVG-BSD.md). Same gaps plus invisible text. Short sample CPU costs unresolved. |
| Linux AMD64 | [Measured under emulation](../verification/VERIFICATION-2026-12-27-SVG-AMD64.md). The same content and refusal gaps persisted. |
| FreeBSD and OpenBSD AMD64 | Retired unmeasured under the [December 18 platform decision](AETHER-DESKTOP-2026-12-18.md). |

The reports record versions, builds, test inputs and per-process
costs. The [previous consolidation](../verification/VERIFICATION-2026-10-25-M4-SVG.md)
remains accepted at its original scope. No BSD candidate install
or six-target package comparison is implied.

## What would change

The prototype removed zero production lines. Replacing the renderer
would still require the current option parsing, scaling, cache and
process contracts. The 116-line C++17 probe omits transformations,
gzip decoding and explicit font registration. Shipping it would add
C++ build and exception boundaries, font and file ownership, pixel
conversion and ongoing PlutoVG maintenance. Static linking moves
bytes into the worker and means updates to embedded code require
rebuilding it. The program still needs the background and effects
paths. Smaller dynamic dependency lists alone do not establish a
smaller desktop.

## December 27 closeout and reconsideration

The Linux comparison completes #46. Keep the existing worker and the
earlier BSD measurement limits. The sample has a smaller linked library
set but adds 5,841,800 executable bytes on AMD64. The report separates
toolchain, notice and incremental file costs from installed Aether
profile measurements under #226. No adoption or migration applies.

Reconsider only a separately scoped adapter that first passes the
existing filter, sibling image, font, aspect and SVGZ controls and
supports FVWM path options. Then test it through the bounded worker
and installed consumers with malformed input, cancellation, teardown,
scale, alpha, disabled SVG and raster fallback. A production change
requires a separate decision and qualification. Retaining the current
worker needs no migration or rollback.
