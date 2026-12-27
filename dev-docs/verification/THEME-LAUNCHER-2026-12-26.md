# Opening saved preferences from the launcher, December 26

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
used [the documented Super+Space binding](../../doc/FvwmDesktop.adoc)
on Slate dark. This path exercises the shipped launcher function,
dynamic menus and editor. The fixture takes the binding, styles and
function from desktop.fvwm. Private, empty XDG data directories keep
the application list out of the task. No application was launched.

## Keyboard route

Super+Space opened Applications. End and two Up presses selected
Appearance. Right opened its submenu. End and five Up presses
selected Edit saved preferences. The test checks each highlight by
looking for solid accent across more than half the row width on at
least four scanlines. It records the vertical positions before Return.

![Applications highlighting Appearance](../../doc/screenshots/theme-launcher-appearance.png)
![Appearance highlighting Edit saved preferences](../../doc/screenshots/theme-launcher-edit.png)

Return dismissed the menus and released the pointer grab. The full
670 × 622 editor took focus. The saved Auto choice and effective
Dark override are both visible. The launcher opacity field shows
94 beside empty parentheses. This baseline precedes the
[opacity label correction](THEME-OPACITY-2026-12-26.md).

![Full preferences editor on Slate dark](../../doc/screenshots/theme-launcher-editor.png)

Escape closed the editor. Super+Space opened the launcher again and
Escape released its grab. No settings file was created. Effective
palette, appearance, generation and provider stayed unchanged.
No unexpected observer X errors occurred.

## Evidence and limits

Use the [saved appearance lab](THEME-SAVED-2026-12-26.md#reproduction-and-earlier-failures)
on Linux arm64 with Xvfb at 1280 × 900 × 24. Run
`meson test -C out75 -j 1 --print-errorlogs theme-launcher-xvfb`.

The first check timed out waiting for upward movement. It accepted
any highlighted row immediately after End. Requiring the bottom row
before moving up passed in 1.79 seconds. The first successful receipt
overwrote the appearance name with a screenshot digest. Separating
the capture fields passed in 1.75 seconds. All three images matched
byte for byte. See the [inputs and positions](../../doc/screenshots/theme-launcher-manifest.json).

This checks keyboard access under isolated discovery. Real application
lists, physical input, other palettes, scaling, assistive tools and
installed Aether acceptance remain open.
