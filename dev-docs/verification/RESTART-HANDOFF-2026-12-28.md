# Restart handoff reporting

The offline attempt for Desktop [#18](https://github.com/gonz0w/aether-desktop/issues/18)
and [#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246), recorded a
failed Restart handoff. The diagnostic report captured a pending loaded
phase at the deadline. The owner had observed the module process ready,
but this does not establish module listening or an exchange.

The reviewed candidate used [Aether #615](https://github.com/gonz0w/Aether/pull/615)
at `fdc372a3047e6f47b3ae40a074d9c9b592b99f0c`. Separate review cleared
the source and frozen media before execution. Host checks passed 66
diagnostic and 74 ordinary program cases, six pin and report cases, and
the applicable cases in both router profiles.

The fresh pair SHA-256 was
`6a347fc1283b07370f88902275477e10b67beb64d31432f1c08cffd030238c14`.
The [result record](RESTART-HANDOFF-2026-12-28/result.json) binds the
inputs, observations and available receipts. The offline pair used one
CPU, 512 MiB and no NIC, with 1,500-second installation and 180-second
cold limits. Installation passed in 1,064.4 seconds and produced an export
receipt.

The session displayed [both prompts](RESTART-HANDOFF-2026-12-28/windows1.png).
Each terminal accepted an assignment and returned a prompt, as captured
for [`x=oak`](RESTART-HANDOFF-2026-12-28/set-oak.png) and
[`x=elm`](RESTART-HANDOFF-2026-12-28/set-elm.png). F9 was sent once.
The [last frame](RESTART-HANDOFF-2026-12-28/last-frame.png) was recorded
during the failed handoff and does not establish restoration.

## The supervisor timed out waiting for manager confirmation

```text
NATIVE restart phase=5 module=7 slot=0 reason=2 start=3414 deadline=4914 tick=4914 status=-110
```

The supervisor served the record through EOF (phase 5). It observed
the renewed module's kernel ready flag (module step 7). Outside peer
polling (slot 0), the supervisor parked and received status `-110`
(reason 2). The [kernel](https://github.com/gonz0w/Aether/blob/fdc372a3047e6f47b3ae40a074d9c9b592b99f0c/kernel/arch/x86_64/native_c.zig#L6572-L6578)
returns that status on deadline expiry. The report tick equals the
reservation tick plus the unchanged 1,500 ticks. Cleanup began and
the observer stopped QEMU after the first forced terminal stop.
The single attempt is consumed.

[FVWM startup](../../fvwm/fvwm3.c#L1452-L1544) calls
[the confirmation helper](../../fvwm/session.c#L169-L201) after client
capture, startup functions and global state loading. The supervisor
had not accepted that confirmation. Its report cannot distinguish a
wait before capture from one inside these steps or during confirmation.
The last scanout matches the previous attempt pixel for pixel. Further
diagnosis should locate the manager's progress within the existing
limit before considering a longer wait.

Aether main advanced during the run. The rebased patch at
`c85890b49d398b2a2402e889c9818c8942f7fb7b` on `f2881af3` passed the
router and policy checks again. Its rebuilt cold kernel matched the
frozen kernel byte for byte. Guest results apply to the pair above.

The attempt did not establish restored frames, module exchange, retained
shell values, normal Quit, serial return or cold export. Published client
opening order remains a separate observation. Stock and the network
trial were outside this attempt.
