# Readable controls and search results, December 26

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
addresses four findings from the [previous walkthrough](THEME-CONTROLS-2026-12-26.md).
The shared Xvfb and AT-SPI checks passed on Slate dark, Dune light and
Classic large. The [manifest](../../doc/screenshots/theme-readable/manifest.json)
records source and binary hashes, all 51 image hashes and the observed
state changes. The directory keeps 24 representative images.

## Walkthrough

In the inspector all seven radio circles remain visible. Tab moves the
square focus outline to Settings. All keeps its dot until Space moves
it to Settings. Shift+Tab and Space restore All. Apply still returns a
filtered report. The separate Choice fixture checked seven submitted
values per profile, including Remember on and off with the same focus.

![Focus on Settings](../../doc/screenshots/theme-readable/dune-light-inspector-focus.png)
![Settings selected](../../doc/screenshots/theme-readable/dune-light-inspector-settings.png)
![Remember checked](../../doc/screenshots/theme-readable/slate-dark-checked.png)
![Remember unchecked](../../doc/screenshots/theme-readable/slate-dark-unchecked.png)

The disabled Tray cross now has a box next to the centered title.
Narrow margins retain the smaller corner mark. The test checked the
box perimeter, refusal of focus and activation, forward and reverse
keyboard traversal, opening Session and returning with Escape.

![Disabled Tray and focused Session](../../doc/screenshots/theme-readable/classic-large-bar-session.png)

Filter a query with no results in the palette or overview. The list
has zero rows and the accessible footer explains how to recover.
Clear Query and press F3. Results and the keyboard hint return. The
test then filtered for the caller, selected it and activated it.
The Go regression checks publication timing, repeated empty filters
and recovery with original row identities.

![Empty palette](../../doc/screenshots/theme-readable/slate-dark-palette-empty.png)

The overview measures labels with the active font and reserves room
for three dots on overflow. The test checked the three strokes within
the row and read the complete role suffix through AT-SPI. This display
rule also applies to other versioned single-column list viewports.
A cell too narrow for the dots keeps the existing clip. Text fitting
uses font character boundaries and makes no grapheme or bidi guarantee.

![Long overview result](../../doc/screenshots/theme-readable/classic-large-overview-query.png)

## Reproduce

Use the [same Linux arm64 build and private display setup](THEME-CONTROLS-2026-12-26.md#reproduction).
Run its native surface command with a fresh output directory. Also run

```sh
(cd bin/FvwmPrompt && go test -mod=vendor -run 'Palette|Overview' ./internal/desktopcontroller)
meson test -C out75 -j1 --print-errorlogs form-list buttons-keyboard-xvfb
python3 tests/live_x/native_control_continuity_live.py --choice-only \
  --build out75 --artifacts-dir checkboxes --profiles slate-dark dune-light classic-large
asciidoctor -b manpage -D /tmp doc/FvwmForm.adoc doc/FvwmDesktop.adoc
```

The Slate probe passed. The first matrix stopped because the pixel
test counted antialiasing between dots as ink. In the retained Slate
row, the blue channel differed from the background by just two or
three levels between strokes. Counting pixels at 2:1 or higher for
stroke separation resolved the measurement. The three-profile rerun
passed without changing the binaries. This threshold detects gaps
only. The previous transition contrast assertions remain in force.

The surface run used the continuity harness from `299906d8`. The
subsequent Choice-only capture addition ran against the same Form
binary. The two harness hashes are recorded separately. Both man
pages rendered and the walkthrough followed their changed instructions.
Existing X hint initializer, AT-SPI cache and deprecated action-name
warnings remained. No unexpected observer X errors occurred. Physical
screens, screen reader usability, arbitrary fonts, installed Aether
and real session operations remain outside these results.
