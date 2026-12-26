# Launcher spacing and opacity, December 26

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
extends the [launcher walkthrough](THEME-LAUNCHER-2026-12-26.md) after
the controller finishes publishing its menus. All 32 combinations of
four palettes, light and dark appearance, two densities and two opacity
settings passed at 1×. See the subsequent [startup repair](THEME-PUBLICATION-2026-12-26.md).

## Using the launcher

Super+Space opened Applications. End selected Session. Two Up presses
selected System and then Appearance. Escape dismissed the menu and
released its grab without writing preferences. The observed palette,
appearance, generation and provider were unchanged. The test uses the
shipped launcher binding, function and menu style with private empty
XDG discovery directories on a 1280 × 900 × 24 Xvfb display.

| Density | Size in pixels | Distance between adjacent highlighted row tops |
| --- | ---: | ---: |
| Compact | 287 × 324 | 24 px |
| Comfortable | 287 × 428 | 32 px |

Compact matches the 24-unit baseline for row spacing. This measures
vertical pitch. It does not map pointer hit regions. See the separate
[scaled menu probes](THEME-SCALE-2026-12-26.md) for sampled pointer hits.

![Compact Grove light](../../doc/screenshots/theme-density/grove-light-compact-tinted.png)
![Comfortable Grove light](../../doc/screenshots/theme-density/grove-light-comfortable-tinted.png)

The controller reported the requested launcher density and transparency.
The core reported 94 percent opacity with transparency on and 100 with
it off. The test checks the solid root against the theme background
and the System row against the menu surface blended over that root.
Opaque channels must be exact. Tinted channels allow two levels of
rounding. Ratios compare solid text and fill pixels in System and
Appearance. The lowest ordinary text ratio was 10.8076 (tinted Ink
light), selected text 5.8919 (Slate light) and selection against its
neighbor 5.5173 (tinted Slate light). No unexpected observer X errors
occurred. All final captures showed Appearance highlighted and both
bottom actions visible without clipping.

| Theme | Compact | Comfortable |
| --- | --- | --- |
| Slate light | [opaque](../../doc/screenshots/theme-density/slate-light-compact-opaque.png) · [tinted](../../doc/screenshots/theme-density/slate-light-compact-tinted.png) | [opaque](../../doc/screenshots/theme-density/slate-light-comfortable-opaque.png) · [tinted](../../doc/screenshots/theme-density/slate-light-comfortable-tinted.png) |
| Slate dark | [opaque](../../doc/screenshots/theme-density/slate-dark-compact-opaque.png) · [tinted](../../doc/screenshots/theme-density/slate-dark-compact-tinted.png) | [opaque](../../doc/screenshots/theme-density/slate-dark-comfortable-opaque.png) · [tinted](../../doc/screenshots/theme-density/slate-dark-comfortable-tinted.png) |
| Dune light | [opaque](../../doc/screenshots/theme-density/dune-light-compact-opaque.png) · [tinted](../../doc/screenshots/theme-density/dune-light-compact-tinted.png) | [opaque](../../doc/screenshots/theme-density/dune-light-comfortable-opaque.png) · [tinted](../../doc/screenshots/theme-density/dune-light-comfortable-tinted.png) |
| Dune dark | [opaque](../../doc/screenshots/theme-density/dune-dark-compact-opaque.png) · [tinted](../../doc/screenshots/theme-density/dune-dark-compact-tinted.png) | [opaque](../../doc/screenshots/theme-density/dune-dark-comfortable-opaque.png) · [tinted](../../doc/screenshots/theme-density/dune-dark-comfortable-tinted.png) |
| Grove light | [opaque](../../doc/screenshots/theme-density/grove-light-compact-opaque.png) · [tinted](../../doc/screenshots/theme-density/grove-light-compact-tinted.png) | [opaque](../../doc/screenshots/theme-density/grove-light-comfortable-opaque.png) · [tinted](../../doc/screenshots/theme-density/grove-light-comfortable-tinted.png) |
| Grove dark | [opaque](../../doc/screenshots/theme-density/grove-dark-compact-opaque.png) · [tinted](../../doc/screenshots/theme-density/grove-dark-compact-tinted.png) | [opaque](../../doc/screenshots/theme-density/grove-dark-comfortable-opaque.png) · [tinted](../../doc/screenshots/theme-density/grove-dark-comfortable-tinted.png) |
| Ink light | [opaque](../../doc/screenshots/theme-density/ink-light-compact-opaque.png) · [tinted](../../doc/screenshots/theme-density/ink-light-compact-tinted.png) | [opaque](../../doc/screenshots/theme-density/ink-light-comfortable-opaque.png) · [tinted](../../doc/screenshots/theme-density/ink-light-comfortable-tinted.png) |
| Ink dark | [opaque](../../doc/screenshots/theme-density/ink-dark-compact-opaque.png) · [tinted](../../doc/screenshots/theme-density/ink-dark-compact-tinted.png) | [opaque](../../doc/screenshots/theme-density/ink-dark-comfortable-opaque.png) · [tinted](../../doc/screenshots/theme-density/ink-dark-comfortable-tinted.png) |

## Early launcher finding and capture correction

The first density run passed but the accompanying editor walkthrough
timed out opening Appearance. The launcher ended at System without
Session, so moving up twice selected Workspaces. The test had waited
only for the settings provider. The controller emits separate commands
for each menu entry. This frame is consistent with opening before
publication completed. The exact interleaving is unconfirmed.

![Early launcher missing Session](../../doc/screenshots/theme-density/early-launcher.png)

The fixture now reads the existing ordered bindings diagnostics and
waits for known, idle application and settings sources with menus.
This isolates the settled presentation. It does not fix early access.
Track opening during publication and recovery on reopen under #75.

Both checks then passed, but visual review found 95 × 92 black
rectangles in two comfortable frames. The probe decoded whole windows
between keystrokes, allowing delayed popups to obscure a parent.
Sampling only the launcher's left padding during navigation and
rejecting black pixels in the final normal-palette captures produced
two clear replacements. The other 30 frames matched byte for byte.

## Reproduction

Use the [offline Linux arm64 lab](THEME-SAVED-2026-12-26.md#reproduction-and-earlier-failures).
Run `meson test -C out75 -j 1 --print-errorlogs theme-density-xvfb theme-launcher-xvfb`.
The final runs passed in 15.85 and 1.97 seconds respectively. The
[manifest](../../doc/screenshots/theme-density/manifest.json) records
inputs, positions, ratios, backgrounds and SHA-256 digests. Wallpaper
images, compositors, other scales for launcher density, physical and
assistive input and installed Aether remain outside this evidence.
