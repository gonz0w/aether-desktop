# Rendered menu selection and contrast, December 26

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
follows the [published role checks](THEME-ROLES-2026-12-26.md)
with a keyboard task on the current Linux X11 build. The initial
Grove light run timed out waiting for a visible selection after Home.
The FVWM preset disables both highlight flags. Assigning colorset 6
alone does not enable them. The shipped style also disables 3D relief.
Enable HilightBack and ActiveFore after the preset, before copying the
launcher style. Keep the existing colors, spacing and override order.

## What the user can see

Home highlighted Open folder. Down skipped Paste unavailable and
highlighted View properties. Return produced the expected action echo.
After reopening, Escape dismissed the menu. Both exits released the
pointer grab. The observed settings and generation stayed unchanged.
All four runs completed without unexpected observer X errors.

| Configuration | First choice | After Down | Normal | Disabled | Selected |
| --- | --- | --- | ---: | ---: | ---: |
| Grove light | ![Grove with Open folder selected](../../doc/screenshots/theme-menu-grove-light-first.png) | ![Grove with View properties selected](../../doc/screenshots/theme-menu-grove-light-last.png) | 9.7557 | 4.7029 | 6.0207 |
| Ink light | ![Ink with Open folder selected](../../doc/screenshots/theme-menu-ink-light-first.png) | ![Ink with View properties selected](../../doc/screenshots/theme-menu-ink-light-last.png) | 9.5585 | 4.6484 | 6.3855 |
| Slate dark | ![Slate with Open folder selected](../../doc/screenshots/theme-menu-slate-dark-first.png) | ![Slate with View properties selected](../../doc/screenshots/theme-menu-slate-dark-last.png) | 12.7836 | 7.2929 | 7.0818 |
| Slate dark, opaque 20 pt | ![Enlarged Slate with Open folder selected](../../doc/screenshots/theme-menu-slate-dark-large-first.png) | ![Enlarged Slate with View properties selected](../../doc/screenshots/theme-menu-slate-dark-large-last.png) | 12.3202 | 7.0286 | 7.0818 |

The lead and separate visual reviewer found distinct selected rows and
legible disabled text without clipping in all eight menu captures.
The 10 pt menu measured 134 × 98 pixels. The 20 pt override measured
258 × 149 pixels. The disabled label sits close to the left edge.
The middle row explicitly identifies the unavailable action in text.

## Measurement and limits

The [driver](../../tests/live_x/theme_menu_live.py) reads the shipped
font and default menu style and starts FvwmDesktop, FvwmMFL and fvwm3.
The F9 binding, three test rows and harmless echo actions are private
fixtures. Each profile runs on a new black 800 × 600 24-bit Xvfb display.
The first three use the default 94% menu tint. The enlarged Slate
fixture disables transparency and overrides the font.

The test reads the window drawable via XGetImage. After Down, it
requires solid foreground pixels in each row and uses the most frequent
interior color as the background. Unrounded sRGB ratios must reach
4.5 for text and 3 for the selection fill against its neighbor.
Antialiased edge pixels are outside the text ratio. The disabled
background matches the ordinary row. Tinted channels are within two
levels of the modeled tint over black. See the [capture and input
manifest](../../doc/screenshots/theme-menu-manifest.json) for measured
colors, counts and SHA-256 values.

## Reproduction

Use the offline arm64 Linux test image
`fvwm-x-local/text-atspi:20261129-ready` with Meson 1.9.1, GCC 13.3.0,
Go 1.27.2, Xvfb, XTest and XRender. Use a fresh writable test copy at
/tmp/desktop, an unprivileged user, no mounts, two CPUs, 3 GiB RAM
and 4 GiB private scratch. From the source root with assertions enabled

```sh
export GOTOOLCHAIN=local GOPROXY=off
meson setup out75 --prefix=/tmp/desktop/stage --wrap-mode=nodownload -Dauto_features=disabled -Dlive-x-tests=true -Dsession-dbus=enabled -Dfreetype=enabled -Dxrender=enabled -Dxfixes=enabled -Dxcursor=enabled -Dbidi=enabled -Diconv=enabled -Dnls=enabled -Dpng=disabled
ninja -j2 -C out75 fvwm3 modules/FvwmMFL/FvwmMFL
ninja -j2 -C out75 bin/FvwmPrompt/FvwmDesktop bin/FvwmPrompt/fvwm-desktop-worker
meson test -C out75 -j 1 --print-errorlogs theme-menu-xvfb
```

The registered test passed in 1.12 seconds. The first six images matched
the corrected standalone run byte for byte. The X server warned about
socket-directory ownership and unresolved extended keysyms. Existing
compiler warnings remained. PNG and SVG support were disabled. The test
encodes observed RGB pixels directly.

This checkpoint covers the three-row menu fixture. It does not qualify
the full launcher, Dune rendering, other controls, SVG artwork, high
contrast rendering, physical keyboards, assistive technology, display
scaling or the installed Aether session. Keep #75 open.
