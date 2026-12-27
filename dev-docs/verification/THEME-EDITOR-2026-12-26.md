# Appearance editor focus and cancellation, December 26

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
continues with the real FvwmDesktop appearance group and FvwmForm.
Each private Xvfb display used 1280 × 900 pixels at depth 24, the
shipped font, general and Form styles and Form defaults. The test
overrides palette, appearance and contrast through module configuration.
The choice marks show saved defaults. The effective request lines
explain the overrides, including why Dune can appear with Slate selected.

## Interaction

A test-only F9 binding opened the editor. X input focus was inside
the editor before F2 requested a Defaults draft. The first check
timed out because it expected a different window ID. The corrected
check subscribes before F2 and requires DestroyNotify for the original
Form, then focus and paint on the replacement. All three runs reused
the ID. Escape dismissed the draft. F9 reopened the editor with focus
and Escape closed it again.

The observed provider, generation, effective palette and appearance
stayed unchanged. The private user directory had no desktop-state.json
before or after the sequence. No unexpected observer X errors occurred.
The initial and reopened PNGs matched byte for byte in each run.
The [manifest](../../doc/screenshots/theme-editor-manifest.json)
records both hashes, input hashes and solid pixel counts on reopening.

## Rendered results

Both visual reviewers could read the labels and override lines without
visible clipping in the 641 × 331 client area. The first Slate choice
had a focus outline. Choice marks were small and unselected choices
relied on their labels. The test requires the expected surface color
on over one third of the pixels and at least 50 solid text pixels.
The ratios below compare those two colors, excluding antialiased edges.
They do not measure visibility of individual controls or focus outlines.

### Dune light, normal contrast, 10.36 to 1

![Dune light appearance settings](../../doc/screenshots/theme-editor-dune-light.png)

### Slate dark, normal contrast, 10.79 to 1

![Slate dark appearance settings](../../doc/screenshots/theme-editor-slate-dark.png)

### Ink light, high contrast, 21 to 1

![Ink high contrast appearance settings](../../doc/screenshots/theme-editor-ink-light.png)

## Reproduction and limits

Use the [offline Linux arm64 menu lab](THEME-MENU-2026-12-26.md#reproduction)
and its build steps. Reconfigure an existing build after updating the
test registration. Then run

```sh
ninja -j2 -C out75 modules/FvwmForm/FvwmForm
meson test -C out75 -j 1 --print-errorlogs theme-editor-xvfb
```

The editor passed in 2.27 seconds. The menu regression passed in
1.09 seconds before the editor-only window ID correction. This checks
cancellation from defaults. Changing saved values, Apply, Preview,
launcher access, physical input, assistive technology and installed
Aether behavior remain outside this evidence. Keep #75 open.
