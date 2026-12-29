# Restore comparison

The fresh offline comparison for Desktop [#18](https://github.com/gonz0w/aether-desktop/issues/18)
and [#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246), recorded
FVWM steps 1 through 5 before the handoff failed at its deadline. Step 2
marks the return from window state load, step 3 the return from defaults,
and step 4 the start of configuration. Step 5 immediately precedes
[dispatch of the final decorations Read](../../fvwm/fvwm3.c#L2425-L2439).
The markers are best effort and can affect timing.

The candidate reused the binaries and manifests from the prior
[restore attempt](RESTART-RESTORE-2026-12-28.md), with path-only driver
changes and fresh media. Separate review cleared media and launch before
execution. The earlier Linux
[handoff](RESTART-RESTORE-2026-12-28/handoff.json) and
[fallback](RESTART-RESTORE-2026-12-28/fallback.json) controls were reused. `make check`, the
observer and five negative controls were rerun before launch.

The fresh pair SHA-256 was
`fe63a320c74041fde853c4f601566354abc7a3b3eb1e8ee4b497cde889e9991a`.
The [result record](RESTART-EXCLUSIVE-2026-12-28/result.json) binds the
inputs, observations and host samples. The offline pair used one CPU,
512 MiB and no NIC, with 1,500-second installation, 180-second cold and
1,500-tick handoff limits. The session retained its 18,000-tick limit. Installation passed in 701.9 seconds and
produced an export receipt. Teardown was verified and there was no retry.

Two preflights released the slot before launch due to other CPU activity.
On December 29 UTC the controller acquired the shared Mac slot at 01:30:59,
passed three quiet checks and launched at 01:31:05. All 66 samples showed
slot ownership, AC power and both sleep assertions. The controller verified
process and disk teardown before releasing the slot at 01:44:28.
In 34 of 58 installation samples and all eight cold samples, the
host samples recorded non-owned QEMU processes during both phases. The
first overlap was at 01:34:42 UTC, and ARM guests were independently
seen during installation and the cold session. The run therefore does
not establish host isolation. The observations cannot attribute the
handoff failure to a cause.

The session displayed [both prompts](RESTART-EXCLUSIVE-2026-12-28/windows1.png).
Each terminal accepted an assignment and returned a prompt, as captured
for [`x=oak`](RESTART-EXCLUSIVE-2026-12-28/set-oak.png) and
[`x=elm`](RESTART-EXCLUSIVE-2026-12-28/set-elm.png). F9 was sent once.
The [last frame](RESTART-EXCLUSIVE-2026-12-28/last-frame.png) was captured
during the failed handoff and does not establish restoration.

| Milestone | Prior elapsed ticks | This run |
| --- | ---: | ---: |
| Restart reservation | 0 | 0 |
| Record validated | 634 | 483 |
| Window state loaded | 704 | 536 |
| Defaults returned | — | 1,282 |
| Configuration began | — | 1,290 |
| Final Read selected | — | 1,298 |
| Phase 5 timeout | 1,500 | 1,500 |

Elapsed ticks start at 3685 and 3451 respectively. A dash means the
marker was unobserved. This time 202 ticks remained at step 5. No step 6
or later marker was recorded before status -110 at tick 4951. This leaves
the return from the final command, recapture and global restore unverified.

The attempt did not establish restored frames, module exchange, retained
shell values, normal Quit, serial return or cold export. Published client
opening order remains a separate observation. Stock and the network
trial were outside this attempt.
