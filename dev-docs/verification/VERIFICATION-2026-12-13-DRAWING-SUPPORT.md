# Form and Buttons theme review and ARM64 drawing checks

December 13, 2026 · [#209](https://github.com/gonz0w/fvwm-x/issues/209)
and [#210](https://github.com/gonz0w/fvwm-x/issues/210)

The three original G1 configurations show readable Form labels and
Buttons titles, including enlarged text. The focused ARM64 checks
exercise font ownership and the shared clipping helper. See the
[configuration, source and test receipts](VERIFICATION-2026-12-13-DRAWING-SUPPORT.json).
The two [Buttons cost exceptions](VERIFICATION-2026-12-13-BUTTONS-ATTRIBUTION.md)
still block release acceptance.

## What the original configurations show

The review covered all 12 candidate captures from
[PR352](VERIFICATION-2026-11-03-DRAWING-GLYPHS.md) and the two
corresponding Classic resize controls. The links below open unchanged
1440×1200 Xvfb captures from the 4,096-entry workload.

| Configuration | What to inspect |
| --- | --- |
| [Slate dark, Sans 10](drawing-themes-2026-12-13/slate-dark.png) | The light selection on entry-4095 stands apart from the dark grid. The top bar shows the Applications, Windows, Tray and Session titles. |
| [Dune light, Sans 10](drawing-themes-2026-12-13/dune-light.png) | The selected entry has a dark background. The status lines and labeled actions remain readable on the light Form. |
| [Classic, DejaVu Sans Mono 18](drawing-themes-2026-12-13/classic-large.png) | Enlarged bar titles fit their cells. The navy Form shows the full status lines, selected entry and Path, Go, Cancel and Close controls. |

The Classic **resized** browser extends beyond the captured display on
both builds. The 1278×1227 client alone exceeds the 1200-pixel display
height. That view cannot establish reachability of its lower controls.
The resized collection also shows crowded captions on both builds.
Use the [later cell clipping repair](VERIFICATION-2026-11-07-NATIVE-LAYOUT-CLOSEOUT.md)
for the gutter and tiny-cell cases. The later
[enlarged Classic scale sweep](VERIFICATION-2026-11-29-R1-BROWSER-SCALE-LAYOUT.md)
checks control containment in the client. The independent
[10 to 20 point check](VERIFICATION-2026-11-29-R1-SCALE-PLATFORM-ACCESSIBILITY.md)
keeps Form at 1× and checks paging, selected values and right-edge redraw.
These checks do not certify physical readability or full contrast compliance.

### Evidence reuse

Both sets of three raw result records equal the baseline and candidate
objects in the [G1 report](VERIFICATION-2026-11-03-DRAWING-GLYPHS.json).
They cover 11 bar leaves, pointer and keyboard identity, browser state
through resize and refresh, and four-column keyboard behavior. These
are runtime observations. The screenshots demonstrate appearance.

Reconstruction used the recorded revision of
[the native layout fixture](https://github.com/gonz0w/fvwm-x/blob/0e6fd93ccf55d795392beb1ad722f7c2cbfd6298/tests/live_x/native_layout_live.py).
The source configuration, desktop and palette hashes matched.
With each run's module and source paths, all six generated configurations
matched byte for byte. The fixture enabled bar keyboard navigation,
variable geometry and focus, and set collection placement. Desktop
settings confirmed the requested palettes and opaque backgrounds.
Classic used Slate dark with larger fonts and explicit wheat/navy
and black/ivory Form colors.

The G1 and current revisions have identical `libs/Flocale.c`,
`libs/Flocale.h`, Form `RedrawText` and Buttons `DrawTitle`.
The desktop configuration and other module code have since changed.
Treat the images as evidence for the shared drawing paths at G1.
Use [PR437](VERIFICATION-2026-12-13-DRAWING-REPAINT.md) for the later
two-consumer mixed-density observations.

## Focused support results

The source for the new checks is `d20a5644d446ae944e63c6c1cfec4df2f6f155a4`.
The ARM64 jobs build Form, Buttons, the font reference test and the
X clipping probe. The two test executables run in each new profile.
The consumer builds establish compilation and linkage. Earlier
[paired BSD sessions](VERIFICATION-2026-11-06-BSD-DRAWING-LAYOUT-PAIRS.md)
and [Form sessions](VERIFICATION-2026-11-29-R1-NATIVE-BROWSER-PLATFORMS.md)
retain their separate source and runtime scope.

| ARM64 profile | Evidence |
| --- | --- |
| Ubuntu 24.04 GCC 13.3 | Reuse [PR430 clipping](VERIFICATION-2026-12-01-DRAWING-REQUEST-COUNTS.md) and [PR431 consumer runtime](VERIFICATION-2026-12-01-DRAWING-PENDING-COLORSET.md). The clip probe, driver, harness and Flocale implementation are unchanged since PR430. |
| Ubuntu 24.04 Clang 18.1.3 | Ordinary debugoptimized build and focused tests passed. |
| Ubuntu 24.04 GCC 13.3 and Clang 18.1.3 | Both debug ASan/UBSan builds and focused tests passed in the ARM64 LinuxKit guest. Leak detection was off. The Linux driver reports an unspecified execution profile. Full native Linux sanitizer qualification remains separate. |
| OpenBSD 8.0 Clang 22.1.6 | Focused build and tests passed on the pinned Xenocara guest. Existing linker warnings about legacy string functions remain. |
| FreeBSD 15.1-RELEASE-p4 Clang 19.1.7 | Focused build and tests passed on a private guest overlay. All backing disk identities matched after shutdown. |

All 3,940 project files matched across the source archives. The OpenBSD
bundle also includes its pinned Go SDK. Five font reference tests and
15 Xvfb cases passed. The 20 backend observations drew visible ink in
two clip rectangles with zero X errors. Each restored the descriptor,
allowed unclipped reuse and left the target unchanged for an empty clip
or refused allocation. The shared path matched the pre-G1 Form request
count every time, with three for XFontSet or XFontStruct and seven for
Xft. The driver reported cleanup of all owned children in every case.

Local receipts under `builddir/r1-drawing-support-20261213` include
`linux-evidence/`, `openbsd-arm64/guest-evidence.tgz` and
`freebsd-arm64-ready/evidence.out`. The JSON above records their test
and binary hashes.

### Test boundaries and reproduction

Use a matching guest with Go 1.27.2 and PNG 1.6.59, the normal X11
dependencies and private Xvfb. From the source root, set a new build
directory in `b` and select the compiler with `CC`. This example covers
the ordinary Linux profile. BSD used session D-Bus disabled. Sanitizer
profiles used `--buildtype=debug -Db_sanitize=address,undefined` in
place of the ordinary build type, with ASan leak detection off and
both sanitizers set to halt on error.

```sh
meson setup "$b" --prefix=/usr/local --buildtype=debugoptimized \
    -Dlive-x-tests=true -Db_lto=false -Dpng=enabled -Dsvg=enabled \
    -Dxcursor=enabled -Dxrender=enabled -Dsession-dbus=enabled \
    -Dnls=disabled -Dmandoc=false -Dhtmldoc=false
ninja -C "$b" -j2 modules/FvwmButtons/FvwmButtons \
    modules/FvwmForm/FvwmForm tests/test-flocale-font-ref tests/test-flocale-clip-x
"$b/tests/test-flocale-font-ref"
python3 tests/live_x/flocale_clip_live.py \
    --probe "$b/tests/test-flocale-clip-x" --artifacts-dir "$b/normal"
```

Repeat the final command with a separate destination for each fallback.
Use `--core-only --no-render` for XFontSet and add `--force-core`
for XFontStruct. These switch the server extension and exercise the
loader fallback. The builds retain XRender support.

The initial Clang sanitizer link lacked `__muloti4`. Reconfiguration
listed compiler-rt in the summary but left the effective link options
empty. The second link failed the same way. A fresh build with
`LDFLAGS=-rtlib=compiler-rt` verified the runtime and both sanitizer
flags in all four Ninja link commands before compilation. Retain
the two failed logs. No product or build defaults changed.

The first FreeBSD admission stopped before launch while VM slots
were occupied. Once a slot was available, the guest booted but the
five-second SSH readiness check timed out during banner exchange.
A longer probe with the same host verification succeeded. The guest
shut down before any build. The corrected job used a new copy-on-write
disk, the same prepared parent chain and a 45-second connection timeout.
OpenBSD used the pinned image and guest-only package preparation.

## Release handoff

Recomputing all four [reference profiles](R1-BUDGETS-2026-12-13.json)
from their hashed receipts reproduced 48 numeric limits and five null
desktop rows. The original comparison still flags Buttons peak memory
and the maximum 1× redraw. The enlarged-text and instrumented runs have
different workloads. They supply no replacement timing or memory limits.

Keep #209 open for the cost decisions, complete process accounting,
wakeups, startup, geometry and feature costs with #29 and #226.
Keep #210 open for the two cost decisions and outstanding combined
support checks. Carry the original uninstrumented comparison and
actual release layout to the candidate checkpoint. AMD64 stays deferred.
Whole-suite, install, default-server and physical checks retain their
[release scope](../SUPPORT.md). The physical docking row remains with
#222. No installed desktop, compositor or hardware coverage is inferred.
