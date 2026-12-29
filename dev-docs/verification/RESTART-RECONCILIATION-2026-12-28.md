# Restart evidence reconciliation

This record reconciles existing observations for Desktop
[#18](https://github.com/gonz0w/aether-desktop/issues/18) and
[#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246). No guest was
launched for this reconciliation. The associated
[record](RESTART-RECONCILIATION-2026-12-28.json) binds the retained
evidence.

## Overlap on December 29 UTC

| Pair | Installation start | Installation finish | Cold start |
| --- | --- | --- | --- |
| [Original restore trace](RESTART-RESTORE-2026-12-28.md) | 00:00:20 | 00:15:56 | 00:15:59 |
| Menu order `35e68d69` | 00:01:36 | 00:17:08 | 00:17:11 |

Both installations passed and overlapped. The menu-order installation
continued into the original cold session. The previously cited 00:17:11
was the start of the menu-order cold session only. The original cold
QEMU log last changed at 00:17:53. These are host timestamps, separate
from guest ticks.

The later [shared-slot comparison](RESTART-EXCLUSIVE-2026-12-28.md)
retained the same binaries as the original restore trace. Its first
sampled overlap was at 01:34:42. Other QEMU processes appeared in 34 of
58 installation samples and all eight cold samples. Six cold samples
had two other guests and two had three. Both other process IDs from the
last sample matched ARM guests at Aether’s 01:45:08 preflight. Aether’s
handoff identified the NewLang compiler m14 build. Working directories
confirmed that build for a later group of three ARM guests at 01:54.
This identifies a scheduling conflict. It cannot identify every sampled
job or establish why any handoff expired.

## What the order checks establish

The earlier [#684](https://github.com/gonz0w/aether-desktop/pull/684)
client-order result used Desktop `511be31c6` and Aether `8f8bccd61`.
The retained observation passed strict replay after the observer was
corrected. That profile had a 3,000-tick allowance. It cannot qualify
the current 1,500-tick path.

The [menu-order attempt](https://github.com/gonz0w/Aether/issues/246#issuecomment-8168235535)
used the literal menu key optimization. The retained manager digest
`e96885d0` matches the Aether `f4009a5` order fixture. The listener was
observed at tick 3912. Step 18 at 4494 was the end of defaults under the
[older map](https://github.com/gonz0w/aether-desktop/blob/d4f0d8d438568c8a96ed12226eb842def6c933ca/fvwm/aether_restart.h#L100-L123).
Step 18 under [#686](../../fvwm/aether_restart.h#L100-L123) instead
marks return from global restore. The older trace did not reach an
observed confirmation or manager-ready event. Phase 5 expired at tick
4902 with status -110. The reservation log at 3414 was emitted after
the budget began.

`BEGIN 13`, `BACK 1 13 harbor` and `LIVE harbor 13` show that the same
serial shell survived failure. Status 1 and forced cleanup leave normal
Quit, both post-Restart shell readbacks, restored client order and cold
export unverified. The final block pass covers the lower-level check.

## Remaining work

The [separately reviewed pair](https://github.com/gonz0w/Aether/issues/246#issuecomment-8169600917)
`f0157806` combines Desktop `9d39ef9ac` with Aether `e198ed7`. Its
Linux comparison retained 169 monitor-history entries while eliminating
169 pointer queries. The 20 markers in those controls provide no
installed result. Aether released its slot at both the 01:45 and 01:52
preflights without launching. The pair remained unclaimed at 01:56 UTC.

Keep one owner for that pair under #246. The shared handoff now records
the additional compiler workload. Coordinate a quiet window covering
both phases before relying on isolated timing. Verify actual host activity
alongside slot ownership through teardown. Preserve the original deadlines,
stock package and network trial. No repeat of either completed attempt
is scheduled here.
