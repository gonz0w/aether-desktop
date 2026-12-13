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
| Linux AMD64 | Deferred to finishing validation. |
| FreeBSD AMD64 | Deferred to finishing validation. |
| OpenBSD AMD64 | Deferred to finishing validation. |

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

## Finishing checks and reconsideration

The choice is settled. Keep #46 open for cost evidence only.
At finishing validation, record the three deferred
targets and reconcile incremental and complete installed bytes,
toolchains, dependency and license closure with #226. Keep BSD
measurement gaps explicit. Preserve the MIT, FreeType and stb
inventory from the Linux report for the component review.

Reconsider only a separately scoped adapter that first passes the
existing filter, sibling image, font, aspect and SVGZ controls and
supports FVWM path options. Then test it through the bounded worker
and installed consumers with malformed input, cancellation, teardown,
scale, alpha, disabled SVG and raster fallback. A production change
requires a separate decision and qualification. Retaining the current
worker needs no migration or rollback.
