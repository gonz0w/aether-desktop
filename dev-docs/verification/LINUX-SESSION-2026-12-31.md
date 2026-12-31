# Linux session checkpoint for #52 and #5

**Linux checkpoint passed.** Codex tested the #500 transition through #733 at
`b863f3c416225477d0de23c100dfa789970ad34c`. The retained changes affect
the [desktop fixture](../../tests/live_x/desktop_live.py) and records only.
The [tracker](../PROJECT-TRACKER.md#linux-session-checkpoint--52-and-5)
keeps installed Aether and candidate qualification open.

## Passed

- The standard DESTDIR entry passed [check_session_entry.py](../../tests/check_session_entry.py).
  The visible Aether Desktop entry retained the FVWM3 and FVWM IDs,
  executable launcher and byte-identical icon. Entry SHA-256 was
  `9747607a56226fc680785df661b4796f1cd17a38bcf7cac9e9ecb0891cdab810`.
- Standalone capture produced two distinct private PNGs per depth at
  16, 24 and 30 bits. RGB, argument, display, indexed visual and failed
  write checks passed, including preservation of existing files.
- The staged session saved `Aether-Desktop-20261231-172504-6JnssC.png`.
  The copied image SHA-256 was
  `2cc0181efc866f3f1c2cf328e49a8d2179fc3bb243f179bd718a45a77b766a54`.
  Installed utilities, simulated power and lock peers, controller restart
  without power replay and logout passed. The same locker survived both
  retirements and was reaped. Core exit was zero with no observer X errors
  or cleanup errors.
- A separate temper_product inspection found readable panel labels and
  complete locker failure text and Dismiss controls in Slate dark, Dune
  light and the classic large Grove view. The latter used more pixelated
  type. Stills establish neither focus behavior nor real locker protection.

## Initial desktop baseline failures

1. The initial check saw 23 choices and expected 58. The all-settings
   query includes four separate pages. The [editor](../../bin/FvwmPrompt/internal/desktopsettings/ui.go)
   opens an eleven-field appearance draft. The corrected test checks its
   exact keys and derives the choice count from their metadata.
2. Grouped apply, defaults, cancel, stale draft, reload and restart passed.
   Explicit opacity rollback then timed out after five seconds.
3. The diagnostic run reproduced the timeout. After opening the launcher
   at 70%, dismissing it and sending Escape to the preview, the dialog
   closed but the final query still read 70% against a 94% baseline.
   Visual inspection confirmed the notice “Preview refused; inspect
   current appearance before retrying.” The timeout PNG SHA-256 was
   `a493e19112286656f4054e28f872373150ab3c9729ac14554864df7d0e216842`.
   No unexpected X errors were recorded.

## Focused follow-up on #734

One disposable build of `d4b91b250` traced appearance changes and
Send_Preview replies. Start succeeded at generation 1049. Root pixmap
publication, colorset update and preparation publication advanced it to
1050, 1051 and 1052 before the launcher opened. Revert returned
`preview_conflict`. The controller barrier confirms submission, while
the wallpaper and tint finish asynchronously. The fixture now observes a
new owned root and idle colorsets 20 and 10 after controller restarts.
The core still refuses conflicting writes.

Restored the uninstrumented sources, rebuilt affected targets and
verified the PNG loaders. The core matched the original SHA-256
`5a814070c8bba4130d56341cf59068856d0d3a1214ef0a70cc76688f73b973a5`.
All three subsequent baseline runs restored 94% after 70%, kept 85%
at runtime, recovered on owner loss and preserved preference bytes.

1. Typing without explicitly focusing the Effects input left 94 in the
   field. The saved preview dialog never opened.
2. Clicking the numeric field after Motion yielded 71. The full baseline
   passed in 31.69 seconds with no unexpected observer X errors. F5,
   schema 12, draft resume, writer refusal, restart and helper loss
   passed. The build-tree action saved
   `Aether-Desktop-20261231-173806-nWVcpH.png` with SHA-256
   `42ffae93ce269a4b377dcddc0cfb918f53c70442a78a23d9a6177790f70f070e`.
   Fixture SHA-256 was
   `3a5348092c10c964231141b56c66464b918e2cf338bf2c8c8c7d72dd4dd1c453`.
   Separate visual review confirmed 71 in the editor and confirmation.
   Two notices wrapped mid-word. The screenshot notice obscured three
   settings panels and open submenus covered some parent rows.
3. The fixture now waits for the screenshot notice before retiring it
   and moves the pointer away from submenu rows. This run stopped before
   those changes executed. F5 did not grab the pointer within five
   seconds. Visual comparison showed 971 instead of 71 before F5.
   The allowed range is 0–100. The point at which the extra digit arose
   remains unknown. Fixture SHA-256 was
   `616cb13b43c777021113e5c1043ba8404a8f8bf6dc3cf50de1233d6c579e111a`.

The investigation paused at its correction limit. The next focused
trace distinguishes a displayed prefix from the actual callback value.

## Form input and final results

Cam resumed #734 on `e833eb8f1`. A temporary diagnostic in the isolated
Form logged focus and the synthetic launcher opacity field at each edit,
then stopped at the chooser callback. Ctrl+U arrived while the choice
still owned focus. The pointer click reached the field afterwards and
placed the caret between 9 and 4. Typing 7 and 1 produced 974 and 9714.
F5 sent 9714 to the controller, which validates the range before opening
the chooser. The three visible digits did not show the full draft.

The [test](../../tests/live_x/desktop_live.py) now waits for Motion to
repaint and uses the [Form Tab order](../../modules/FvwmForm/list_widget.c)
from On or Off to the numeric field. It sends navigation, Ctrl+U, the two
digits and F5 to the same Form. No new sleep, relaxed assertion or
production change. Restored the original Form sources and rebuilt before
rerunning the full baseline twice. Final fixture SHA-256 was
`0ed9a874ce96afd9515581e2bd5ae1e3f6238960e5ae7ea91420f92ea0a5deb2`.

| Run | Meson result | Newly saved private screenshot |
| --- | --- | --- |
| 1 | Pass in 31.74 s | `Aether-Desktop-20261231-174756-P2X4w5.png` |
| 2 | Pass in 32.31 s | `Aether-Desktop-20261231-174835-MKaxIR.png` |

Both runs restored 94%, saved 71 under schema 12, resumed the draft,
refused a locked write, recovered on helper loss and passed restart
persistence with zero unexpected observer X errors. The second baseline
capture SHA-256 was
`faba997ad6395f7fc0e5d47bf043057d391a01316eb9b2a2e93290829869c7f2`.
Separate temper_product review saw 71 in both editors and 71% in the
confirmation. The new Slate dark, Dune light and classic large Grove
captures showed unobscured Effects fields and menu rows. Classic type
was pixelated but legible. See the [notice follow-up](#opacity-notices-for-75)
for the mid-word wrapping. No display manager selection, native Aether,
hardware, contrast compliance or release qualification is claimed.

## Reproduction and retention

Offline Ubuntu 24.04.5 ARM64, GCC 13.3, Go 1.27.2, Meson 1.9.1.
[ci_png.py](../../tools/maintenance/ci_png.py) verified the cached
1.6.59 input, passed 36 upstream tests and verified the build and
installed core and SVG worker loaders. Use its prefix for pkg-config
and the loader. From /tmp/work with the source in src, configure with

```sh
meson setup off src --prefix=/usr/local --wrap-mode=nodownload \
  -Dauto_features=disabled -Dlive-x-tests=true -Dsession-dbus=enabled \
  -Dfreetype=enabled -Dxrender=enabled -Dxfixes=enabled -Dxcursor=enabled \
  -Dbidi=enabled -Diconv=enabled -Dnls=enabled -Dpng=enabled -Dsvg=enabled
```

Build the Ninja outputs in Meson's install list with two jobs. Exclude
configure-time copies such as Module.pm from Ninja targets. Then run

```sh
stage="$PWD/off/install-stage"
DESTDIR="$stage" meson install -C off --no-rebuild
python3 src/tools/maintenance/ci_png.py verify --output png --build-directory "$PWD/off"
python3 src/tests/check_session_entry.py "$stage"
meson test -C off --no-rebuild -j1 --print-errorlogs desktop-capture-xvfb desktop-baseline-xvfb
timeout 180 python3 -B src/tests/live_x/desktop_session_live.py \
  --prefix "$stage/usr/local" --version 1.1.6 --artifacts-dir "$PWD/session"
```

Only the baseline was repeated. Codex retired the isolated lab after
checking its sole sleep process, empty mount list, 730,652 KiB tmpfs
usage and 20,480-byte writable layer. Removed the duplicate verified
tar. Shared host free space moved from 690,072,928 to 690,150,236 KiB.
The follow-up used the same limits and profile with just the desktop
baseline dependencies, capture and SVG worker. Removed the second lab
after verifying no mounts, only sleep running, 573,828 KiB tmpfs and
20,480 bytes in the writable layer. Shared host free space changed from
735,619,724 to 735,485,808 KiB. The final lab used the same offline profile and
limits. At retirement only sleep remained, with no mounts, 574,216 KiB
tmpfs and 20,480 writable bytes. Shared host free space moved from
736,091,700 to 736,119,520 KiB. The lead retained 2,244 KiB of receipts,
the latest two cycles and distinct diagnostics in /private/tmp/desktop52-ui
through separate review, for retirement after verification.

## Opacity notices for #75

On `b6f23d290`, the 72-character diagnostic rows broke “unobserved”
after “uno” and “retrying” after “r”. Both checks below reproduced the
breaks with the original controller. They passed after giving each
sentence its own row in the [opacity result](../../bin/FvwmPrompt/internal/desktopcontroller/preview.go).
The shared diagnostic formatter, timeout and save behavior are unchanged.

Use the offline profile above with the desktop baseline dependencies,
capture and SVG worker. Run from the source tree with the build in ../off.

```sh
(cd bin/FvwmPrompt && go test -mod=vendor -count=1 \
  -run '^(TestPreviewKeepSaveAndDraftOwnership|TestScalarSavedOpacityFailureRetainsTypedOverlay)$' \
  ./internal/desktopcontroller)
meson test -C ../off --no-rebuild -j1 --print-errorlogs desktop-baseline-xvfb
```

The 1440×900 Linux Xvfb baseline passed in 34.49 seconds with no
unexpected observer X errors. F2 saved 71% and the draft resumed.
The locked write kept 85% active without changing the saved bytes.
Restart restored 71%. This matches the [preview contract](../../doc/FvwmDesktop.adoc).
The test measured each mapped client relative to the root and sent
Escape to the Form. Both notices closed within the five-second check.

| Outcome | Origin | Size | Captured PNG SHA-256 |
| --- | --- | --- | --- |
| Saved | 552, 401 | 344 × 106 | `93b17a439ed29a0f5d11ed3bdc5e77bf6bd73424786298f668f04cc08383ceae` |
| Active but unsaved | 571, 411 | 306 × 85 | `21780b4b56687324f2a74b70cc7fba5a7afa7a6efdfe19e25d07f8a5191acd43` |

Visual inspection confirmed the 71% prompt, three complete saved lines,
two unsaved lines including the reload instruction, and visible Dismiss
buttons. No clipping or mid-word breaks remained in either notice.
The saved notice overlays part of the resumed editor until dismissal.
This check covers the default notification size. See the enlarged
Form check below for the same task at 20 pt.

The lead retired the offline lab with no mounts and only sleep running.
Its tmpfs used 672,072 KiB and the writable layer used 20,480 bytes.
Shared host free space moved from 731,523,720 to 731,499,792 KiB.
The lead retired 136 KiB of review scratch after #735 merged.

## Enlarged opacity notices

On `09e819287`, the [#75 text check](../THEME-STANDARDS.md) doubled
Form type from 10 to 20 pt. Display scale and panel type stayed fixed.
The saved notice grew from 344 × 106 to 656 × 174 pixels and the
unsaved notice from 306 × 85 to 589 × 136. Both fit the 1440 × 900
Xvfb screen. Their client origins were (396, 367) and (429, 386).

Separate visual inspection found all three confirmation buttons,
the rendering caveat, the reload instruction and both Dismiss buttons
fully visible. No word broke across rows. The success notice overlays
the resumed editor until dismissed. Escape closed both notices.
The fixture saved 71%, kept 85% active during a refused write without
changing the file and restored 71% after restart. No unexpected X
errors were observed. Physical displays, assistive usability and
installed Aether remain separate.

Use the offline profile above. In a private copy of `default-config`
under `large/`, replace only the FvwmFormDefault Font, InputFont and
ButtonFont values in `desktop.fvwm` with `"xft:Sans:size=20:antialias=True"`.
Run from the parent of src, off and large.

```sh
export FVWM_IMAGE_SVG_WORKER="$PWD/off/bin/fvwm-image-svg-worker"
export FVWM_IMAGE_EFFECT_WORKER="$FVWM_IMAGE_SVG_WORKER"
timeout 120 python3 -B src/tests/live_x/desktop_live.py --build "$PWD/off" \
  --settings-only --installed-data "$PWD/large" --artifacts-dir "$PWD/review"
```

For the next build-tree run, replace `--settings-only --installed-data
"$PWD/large"` with `--enlarged-settings`. The fixture creates the private
copy and records the modified desktop.fvwm digest in `evidence.json`
under `settings_20pt_sha256`. Compare it with the first row below and
inspect all three captures. The original run used the manual copy.

| Input or capture | SHA-256 |
| --- | --- |
| Private desktop.fvwm | `d7f52d4c7669662239eb3e6bdbb57570f4ce3c9fd117a54bd188de0fcf0aca74` |
| Confirmation | `4f83442a8b5016be22753777fbc88a8b3ed9e3ab2a7d26f2bb0cc0e456f44a10` |
| Saved | `b3c72dfde1f8abb8db2d7f5017e9c84c70d4145ea8b4b115d38ef0d7476e5a11` |
| Active but unsaved | `a28bc767eb7f605578709dc5744641743ccf03d9a622192ac5749499f9ca2326` |

At retirement the isolated lab had no mounts and only sleep running.
Tmpfs used 571,672 KiB and the writable layer used 20,480 bytes.
Shared host free space moved from 731,792,724 to 731,781,712 KiB.
The lead kept 196 KiB in /private/tmp/desktop75-large through review.

## Integrated capture and Settings

On `0c64a8616`, the [four Linux results](SESSION-CAPTURE-2026-12-31.json)
cover #5, #52 and #75. Both desktop screenshot actions produced a
new private RGB8 file with valid chunk checksums, a complete compressed
stream, valid row filters and dimensions matching the 1440 × 900 root.
The earlier observer accepted a header and end marker without pixels.
The host regression now rejects that file. A second control checks
completion during a poll. All 18 session observation tests, 30 observer
tests and eight native gate tests passed on the host.

| Linux check | Result |
| --- | --- |
| desktop-capture-xvfb | Passed in 0.37 s. Two private files at each of 16, 24 and 30 bits. RGB pixels and refusal cases passed. |
| desktop-baseline-xvfb | Passed in 32.44 s. The core answered during capture. |
| Staged session | Screenshot, simulated locker and power peers and logout passed. Core exit was zero with no cleanup errors. |
| Enlarged Settings | The private Form profile matched the earlier SHA-256. Both notices fit, Escape dismissed each and restart restored 71% after the refused write kept 85% active. |

The desktop, staged session and enlarged run reported no unexpected
observer X errors. Separate visual review found complete panels and
wallpaper in both desktop captures. The 20 pt prompt showed 71% and
all three actions. Both notices showed complete words and Dismiss.
The saved notice retained its rendering caveat and covered part of
the resumed form. The refusal included the reload instruction.

### Repeat this checkpoint

Use the [offline recipe](#reproduction-and-retention) above on the ARM64
image in the receipt. The image entrypoint is sleep. Pass only `1800`
as its argument. An initial duplicate sleep argument exited before setup.
Run offline with two CPUs, 3 GiB RAM and 4 GiB of private tmpfs at
/tmp/work. Use the image's Go 1.27.2 SDK and extract the
[pinned Meson 1.9.1 wheel](R1-OFFLINE-2026-12-27.json) on PYTHONPATH
ahead of the image's 1.7.0. Use GCC 13.3 and Ninja 1.11.1.
Run the build and tests as UID 1000. All 36 upstream libpng tests,
the four loader checks and the staged entry check passed.

After the three standard checks, run the [20 pt command](#enlarged-opacity-notices)
with `--enlarged-settings` instead of the two manual profile arguments.
The receipt retains the five reviewed PNG hashes. The lab had no mounts
and only sleep running at retirement. Scratch used 722,232 KiB and
the writable layer used 69,632 bytes. Shared host free space changed
from 728,000,000 to 729,272,952 KiB. Keep physical and human assistive
review, native Aether and frozen release qualification open.
