# Staged background repair and matched Buttons measurements

December 13, 2026 · Linux ARM64 · #209, #210, #29 and #226

**The staged desktop tried to launch the image worker from the absent
installation prefix.** Selecting the worker from the same stage restored
the root pixmap. The two new Buttons comparisons stayed within their
1× redraw limits. The release build exceeded its paired peak limit by
8 KiB. Form also exceeded its paired 1.25× redraw limit. Keep release
acceptance open.

[Measurement record](VERIFICATION-2026-12-13-BACKGROUND-BUTTONS.json)
includes worker and executable identities, pixel checks, all 1× Buttons
times, memory observations, matched limits and raw result hashes.

## Why the log said SVG

The shipped [Backer configuration](../../default-config/desktop.fvwm)
requests a core-owned pixmap for Colorset 20. The
[background client](../../libs/image_background_client.c) invokes
`fvwm-image-svg-worker --background` for this operation. The
[renderer](../../libs/image_background.c) accepts a solid or PNG plan.
The [failure logger](../../libs/picture_async.c) labels failures
outside its effect branch as SVG. The label alone does not establish
an SVG decoding error.

On the PR444 portal stage the compiled worker path was
`/usr/local/libexec/fvwm3/1.1.6/fvwm-image-svg-worker`. It did not
exist in the lab. The executable under the staged prefix matched the
inventory. The PR447 driver set ModulePath but left the worker lookup
at its default. A pair of fresh desktop sessions used that driver
with the same two root observations added. Only the second supplied
`FVWM_IMAGE_SVG_WORKER` pointing at the staged file.

| Run | Root after settling | Root after activity | Preparation failure |
| --- | --- | --- | --- |
| Compiled path | Absent | Absent | Yes |
| Staged path | Published | Same pixels | No |
| Fixed desktop | Published | Same pixels | No |
| Fixed broker, Notify and portal | Published | Same pixels | No |

Both corrected runs inherited an intentionally missing worker path.
The [driver](../../tests/live_x/desktop_session_live.py) now requires
the stage's executable and selects its absolute path. In chroot mode
it clears the host override and exercises the compiled path inside
the installation. Unit tests cover both selection branches. This
batch did not repeat the installed chroot run.

For cost profiles the driver waits for a typed `_XROOTPMAP_ID` and
uses the existing [X witness](../../tests/live_x/settings_preview_live.py)
to read the published drawable before idle and after the workload.
It checks the 1440×900×24 geometry, absence of legacy ownership
properties and stable pixel digest. All six successful reads shared
SHA-256 `4b44deff3ad799622652122e7a5226195ccba6a5eca8258fd8e68673b039911b`.
No fixed XID or theme hash is required by the driver.

All four sessions completed the same editor, discovery, menu, key and
logout checks. The staged-path diagnostic had one partial idle interval.
The corrected pair kept all seven and ten residents respectively across
213 and 207 idle samples. The early compiled-path misses for MFL and
ConfigFvwmDefaults and the MonitorUI fallback remain visible. This is
focused recovery evidence. Keep the [PR447 cost series](VERIFICATION-2026-12-13-WHOLE-SESSION.md)
scoped to its original failed background. The worker and pixmap reads
change that measurement context. Do not pool those costs with these
functional runs.

## Buttons and Form

The [unchanged repaint driver](../../tests/live_x/drawing_repaint_live.py)
ran three controls and three candidates each for the desktop reference
options and the same feature set with Meson release optimization.
Each row compares the largest of three observations to the corresponding
control maximum plus the larger of the control range or counter quantum.

| Profile and measure | Control observations | Limit | Candidate observations |
| --- | --- | ---: | --- |
| Desktop Buttons 1× maximum, ns | 340875, 196500, 216500 | 485250 | 260375, 198792, 205375 |
| Desktop Buttons VmHWM, KiB | 6396, 6388, 6388 | 6404 | 6380, 6400, 6392 |
| Release Buttons 1× maximum, ns | 360458, 218417, 148125 | 572791 | 213709, 206958, 262750 |
| Release Buttons VmHWM, KiB | 6380, 6376, 6380 | 6384 | **6392**, 6372, 6380 |
| Release Form 1.25× median, ns | 196792, 193167, 139708 | 253876 | 209333, 253375, **280042** |

The desktop [control](R1-2026-12-13-REPAINT-DESKTOP-CONTROL.json)
and [candidate](R1-2026-12-13-REPAINT-DESKTOP-CANDIDATE.json)
met all 21 proposed limits. The release
[control](R1-2026-12-13-REPAINT-RELEASE-CONTROL.json) and
[candidate](R1-2026-12-13-REPAINT-RELEASE-CANDIDATE.json)
met 19 of 21. The two exceptions occurred in different launches.
For Form, run 6 crossed the median limit after the in-place change
from 2× to 1.25×. This client-side interval includes XSync, image
reads and comparison. Preserve the result for matched timing
attribution under #210.

The 12 mixed-output runs restored both original raster crops on all
792 redraws. All 36 half-second quiet windows retained the cleared
crops. No unexpected X errors occurred. Buttons recorded zero idle
and redraw tick deltas at 100 Hz. Work below tick resolution remains
possible. All nine VmHWM samples in the high release run already
read 6392 KiB starting before the first idle interval.

### Separate mapping observations

Twelve additional first-output launches recorded Buttons status and
smaps at mapping, after settling and after the first redraw series.
All three snapshots agreed in each launch. The executable mapping
had zero anonymous KiB throughout.

| Profile | GNU size text (bytes) | Executable mapping (KiB) | Resident executable (KiB) | Heap RSS (KiB) |
| --- | ---: | ---: | ---: | ---: |
| Desktop control | 456755 | 448 | 448 | 604–612 |
| Desktop candidate | 460835 | 452 | 448 | 600–616 |
| Release control | 491619 | 484 | 448 | 600–608 |
| Release candidate | 491603 | 484 | 448 | 600–612 |

In the release mapping series, the highest candidate used 612 KiB
of heap versus 608 KiB for the highest control. All other resident
groups agreed between those two launches. The uninstrumented series
has no smaps sample. Its peak cannot be assigned to heap from this
separate observation. The [earlier three-page executable difference](VERIFICATION-2026-12-13-BUTTONS-ATTRIBUTION.md)
did not recur in either resident executable comparison.

## Repeat and disposition

1. Use the [PR444 offline setup](VERIFICATION-2026-12-13-REDUCED-COSTS.md)
   and retained standard and portal stages. For the background pair,
   run the PR447 parent recipe twice, observing the root after settling
   and before logout. Supply the worker only on the second launch.
   Run the corrected driver with the same arguments for `parent` and
   `both`. Use fresh output directories and private Xvfb instances.
2. Reuse the desktop build's shared objects and commands in a private
   copy. For the second build change only `buildtype` to `release`
   (GCC 13.3.0, -O3, PIE, no sanitizer, LTO or PGO). Build just
   FvwmButtons and FvwmForm with dependencies. The measurements use
   build-tree executables before installation or stripping. Full
   release candidate qualification remains separate.
3. For each build, save the candidate, reverse only the two caller
   changes from `0e6fd93cc` in `modules/FvwmButtons/draw.c` and
   `modules/FvwmForm/FvwmForm.c`, then rebuild the control. Restore
   the sources and require byte-identical candidate rebuilds. Both
   desktop executables also matched the retained standard build.
4. Follow the [PR437 mixed-output recipe](VERIFICATION-2026-12-13-DRAWING-REPAINT.md)
   with each new pair under its own variants directory. Reuse its
   verified core fixture, MFL and Xorg dummy configuration. For the
   mapping runs use the same order with the PR440 memory reader at
   the three boundaries above and stop after DUMMY0. Exclude those
   launches from every timing comparison.

The 376-file export verified against its manifest. Raw logs, receipt
generator and diagnostics remain in `builddir/r1-background-buttons-20261213`.
The lab is stopped. No installed code or build settings changed.

The new profiles differ from PR437's development feature set and
layout. The 605458 ns 1× delay did not recur. Preserve that original
exception and its 7348 KiB peak alongside the two new release-build
exceptions. Keep the [frozen limits](R1-BUDGETS-2026-12-13.json)
unchanged. Require attribution and correction or a reviewed cost
decision before release. Keep the remaining #209 kernel and budget
work, #222 hardware flag, AMD64 deferral and parked #43/#80.
