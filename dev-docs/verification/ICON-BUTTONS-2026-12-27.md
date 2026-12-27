# Named glyphs in FvwmButtons, December 27

[Desktop #216](https://github.com/gonz0w/aether-desktop/issues/216)
starts with an optional button title prefix. See the
[manual](../../doc/FvwmButtons.adoc) for the ten names shared with
the shipped Lucide set. A button chooses a name and a concrete user
font family. No private code point appears in configuration. The
existing pictures and the optional font run have distinct owners.
A configured picture takes priority. The shipped configuration,
application lookup, accessible title and actions stay unchanged.

## Observations

The [manifest](../../doc/screenshots/button-glyphs/manifest.json)
contains the actual configuration lines, hashes, accessible titles,
additional ink counts and font measurements. In each pair the left
button uses the normal label. The right requests a glyph.

![Slate, 16 pixels](../../doc/screenshots/button-glyphs/slate-dark-compact-opaque-buttons.png)
![Dune, 22 pixels](../../doc/screenshots/button-glyphs/dune-light-comfortable-opaque-buttons.png)
![Ink with keyboard focus, 32 pixels](../../doc/screenshots/button-glyphs/ink-dark-comfortable-high-focus.png)

All three profiles passed. The test compared the central ink area
of each translated label including antialiasing. Each of six positive
pairs per profile added separate ink to the left. These include two
families, accented Latin, Greek, Cyrillic and a disabled command.
The two disabled buttons retained their badge. The final three
fallback cases before Next matched the plain cells pixel for pixel.

- Fontconfig resolved the nonexistent family to DejaVu Sans. The
  explicit family check rejected that substitution.
- The installed fonts had no U+1F4C1 folder glyph.
- The unknown name was rejected by the parser.

A long replacement title dropped the decoration. Restoring Back
restored its original pixels. Direct AT-SPI observations checked
the 18 command names and both disabled states. Focus on decorated
Back preserved the glyph and label. Return sent its original Echo
once and Tab moved to the next command. Visual inspection of all
six frames found no apparent clipping, overlap or obscured focus.
The private AT-SPI cache warning persisted. No unexpected X errors
or surviving harness children were recorded.

A separate X test supplied real scaled Flocale fonts to the module
helper with a single button and fixture font and picture accessors.
All 13 quarter steps from 1× through 4× passed. The arrow plus gap
grew from 17 to 68 pixels. At each scale the test accepted exact fit,
rejected one pixel less, suppressed a competing picture and declined
a stale generation before acquiring a fresh font. Recompiling just
the X probe, policy and companion owner with GCC address and undefined
behavior sanitizers, frame pointers and leak detection gave identical
measurements without a diagnostic. The shared library was uninstrumented.
These are Linux arm64 lab results only.

## Reproduction and cost

Use the [offline Linux setup](THEME-CONTROLS-2026-12-26.md#reproduction)
at `74d211952` plus this change. Use the same setup flags and in-tree
targets with build directory `out216`, Ubuntu 24.04 arm64, GCC 13,
libXft 2.3.6 and fonts-dejavu-core 2.37. From the repository root run

```sh
set -e
ninja -C out216 -j2 tests/test-title-icon-x tests/test-title-icon-policy
meson test -C out216 -j1 --print-errorlogs title-icon-policy buttons-navigation \
  buttons-startup buttons-updates buttons-packet buttons-keyboard-xvfb
LC_ALL=C.UTF-8 xvfb-run -a out216/tests/test-title-icon-x
for profile in slate-dark-compact-opaque dune-light-comfortable-opaque \
  ink-dark-comfortable-high
do
  timeout 38 python3 tests/live_x/title_icon_live.py --build out216 \
    --artifacts-dir matrix --profile "$profile"
done
```

The six registered tests passed. The Buttons manual rendered with
Asciidoctor. The compiler retained two existing fallthrough warnings
in unrelated FvwmButtons switch cases.

No new font, service or dependency is installed. Users supply and
license their own fonts. The ten names map to Unicode characters,
without copying Lucide paths. Each button adds one nullable pointer.
A resolved request owns one small record and one reference to a
shared font. It measures at load time and adds one clipped run when
visible. No glyph lookup is needed on an unconfigured button.

Keep #216 open for broader consumer and support-profile qualification,
including live monitor transitions and installed Aether. The scale
probe does not exercise physical display changes. The three live
profiles use explicit font sizes. No new shaping or ligature path
is introduced. Keep the installed #52 selection at `2e33218b`.
