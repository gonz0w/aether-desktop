# Pinned image reads during Restart

The offline attempt for Desktop [#18](https://github.com/gonz0w/aether-desktop/issues/18)
and [#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246), progressed
past the earlier image-read barrier. After F9, the trace recorded the
original module exit and another manager admission. The manager then
exited with status 77 before a new module admission appeared. The
driver stopped on the failed handoff.

The diagnostic changes in [Aether #605](https://github.com/gonz0w/Aether/pull/605)
used reviewed head `51713f901b996725c941f852aa4a090a5c852a55`.
Independent review cleared the candidate before execution. Host controls
passed 57 diagnostic and 55 normal-profile tests. The serial owner fit
check reported 135,120 bytes and a 24,392-byte runtime. The package was
the same separate diagnostic package used by the prior observer attempt.

The fresh pair SHA-256 was
`ba8a5a4994b2f2e1803a0543aeed6bcde42832a677092a6e89610ee15252c6fb`.
The [result record](RESTART-READS-2026-12-28/result.json) binds the
inputs, observations and available receipts. The offline pair used one
CPU, 512 MiB and no NIC, with 1,500-second installation and 180-second
cold limits. Installation passed in 1,019.8 seconds and produced an
export receipt.

The cold session displayed [both prompts](RESTART-READS-2026-12-28/windows1.png).
The terminals accepted distinct assignments and returned prompts, as
captured for [`x=oak`](RESTART-READS-2026-12-28/set-oak.png) and
[`x=elm`](RESTART-READS-2026-12-28/set-elm.png). F9 was sent once.
The record does not establish restored shell values, module renewal,
normal Quit, serial return or cold export. Published client opening
order remains a separate observation. Stock and the network trial were
outside this attempt.

## Where startup stopped

The host tests read both pinned roles through the filesystem client.
The guest reached the manager reload only. The original module in
slot 2 exited cleanly. Slot 1 was admitted again in generation 1,
then exited 77. Termination of slots 5 and 7 during containment
cannot establish voluntary Quit. The driver stopped on that failure
before the cold deadline. The single attempt is consumed.

In the [tested kernel](https://github.com/gonz0w/Aether/blob/51713f901b996725c941f852aa4a090a5c852a55/kernel/arch/x86_64/native_c.zig#L2576-L2586),
`desktopConsoleStat` returns -38 for a nonzero image commit sequence.
Replacement stores the sequence at line 5451. Publication clears
pending and frozen state at lines 5337–5338 and retains the sequence.
This excludes the replaced manager even with fresh channels.

[FVWM startup](../../fvwm/fvwm3.c#L1685-L1705) checks descriptors
0 through 2. In the pinned manager, the call to `fstat` at
`0x365e9c` branches on failure with errno other than EBADF to
`exit(77)` at `0x365efa`. This explains the observed status by source
and disassembly. The guest trace did not capture the descriptor or
errno. Any change to console metadata access requires a separate
decision. Keep the current channel, image and memory checks intact.
