# Restart defaults tracing

The offline attempt for Desktop [#18](https://github.com/gonz0w/aether-desktop/issues/18)
and [#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246), recorded
steps 1 through 17 before the handoff failed. Step 17 was recorded at
tick 4350, leaving 492 ticks before the deadline at 4842. The guest
record did not show a return from defaults processing. The observations
do not identify a cause. Module registration and readiness are separate
events.

The separately reviewed source and frozen media used
[Desktop #682](https://github.com/gonz0w/aether-desktop/pull/682) at
`e81207bac015c8a7d8842a110d423188579b1d01` and
[Aether #619](https://github.com/gonz0w/Aether/pull/619) at
`61f078edb8d7977e5bb2992bbf69b9e64a023884`. Host checks passed 116
Desktop, 12 package, 66 program and seven kernel policy cases, applicable
router cases, wire controls and observer checks. The first Linux fallback
fixture repeated launch markers. FVWM now suppresses repeated or earlier IDs.
Both the [handoff](RESTART-DEFAULTS-2026-12-28/handoff.json)
and [fallback](RESTART-DEFAULTS-2026-12-28/fallback.json) controls passed.
Those controls do not establish the guest outcome.

The fresh pair SHA-256 was
`d1b264ffec62deacf3903ed6bfef85b861a934e18fbe6c201d0c0b2dfa955a31`.
The [result record](RESTART-DEFAULTS-2026-12-28/result.json) binds the
inputs, observations and available receipts. The offline pair used one
CPU, 512 MiB and no NIC, with 1,500-second installation and 180-second
cold limits. Installation passed in 751.6 seconds and produced an export
receipt. The existing 1,500-tick handoff limit remained in effect.

The session displayed [both prompts](RESTART-DEFAULTS-2026-12-28/windows1.png).
Each terminal accepted an assignment and returned a prompt, as captured
for [`x=oak`](RESTART-DEFAULTS-2026-12-28/set-oak.png) and
[`x=elm`](RESTART-DEFAULTS-2026-12-28/set-elm.png). F9 was sent once.
The [last frame](RESTART-DEFAULTS-2026-12-28/last-frame.png) was captured
during the failed handoff and does not establish restoration.

## Last observed command

| Tick | Replacement manager or supervisor observation |
| ---: | --- |
| 3342 | Supervisor started the handoff |
| 3846–4026 | Steps 1–3 validated the record, loaded windows and entered defaults |
| 4076–4082 | Steps 4–10 reached FvwmMFL, forked, closed child pipe ends in the parent, set nonblocking mode and registered the module |
| 4082–4182 | Steps 11–16 reached the font, styles, function, root menu and binding commands |
| 4350 | Step 17 preceded dispatch of the ConfigFvwmDefaults read |
| 4842 | Supervisor park expired in phase 5 with module milestone 7 and status -110 |

The supervisor observed kernel readiness for the renewed module. Both
terminals then received forced stops with detail 143. The observer's
“renewed module and restored frames” line names a wait, not a result.

The [defaults loop](../../fvwm/fvwm3.c#L1380-L1414) emits step 17
before constructing the execution context. The interval to step 18
includes [Read](../../fvwm/read.c#L426-L470), opening the immutable
6,141-byte input in memory, [executing its commands](../../fvwm/read.c#L125-L173),
cleanup and [finishing menu bindings](../../fvwm/menubindings.c#L369-L374).
The [input](../../fvwm/ConfigFvwmDefaults) includes 80 Silent Key lines.
The trace cannot distinguish time spent before dispatch, inside the
stream or after it. Best-effort yields can also affect timing.

The attempt did not establish restored frames, module exchange, retained
shell values, normal Quit, serial return or cold export. There was no
retry. Published client opening order remains a separate observation.
Stock and the network trial were outside this attempt.
