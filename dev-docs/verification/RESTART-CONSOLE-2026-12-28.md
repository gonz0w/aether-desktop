# Restart console metadata diagnostic

The offline attempt for Desktop [#18](https://github.com/gonz0w/aether-desktop/issues/18)
and [#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246), reached
manager replacement and admission of generation 2 in slot 2. The
driver then recorded a failed handoff. That admission confirms the module
image loaded but does not establish readiness or a module exchange.

[Aether #608](https://github.com/gonz0w/Aether/pull/608) at
`73b73498477afc102be519d11acd790e2a49fb46` supplied the scoped console
metadata change. Separate review cleared the source and frozen pair.
The diagnostic router control failed before the correction with an
expected return of 0 and an actual return of `-38`. After the correction, the host
checks passed their applicable router cases and five Restart policy
tests, with the opposite-profile router case skipped in each profile.

The fresh pair SHA-256 was
`55497d1a95c4478f9f65631959caef741bdab1b8d86aaacf519f1162a9b3b1ae`.
The [result record](RESTART-CONSOLE-2026-12-28/result.json) binds the
inputs, observations and available receipts. The offline pair used one
CPU, 512 MiB and no NIC, with 1,500-second installation and 180-second
cold limits. Installation passed in 971.2 seconds and produced an export
receipt.

The cold session displayed [both prompts](RESTART-CONSOLE-2026-12-28/windows1.png).
The terminals accepted distinct assignments and returned prompts, as
captured for [`x=oak`](RESTART-CONSOLE-2026-12-28/set-oak.png) and
[`x=elm`](RESTART-CONSOLE-2026-12-28/set-elm.png). F9 was sent once.
The [last frame](RESTART-CONSOLE-2026-12-28/last-frame.png) was recorded
during the failed handoff and does not establish restoration.

The attempt did not establish renewed module readiness, retained shell
values, normal Quit, serial return or cold export. Published client
opening order remains a separate observation. Stock and the network
trial were outside this attempt.

## Where the trace ends

The [kernel loader](https://github.com/gonz0w/Aether/blob/73b73498477afc102be519d11acd790e2a49fb46/kernel/arch/x86_64/native_c.zig#L3559)
reported slot 1 in generation 1 again and then slot 2 in generation 2.
The fork copy uses a different path. This advances beyond the
[previous exit 77](RESTART-READS-2026-12-28.md). Eleven samples from
89.981 to 97.752 seconds matched the final scanout hash prefix. It
shows the upper assignment without restored window decorations.
Slots 5, 7 and 1 were forcibly stopped with detail 143. The driver
stopped QEMU on failed handoff before complete cleanup was observed.

The [supervisor](https://github.com/gonz0w/Aether/blob/73b73498477afc102be519d11acd790e2a49fb46/sys-init/prototypes/native-filesystem-session/visible_owner.rs#L1134)
routes dispatch errors during a pending Restart to the same cleanup.
The last budget sample was tick 4455. The trace lacks the reservation
tick, failing operation and return code. It cannot establish expiry of
the [1,500-tick handoff limit](https://github.com/gonz0w/Aether/blob/73b73498477afc102be519d11acd790e2a49fb46/sys-init/prototypes/native-filesystem-session/visible_restart.rs#L137-L182).
Capture those details around module publication, greeting and readiness
before considering any change to that limit. No retry was made.

Aether main advanced during the run. The integrated head
`87effd31977fb5d893e4d77950b74cb415f83f05` on `59b02a82` has the same
patch and identical kernel sources. Both host profiles and the five
policy tests passed again. Guest results apply only to the frozen pair.
