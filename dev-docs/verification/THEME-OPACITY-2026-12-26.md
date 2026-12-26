# Launcher opacity unit, December 26

During the [keyboard walkthrough](THEME-LAUNCHER-2026-12-26.md)
for [Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75),
the full preferences editor showed “Launcher opacity ()” next to 94.
The Form label filter removes percent signs from command text.
The shared setting description now spells out “percent”. Filtering
and numeric validation stay unchanged. The [manual](../../doc/FvwmDesktop.adoc)
already specifies integer percent from 0 through 100 with a default of 94.

![Corrected launcher opacity in the full editor](../../doc/screenshots/theme-opacity-editor.png)

## Verification

In the same offline Linux arm64 lab, run from bin/FvwmPrompt with
GOPROXY=off and GOTOOLCHAIN=local.

```sh
go test -mod=vendor -count=1 -run '^TestEditorAndMenuPlansKeepScopedCallbacks$' ./internal/desktopsettings
go test -mod=vendor -count=1 ./internal/desktopsettings
```

The new assertion failed against the old description because the
generated Text line lacked the unit immediately before the numeric
input. After the change the settings package passed. From the root,
the [launcher check](THEME-LAUNCHER-2026-12-26.md#evidence-and-limits)
rebuilt FvwmDesktop and its worker and passed in 1.68 seconds.

The 670 × 622 Slate dark editor shows the full label and 94 without
clipping. Both preceding menus matched the earlier captures byte for
byte. See the [manifest](../../doc/screenshots/theme-opacity-manifest.json).
Other font sizes, translations and installed Aether remain open.
