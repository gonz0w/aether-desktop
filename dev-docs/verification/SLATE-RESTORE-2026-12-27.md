# Installed Slate focus and personal configuration

Desktop #541 passed on the offline Aether development guest. See the
[bound records and stock trace](SLATE-RESTORE-2026-12-27/result.json).
The installed payload remains Desktop ca1a0a22b and Origins 7d57ee8.
[Aether #582](https://github.com/gonz0w/Aether/pull/582) at a6b1c47
adds pointer request classes to the existing 64-row observer. All 74
selected program checks passed, including fragmented requests. The
supervisor used 46,288 of 65,536 code bytes, 2,360 of 4,096 runtime
bytes and a measured 19,536 of 65,528 stack bytes.

## What changed after the two failed clicks

[Earlier trials](SLATE-PERSONAL-2026-12-27.md) saw press and release at
the manager without a focus request. FVWM runs the title action and
can discard button events in `WaitForButtonsUp` before
`HandleButtonPress` releases the passive grab. A repainted prompt
alone cannot establish completion. The earlier trace cannot identify
which handler consumed those clicks.

For each title action, start at the current serial offset, click once,
then require a manager press (mask 0x02) followed in a later X11 row
by UngrabPointer (0x80). Reject a second press while waiting. Require
the expected frame too. The trace observes requests. Verify the outcome
with terminal focus events, stacking and colors. Keep the original
client click, deadlines and shared one-million-credit budget.

| Action | Observed peer ticks |
| --- | --- |
| Maximize at (242,58) | Press 1996, ungrab 2303 |
| Restore at (274,18) | Press 2319, ungrab 3011 |
| Click upper client at (106,38) | Press 3255, SetInputFocus 3257, slot 5 gained and slot 7 lost focus 3259 |
| Deliver click | ReplayPointer 3365, ungrab 3366, slot 5 press 3367 |

[Stock](SLATE-RESTORE-2026-12-27/windows1.png) shows automatic
placement. The [maximized frame](SLATE-RESTORE-2026-12-27/maximized.png)
covers the display. This capture shows no prompt and establishes frame
geometry only. The [restored pair](SLATE-RESTORE-2026-12-27/restored.png)
shows both prompts and the lower terminal active. After the click the
[upper terminal](SLATE-RESTORE-2026-12-27/focused.png) covers the
overlap and takes the cyan border and active title. Minimize and close
retain the separate Linux evidence in the earlier report.

## Same-boot restart

The first Quit returned to serial Zsh. The user wrote
`Colorset 2 fg #e5edf0, bg #883366` to `/home/fvwm/config`.
[Restart](SLATE-RESTORE-2026-12-27/windows2.png) shows the new active
title. Placement reversed the slot order. The lower terminal received
[blue](SLATE-RESTORE-2026-12-27/blue.png) on slot 5 and the raised
upper terminal received [red](SLATE-RESTORE-2026-12-27/red.png) on
slot 7. Both showed the response and a fresh prompt. Both Quit actions
returned to the original live shell. All 20 admissions and exits,
stale input drain, reclamation and final export passed.

The independently reviewed pair used fresh media and 512 MiB.
Installation took 844.7 of 1,500 seconds and cold verification took
135.2 of 180 seconds. The launch record matched byte for byte.
The prior headless comparison remains applicable. No fresh headless
boot, physical check, panel or release qualification is claimed.
