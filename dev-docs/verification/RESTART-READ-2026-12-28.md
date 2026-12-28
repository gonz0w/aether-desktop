# Embedded Read tracing

The offline attempt for Desktop [#18](https://github.com/gonz0w/aether-desktop/issues/18)
and [#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246), recorded
progress up to the command at line 171 before the handoff failed. That
marker preceded dispatch, with 56 ticks remaining before the deadline.
The record contains no marker for line 211. These best-effort markers
can affect timing and do not establish the cause of the failure.

Separate review cleared the source and frozen media for
[Desktop #683](https://github.com/gonz0w/aether-desktop/pull/683) at
`d81bf94f4e9a52495edba35bdb087acb63e7f318` and
[Aether #620](https://github.com/gonz0w/Aether/pull/620) at
`4f97ad5391457355d6675fe33fac361e7053d779`. Host checks passed 116
Desktop, 12 package, 66 program and seven kernel policy cases, applicable
router cases, wire controls and observer checks. Linux
[installed](RESTART-READ-2026-12-28/handoff.json) and
[missing-defaults](RESTART-READ-2026-12-28/fallback.json) controls passed
on their first run. They do not establish the guest outcome.

The fresh pair SHA-256 was
`4ba4ea05ccf46b0dd6162739952ba4cd2ae0c37a1fe1aa08f0ac36be2f0c81fd`.
The [result record](RESTART-READ-2026-12-28/result.json) binds the
inputs, observations and available receipts. The offline pair used one
CPU, 512 MiB and no NIC, with 1,500-second installation, 180-second cold
and 1,500-tick handoff limits. Installation passed in 715.7 seconds and
produced an export receipt. There was no retry.

The session displayed [both prompts](RESTART-READ-2026-12-28/windows1.png).
Each terminal accepted an assignment and returned a prompt, as captured
for [`x=oak`](RESTART-READ-2026-12-28/set-oak.png) and
[`x=elm`](RESTART-READ-2026-12-28/set-elm.png). F9 was sent once.
The [last frame](RESTART-READ-2026-12-28/last-frame.png) was captured
during the failed handoff and does not establish restoration.

| Step | Tick | Milestone |
| --- | ---: | --- |
| 1–2 | 3923, 3978 | Record validated, window state load returned |
| 3–4 | 4107, 4438 | Enter defaults, reach the Read command |
| 5–6 | 4442, 4442 | Enter stream, expose handling returned |
| 7–10 | 4442, 4476, 4552, 4634 | Lines 11, 23, 51 and 65 |
| 11–13 | 4669, 4717, 4765 | Lines 90, 111 and 130 |
| 14–15 | 4817, 4869 | Lines 151 and 171 |

## Timing of the menu bindings

The supervisor started the handoff at tick 3425. Its park expired in
phase 5 at tick 4925 with module milestone 7 and status -110. The last
four complete intervals in the [pinned defaults](../../fvwm/ConfigFvwmDefaults#L90-L211)
contain 12, 12, 13 and 13 `Silent Key` commands. They took 48, 48,
52 and 52 ticks respectively. That is 200 ticks across 50 commands.
The [stream markers](../../fvwm/read.c#L128-L212) precede dispatch.
These intervals include all work between markers.

Lines 171–210 contain another 29 such commands. At the observed average
they would take about 116 ticks, more than twice the 56 remaining,
before mouse bindings, cleanup or recapture. This estimate is consistent
with cumulative work exhausting the budget. It cannot identify an
individual slow command or distinguish parsing, binding and scheduling
costs. The next useful comparison is a host profile of the same command
sequence with binding order and results held constant.

Only slot 5's forced stop was observed in the recorded trace. The attempt
did not establish restored frames, module exchange, retained shell values,
normal Quit, serial return or cold export. Published client opening order
remains a separate observation. Stock and the network trial were outside
this attempt.
