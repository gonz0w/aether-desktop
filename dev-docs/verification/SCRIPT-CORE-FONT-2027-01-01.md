# Script fallback with Latin and Hebrew core fonts

For #54, the Linux Script fallback fixture now requests a font set
that covers both parts of the mixed text. The Xvfb server's `fixed`
alias selected ISO8859-1. A UTF-8 hint gave Script the expected
character positions but did not supply the missing glyphs. This
change affects the test only. It leaves the separate list test, user
configuration, product font selection and shaping defaults unchanged.

![Original fixed alias](LIVE-SCROLL-2027-01-01/script-text-fallback/long-scrolled.png)
![Combined font set](SCRIPT-CORE-FONT-2027-01-01/long-scrolled.png)

## Observations

All [six receipts](SCRIPT-CORE-FONT-2027-01-01/) identify the same
manager, MFL and Script binaries. The original fallback and both
shaped profiles matched their [#755 images](LIVE-SCROLL-2027-01-01/)
byte for byte. The new fallback retained the same Home and BCD selection
images. Its scrolled field changed 125 of 160 sampled columns from Home.

1. The original `fixed/UTF-8` control reported three characters for
   אבג but advanced 36 pixels, or six fixed cells.
2. The Unicode face alone advanced 18 pixels, but the driver observed
   position six instead of three at End and after Right. Keep the
   [failed character check](SCRIPT-CORE-FONT-2027-01-01/unicode-failed.json).
3. An explicit `/UTF-8` hint corrected the position. The
   [anchor click](SCRIPT-CORE-FONT-2027-01-01/explicit-failed.json)
   then selected zero instead of one. The caret after A remained at
   x=5. Independent XmbTextEscapement calls in C.UTF-8 returned zero
   pixels for A and 12 for ABCD with this single-face XFontSet.
4. Combining fixed and the Unicode face with the hint yielded widths
   of 6 for A, 24 for ABCD and 18 for the Hebrew run. The complete
   [fallback exercise](SCRIPT-CORE-FONT-2027-01-01/script-text-fallback.json)
   passed. The driver now rejects a wrong advance, blank cell or
   repeated glyph in these three distinct letters. It also checks
   the three-cell width of BCD.

For an independent comparison, load the Unicode face below with
XLoadQueryFont. On a black 18 × 13 pixmap at depth 24, draw U+05D0,
U+05D1 and U+05D2 in that order with XDrawString16 at (0, 11) in
white. Read each six-column cell using XGetImage. Look for the full
6 × 13 foreground masks in the scrolled PNGs. None appeared in the
original. The new image had one match per letter at y=5 and x=275,
269 and 263 respectively. These coordinates describe this fixture only.

Separate visual review of the six before and after images confirmed
three distinct letters beside TAIL, HEAD at Home and BCD highlighted
between A and E. Text remains small. This does not qualify other fonts,
physical readability, accessibility or installed Aether.

## Reproduction

Use the [#755 Linux ARM64 setup](LIVE-SCROLL-2027-01-01.md#repeat-the-runs)
with source `1d61b919fc3b4b02b279d195f9c70644ffe2bdb2`. Build only
fvwm3, FvwmMFL and FvwmScript in the combined tree. Use the existing
X11 misc fonts. The SHA-256 of `6x13.pcf.gz` was
`08a0eb134120be2afb31580a7daf70e0c8001f1b21fce5ed5ff5db9bd6a190bf`.
Run the original fallback test first. For the diagnostic comparisons,
pass these font values in turn to the original driver.

```sh
set -eu
face=-misc-fixed-medium-r-semicondensed--13-120-75-75-c-60-iso10646-1
# Select one value per attempt. The first two are expected failures.
font="$face"
# font="$face/UTF-8"
# font="fixed,$face/UTF-8"
python3 -B src/tests/live_x/script_shaping_live.py --fvwm on/fvwm3 \
    --mfl on/modules/FvwmMFL/FvwmMFL --script on/modules/FvwmScript/FvwmScript \
    --font="$font" --artifacts-dir diagnostics
```

Apply this change's test driver and tests/meson.build in src, then run

```sh
meson setup --reconfigure on src
meson test -C on --no-rebuild -j1 --print-errorlogs script-text-fallback-xvfb \
    script-text-shaped-xvfb script-text-shaped-large-xvfb
```

All three passed. The 17 host evidence tests passed. The lead checked
the nine exported files against the lab before removing it. Only sleep
remained, with no external mounts, 439,292 KiB in scratch and 65,536
writable layer bytes. Shared host free space changed from 809,192,376
to 809,163,056 KiB during retirement.
