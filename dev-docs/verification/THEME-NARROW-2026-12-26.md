# Narrow screens, fallback fonts and menu gestures, December 26

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
found a font scaling defect during the 800 × 600 launcher check.
At 2× the numeric prefix grew, but the Chinese text beside it stayed
at its original size. The same final application on Slate dark occupied
a 196 × 108 menu before the repair and a 336 × 108 menu afterward.

![Before, small fallback glyphs](../../doc/screenshots/theme-narrow/before.png)
![After, scaled fallback glyphs](../../doc/screenshots/theme-narrow/after.png)

## Why the text stayed small

The primary Xft match applies monitor scaling to the pixel size.
Fallback matching reused the original point size. The fallback request
and its cache key now use the resolved pixel size when available.
The existing point-size path remains for patterns without a positive
pixel size. The request preserves weight and slant. See
[MonitorScale](../../doc/fvwm3_manpage_source.adoc).

The focused Xft probe used DejaVu Sans at 10 pt and two characters
missing from the primary face. Before the change, the advance of
**終文** was 28 pixels at every scale. The increasing-width assertion
failed. Afterward the same process measured 28, 36, 42, 56 and 28
pixels at 1×, 1.25×, 1.5×, 2× and back at 1×. The drawn pixels changed
at each increase and the 1× rendering matched after returning. The
probe also distinguished two fallback glyphs and two Georgian glyphs,
checked mixed Arabic direction and reported zero X errors.

## Observed launcher behavior

Two 32-case suites exercised the [application page boundary](THEME-POPULATED-2026-12-26.md)
on 800 × 600 Xvfb. Each suite paired one of its two languages with each
palette and appearance and kept it fixed across all four scales. Each
language appeared in 16 cases. The table gives the width of the first
page in actual pixels.

| XDG application names | 1× | 1.25× | 1.5× | 2× |
| --- | ---: | ---: | ---: | ---: |
| [Arabic](../../doc/screenshots/theme-narrow/rtl-slate-light-q8-last.png) | 195 | 247 | 289 | 382 |
| [Hebrew](../../doc/screenshots/theme-narrow/rtl-slate-dark-q4-first.png) | 167 | 210 | 246 | 324 |
| [Simplified Chinese](../../doc/screenshots/theme-narrow/cjk-slate-light-q8-first.png) | 181 | 228 | 267 | 351 |
| [Traditional Chinese](../../doc/screenshots/theme-narrow/cjk-slate-dark-q4-continued.png) | 153 | 192 | 225 | 295 |

The root and captured menus stayed inside the screen. Each case
checked sorted localized actions, selected private application 10
through its untranslated name, followed More to 20 and opened the
second page for 21. All 192 expected private markers appeared.
Escape, grab release, saved state and observer checks passed. The
test requires the 2× page width to reach at least 1.5 times the 1×
width so a growing numeric prefix alone cannot pass these fixtures.

## Menu interactions

The 640 × 480 suite ran all eight palette and appearance pairs at
four scales. The three-row menu uses shipped styles with test-only
echo actions. Hover and held captures were identical in all 32 cases.
Dragging over the disabled row cleared the highlight. Releasing on
View properties delivered its echo. Clicking the disabled row dismissed
the menu without either action echo. Reopening, moving to the last
row, pressing Home and cancelling with Escape restored keyboard use.
The fixture checked for stray action echoes through an ordered fence.
It also retained the [scaled target probes](THEME-SCALE-2026-12-26.md).

| Hover | Button held | Disabled | Drag | Keyboard |
| --- | --- | --- | --- | --- |
| ![Open folder](../../doc/screenshots/theme-narrow/gestures-slate-light-q8-hover.png) | ![Held](../../doc/screenshots/theme-narrow/gestures-slate-light-q8-held.png) | ![Paste unavailable](../../doc/screenshots/theme-narrow/gestures-slate-light-q8-unavailable.png) | ![View properties](../../doc/screenshots/theme-narrow/gestures-slate-light-q8-drag.png) | ![Home](../../doc/screenshots/theme-narrow/gestures-slate-light-q8-keyboard.png) |

Minimum solid text contrast measured 9.559 for normal, 4.553 for
disabled and 5.892 for selected text. Representative inspection found
readable labels and no obvious missing boxes or clipping. Some underlying
content shows faintly through translucent menus.

## Verification and limits

Use the [offline Linux arm64 setup](THEME-SAVED-2026-12-26.md#reproduction-and-earlier-failures)
with Xft, XRender and FriBidi. The test lab included DejaVu Sans.
The Ubuntu Noble package index identified `fonts-noto-cjk` version
`1:20230817+repack1-3` with SHA-256
`7d64b985f6fe128c99eae5610d5c047338e572bdcfb2bb09736be01b824a7f6c`.
The lab extracted the verified package into private scratch and set
`FONTCONFIG_FILE` to a file including the system configuration and
that font directory. No runtime dependency was added. The script
suites return skip status 77 if fc-list or required font coverage is
missing. No target skipped in this run.

Run `out75/tests/test-flocale-clip-x --locale-samples` on a private
Xvfb display with UTF-8 and the above fonts. From the source root run

```sh
meson test -C out75 -j 1 --print-errorlogs \
    theme-rtl-xvfb theme-cjk-xvfb theme-gestures-xvfb \
    theme-short-xvfb theme-scales-xvfb flocale-clip-xvfb \
    flocale-clip-fallback-xvfb flocale-clip-core-font-xvfb \
    flocale-font-ref font-shadow
```

All ten targets passed. The 96 new cases and 96 existing short-screen
and scaling cases passed. The 64 scale images matched the earlier
hashes. The [manifest](../../doc/screenshots/theme-narrow/manifest.json)
records input hashes, coordinates, actions and 416 new frame hashes.
The directory retains 52 representative frames and the matched
before/after pair. The combined man page rendered with Asciidoctor.
Existing compiler and X server keysym warnings remained.

After wrapping the new C lines and shortening the comment, the rebuilt
window manager and clip probe each matched their matrix binary after
removing debug information and the GNU build ID from comparison copies.
Raw hashes for both builds are in the manifest. The focused locale
probe passed again on the final source.

The labels exercise synthetic XDG strings. Hebrew adds a test case
without adding a shipped translation. These observations do not certify
translations, shaping, regional font choices, right-to-left layout,
arbitrary display sizes, other desktop controls, physical or assistive
input, or installed Aether. Full catalog acceptance stays with #80.
