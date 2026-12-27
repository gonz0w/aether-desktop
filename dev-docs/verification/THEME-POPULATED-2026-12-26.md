# Application lists at the page boundary, December 26

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
checked the settled launcher with private application entries. At 20
entries the Slate dark 1× [flat launcher](../../doc/screenshots/theme-populated/flat-slate-dark-q4-SlateLauncherMenu.png)
showed Studio 01 through Studio 20 above the fixed actions. Home
selected Studio 01. The menu measured 309 × 1066 pixels.

At 21 entries all eight palette and appearance pairs at four scales
published two page links. The first led to 20 applications and the
second to one. Super+Space, Home, Right and End reached Studio 20.
Escape dismissed the menus and released the pointer grab. Reopening
with Down after Home selected the next page. Right and End reached
Studio 21. The fixture did not press Return. It observed neither its
launch marker nor a saved settings file.

![Studio 20 selected at 1×](../../doc/screenshots/theme-populated/slate-light-q4-SlateApps0.png)
![Studio 21 selected at 2×](../../doc/screenshots/theme-populated/slate-dark-q8-SlateApps1.png)

## Measurements

| Scale | Full page (px) | Last page (px) | Selection height (px) |
| --- | ---: | ---: | ---: |
| 1× | 183 × 680 | 183 × 72 | 32 |
| 1.25× | 231 × 785 | 231 × 82 | 37 |
| 1.5× | 274 × 850 | 274 × 90 | 40 |
| 2× | 362 × 1039 | 362 × 108 | 49 |

Geometry matched across the eight pairs. Minimum observed contrast
was 9.559 for ordinary text on a full page, 5.892 for selected text
and 4.879 for selection fill against the predominant unselected
background. On the single-entry page the comparison region is the
title. These are solid color samples. The highlight height is measured
between the outside edges, without inferring pointer hit area.

Visual inspection of six representative frames found readable labels
through Studio 21. The 2× labels approach the right edge. Some
underlying content shows through the translucent title. The
[manifest](../../doc/screenshots/theme-populated/manifest.json)
records inputs, per-page ratios, bands, dimensions and all 65 PNG hashes.

## Reproduction and limits

Use the [offline Linux arm64 setup](THEME-SAVED-2026-12-26.md#reproduction-and-earlier-failures)
with a 2560 × 1800 × 24 Xvfb display supplied by the fixture. The
product binaries came from `c370bfb27`. The intervening scale check
in `704c46ac7` changed only tests and evidence. Run
`meson test -C out75 -j 1 --print-errorlogs theme-populated-xvfb`.
The revised run passed in 17.86 seconds with no unexpected observer
X errors. No product or OS change was required.

The test creates numbered desktop files in reverse order, observes
the controller through the native module relay and checks page links,
sorted labels and launch indices. It waits for settled bindings and
checks the effective monitor scale. The [startup test](THEME-PUBLICATION-2026-12-26.md)
covers early access separately.

The original 900-pixel read limit excluded the flat list. Supporting
taller menus kept the same total pixel cap. At 2× the narrow left
sample crossed glyphs. Even across the full width, the 1× Studio 20
label interrupted eight majority-fill scanlines inside the highlight.
The first matrix stopped there. After review and authorization, the
revised measurement used the first and last majority-fill rows and
required painted text in the same selection frame. The separate
[scale capture correction](THEME-SCALE-2026-12-26.md#selection-paint)
retains its own result.

This display fits the tall lists. Short-screen continuations, longer
localized names, actual launches, physical and assistive input and
installed Aether remain outside this check.
