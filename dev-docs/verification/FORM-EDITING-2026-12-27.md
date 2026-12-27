# Editable Form text on Linux AMD64

[Desktop #54](https://github.com/gonz0w/aether-desktop/issues/54)
extends the [Form pilot](FORM-SHAPING-2026-12-27.md) to eligible Input
controls with both [build options](../../INSTALL.md#optional-form-text-shaping).
Both options remain off by default. The installed locale and input method
contract is tracked in [Aether #554](https://github.com/gonz0w/Aether/issues/554).
No guest or pinned Desktop package changed.

## What users can do

In the [Form manual](../../doc/FvwmForm.adoc), follow the Input guidance.
Left and Right follow the strong caret. Control-b and Control-f follow
stored text order. Home and End still target logical endpoints. A click
uses the last painted scroll offset. Native deletion works on whole
clusters and assistive offsets remain Unicode scalars. No range selection
or new preedit renderer was added.

A temporary layout covers the full line. The control stores the pixel
offset, font generation, width and cursor affinity between operations.
Pointer placement and movement validate Pango byte indices and trailing
characters against libgrapheme. A native move from inside a cluster first
takes the existing logical boundary step. Unsupported controls use the
previous renderer. Visual movement requires a shaped paint. Disabling
Form shaping restores logical editing throughout.

## Linux evidence

Ubuntu 24.04.5 AMD64 emulated on macOS ARM64, PangoXft 1.52.1,
libgrapheme 3.0.0, UTF-8 locale. [Source and image hashes](FORM-EDITING-2026-12-27.json)
distinguish the binaries. The first enabled build passed 12 Meson checks,
including five Form Xvfb checks. The standard text workload admitted 16
samples, rejected CRLF and malformed input and verified 80 cluster edits.
Two AT-SPI fixtures covered interior scalar carets, read-only refusal,
pointer placement, paste and flag recomposition. Disabled builds passed
the original Compose and scalar workload checks. An affected GCC
ASan/UBSan build instrumented Form, ReadXServer, the adapter and shared
layout. Its bidi and cluster tests passed with leak detection disabled.
Existing X hints and timeout formatting warnings remain.

After moving single-line setup into the layout owner and requiring a
successful shaped paint for arrow movement, both builds compiled.
The final enabled binary passed the three bidi profiles, the fixed-font
logical fallback workload, AT-SPI caret checks and five Xorg dummy
monitor steps. The field grew from 164 × 34 to 328 × 68 and returned.
Each move preserved the logical insertion point. The nine PNGs matched
the previously inspected images exactly. The product reviewer found
legible carets, contained scrolling and no unexpected overlap. The private
AT-SPI cache warning did not prevent direct queries. The manual rendered.

The initial mixed-direction expectation put the strong caret at scalar
4 after moving right from 5 in `abc אבג xyz`. That is the opposite
visual edge of the Hebrew run. The corrected test checks increasing x
and insertion at scalar 7, before the following space. Left from 5 inserts
at 6. Control-b inserts at 4. In Slate the respective x coordinates
were 56 before movement, 67 after Right and 47 after Left. All three
profiles also checked Hebrew endpoints, clicks in mixed and scrolled
text and restoring a damaged caret pixel.

The original standalone Compose fixture had no manager colorset.
Its zero alpha selected the fallback renderer on both baseline and
candidate. With explicit opaque colors the hide command overtook
pending X keys. The corrected fixture waits for a child Expose response
after the keys before sending the pipe command. All 13 observations
passed, including inserting a decomposed accent between Hebrew letters
and deleting the entire cluster with one Backspace.

## External Hangul and provider ownership

Stock Ubuntu Fcitx 5.1.7 passed seven observations before the Form hide
deadline expired. Cleanup killed Form. The [private provider comparison](VERIFICATION-2026-12-01-NATIVE-CONTROL-ACCEPTANCE.md#provider-provenance-and-limits)
used the same source archive and upstream XCB patch as the earlier
control checks. Both patched file hashes matched. The comparison
reached ten observations but returned 갘 instead of z after attempted
provider shutdown. In both runs the readiness query triggered D-Bus
activation. In the second run the auto-started process acquired the
service name and the intended provider exited. Stopping that process
did not remove the active IME. The private comparison cannot establish
provider identity or behavior on loss. Neither run qualifies this gate.

Cam approved one corrected comparison. The private bus has no service
directories. The driver uses dbus-send to check the name and PID before
running fcitx5-remote. PID 8088 owned the name at readiness and just
before shutdown. Its sampled Linux process mappings included the patched
XCB module, private XIM and system Hangul plugins. The XIM selection
window stayed the same at both checks. Both owners disappeared after
shutdown. All ten committed-value checks passed on the final enabled
binary, including hide and remap, focus changes and a lone z after loss
of pending Hangul. Form and the provider exited with status zero.
See the [receipt](FORM-EDITING-2026-12-27.json) under owned-ime.
This covers root-style committed values with the patched test provider.
It leaves stock-provider behavior, preedit painting and installed input
unqualified.

## Reproduction

Use the [Form lab](ICON-FORM-2026-12-27.md) with Pango development
packages, the pinned libgrapheme and the XTest, Xvfb, Xorg dummy and
private AT-SPI fixtures. Use fresh output directories. From the repo root
with the combined options enabled and Form built, run the following.

```sh
set -e
form=out/modules/FvwmForm/FvwmForm
python3 tests/live_x/form_bidi_live.py --module "$form" --artifacts-dir slate \
    --foreground '#e5edf3' --background '#202a34'
python3 tests/live_x/form_bidi_live.py --module "$form" --artifacts-dir dune \
    --foreground '#29241f' --background '#f7f1df'
python3 tests/live_x/form_bidi_live.py --module "$form" --artifacts-dir large \
    --foreground white --background '#222222' --font 'xft:DejaVu Sans:pixelsize=28'
python3 tests/live_x/form_text_workload_live.py --module "$form" \
    --artifacts-dir workload --graphemes --shaping
python3 tests/live_x/form_compose_live.py --module "$form" --artifacts-dir local --shaping
python3 tests/live_x/form_atspi_live.py --module "$form" --graphemes --artifacts-dir atspi
python3 tests/live_x/form_atspi_live.py --module "$form" \
    --grapheme-regressions-only --artifacts-dir paste
python3 tests/live_x/viewport_scale_live.py --build out --shaped-input \
    --profiles slate-dark --artifacts-dir scale
```

For the external comparison, stage the private provider linked above in
/tmp/provider with bin and addons as listed in the receipt. Include
dbus-send and dbus-daemon in the lab.

```sh
PATH=/tmp/provider/bin:$PATH FCITX_ADDON_DIRS=/tmp/provider/addons \
    FCITX_DATA_DIRS=/usr/share/fcitx5 \
    timeout 90 python3 tests/live_x/form_ime_isolation_live.py \
    --module "$form" --artifacts-dir owned-ime --acceptance --shaping
```
