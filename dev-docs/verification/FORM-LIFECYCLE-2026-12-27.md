# Form withdrawal, preedit contrast and live font loss

[Desktop #54](https://github.com/gonz0w/aether-desktop/issues/54) now
has a passing stock Linux profile for the [Form input workflow](../../doc/FvwmForm.adoc).
Use Ubuntu 26.04 Fcitx 5.1.19-1 with fcitx5-hangul 5.1.9-1 for this
test. Retain the older failures below. There is no runtime version
gate, provider replacement, timeout workaround or change to Desktop
defaults. [Aether #554](https://github.com/gonz0w/Aether/issues/554)
owns installed input capabilities.

## Stock provider results

All checks used the [#623 enabled Form](FORM-EDITING-2026-12-27.md),
SHA256 `57fbcd4931547ba01eba2a0386d01e300e66f9f8d0620f507fb55ede98122e38`,
on emulated Linux AMD64 with Xvfb, C.UTF-8 and the PID-verified private
bus. All five launches used the distribution's /usr/bin/fcitx5. The
first three used the [unchanged driver](https://github.com/gonz0w/aether-desktop/blob/37d7b3812cd3ee6e9050a714b066186608e26ec0/tests/live_x/form_ime_isolation_live.py).

| Profile and receipt | Outcome |
| --- | --- |
| [Ubuntu 24.04, 5.1.7-1build3, passive recorder](form-lifecycle-2026-12-27/passive/evidence.json) | Seven values matched. Hide timed out. Form required SIGKILL. |
| [Debian 13, 5.1.12-2, Hangul 5.1.6-1](form-lifecycle-2026-12-27/stock/evidence.json) | Seven values matched. Hide timed out. Form required SIGKILL. |
| [Ubuntu 26.04, unmodified settings for panel and font](form-lifecycle-2026-12-27/resolute/evidence.json) | Ten matched, including hide/remap and provider loss. Clean exit. |
| [Ubuntu 26.04, private font removed](form-lifecycle-2026-12-27/normal/evidence.json) | Ten matched. Clean exit. |
| [Ubuntu 26.04, fresh fallback](form-lifecycle-2026-12-27/large/evidence.json) | Ten matched. Clean exit. |

The [previous direct run](FORM-PREEDIT-2026-12-27.md) stalled on remap.
This time the passive trace shows the stall before hide. Records
1286–1289 show RESET_IC and its reply. Records 1290–1291 show the
GET_IC_VALUES request (56) delivered to the provider. The three-second
deadline expired. Record 1292 shows destruction of the client connection
window during cleanup. Record 1293 shows the provider sending reply 57,
4.019 seconds after delivery. The recorder drained through EndOfData.
This distinguishes delayed service from failure to deliver the query.

Upstream [5a875292](https://github.com/fcitx/fcitx5/commit/5a8752922f34539da621bf65e78e094789eab573)
moves the XCB reader wakeup after flush. Comparing release ancestry
showed 5.1.12 predates the change and 5.1.13 and 5.1.19 include it.
That motivated one additional distribution comparison after Debian.
This is consistent with the [earlier protocol diagnosis](VERIFICATION-2026-11-29-IME-PROTOCOL.md).
The distributions, libraries and Hangul modules also differ. These
results cannot isolate causality or qualify all later versions.

## Rendered controls

The [private Classic UI fixture](../../tests/live_x/form_ime_fixture.py)
selects white highlight text over black. Independent inspection of
26 frames found pending 가 and revised ㄱ visibly clearer than in the
[previous profile](FORM-PREEDIT-2026-12-27.md). The provider owns those
colors. The new fixture applies only inside the test session.

| State | Ordinary | Enlarged |
| --- | --- | --- |
| Pending | [가](form-lifecycle-2026-12-27/normal/pending.png) | [가](form-lifecycle-2026-12-27/large/pending.png) |
| Backspace | [ㄱ](form-lifecycle-2026-12-27/normal/revised.png) | [ㄱ](form-lifecycle-2026-12-27/large/revised.png) |
| Scrolled commit | [Suffix](form-lifecycle-2026-12-27/normal/scrolled-commit.png) | [Suffix](form-lifecycle-2026-12-27/large/scrolled-commit.png) |

In both sizes the pending and revised text interiors contain white
pixels. Excluding margins and caret, the most common background was
#000000 versus #a5a5a5 in the earlier captures. These sampled colors
give nominal white-to-background ratios of 21:1 and about 2.46:1.
Antialiased edges vary. This comparison does not establish accessibility
compliance or a change to the stock theme. Panels measured 25 × 33
and 38 × 52 pixels. The scrolled suffix stayed visible with partial
left-edge clipping. No stale panel remained after restart, focus loss,
withdrawal or provider stop. Xvfb ran without a window manager.

The ordinary run requested DejaVu Sans Mono at 16 pixels. With Hangul
pending, the driver verified the copied font in Form's Linux mappings
and unlinked that private copy. A new Fontconfig query selected DejaVu
Serif. The original Form completed commit, further edits, long-prefix
scrolling and teardown. The enlarged 28-pixel run started without the
mono copy and verified Serif in its own mappings. The first process
could retain mapped pages. No hot reload or font remapping is inferred.

## Reproduction

Use the [preedit lab](FORM-PREEDIT-2026-12-27.md) with distribution
Fcitx, Hangul and Classic UI, DejaVu core, Noto CJK and fontconfig.
Keep the private libgrapheme on LD_LIBRARY_PATH. Leave provider overrides
unset. For the first three checks use the base driver above with
`--acceptance --shaping` and a fresh artifacts directory per run. Only
the Ubuntu 24.04 diagnostic adds the [XRecord helper](VERIFICATION-2026-11-29-IME-PROTOCOL.md#reproduction-and-retention).
The standalone helper used an empty config.h, as it needs no project
macros. No preload or proxy ran inside Form.

Run the two visual checks from the repository root in Ubuntu 26.04 with
Pillow XCB support and readable /proc mappings.

```sh
set -e
form=out/modules/FvwmForm/FvwmForm
python3 tests/live_x/form_ime_isolation_live.py --module "$form" \
    --acceptance --shaping --preedit normal --font-lifecycle remove \
    --artifacts-dir normal
python3 tests/live_x/form_ime_isolation_live.py --module "$form" \
    --acceptance --shaping --preedit large --font-lifecycle fallback \
    --artifacts-dir large
python3 tests/live_x/check_form_preedit.py --lifecycle .
```

Replay the checked-in images and compact receipts offline.

```sh
python3 tests/live_x/check_form_preedit.py --lifecycle \
    dev-docs/verification/form-lifecycle-2026-12-27
```

Replay passed. Both earlier gray panels failed the contrast check.
Two wrong-font receipts failed their respective mapping checks.
The older replay still passed under its original criteria. The Linux
lab used offline package archives with matching apt indexes after the
Debian local archive path error. Ubuntu 26.04 tar extraction failed
under emulation, so Docker copied the files without host extended
attributes. Binary and driver hashes matched before execution.
