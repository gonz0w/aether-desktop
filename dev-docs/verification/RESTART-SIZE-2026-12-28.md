# Restart file and Aether lifetime limits

Desktop #18 and #52 with Aether #246. The complete two-client Linux
record took **1,075 bytes**. Aether currently cannot perform the
[proposed handoff](../decisions/AETHER-RESTART-2026-12-28.md). Manager
replacement is excluded and the owner cannot renew FvwmMFL while
preserving the other clients. Keep installed Restart open.

## Host measurement

One isolated offline Linux arm64 run from Desktop `a0da9039` passed
the [inventory](../../tests/live_x/ewmh_inventory_live.py) under
800×600×24 Xvfb. The temporary build copied the file in binary mode
after loading global state immediately before the restart-only unlink
in [fvwm3.c](../../fvwm/fvwm3.c). The
[serializer](../../fvwm/session.c) and test source were unchanged.
The [record and hashes](RESTART-SIZE-2026-12-28.json) include both
complete ASCII files, including spaces before newlines.

| Part | Bytes |
| --- | ---: |
| Header, version and mapping marker | 178 |
| Window 600001 (hex) | 390 |
| Window 800001 (hex) | 384 |
| Global state | 123 |

Removing the two window sections reproduces the 301-byte empty file
exactly. Both sides of Restart reported mapping 600001, 800001 and
stack 800001, 600001. The root tree agreed. The replacement manager
also passed the supporting-window ownership checks.

To repeat, use Meson 1.7.0 and GCC 13.3 with auto features disabled,
iconv, FreeType, Xrender, Xfixes, Xcursor and live X tests enabled,
manual and HTML generation disabled. Build fvwm3 and FvwmMFL with the
copy probe above. Run the inventory with the resulting manager and
module, `fvwm/ewmh.c` and a fresh artifacts directory. Compare section
lengths and identities. Values can vary across runs.

A 4,096-byte page would leave 3,021 bytes in this example. The Linux
probe names, window flags, monitor and configuration differ from the
installed terminals. Names and global entries vary. Neither this sample
nor the [78-byte model projection](RESTART-MODEL-2026-12-28.md) sets
a safe transfer limit. The ordinary Aether file adapter still rejects
creation. A private bounded store needs explicit overflow handling.

## Installed baseline and constraints

Use Aether `254a86ff` and the retained
[activation run](XCB-DEFAULTS-2026-12-28.md) cold serial log and
`peer4.log`. No new guest or target build ran.

- The [boot map][scatter] contributed 0, 1,792, 3, 5, 88,620, 7,168
  and 9,207 usable pages before reserving 128 supervisor pages.
  [Capacity][roles] gives 106,667 pages divided by 8,192 rounded down
  to 13 processes, hence 28 channels. The [factory][factory] has 26.
  Six communicating roles use two channels each. Reserving another
  pair each for manager and module would bring that count to 16.
  This arithmetic cannot establish live availability or socket space.
- Admission used 1,001 manager pages, 94 module pages and 65 per
  terminal. 36,073 shared pages remained at second terminal admission.
  A new fork must also fit the manager copy at handoff time. Owner
  code had 19,296 bytes left in 65,536. The static entry estimate
  was 19,536 of 65,528 stack bytes. Neither measures a replacement peak.
- The last periodic sample had 99,993 of 1,000,000 work credits left
  at tick 6,923. The visible ceiling is 18,000 ticks. Additional work
  and elapsed cost are unknown. Preserve cumulative limits.
- Slot 1 at generation 1 gives PID 9. The [image primitive][image]
  retains generation, but [exec][exec] and [dispatch][dispatch]
  independently exclude the manager. [Worker shutdown][workers] can
  leave the runtime closing even on a busy return.
- [Module admission][fork] needs an unused generation and no parent
  plan. Replacement rejects the committed socket. The ten-endpoint
  [socket table][socket] rejects retired roles and resets only with
  every endpoint free. [Manager completion][exit] ends dispatch and
  cleanup settles both terminals, display and X server.

Return these constraints to the owners. A next host prototype would
need to distinguish a reserved handoff from Quit, keep X service live,
renew only the two transport identities and bound the record. Runtime
permission, installed measurement and another guest remain separate.

[scatter]: https://github.com/gonz0w/Aether/blob/254a86ffa5d660a9ba7db9bd166caaf709d40f46/kernel/boot_backing.zig#L138
[roles]: https://github.com/gonz0w/Aether/blob/254a86ffa5d660a9ba7db9bd166caaf709d40f46/kernel/arch/x86_64/desktop_roles.zig#L14
[factory]: https://github.com/gonz0w/Aether/blob/254a86ffa5d660a9ba7db9bd166caaf709d40f46/kernel/arch/x86_64/native_c.zig#L1130
[image]: https://github.com/gonz0w/Aether/blob/254a86ffa5d660a9ba7db9bd166caaf709d40f46/kernel/arch/x86_64/native_c.zig#L5368
[exec]: https://github.com/gonz0w/Aether/blob/254a86ffa5d660a9ba7db9bd166caaf709d40f46/kernel/arch/x86_64/native_c.zig#L5257
[dispatch]: https://github.com/gonz0w/Aether/blob/254a86ffa5d660a9ba7db9bd166caaf709d40f46/kernel/arch/x86_64/native_c.zig#L5950
[workers]: https://github.com/gonz0w/Aether/blob/254a86ffa5d660a9ba7db9bd166caaf709d40f46/userland/experiments/native-service-runtime/backend.c#L378
[fork]: https://github.com/gonz0w/Aether/blob/254a86ffa5d660a9ba7db9bd166caaf709d40f46/sys-init/prototypes/native-filesystem-session/visible_owner.rs#L638
[socket]: https://github.com/gonz0w/Aether/blob/254a86ffa5d660a9ba7db9bd166caaf709d40f46/sys-init/prototypes/native-filesystem-session/desktop_socket.rs#L69
[exit]: https://github.com/gonz0w/Aether/blob/254a86ffa5d660a9ba7db9bd166caaf709d40f46/sys-init/prototypes/native-filesystem-session/visible_owner.rs#L1014
