# Native control states and accessibility, December 26

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
extends the [native control checks](VERIFICATION-2026-12-01-NATIVE-CONTROL-ACCEPTANCE.md)
with real keyboard input, a private AT-SPI client and captures of the
same X windows. All three profiles passed. The [manifest](../../doc/screenshots/theme-controls/manifest.json)
records the inputs, 45 frame hashes, target rectangles and 21 transitions.
The product binaries and installed Desktop selection are unchanged.

## What changed on screen

Tab puts an outline around the match. Space fills the row. The client
read focused and unselected before Space, then focused and selected.
Both palette and overview recovered from an empty search by editing
the same field. Assistive activation reached the core and returned
focus to the caller. Reopening and pressing Escape also returned focus.

![Focused row](../../doc/screenshots/theme-controls/slate-dark-palette-focus.png)
![Selected row](../../doc/screenshots/theme-controls/slate-dark-palette-selected.png)

In the inspector, Tab moved the square from All to Settings while
the circle stayed on All. Space moved the circle. Shift+Tab and Space
restored All before filtering for `font` and activating Apply. The
new report retained the filter. The entry binding is test-owned.

![Focus on Settings while All remains checked](../../doc/screenshots/theme-controls/dune-light-inspector-focus.png)
![Settings checked](../../doc/screenshots/theme-controls/dune-light-inspector-settings.png)

The bar exposed 11 named buttons per profile. At 1× their reported
rectangles were on screen, disjoint and at least 34 × 36 pixels.
Tray exposed an action but refused activation and focus. Tab and
Shift+Tab skipped it in both directions. The Session button opened
its menu. Home highlighted the first available entry. Escape returned
to Session. Applications also opened and closed before Escape returned
to the original window. No session operation ran.

![Session with enlarged type](../../doc/screenshots/theme-controls/classic-large-session-menu.png)

## Measurements and limits

For each pair, compare the most frequent changed pixel value pair
with the [theme contrast formula](../THEME-STANDARDS.md). Require
at least 12 such pixels and a ratio of 3 or higher for focus and
radio changes, 4.5 for selection inversion. Restrict the bar comparison
to Session to exclude the clock and resource counters.

| Profile | List focus, selection and inspector marks | Session focus |
| --- | ---: | ---: |
| Slate dark | 10.788 | 12.320 |
| Dune light | 10.361 | 11.983 |
| Classic large, Slate colors | 10.788 | 12.320 |

These are changes between frames. Adjacent-color contrast, indicator
thickness, all text and all palettes require separate review.
Visual inspection found several remaining #75 concerns. The inspector
shows only the checked circle, making unchecked choices hard to identify.
The disabled Tray mark is small. Empty Matches has no explanatory text.
Long overview rows clip at the right edge, including with enlarged type.
Keep those findings open. This checkpoint excludes hardware, screen
reader usability, installed Aether, compositor effects and OS services.

## Reproduction

Use Ubuntu 24.04 arm64 with GCC 13, Meson 1.9.1, Go 1.27.2, Xvfb,
Python GI with Atspi, D-Bus and the accessibility bus launcher. Use
an offline build with the repository's Go inputs. From the source root run

```sh
meson setup out75 --prefix="$PWD/stage" --wrap-mode=nodownload \
  -Dauto_features=disabled -Dlive-x-tests=true -Dsession-dbus=enabled \
  -Dfreetype=enabled -Dxrender=enabled -Dxfixes=enabled -Dxcursor=enabled \
  -Dbidi=enabled -Diconv=enabled -Dnls=enabled -Dpng=disabled
ninja -C out75 -j2 fvwm3 modules/FvwmMFL/FvwmMFL modules/FvwmForm/FvwmForm \
  modules/FvwmButtons/FvwmButtons modules/FvwmBacker/FvwmBacker \
  bin/FvwmPrompt/FvwmDesktop bin/FvwmPrompt/fvwm-desktop-worker \
  bin/fvwm-image-svg-worker
python3 tests/live_x/native_surface_acceptance_live.py --theme-states \
  --build out75 --artifacts-dir corrected
```

The Slate probe passed. Visual review of the first matrix caught a
partial Session repaint. The highlight could arrive before its label.
The corrected capture waits for at least 24 accent rows and 12 solid
on-accent pixels. All three final menus show the highlighted label.
The direct AT-SPI queries worked despite cache and deprecated action
name warnings. All tracked child processes exited zero and the X
observer recorded no unexpected errors.
