# Saving and previewing appearance settings, December 26

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
continues the [editor checks](THEME-EDITOR-2026-12-26.md) with a
private user directory and no preference overrides. The task follows
[the FvwmDesktop help](../../doc/FvwmDesktop.adoc). Apply saves the
group. Preview lets the user keep just one change.

## Apply and reopen

The test binding F9 opened the real appearance editor. XTest clicked
the Dune and Light choices. No settings file existed until F3 applied
both changes. The editor closed. Both the saved JSON and the controller
reported Dune light. F9 showed the saved choices.

![Applied Dune light](../../doc/screenshots/theme-saved-applied.png)

Clicking Grove and Dark changed the marks while the editor kept its
Dune light colors. The square shows focus. The circles show choices.

![Grove dark draft](../../doc/screenshots/theme-saved-draft.png)

## Preview just the palette

F5 opened the chooser. Home and Return selected the palette. The
confirmation took focus and displayed Grove light colors, the
15-second limit and the scope of Save. Both previews produced the
same PNG. During each preview the core reported the slot occupied
and the settings file still matched the original bytes.

![Grove confirmation](../../doc/screenshots/theme-saved-preview.png)

Escape restored Dune light. The editor regained focus with Grove
and Dark still marked. The settings file, provider, generation and
effective palette and mode were unchanged.

![Draft after cancelling](../../doc/screenshots/theme-saved-cancel.png)

Repeating the preview and pressing Return saved Grove. The generation
changed. Comparing the entire decoded file against the applied file
found only the palette changed. The core released the slot after both
decisions. Dark remained marked in the draft.

![Draft after saving Grove](../../doc/screenshots/theme-saved-save.png)

Escape discarded the unsaved edit. Reopening showed Grove and Light.
The file remained byte-identical to the single-setting save.

![Reopened Grove light](../../doc/screenshots/theme-saved-reopened.png)

The test checks focus, solid surface and text pixels, settings and
file results. Reviewers inspected the choice marks and labels in the
captures. The small circles remain a visibility concern. This does
not cover process restart, expiry, write failures, the full launcher,
physical input, assistive technology or installed Aether behavior.

## Reproduction and earlier failures

Use the [offline arm64 Linux setup](THEME-MENU-2026-12-26.md#reproduction)
with PNG and SVG disabled, Xvfb at 1280 × 900 × 24 and assertions on.
After building the core and Desktop targets, run

```sh
ninja -j2 -C out75 modules/FvwmForm/FvwmForm modules/FvwmBacker/FvwmBacker bin/fvwm-image-svg-worker
meson test -C out75 -j 1 --print-errorlogs theme-saved-xvfb theme-editor-xvfb theme-menu-xvfb
```

The first run timed out waiting for the preview confirmation. The
minimal editor fixture omitted FvwmBacker. Adding the shipped Backer
directives and checking ownership exposed a second missing dependency.
The core reported no owned root background. Even a solid background
uses the image worker, absent from the incremental build. Registering
the worker dependency and passing its build path completed the fixture.

Saved preferences passed in 10.37 seconds, editor in 2.61 seconds
and menu in 1.05 seconds. No unexpected observer X errors occurred.
The [manifest](../../doc/screenshots/theme-saved-manifest.json)
records inputs, settings digests and all seven capture hashes.
