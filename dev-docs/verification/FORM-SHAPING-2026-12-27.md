# Optional Form shaping on Linux AMD64

[Desktop #54](https://github.com/gonz0w/aether-desktop/issues/54) adopts
the [shared layout](../../libs/shaped_run.c) for a limited production
pilot. [Enable it at build time](../../INSTALL.md#optional-form-text-shaping)
to shape LabelViewport values and Button and GlyphButton captions. Rebuild
with `-Dform-shaping=false` to roll back. Existing configurations and
defaults are unchanged.

The [adapter](../../modules/FvwmForm/form_shaping.c) uses one layout per
paint. It takes the matched Xft style and actual pixel size from the
current font, measures before icon placement and ellipsizes in the
remaining allocation. The icon stays outside the string. The run and
context are released before returning, with no new timer or persistent
control cache. Existing Form geometry and assistive strings stay intact.
The path requires UTF-8, untransformed opaque unshadowed Xft text,
8–48 px, at most 8192 bytes and 1–4096 available pixels. Unsupported
inputs and failed preparation use the existing renderer. Input editing,
selection and assistive offsets do not use the new layout.

## Repaint regression and controls

The first fixture assumed the buttons were the first accessible children.
The viewport exposed its full string first. Checking that string and the
twelve captions in order fixed the fixture. All three disabled profiles
passed. Enabled Slate at 1.25× lost label ink. Waiting for both the
parent and child paints timed out at the same scale. The renderer cleared
the whole label and then intersected its paint with the partial Expose.
It now repaints the same rectangle it cleared.

One corrected matrix passed on Ubuntu 24.04.5 AMD64 emulated on macOS
ARM64, Xorg dummy, Pango 1.52.1. Slate, Dune and Classic each moved
through 1×, 1.25×, 1.5×, 2× and back to 1×. At every step, clearing
one ink pixel with exposure enabled restored the complete label raster.
Mixed Arabic and Latin label and caption pixels differed from the disabled
reference. Button rectangles and accessible names matched. All button
rasters returned to their original values at 1×. The label comparison
uses its current allocation at each step, as the parent can retain extra
width. Three configured icons added separate ink, three fallback buttons
matched their plain equivalents. F9, F10 and a 2× pointer click delivered
the expected commands. Direct AT-SPI queries passed despite a private
cache warning. No unexpected observer X errors or child exit failures.

The product reviewer inspected all six 1× and 2× captures. The long
label ended with an ellipsis and visible icons and captions stayed legible
and separate. The crop ends at the last button row. The Form manual
rendered with Asciidoctor. The [measurements](FORM-SHAPING-2026-12-27.json)
record source, image and binary hashes. The unstripped Form grew from
1,459,632 to 1,484,744 bytes. Enabled linkage adds PangoXft, PangoFT2,
Pango, GObject and GLib. These file sizes exclude runtime dependencies.

## Reproduction

Use the [Form lab](ICON-FORM-2026-12-27.md) with Pango development
packages installed. Keep the two sets of evidence directories fresh.
Run each theme in its own process.

```sh
set -e
for option in false true
do
    meson configure out216 -Dform-shaping="$option"
    ninja -j2 -C out216 modules/FvwmForm/FvwmForm
    for theme in slate-dark dune-light classic-large
    do
        ref=legacy
        if test "$option" = true
        then
            set -- false/viewport-*/"$theme"/evidence.json
            ref=$1
        fi
        timeout 100 python3 tests/live_x/viewport_scale_live.py \
            --build out216 --glyph-buttons --profiles "$theme" \
            --shaping "$ref" --artifacts-dir "$option"
    done
done
```

The earlier disabled references predate the explicit pixel damage step.
Before the clip repair, eleven focused Meson checks passed (Form scale,
input, list, accessibility, command, text grapheme, title icon policy and
Xvfb input, fields, data and command). Nine independent Xvfb scenes passed
using the [primary, fallback and emoji profiles](../../tests/text_eval/README.md)
against the moved layout source. Only the affected adapter and control
matrix needed the repair. General adoption, complete costs, editable
bidi, XIM/IME and installed [Aether X.Org](https://github.com/gonz0w/Aether/issues/247)
remain open. No guest or pinned #52 input changed.
