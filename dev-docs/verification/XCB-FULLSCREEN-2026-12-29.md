# Fullscreen monitor diagnostic preflight

This preflight supports Desktop [#16](https://github.com/gonz0w/aether-desktop/issues/16),
[#18](https://github.com/gonz0w/aether-desktop/issues/18) and
[#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246). The separate
terminal in [Aether #628](https://github.com/gonz0w/Aether/pull/628)
probes W08 and W03. No installed guest result is recorded here.

The candidate uses Desktop `4065bc5bd8105c399ae67973dd19a128d7f554ea`
and Aether `8d8c4a582b48ef1f62e670e732bf01f1f1505e35`. The manager
and module reuse the pair built from Desktop
`0884c8771a6a01c0e9e41a1f684b6b9628dceed5`.
The diagnostic terminal SHA-256 is
`0f7fa58dd2115f9cacf9a98a660fe4e57289b29df2271139db7bfb57976f9f25`.
The package receipt SHA-256 is
`b9340caf8f1c3d2239f2d0ab5a122b099b3640538b9cb68e7f957804e431370d`.
The terminal requires 66 pages in the measured profile. The visible owner
fit reports 46,256 of 65,536 code bytes and a static estimate of 19,512
of 65,528 usable stack bytes. The stock and work-area terminals rebuilt
byte for byte.

The scripted manager passed the fullscreen sequence and 32 negative
controls. Seven fullscreen reader cases, six work-area reader cases, four
desktop reader cases, two activation cases, 14 package cases and ten
audit cases passed. Synthetic observer controls checked success,
incomplete paint, unequal rows and the serial lifecycle. The diagnostic
terminal rebuilt identically. Initial path and incomplete-header setup
errors were corrected before these host checks. Host results do not
establish installed guest behavior.

On one F8 press, the focused terminal selects monitor index zero for all
four edges, sends an invalid index and enters fullscreen. The changed
fullscreen state witnesses dispatch of the earlier request while the
selected indices must remain unchanged. The observer checks root geometry,
then exits fullscreen and checks restored geometry and state for both
clients. The valid monitor selection persists after exit. Restoration
does not turn a failed check into a pass.

The authorized offline install and cold session require both terminal
prompts, all eight checks and restoration set, stage and failure zero,
and the expected initial and final rows. They also require normal Quit,
the original live serial shell and clean exports. Live X, independent
source and frozen media review precede the run in an exclusive shared
slot with NewLang parked. Preserve one CPU, 512 MiB, no NIC, 1500/180
seconds, stock and the network trial. A failed or incomplete observation
remains a failure. Physical and multi-monitor behavior remains open.
