# FVWM Restart progress markers

The offline attempt for Desktop [#18](https://github.com/gonz0w/aether-desktop/issues/18)
and [#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246), recorded
FVWM progress steps 1, 2 and 3 before the handoff failed. Step 3 marks
entry to `SetRCDefaults` at tick 5065, leaving 604 ticks until the
existing deadline at tick 5669. No return from that function was
observed in the guest record. The observations do not identify a cause.

The separately reviewed frozen candidate used Desktop
`769aacce0cce80e72d4de2f36a47b4ca5b43b36b` and Aether
`eb1ca01b8115ab9c5a4805f50e29e83fb5db80c7`, with
[Desktop #681](https://github.com/gonz0w/aether-desktop/pull/681) and
[Aether #618](https://github.com/gonz0w/Aether/pull/618). Host checks
passed 116 Desktop, 12 package, 66 program and seven kernel policy
cases, applicable cases in both router profiles, native wire controls
and a Linux nested-X fixture. The first Linux container invocation used
its default sleep entrypoint. The fixture ran after that was corrected.
Its [handoff record](RESTART-MARKERS-2026-12-28/handoff.json) is Linux
host evidence and does not establish the Aether guest outcome.

The fresh pair SHA-256 was
`9fd8ff54e9c56c8767a07cdf66c3e674b482ba4eba465b083fc06d4901154081`.
The [result record](RESTART-MARKERS-2026-12-28/result.json) binds the
inputs, observations and available receipts. The offline pair used one
CPU, 512 MiB and no NIC, with 1,500-second installation and 180-second
cold limits. Installation passed in 841.4 seconds and produced an export
receipt.

The session displayed [both prompts](RESTART-MARKERS-2026-12-28/windows1.png).
Each terminal accepted an assignment and returned a prompt, as captured
for [`x=oak`](RESTART-MARKERS-2026-12-28/set-oak.png) and
[`x=elm`](RESTART-MARKERS-2026-12-28/set-elm.png). F9 was sent once.
The [last frame](RESTART-MARKERS-2026-12-28/last-frame.png) was captured
during the failed handoff and does not establish restoration.

## Where the guest trace ends

| Tick | Observation |
| ---: | --- |
| 4169 | Supervisor started the 1,500-tick handoff |
| 4871 | Step 1 validated the record |
| 4934 | Step 2 followed the window state load |
| 5065 | Step 3 preceded the defaults commands |
| 5669 | The supervisor park expired with status -110 |

Between steps 3 and 4, [the defaults loop](../../fvwm/fvwm3.c#L1298-L1379)
starts FvwmMFL, sets up styles and bindings, reads the embedded
`ConfigFvwmDefaults` and finishes menu bindings. The trace records
generation 2 module image load and the supervisor observed kernel
readiness (module step 7). Neither establishes which command was last
to finish. The supervisor remained in phase 5 after serving the record
through EOF. Both terminal processes received forced stops with detail
143. The observer stopped QEMU before complete cleanup was recorded.

The [marker list](../../fvwm/aether_restart.h#L100-L130) uses best-effort
yields that can affect timing. No later marker was seen. The Linux
control reached step 20 under PID 1195, renewed the module, refused a
second Restart and quit normally. Keep the existing limit while
distinguishing module launch from the remaining defaults work.

The attempt did not establish restored frames, module exchange, retained
shell values, normal Quit, serial return or cold export. Published client
opening order remains a separate observation. Stock and the network
trial were outside this attempt.
