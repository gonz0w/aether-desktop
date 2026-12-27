# Shipped theme roles, December 26

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
checks whether users can read disabled labels in the shipped menus.
The [October report](VERIFICATION-2026-10-06-STANDARDS-THEME.md)
describes adjusted colors. The December 26 checkout at `612dc48b9`
still contained the earlier light muted tokens. Test the actual
controller output instead of carrying those historical passes forward.

| Light muted | Original | Menu minimum | Restored | Menu minimum |
| --- | --- | ---: | --- | ---: |
| Grove | `#62735a` | 4.165422 | `#5b6b54` | 4.667797 |
| Ink | `#60728d` | 4.067625 | `#586982` | 4.642376 |

Only these two values changed. They supply inactive titles, disabled
menu text and muted panel text. Dune light passed the current menu
model at 4.529488 and stays unchanged. The old Session raised-surface
pair is not a current projected muted role. Slate, layout, wallpapers,
opacity settings and personal overrides remain unchanged.

## Inventory and method

The [regression](../../bin/FvwmPrompt/internal/desktopcontroller/shipped_roles_test.go)
captures commands from the real controller with test preferences and
no X connection. Four palettes, two resolved appearances and normal
or high contrast give 16 variants. Auto uses the resolved light or dark
variant. The test checks the 14 emitted role IDs, highlights and shadows
and compares Slate dark to the bootstrap. The [shipped configuration](../../default-config/desktop.fvwm)
and [projection](../../bin/FvwmPrompt/internal/desktopsettings/composition.go)
define these groups.

| Colorsets | Use and measurement |
| --- | --- |
| 0, 1, 2 | Surface and form text, inactive and active window titles |
| 3, 4 | Decorative border excluded from text. Focus color checked against surface and raised backgrounds |
| 5, 6, 7, 8 | Menu normal, selected, disabled and heading text |
| 10, 11, 12, 13, 14 | Bar, current desk, hover and form items, pager selection and muted panel labels |
| 20 | Wallpaper outside the text inventory |

Follow [theme standards](../THEME-STANDARDS.md) using unrounded sRGB
relative luminance ratios. Require 4.5 for text and 3 for focus marks.
For normal contrast, confirm the emitted 94% menu and launcher tint and
88% bar tint. Blend each channel against black and white before
linearization. The nearest luminance in that interval gives the worst
ratio. Check menu roles 5, 7 and 8 over the normal menu and role 10
over the tinted bar. Check selection against its opaque accent.
High contrast must disable both tints. Values below are minima to six
decimal places, with the high contrast columns measured separately.

| Palette | Mode | Opaque text | Focus | Menu model | Bar model | High text | High focus |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| slate | light | 5.328062 | 4.999627 | 4.665998 | 9.163455 | 5.891925 | 5.891925 |
| slate | dark | 6.278220 | 5.497577 | 5.233563 | 8.434788 | 9.021496 | 9.021496 |
| dune | light | 5.171547 | 4.818905 | 4.529488 | 9.127602 | 6.007503 | 6.007503 |
| dune | dark | 6.337418 | 5.538456 | 5.279284 | 8.309989 | 9.081199 | 9.081199 |
| grove | light | 5.329793 | 5.106127 | 4.667797 | 8.420615 | 6.020724 | 6.020724 |
| grove | dark | 6.932863 | 5.767462 | 5.765089 | 7.748929 | 11.018403 | 11.018403 |
| ink | light | 5.301739 | 5.482065 | 4.642376 | 8.299854 | 6.385496 | 6.385496 |
| ink | dark | 7.251833 | 5.902943 | 6.037721 | 8.101585 | 10.955743 | 10.955743 |

## Evidence and remaining checks

The original numeric gate failed on exactly Grove light and Ink light
in normal contrast. The final test also asserts the effective settings
and factors out the per-variant check. The corrected Linux arm64 run
passed 10 tests and 36 subtests, including all 16 variants. The host
palette check passed. Seven staged source hashes matched. Use Go 1.27.2
in the offline Linux lab from bin/FvwmPrompt with the shipped config
at its repository path.

```sh
set -eu
export GOTOOLCHAIN=local GOPROXY=off CGO_ENABLED=0
go version
timeout 90 go test -mod=vendor -run '^Test(ShippedRoleContrast|ThemeProjection|HighContrastPublished|HighContrastPublication|SettingsCommitOverrides|ThemeReloadAdmission|PaletteSource)' -count=1 -timeout=60s -v ./internal/desktopcontroller ./internal/desktopsettings
```

Also run `python3 -B tests/test_desktop.py` from the repository root.

| File | SHA-256 |
| --- | --- |
| palettes.json before | `aa6145894b04908768f6556b904e8d139de384d0935c15028d7853662a741d96` |
| palettes.json after | `a4b2fa4cd4697accf9b736322b12896f4ea6ed99dcd1752bf5c7ea19b1482270` |
| config | `94c9edf7a4523c0ead7588f7da9ca3aaefa76310e19a389ec376d107468f0558` |
| desktop.fvwm | `815ecc2b16b3371880bd472a13aa4fe0f694a24c4b4b134770e2e94336d98bac` |

The model cannot establish rendered contrast or focus visibility.
At the shared nested-X checkpoint compare Grove and Ink light over a
black root with Slate dark as control. Capture disabled and active rows,
keyboard navigation, actual focus boundaries and opaque fallback.
Keep error and pressed states, geometry, enlarged text, SVG and minimal
fallbacks, other consumers, physical and assistive checks and installed
Aether qualification open.
