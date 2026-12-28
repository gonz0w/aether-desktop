# Restart pointer binding requests

The offline attempt for Desktop [#18](https://github.com/gonz0w/aether-desktop/issues/18)
and [#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246), passed the
previously observed defaults boundary but did not complete Restart.
Defaults returned at tick 4620, with 204 ticks remaining before the
existing deadline. No confirmation marker appeared before timeout.

The separately reviewed source and frozen media used
[Desktop #685](https://github.com/gonz0w/aether-desktop/pull/685) at
`64f3e1e13a4d46a315e835fe6513ad11815dc7c2` and
[Aether #622](https://github.com/gonz0w/Aether/pull/622) at
`6a2d7c982e85f71117c0e6ee1b9d9e15a5090976`. Host checks passed 116
Desktop, 12 package, 66 program and seven kernel policy cases, applicable
router cases, wire controls and observer checks. The Linux
[binding control](RESTART-POINTER-2026-12-28/host.json) reduced requests
from 158 to two, with 80 ordered bindings and 79 history observations
matching. The Linux [installed](RESTART-POINTER-2026-12-28/handoff.json)
and [missing-defaults](RESTART-POINTER-2026-12-28/fallback.json)
controls passed. These controls do not establish the guest outcome.

In a separate instrumented Xvfb build, each command from line 90
through 210 was bracketed by X request sequence readings. Both runs
of the block in the same process scanned 116,636 keycode entries.
The initial launch used two queries for each of 79 commands. On
replacement only the first retained both. Current and previous monitor
names were recorded after every key command. The ordered fallback list
comparison covered type, keycode or button, context, modifier,
replacement status and action at the end of defaults. Multi-monitor,
changed generation, variable and continued-line exclusions have host
policy checks. This comparison covers one active monitor.

In the guest, the markers for defaults lines 90 and 171 were five ticks
apart, compared with 200 ticks in the previous
[Read tracing attempt](RESTART-READ-2026-12-28.md). Lines 90 and 211 were
six ticks apart in this attempt. These markers precede dispatch and can
affect timing.

The fresh pair SHA-256 was
`a97aa82168f5733617bf30a2750966579fc01ebb62110c32c8023e96e48c4301`.
The [result record](RESTART-POINTER-2026-12-28/result.json) binds the
inputs, observations and available receipts. The offline pair used one
CPU, 512 MiB and no NIC, with 1,500-second installation, 180-second cold
and 1,500-tick handoff limits. Installation passed in 670.8 seconds and
produced an export receipt.

The session displayed [both prompts](RESTART-POINTER-2026-12-28/windows1.png).
Each terminal accepted an assignment and returned a prompt, as captured
for [`x=oak`](RESTART-POINTER-2026-12-28/set-oak.png) and
[`x=elm`](RESTART-POINTER-2026-12-28/set-elm.png). F9 was sent once.
The [last frame](RESTART-POINTER-2026-12-28/last-frame.png) was captured
during the failed handoff and does not establish restoration. Only slot
5's forced stop appeared in the recorded trace.

The supervisor started the handoff at tick 3324. Steps 11, 15, 16
and 18 appeared at 4594, 4599, 4600 and 4620. The park expired in
phase 5 at 4824 with module milestone 7 and status -110. The remaining
interval includes startup commands, personal configuration, capture
and global restore. No individual operation is identified as the cause.
There was no retry.

This result applies to the original 1,500-tick profile. Parallel
Desktop #684 and Aether #621 merged after the candidate was frozen. No
new guest tested the integrated tree, and the separate 3,000-tick result
has its own scope. The attempt did not establish restored frames, module
exchange, retained shell values, normal Quit, serial return or cold
export. Published client opening order remains a separate observation.
Stock and the network trial were outside this attempt.


After integration with Desktop `b2378d918` and Aether `595e568e`,
the installed and missing-defaults nested-X fixtures passed, including
the focus-on-remap checks. Host checks passed 116 Desktop, 13 package,
eight Restart and 67 program cases, the applicable router cases and
seven kernel policy cases. The original diagnostic receipt and argv
verified. The integrated owner measured 53,856 code bytes, 3,520 runtime
bytes and an estimated 20,648 stack bytes within the existing limits.
