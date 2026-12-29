# Restart restore checkpoint

The offline attempt for Desktop [#18](https://github.com/gonz0w/aether-desktop/issues/18)
and [#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246), recorded
FVWM steps 1 and 2 before the handoff failed. The guest record showed no
defaults return or later markers. Only slot 5's forced stop appeared in
the recorded trace.

Separate review cleared the source and frozen media for
[Desktop #686](https://github.com/gonz0w/aether-desktop/pull/686) at
`1ae8cda41a094f003bb639077d27c775b8076bba` and
[Aether #623](https://github.com/gonz0w/Aether/pull/623) at
`977e298ccecb6721324d6cdbe8a5fde3d7d568d2`. Host checks passed 116
Desktop, 13 package, eight Restart, 67 program and seven kernel policy
cases, applicable router cases, fit, wire and observer checks. Both Linux
[handoff](RESTART-RESTORE-2026-12-28/handoff.json) and
[fallback](RESTART-RESTORE-2026-12-28/fallback.json) controls recorded
steps 1 through 20. They do not establish the guest outcome.

The fresh pair SHA-256 was
`341c1bed54cd9055a63ab1a95690918a85fd8e872dd3d20ce7f84389f650bae7`.
The [result record](RESTART-RESTORE-2026-12-28/result.json) binds the
inputs, observations and available receipts. The offline pair used one
CPU, 512 MiB and no NIC, with 1,500-second installation, 180-second cold
and 1,500-tick handoff limits. Installation passed in 936.1 seconds and
produced an export receipt. AC power was present at launch and caffeinate
was active. Teardown was verified and there was no retry.

The cold attempt started at 00:15:59 UTC on December 29. The separate
[menu-order installation](RESTART-RECONCILIATION-2026-12-28.md) began
at 00:01:36 UTC and its cold session began at 00:17:11 UTC. The cold QEMU log last changed
at 00:17:53 UTC when the observer stopped the guest.
Host timing was therefore not isolated, and the record cannot attribute
the failure to a cause. This result applies to the frozen pair and stays
separate from the parallel menu-order builds.

The session displayed [both prompts](RESTART-RESTORE-2026-12-28/windows1.png).
Each terminal accepted an assignment and returned a prompt, as captured
for [`x=oak`](RESTART-RESTORE-2026-12-28/set-oak.png) and
[`x=elm`](RESTART-RESTORE-2026-12-28/set-elm.png). F9 was sent once.
The [last frame](RESTART-RESTORE-2026-12-28/last-frame.png) was captured
during the failed handoff and does not establish restoration.

## Reading this trace

| Tick | Observation |
| ---: | --- |
| 3685 | Handoff reservation started |
| 4319 | Step 1 validated the restart record |
| 4389 | Step 2 followed the window state load |
| 5185 | Supervisor park expired in phase 5 with module milestone 7 and status -110 |

The [marker IDs](../../fvwm/aether_restart.h#L100-L123) are specific to
this receipt. Step 3 follows the return from defaults. Steps 4–8 cover
startup configuration and entry to the event loop. Steps 9–15 cover
the root tree, the [first two eligible windows](../../fvwm/add_window.c#L3847-L3947)
in tree order and the capture check. Steps 16–20 cover startup
functions, global restore and confirmation. The markers are best effort
and can perturb timing. The 796 ticks after step 2 do not identify
where execution stopped or prove a regression in defaults processing.

The attempt did not establish restored frames, module exchange, retained
shell values, normal Quit, serial return or cold export. Published client
opening order remains a separate observation. Stock and the network
trial were outside this attempt.
