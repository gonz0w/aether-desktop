# Personal Slate settings on Aether

Desktop [#541](https://github.com/gonz0w/aether-desktop/issues/541)
under [#52](https://github.com/gonz0w/aether-desktop/issues/52) covers
stock decorations, focus, controls and personal overrides. The
[earlier pair](SLATE-AETHER-2026-12-27.md) exercised the stock manager
without a personal configuration reader.

## Selection and access

Use the [personal manager build](../../tools/maintenance/AETHER-PACKAGING.md#personal-configuration-on-aether)
from [Desktop #642](https://github.com/gonz0w/aether-desktop/pull/642).
Rebuilding from merged main reproduced the candidate directory byte for
byte. [Origins #80](https://github.com/gonz0w/Aether-origins/pull/80)
still owns the inventory. [Aether #582](https://github.com/gonz0w/Aether/pull/582)
selects the personal receipt. The stage check verified six packages,
131 files and the same nine arguments. The seed and installed engine
agreed on all 159 snapshot entries, including package state.

Serial Zsh can provision the directory and write the file. The manager
gets only a read-only snapshot of trusted commands from
`/home/fvwm/config` after Slate. The file must contain at most 4095
bytes without NULs. The manager receives no home directory handle.
The module and socket directory do not supply configuration.

## Checks before boot

* Desktop passed 102 host tests, repository checks and manual rendering.
  On Linux arm64 Xvfb the real manager ran against a fixture snapshot.
  Maximizing enlarged a 268×196 frame to 320×240. The harness restored
  it, iconified it, restored it by command and closed it. The surviving
  terminal remained available. The title background changed from
  `#26343d` to `#883366` with the later rule.
* Aether passed 13 package tests, the loader and traffic replay,
  73 program and service checks, and 53 selected runtime checks after
  the transport repair. The initial supervisor exceeded its resident
  limit. Keeping the snapshot on the session stack brought the runtime
  to 2360 of 4096 bytes and the measured stack to 19536 of 65528 bytes.
  Moving lookup into the filesystem service and outlining repeated
  instructions brought the serial owner from 138544 to 135008 bytes
  within the 135168-byte limit.
* Compare Aether `da64b07` and `a7b6433` using the headless portion of
  `sys-init/scripts/check-desktop-exec.py`. Save the records immediately
  after the C startup check, before the visible tests overwrite them.
  All 12 headless tests passed on each revision. Manager and module
  arguments and the module startup record matched byte for byte.
  This checks the launch contract. No new headless guest ran.

## First installation and transport correction

The first offline pair
`89258624117751d7164420e1022f7eda0d114063bcaee3fc4d5d6afc8649101f`
at Aether `d29ecae` installed the package and exported successfully.
The cold boot reached serial Zsh. Starting the desktop stopped with
owner error −5 before any graphical worker was admitted. The serial
transport rejected selector 7 with −22 and the relay returned zero.
The client and service fixtures had bypassed this intermediate filter.

The regression `visible_namespace_relays_only_one_config_page_shape`
failed on that revision and passed after the correction. Selector 7
requires offset zero, the existing visible phase and zero reserved
fields. The original six image selectors keep their size and alignment
checks. The next proposal used fresh media and a separate review.

## Restore observation

The second pair
`031bab37cfa5c0e73d2f1c8dfffd7476818816b436609d3a931dc588376b7006`
at Aether `a7b6433` installed successfully. The stock desktop launched
and the lower frame maximized and returned to its original geometry.
The observer then clicked the upper terminal before its exposed prompt
had repainted. Focus stayed on the lower terminal until the supervisor
exhausted its work budget and stopped with error −110. This run did
not reach the override. It remains unclear how an early click during
repaint should behave.

The corrected observer requires the exposed upper prompt glyphs,
the full lower prompt and its cursor, both original title identities,
frame edges and stacking before the click. Against the retained scanouts
it accepted the initial state, rejected the early restore capture and
accepted the last repainted state. The guest binaries, resource limits
and remaining checks are unchanged.

## Confirmed blocker after full repaint

[Evidence and hashes](SLATE-PERSONAL-2026-12-27/result.json) cover the
three separate 512 MiB offline QEMU pairs. All three seeds exported.
None of the cold sessions completed. Both stopped post-restore runs
used the same Aether tree and native payloads. Terminal identities
swapped between those runs. The lower frame stayed active in both.

| Stock Slate | Maximized |
| --- | --- |
| ![Two prompts and active lower terminal](SLATE-PERSONAL-2026-12-27/windows1.png) | ![Lower frame fills the display](SLATE-PERSONAL-2026-12-27/maximized.png) |

| Restored with both prompts | After clicking the upper client |
| --- | --- |
| ![Both prompts painted](SLATE-PERSONAL-2026-12-27/restored.png) | ![Pointer over upper terminal while lower title retains highlight](SLATE-PERSONAL-2026-12-27/after-click.png) |

The third pair reached both prompts at 69.5 seconds. Clicking the lower
maximize button at (242, 58) expanded the frame. Clicking (274, 18)
restored it. At 89.7 seconds the observer confirmed the original title
order, both prompts and both sets of frame edges. It clicked (106, 38)
in the exposed upper client. The pointer arrived, but the lower frame
kept its active title and border. Error −110 followed at zero remaining
work units. Waiting for repaint did not resolve the failure. The
[early capture](SLATE-PERSONAL-2026-12-27/early.png) from the second
pair explains the fixture change and cannot explain both failures.

Keep Desktop #541 and Aether #582 open. The installed override,
second launch and clean return remain unverified for this selection.
The earlier two-terminal test changed focus without a maximize cycle.
It does not establish that the new snapshot code caused this failure.

## Independent X focus and stacking comparison

Linux arm64 Xvfb with the same 320×240 logical screen and placement
passed both cases. First click (106, 38) with the lower frame active.
In the second case, maximize and restore the lower frame before the
same click. In each case the X input focus and last entry of
`_NET_CLIENT_LIST_STACKING` both changed from the lower window
(8388608) to the upper one (6291456). The evidence records each pair
in that order. Both controls and distinct Zsh sessions passed.

Stop this guest campaign. The Desktop and Aether integration lead
needs to trace delivery of the button press and release, FVWM's
selected client and resulting X focus and stacking on Aether.
The scanout alone cannot distinguish a missed event from a window
management or display problem. Require a diagnosed correction and
review before another guest. Keep the original limits and failed media.
