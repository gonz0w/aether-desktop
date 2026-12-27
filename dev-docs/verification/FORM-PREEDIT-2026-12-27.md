# Form preedit and provider behavior

[Desktop #54](https://github.com/gonz0w/aether-desktop/issues/54) keeps
the [documented root style](../../doc/FvwmForm.adoc). The external
provider draws pending text. Form displays committed text. This Linux
checkpoint exercises the existing application without a product change.

## What a user sees

With Hangul active in the first field, type r then k on the test US
layout. The panel below Form changes from 한 to 가 while the field
stays empty. Backspace revises 가 to ㄱ. In a separate sequence,
Return commits 가 to the first field and the panel disappears.
The observed Return also advances the caret. Input methods can consume
or forward keys, so this sequence applies to the tested configuration.

| State | Ordinary | Enlarged with missing Form family |
| --- | --- | --- |
| Pending | [가](form-preedit-2026-12-27/normal/pending.png) | [가](form-preedit-2026-12-27/large/pending.png) |
| Backspace | [ㄱ](form-preedit-2026-12-27/normal/revised.png) | [ㄱ](form-preedit-2026-12-27/large/revised.png) |
| Return | [Committed](form-preedit-2026-12-27/normal/committed.png) | [Committed](form-preedit-2026-12-27/large/committed.png) |
| Long prefix | [Pending](form-preedit-2026-12-27/normal/scrolled.png) | [Committed](form-preedit-2026-12-27/large/scrolled-commit.png) |
| Provider exit | [Empty](form-preedit-2026-12-27/normal/stopped.png) | [Fallback z](form-preedit-2026-12-27/large/fallback.png) |

Independent product inspection covered all 26 frames and the manual.
The pending panel grew from 29 × 37 to 42 × 56 pixels. No stale panel
remained after restart, focus loss, withdrawal or provider shutdown.
Scrolling can cut the leftmost glyph at the viewport edge. The committed
suffix remained visible. The provider's pale selection has modest
contrast. Neither accessible contrast nor panel placement under a window
manager was qualified. The Form man page rendered with Asciidoctor.

## Results by provider

All runs used the same [#623 enabled binary](FORM-EDITING-2026-12-27.md)
on Ubuntu AMD64 emulated on macOS ARM64, Xvfb 800 × 600, C.UTF-8,
fcitx5-hangul 5.1.1-1 and a private bus with service activation disabled.
The lab used system libpng. No shim, proxy or recorder ran in Form.

**Stock Ubuntu 5.1.7-1build3 failed.** The [base driver at 5ca3b435](https://github.com/gonz0w/aether-desktop/blob/5ca3b435729bdce37038b5486cf96846b85fe59c/tests/live_x/form_ime_isolation_live.py)
verified PID 797 at readiness. [Seven observations](form-preedit-2026-12-27/stock-verified/evidence.json)
matched through focus loss. Form hid but failed the three-second remap
deadline. Cleanup required SIGKILL for Form. No retry or visual pass is
claimed for stock. This resembles the earlier [delayed XIM reply](VERIFICATION-2026-11-29-IME-PROTOCOL.md).
This run does not establish the internal cause. Keep stock remap open.
Do not introduce synthetic wakeups or relax Form's cancellation checks.

**Private Fcitx passed both visual profiles.** The [provider build](VERIFICATION-2026-12-01-NATIVE-CONTROL-ACCEPTANCE.md#provider-provenance-and-limits)
uses upstream 5.1.7 with the XCB reader wakeup fix. The executable and
XCB addon hashes matched the previous stage. [Normal](form-preedit-2026-12-27/normal/evidence.json)
and [large](form-preedit-2026-12-27/large/evidence.json) each passed ten
value checks with clean exits. The launched PIDs 900 and 1018 owned the
service at readiness and before stop. Both the service and XIM selection
cleared on shutdown. The enlarged profile requests an absent family at
28 pixels. Fontconfig selected Noto Sans, with Noto Sans CJK KR available.
This exercises fallback at startup. Live font removal remains untested.

The visual runs add 250 ms before each capture and explicitly select
panel fonts. Compare behavior per configuration. These runs do not
isolate patch causality, general timing, other providers or inline XIM.
The [earlier direct comparison](FORM-EDITING-2026-12-27.md) covers the
patched provider without capture pauses. [Aether #554](https://github.com/gonz0w/Aether/issues/554)
tracks installed capabilities. No installed input or package changed.

## Replay

Use Pillow with XCB support (Ubuntu python3-pil 10.2.0 here). The
[offline checker](../../tests/live_x/check_form_preedit.py) verifies hashes,
ownership, value results, field and panel changes and clearing in the
fixed Xvfb scene. Inspect glyphs separately. Five negative controls
substituted other frames with matching updated hashes in scratch copies.
The checker rejected stale shutdown, missing pending text, unchanged
revision, a missing scrolled commit and an empty committed field.

```sh
python3 tests/live_x/check_form_preedit.py dev-docs/verification/form-preedit-2026-12-27
```

For live reproduction use the #623 lab and fresh directories. With
stock PATH and the base driver, the following command failed at remap.

```sh
form=out/modules/FvwmForm/FvwmForm
timeout 90 python3 tests/live_x/form_ime_isolation_live.py --module "$form" \
    --acceptance --shaping --artifacts-dir stock-verified
```

Use the current driver and private stage for the two visual checks.

```sh
set -e
export PATH=/tmp/provider/bin:$PATH FCITX_ADDON_DIRS=/tmp/provider/addons
export FCITX_DATA_DIRS=/usr/share/fcitx5
for size in normal large; do
    timeout 90 python3 tests/live_x/form_ime_isolation_live.py \
        --module out/modules/FvwmForm/FvwmForm --acceptance --shaping \
        --preedit "$size" --artifacts-dir "$size"
done
python3 tests/live_x/check_form_preedit.py .
```

Setup history includes an offline apt attempt that requested extra
packages. Installing the downloaded archives directly passed dpkg audit.
The first staging omitted the diagnostic C sources needed for hashing.
The driver stopped before provider launch. Both sources were restored
before the recorded stock check.
