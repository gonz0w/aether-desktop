# Managed Form placement and accessible text

[Desktop #54](https://github.com/gonz0w/aether-desktop/issues/54)
exercises the [Form manual](../../doc/FvwmForm.adoc) under this repository's
FVWM. A user composing Hangul should be able to identify the active field,
revise the pending syllable and commit it without the input panel obscuring
the controls. Root-style preedit stays with the external provider.

## Placement regression and repair

The enlarged [original frame](form-managed-2026-12-27/before.png) extended
past the 800 × 600 display. The panel covered part of First. The
[recorded rectangle](form-managed-2026-12-27/before.json) was
(489, 486) to (827, 675). Form converted negative Position arguments
to positive distances before adding them to the edge-aligned origin.
This reversed the direction of both offsets.

Position now retains a signed inward offset with -1 at the edge.
The parser bounds offsets to signed 16-bit coordinates before use.
The Geometry parser and configuration syntax are unchanged.
For example, `Position -28 -76` should leave 27 pixels on the right
and 75 below. The [corrected frame](form-managed-2026-12-27/bottom/pending.png)
does so, including after withdrawal and remapping.

| Profile | Frame bounds | Pending panel bounds | AT-SPI and values |
| --- | --- | --- | --- |
| [Position 80 75](form-managed-2026-12-27/top/evidence.json) | (80,75)–(304,226) | (87,229)–(112,262) | 10 matched |
| [Position -28 -76](form-managed-2026-12-27/bottom/evidence.json) | (435,336)–(773,525) | (442,528)–(480,580) | 10 matched |

Right and bottom bounds are exclusive. Each panel cleared the frame by
three pixels. The test waits for the manager's MFL response, uses the
EWMH client list and walks the X tree to the actual frame. It checks
withdrawal and readmission of the same client. Form receives fixture
configuration through its own module pipes. The initial fixture counted
FVWM's mapped 10 × 10 off-screen focus sink as an extra popup. The
correction records that specific XID before provider startup. A corrected
upper run passed before the lower run exposed the product defect.

## Input and accessibility

- Tab and a pointer click each transferred accessible focus to Second
  with no committed text while the syllable was pending. Return put the
  text in the intended field. All 20 command observations matched the
  expected bytes and the independent libatspi text queries.
- First stayed empty at caret zero during [pending input](form-managed-2026-12-27/top/pending.png)
  and [revision](form-managed-2026-12-27/top/revised.png). In the
  [scrolled case](form-managed-2026-12-27/bottom/scrolled.png), its
  accessible value retained all 24 prefix characters and caret 24.
  The [commit](form-managed-2026-12-27/bottom/scrolled-commit.png)
  retained the prefix and added 가.
- Focus loss left neither field focused. Restart and provider shutdown
  cleared pending composition. After shutdown, z appeared at caret one.
  The manager, Form, Fcitx, accessibility launcher, bus and Xvfb exited
  cleanly in both final profiles.
- Independent product inspection covered 26 captures. The labels,
  scrolled suffix and white-on-black preedit remained visible. One
  apparent missing frame in a grouped preview was ruled out by direct
  inspection and matching PNG hashes. The private theme comes from
  the [provider fixture](FORM-LIFECYCLE-2026-12-27.md).
- The AT-SPI cache warning is expected for the private adapter. Direct
  accessible object queries succeeded. These checks cover the two
  labeled Form fields. Provider-tree discovery, spoken announcements,
  other themes, physical displays, general accessibility compliance and
  [installed Aether input](https://github.com/gonz0w/Aether/issues/554)
  remain outside this result. Earlier provider failures still stand.

## Reproduction

Use the Ubuntu 26.04 AMD64 lab from the provider report with
Fcitx 5.1.19-1, Hangul 5.1.9-1, Xvfb, Pillow XCB, python3-gi,
gir1.2-atspi-2.0 and at-spi2-core. This was emulated on macOS ARM64.
Use GCC 15.2, Meson 1.10.1, Go 1.27.2, gettext, PangoXft 1.57
and the private libgrapheme 3.0.0 prefix. The pilot setup initially
lacked msgfmt. Installing gettext in the isolated lab resolved it.
Existing compiler warnings include partially initialized X hints.
The revised man page rendered. Both native form-scale targets passed
including zero, near and far offsets, missing input and extreme numbers.

```sh
set -e
export PKG_CONFIG_PATH=/tmp/native/lib/pkgconfig LD_LIBRARY_PATH=/tmp/native/lib
set -- -Dauto_features=disabled -Dpng=disabled -Dxrender=enabled \
    -Dxfixes=enabled -Dxcursor=enabled -Dbidi=enabled -Dfreetype=enabled \
    -Dsession-dbus=enabled --wrap-mode=nodownload
meson setup managed "$@"
ninja -j2 -C managed fvwm3 modules/FvwmMFL/FvwmMFL
meson setup pilot "$@" -Diconv=enabled -Dnls=enabled \
    -Dform-shaping=true -Dtext-graphemes=enabled
for build in managed pilot; do
    ninja -j2 -C "$build" modules/FvwmForm/FvwmForm tests/test-form-scale
    meson test --no-rebuild -C "$build" form-scale
done
for size in normal large; do
    timeout 90 python3 tests/live_x/form_ime_isolation_live.py \
        --module pilot/modules/FvwmForm/FvwmForm --acceptance --shaping \
        --preedit "$size" --managed managed --artifacts-dir "$size"
done
```

The final live runs used the combined pilot. The ordinary profile uses
DejaVu Sans at 16 pixels and the enlarged one requests a missing family
at 28 pixels. Only the input font and provider panel font vary in size.

Replay the compact records with Pillow. Both passed. Separate negative
controls rejected overlap, a panel beyond the screen, lost keyboard
focus, pending text leaking into the field, a wrong caret, a wrong
committed value and a missing panel.

```sh
for profile in top bottom; do
    python3 tests/live_x/form_ime_managed.py \
        "dev-docs/verification/form-managed-2026-12-27/$profile"
done
```
