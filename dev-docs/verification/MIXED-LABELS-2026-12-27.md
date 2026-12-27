# Mixed text, fallback fonts and icons

December 27, 2026 · [#54](https://github.com/gonz0w/aether-desktop/issues/54)
on #619 · [Measurements](MIXED-LABELS-2026-12-27.json)

The retained PangoXft candidate can now place a named icon before
a single-line label. Text keeps its original bytes, layout and
cursor positions. Icons use the [shared name and spacing policy](../../libs/title_icon_policy.c)
from #216 with a separate exact-family layout. The label can use
fallback fonts. The icon cannot silently switch families. No fonts,
new dependencies or renderer changes ship with this comparison.

## What the scenes showed

The product reviewer inspected all three fallback scenes and the
primary-only dark control. The bottom eight rows compare plain text,
an arrow with the same text and the label after icon refusal. Arrows
were visibly separate from the text, including at 32 px. Devanagari,
Hangul and fullwidth text replaced missing-glyph boxes. Arabic and
mixed Hebrew and Latin remained legible. The long wrapped example
still clips at the fixed row boundary.

| Linux Xvfb profile | Missing glyphs with DejaVu Sans alone | With fallback | Icon spacing before, during and after font loss |
| --- | ---: | ---: | --- |
| Slate dark 16 px | 20 | 0 | 21 → 0 → 21 px |
| Dune light 16 px | 20 | 0 | 21 → 0 → 21 px |
| Classic enlarged 32 px | 20 | 0 | 43 → 0 → 43 px |

**Emoji composition remains open.** Symbola covered the individual
characters. The person and computer, family members, regional letters
and skin tone modifier appeared separately. The edit checks preserve
the frozen cursor boundaries even where the font draws several symbols.

## Checks and corrections

- Each of the six mixed scenes checked 18 inputs and eight original
  edits. Eight additional labels per scene tested exact fit, one pixel
  short, byte-preserving insertion and backspace, stale measurements
  and hit translation across the text width. Icon hits select the start
  outside the editable region. Missing family, unavailable glyph,
  invalid name and insufficient room each yielded a pixel-identical
  plain label. Translated label pixels matched the natural column.
- A live font-map change kept the same run and request. Removing extra
  faces left two missing glyphs in the Latin and Devanagari sample and
  suppressed the Symbola arrow. Reinstating the faces restored coverage,
  icon spacing and widths of 54 px or 108 px. This check measured layout
  and stale hit rejection between changes, without a hotplug claim.
- The first exact-fit check failed on Devanagari. Its ink occupied 17 px
  at a 16 px advance. The adapter now includes the trailing ink edge in
  both measurements. The next capture overprinted an existing edit
  cell. Mixed mode now clears those rows after verifying edits and
  draws three fresh columns. Pixel comparisons stayed exact.
- All three default captures matched the [#619 control](SHAPING-AMD64-2026-12-27.md).
  The top 18 rows matched the corresponding unmodified profile with
  either font set. Every successful scene reported clean teardown
  and zero X errors. GCC ASan/UBSan with leak detection passed the
  dark mixed fallback scene and produced the same image. Libraries
  were unsanitized. This was emulated AMD64, outside native CPU gates.

## Reproduction and scope

Follow the [fixture instructions](../../tests/text_eval/README.md#mixed-labels).
Use the recorded Ubuntu 24.04 image, GCC 13.3, PangoXft 1.52.1 and
a private Fontconfig setup. The record pins the source, fonts and
24 exported files. Mixed rows list ID, total width, icon advance and
control number in the refusal order above, numbered from zero.
The 13 final and control captures include three earlier full-font
controls, three legacy captures, six mixed captures and one sanitized
capture. The lead retains 80 MiB under builddir/mixed54 through review.

Keep the [production decision](../decisions/SHAPED-RUN-CANDIDATE-2026-12-01.md)
open. A shipped control still needs an adoption decision, font and
scale lifecycle, real input and accessibility checks, and installed
Aether verification with [Aether #247](https://github.com/gonz0w/Aether/issues/247).
No new OS dependency surfaced.
