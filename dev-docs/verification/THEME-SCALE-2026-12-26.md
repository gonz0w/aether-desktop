# Menu scaling and interaction, December 26

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
extends the [three-row menu check](THEME-MENU-2026-12-26.md) across
all eight palette and appearance pairs at four monitor scales. All 32
passed. The font stayed at the shipped 10 pt setting. The monitor
factor changed independently of the earlier enlarged-text check.

## Geometry and pointer targets

| Monitor scale | Menu pixels | Highlight height | Tested square side |
| --- | ---: | ---: | ---: |
| 1× | 134 × 98 | 32 | 24 |
| 1.25× | 167 × 113 | 37 | 30 |
| 1.5× | 197 × 124 | 40 | 36 |
| 2× | 260 × 151 | 49 | 48 |

These dimensions held across all eight pairs. The test verifies
the requested factor through the core workspace query. It measures
the first and last highlight bands from scanlines with a majority of
solid accent pixels. XTest moves to the upper left and lower right
pixels of a centered square on both actions, alternating rows. Each
move must highlight the expected band. Clicking Open folder must
produce its action echo. This samples opposite corners of the
[24-unit target](../THEME-STANDARDS.md), without mapping every hit pixel.
At 2× the band exceeds the sampled square by just one pixel.

Home selected Open folder. Down skipped Paste unavailable. Return
activated View properties. Reopening and pressing Escape dismissed
the menu. All exits released the pointer grab. Settings observations
stayed unchanged and the observer reported no unexpected X errors.

## Rendered contrast

Ratios remained constant across scale factors. Fill compares the
selection background with the ordinary row. Text uses solid glyph
pixels against the rendered row, excluding antialiased edges. These
menus use the shipped 94 percent tint over a black root. Disabled
Dune light is closest to the 4.5 threshold.

| Theme | Normal | Disabled | Selected | Fill | Captures by scale |
| --- | ---: | ---: | ---: | ---: | --- |
| Slate light | 10.6205 | 4.7026 | 5.8919 | 4.8786 | [1×](../../doc/screenshots/theme-scale/slate-light-q4.png) · [1.25×](../../doc/screenshots/theme-scale/slate-light-q5.png) · [1.5×](../../doc/screenshots/theme-scale/slate-light-q6.png) · [2×](../../doc/screenshots/theme-scale/slate-light-q8.png) |
| Slate dark | 12.7836 | 7.2929 | 7.0818 | 6.5144 | [1×](../../doc/screenshots/theme-scale/slate-dark-q4.png) · [1.25×](../../doc/screenshots/theme-scale/slate-dark-q5.png) · [1.5×](../../doc/screenshots/theme-scale/slate-dark-q6.png) · [2×](../../doc/screenshots/theme-scale/slate-dark-q8.png) |
| Dune light | 10.5494 | 4.5530 | 6.0075 | 4.9065 | [1×](../../doc/screenshots/theme-scale/dune-light-q4.png) · [1.25×](../../doc/screenshots/theme-scale/dune-light-q5.png) · [1.5×](../../doc/screenshots/theme-scale/dune-light-q6.png) · [2×](../../doc/screenshots/theme-scale/dune-light-q8.png) |
| Dune dark | 12.6386 | 7.2542 | 6.9341 | 6.5904 | [1×](../../doc/screenshots/theme-scale/dune-dark-q4.png) · [1.25×](../../doc/screenshots/theme-scale/dune-dark-q5.png) · [1.5×](../../doc/screenshots/theme-scale/dune-dark-q6.png) · [2×](../../doc/screenshots/theme-scale/dune-dark-q8.png) |
| Grove light | 9.7557 | 4.7029 | 6.0207 | 4.9564 | [1×](../../doc/screenshots/theme-scale/grove-light-q4.png) · [1.25×](../../doc/screenshots/theme-scale/grove-light-q5.png) · [1.5×](../../doc/screenshots/theme-scale/grove-light-q6.png) · [2×](../../doc/screenshots/theme-scale/grove-light-q8.png) |
| Grove dark | 11.7979 | 7.2291 | 8.1720 | 7.3428 | [1×](../../doc/screenshots/theme-scale/grove-dark-q4.png) · [1.25×](../../doc/screenshots/theme-scale/grove-dark-q5.png) · [1.5×](../../doc/screenshots/theme-scale/grove-dark-q6.png) · [2×](../../doc/screenshots/theme-scale/grove-dark-q8.png) |
| Ink light | 9.5585 | 4.6485 | 6.3855 | 5.3117 | [1×](../../doc/screenshots/theme-scale/ink-light-q4.png) · [1.25×](../../doc/screenshots/theme-scale/ink-light-q5.png) · [1.5×](../../doc/screenshots/theme-scale/ink-light-q6.png) · [2×](../../doc/screenshots/theme-scale/ink-light-q8.png) |
| Ink dark | 12.3077 | 7.5819 | 8.2250 | 7.5469 | [1×](../../doc/screenshots/theme-scale/ink-dark-q4.png) · [1.25×](../../doc/screenshots/theme-scale/ink-dark-q5.png) · [1.5×](../../doc/screenshots/theme-scale/ink-dark-q6.png) · [2×](../../doc/screenshots/theme-scale/ink-dark-q8.png) |

![Dune light at 1×](../../doc/screenshots/theme-scale/dune-light-q4.png)
![Dune light at 2×](../../doc/screenshots/theme-scale/dune-light-q8.png)

Separate visual inspection covered all 32 final frames and four Dune
light first selections. Labels remained legible without visible clipping.
The [manifest](../../doc/screenshots/theme-scale/manifest.json) records
input hashes, both frame hashes per case, scale in quarters and inclusive
band positions. The final frames are retained here.

## Selection paint

During the #75 populated launcher work on `c370bfb27`, the separate
three-row check caught a Slate light 1.5× frame with the selection
background already visible and no foreground pixels in its interior.
The old readiness check accepted the background alone. The contrast
assertion then failed. The retained frame shows the missing label.

![Selection background only](../../doc/screenshots/theme-scale/slate-light-q6-fill-only.png)
![View properties painted](../../doc/screenshots/theme-scale/slate-light-q6.png)

The probe now waits for both accent and selected text pixels in the
same row of the same frame. The original deadline, contrast checks,
pointer targets and keyboard route still apply. This changes test
observation only. The scale run used the same offline profile with the
populated fixture present but inactive and a taller image bound with
the same pixel budget. Those unrelated fixture changes were set aside.

All 32 profiles passed in 17.36 seconds. Both PNGs per profile matched
the [retained hashes](../../doc/screenshots/theme-scale/manifest.json)
byte for byte. Menu sizes and highlight bands also matched. The failed
frame had SHA-256
`3c9f487bf350f0903ad73414ed0f5d698501230a93892851d3914cf0101fb33e`.
The comparison covers the three-row menu only.

## Reproduction and limits

Use the [offline arm64 Linux setup](THEME-MENU-2026-12-26.md#reproduction)
and run `meson test -C out75 -j 1 --print-errorlogs theme-scales-xvfb`.
The suite passed in 18.79 seconds. Each case used a fresh 800 × 600 × 24
Xvfb display. The shipped menu style and controller ran with synthetic
labels and actions. Launcher density, other surfaces, real wallpaper,
physical input, assistive technology and installed Aether remain separate.
