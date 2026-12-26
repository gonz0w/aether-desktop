# Linux theme and accessibility matrix, December 26

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
extends the [control walkthrough](THEME-READABLE-2026-12-26.md) to
Slate, Dune, Grove and Ink. Each light and dark variant runs with
compact and comfortable launcher spacing. At each setting the test
requests normal opaque, normal translucent and high contrast with
transparency requested. Motion stays off. The high contrast override
must keep the launcher opaque.

## What a user can do

Each fresh private X display runs the shipped configuration with
test-only local preferences. The test reads back six settings and the
launcher style through FvwmMFL. It uses keyboard input and a real
AT-SPI client to check the following tasks.

- Search in the palette and overview, recover from an empty query
  result, select a window, activate it and return with Escape on reopen.
  Check that a shortened row retains its full accessible name.
- Move focus without changing the checked radio, change and restore
  the selection, then filter the inspector and apply the query.
- Open Session and services with the existing controller command.
  Wait for unavailable status after the pending panel. Read the
  owner label and verify Close, Refresh and Settings names, enabled
  actions and bounds. Escape must return to the caller.
- Traverse the bar both ways, check disabled Tray refusals and
  open Session and Applications without invoking a session operation.

The [manifest](../../doc/screenshots/theme-linux/manifest.json) contains
the inputs, frame digests, field colors, contrast ratios, transitions
and bar dimensions. The directory retains representative images from
each palette and mode.

![Grove light bar](../../doc/screenshots/theme-linux/grove-light-comfortable-tinted-bar-session.png)
![High contrast Session menu](../../doc/screenshots/theme-linux/ink-dark-compact-high-session-menu.png)
![Unavailable services](../../doc/screenshots/theme-linux/dune-light-compact-opaque-session-panel.png)

## Measurements

Use the [sRGB formula](../THEME-STANDARDS.md#contrast-calculation-and-asset-review)
at full precision. For the empty palette and overview, inspector,
bar, Session panel and Session menu, require at least 12 pixels of
the expected solid text color and measure it against the most frequent
field color. Check the muted menu role too. The Home highlight must
span at least 24 rows with visible on-accent text. Transition checks
compare changed pixels as in the [control report](THEME-CONTROLS-2026-12-26.md).
These samples do not measure each individual glyph or every background
under a translucent surface.

All 48 cases passed. The table gives the lowest observed ratios
in each group. Each group contains 16 cases.

| Presentation | Launcher opacity | Text to field | Muted Session text | State transition |
| --- | ---: | ---: | ---: | ---: |
| Opaque | 100% | 9.267 | 5.172 | 9.267 |
| Tinted | 94% | 9.267 | 5.123 | 9.267 |
| High contrast | 100% | 21 | 21 | 21 |

The 528 reported bar rectangles were disjoint within each bar and
at least 43 × 36 pixels. Session panel button bounds were checked
against the frame, without asserting a pointer target minimum there.
The run verified 336 focus, selection and radio transitions and
768 frame hashes. Every tracked child exited zero. The observer
reported no unexpected X errors.

Visual review confirmed separate focus and selection marks, the
disabled Tray box and empty-search instructions. Two long Session
status lines end in ellipses. The missing owner is identifiable but
the full explanation is hidden. In high contrast, muted menu text
uses the same foreground as other rows. Keep the visibility of
unavailable actions and the shortened feedback under review.

## Reproduction and limits

Use the [offline Linux arm64 setup](THEME-CONTROLS-2026-12-26.md#reproduction)
at `b5e92a970` plus this PR's test files. Use the in-tree binaries and a
fresh artifact directory. Start in the repository root.

```sh
python3 tests/live_x/native_surface_acceptance_live.py --theme-matrix \
  --build out75 --artifacts-dir matrix
```

The first probe timed out before querying settings. The default module
lookup ran before the test ModulePath was available. The fixture now
starts the built FvwmMFL from StartFunction and points the private
background worker at the build. Grove light tinted and Ink dark high
contrast passed the endpoint check. A capture still showed the
pending Session message, so the full run requires the final unavailable
label before measuring. The initial install-path lookup warning remains.
The build omits FvwmEvent and its workspace and topology hooks.
Direct AT-SPI queries worked despite cache and action-name warnings.

Independent review found four early high contrast menu captures.
The border matched the text color and satisfied the ink count while
the highlighted label was still blank. The corrected test excludes
five columns on each side. Slate dark compact, Grove dark comfortable
and both Ink compact modes passed again. A separate pixel audit of
all 48 final menus found at least 16 solid on-accent pixels inside
each highlight. The manifest identifies 44 original cases as
`matrix` with the initial surface harness hash and four replacements
as `repair` with the final source hash. Product binaries were identical.

The palette matrix covers launcher density preferences and control
states at 1440 × 1200, 24-bit Xvfb, 1×. See the earlier checks for
[launcher spacing](THEME-DENSITY-2026-12-26.md),
[scales](THEME-SCALE-2026-12-26.md), [pressed and disabled menu states](THEME-NARROW-2026-12-26.md),
[saved preferences](THEME-SAVED-2026-12-26.md),
[browser lists and grids](VERIFICATION-2026-10-23-BROWSER-DIRECTORY-WATCH.md),
[clipboard access](CLIPBOARD-FOCUS-2026-12-26.md) and
[SVG and fallback assets](VERIFICATION-2026-10-06-SLATE-SVG.md).
Those results retain their original configurations and revisions.

The cached Desktop Linux images lacked Picom and Orca. Keep compositor
blending, arbitrary wallpapers, spoken feedback, physical input and
displays, and installed Aether qualification open. This run exercised
the accessibility interfaces without certifying screen reader usability.
