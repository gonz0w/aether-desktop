# Composed emoji and complete wrapped text

December 27, 2026 · [#54](https://github.com/gonz0w/aether-desktop/issues/54)
on #620 · [Measurement record](EMOJI-WRAP-2026-12-27.json)

The retained PangoXft candidate displayed four emoji sequences as
single glyphs and showed all lines of the long combining-mark sample.
These results apply to the [private Linux profile](../../tests/text_eval/README.md#composed-emoji).
No font, Fontconfig change or new dependency ships with Desktop.

## Font selection and editing

The [previous Symbola profile](MIXED-LABELS-2026-12-27.md) reported
zero missing glyphs but split the four emoji into 2, 4, 2 and 2
components respectively. Adding Noto Color Emoji to the directory
or to the text family list still selected Symbola. A strong alias
for the emoji family selected Noto, initially at 136 × 128 px.
Including Ubuntu's bitmap scaling rule reduced that to 20 × 19 px
at 16 px text size. Ordinary script fallback and the exact-family
icon policy remain separate.

| Sequence | Original UTF-8 bytes | Visible glyph ID in the pinned Noto font |
| --- | ---: | ---: |
| Woman technologist | 11 | 2366 |
| Family of four | 25 | 2113 |
| US flag | 8 | 1765 |
| Medium skin tone thumbs-up | 8 | 2059 |

Each ID matched the independent hb-shape probe. The driver checks for
one nonempty glyph at byte zero, positive advance, a distinct glyph
for each sequence, one cursor step, bounded size and actual ink. The
inserted technologist retained the same glyph at byte 3 between text
clusters. Backspacing the separator between regional indicators formed
the same flag at byte zero. All eight existing edit oracles passed.
The driver rejected the separate Symbola components in a negative check.

## Reflow and inspection

The probe measures natural width first, then reflows labels wider
than the 304 px first cell. The second column wraps at 240 px.
The third keeps intentional end ellipsis. The deepest measured cell
sets the next row origin. The atlas remains bounded to 1024 × 2560
and 7,864,337 bytes including its header.

| Scene | Natural width | First column lines | Second column lines | Second column height |
| --- | ---: | ---: | ---: | ---: |
| Slate dark 16 px | 960 px | 4 | 4 | 76 px |
| Dune light 16 px | 960 px | 4 | 4 | 76 px |
| Classic enlarged 32 px | 1,920 px | 7 | 8 | 304 px |

Every expected paragraph line contained ink. Erasing the final wrapped
line in a local copy failed verification. A 64 px wrap request at
32 px exceeded the atlas budget and exited 2 without creating a PPM.
The diagnostic followed a partial JSON record, so the first anchored
log search missed it. Inspection confirmed the expected refusal.

The product reviewer inspected all three scenes. The family appeared
as a single monochrome group. The other three sequences and embedded
technologist appeared in color. All lines were visible and the mixed
labels remained legible and separate from their arrows.

## Linux checks and scope

The lead ran the frozen workload offline under emulated Ubuntu 24.04
AMD64 on an ARM Mac with GCC 13.3 and PangoXft 1.52.1. Each of the
four profiles (default, primary only, Symbola, composed emoji) passed
three Xvfb scenes. The first primary control reused the font directory
as an output path. The empty-directory guard refused it before testing.
A fresh output directory resolved the collision. All rows except the
reflowed paragraph in the three older profiles matched #620 pixel for
pixel after row translation. The enlarged emoji scene reproduced under
ASan/UBSan with leak detection. Libraries were unsanitized.

Five fresh dark processes with the emoji fonts and ordinary edit cells
returned identical PPMs. Median elapsed time was 152.214 ms, child CPU
158.525 ms and peak RSS 46,936,064 bytes. This includes loading, paint,
serialization and teardown. Changed fonts and output dimensions preclude
a direct comparison with the earlier timing. The record gives glyph
triples as byte offset, glyph ID and Pango advance. The lead verified
45 exported hashes and retains 137 MiB in builddir/emoji54 through review.

Keep #54 open for production adoption, control integration, input and
installed qualification with [Aether #247](https://github.com/gonz0w/Aether/issues/247).
Native CPU results and broader emoji coverage remain unqualified.
No new OS dependency surfaced.
