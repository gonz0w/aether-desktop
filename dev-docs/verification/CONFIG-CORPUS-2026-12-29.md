# R1 configuration corpus

[Desktop #3](https://github.com/gonz0w/aether-desktop/issues/3) keeps
the [FVWM 3.x configuration contract](../decisions/CONFIG-COMPATIBILITY-SCOPE-2026-10-07.md).
The source baseline is Desktop `8eb4a00f4`. The
[driver](../../tests/live_x/compatibility_live.py) pins the file names and
SHA-256 values of the three [fixtures](../../tests/fixtures/compat).
Changing a file, adding a file or replacing one with a link requires
review of the corpus. The fixture commands and configured actions stay
unchanged.

## Frozen observations

All six rows await candidate execution. The exact geometry below belongs
to the controlled single-screen fixture with its fixed font, borders and
title height. It does not require matching every historical theme pixel.

| Configuration and action | Expected observation in evidence.json |
| --- | --- |
| C1 · Load theme.fvwm, including quoted Read of nested config.fvwm and PipeRead of pipe config.fvwm | Both read_piperead_order and theme_reload_order record read begin, nested begin/end, pipe begin/end, read end and caller return in that order. |
| C2 · Run FvwmMFL from StartFunction and module-fd-probe from both included files | MFL delivers the echoes. Both descriptor_reports pairs contain zero for read-fds.txt and pipe-fds.txt. The [native probe](../../tests/module_fd_probe.c) checks protocol descriptors across its child exec. |
| C3 · Apply Colorset, recreated CompatDecor, continued vector ButtonStyle, BorderStyle and Style | initial_frame_size is 206 × 150. The same configuration can be read again with reload_preserved_geometry true. This checks the resulting frame and reload, without a separate pixel oracle for the vector drawing. |
| C4 · Invoke CompatResize through WindowId | Function begin and end echoes arrive in order. resized_client is 280 × 160 and theme_and_function_geometry is (120, 90, 286, 190). |
| C5 · Press root mouse button 1, then press F8 | Each server-generated action independently delivers compat-binding. See mouse_binding and key_binding. |
| C6 · Open CompatMenu and dismiss it with Escape | The pointer is grabbed and released and the final echo arrives. See themed_menu_popup_and_dismissal. |

## Checkpoint and limits

The existing [historical Linux result](DESKTOP-VERIFICATION-2026-10-04.md)
retains its original scope. Seven [host tests](../../tests/test_compatibility_corpus.py)
checked exact staging, edits, membership, symlink substitution, missing
input, binary drift and failed teardown. No X display was used.

After #712, a host regression changed the staged nested configuration
during a simulated exercise. The driver still returned success. It now
records `final_configuration_sha256` immediately after the exercise,
before temporary files are removed. Compare all three hashes with
`configuration_sha256`. Changed bytes, a missing file or a symlink
leave the receipt incomplete. This checks the files at two points and
cannot detect a temporary edit restored between them. The eleven host
tests include an unchanged control. The [installed applicability
record](SLATE-CHECKPOINT-2026-12-30.md) still applies to C1–C6.

At the shared Linux checkpoint use the existing Meson live-X build
and run `meson test -C builddir compatibility-corpus compatibility-xvfb
--print-errorlogs`. Preserve the receipt and logs from
`builddir/tests/live-x-artifacts/compatibility` with the source revision
and build options. The driver records the manager, MFL, probe and driver
hashes before and after the exercise. It writes incomplete on entry and
only records passed after all checks and successful teardown. A failed
run may contain partial observations. Keep the failed row open and
preserve its evidence before another attempt.

For #52, #5 and #79, record the actual installed x86_64 Aether candidate,
profile and equivalent observations for each row. Identify any missing
X input, module launch, shell or file capability with its owner. Passing
an external display to this Linux driver does not establish installed
qualification. A configuration break still requires a fix or explicit
owner decision and migration. No exception has been granted here.

## Observation checks · December 31

The host controls reproduced two ways incomplete observations could
pass. A simulated exercise returning without any observations left a
passed receipt. Two queued copies of the same mouse echo satisfied
both binding expectations without a keyboard response. These were
simulated failures. No duplicate was observed in a real session.

The driver now checks the recorded C1–C6 values before marking the run
passed. After each binding echo, it requests a distinct MFL echo and
requires that marker to be the next echo before continuing. Unrelated
non-echo records may intervene. This separates queued echoes in the
ordered stream. It does not identify which physical device sent input.

Run `python3 -B tests/test_compatibility_corpus.py` from the source
root. All 14 host tests passed, including the socket pair control,
missing fields, changed observations and incomplete receipt handling.
The observation check accepted the [ARM64 observations](LIVE-TEXT-2026-12-31/compatibility-arm64.json)
and rejected the [partial Rosetta observations](LIVE-TEXT-2026-12-31/compatibility-rosetta.json).
Those earlier runs predate the new markers. Exercise them with the
next shared Linux compatibility checkpoint. Candidate and installed
acceptance remain open.
