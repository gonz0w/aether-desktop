# Desktop request diagnostic

This preflight supports Desktop [#16](https://github.com/gonz0w/aether-desktop/issues/16),
[#18](https://github.com/gonz0w/aether-desktop/issues/18) and
[#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246). Source and
frozen media for [Aether #625](https://github.com/gonz0w/Aether/pull/625)
passed independent review before the offline run recorded below.

## Preflight

The frozen pair uses Desktop `0884c8771a6a01c0e9e41a1f684b6b9628dceed5`
and Aether `23584e02ad05a626bbbcb126726306b4aae9c250`. The package
differs from the stock receipt in the manager, module and terminal.
The separate terminal SHA-256 is
`17cbac83b7250c3fa259cf5cb4ebc86ee325ae244af5574af68fc6d6a96e3954`.
Its package receipt is
`6d6034378d3feb23ca08e9afdef87df67d59573d8de30939bbcb088957f0777e`.
The frozen pair SHA-256 is
`0bba473c308342088216ba275305b2b50ebc90ca7b3d58e88d2a03a14b590baa`.
Stock and activation terminal rebuilds matched their existing pins.
Host checks included 74 program and provider cases, 14 package cases,
four reader tests and two activation tests. The scripted manager passed
three desktop ranges and 18 negative controls. Linux X count, current
desktop and array checks also passed. The visible owner
fit reported 46,256 of 65,536 code bytes and a static estimate of
19,512 of 65,528 usable stack bytes. The Linux fixture completed with
all eight test bits set, stage and failure zero, and restoration set.
These host results do not establish guest behavior.

The opt-in terminal uses its existing XCB connection to add a desktop,
switch to it, request a shrink while current, return to the original
desktop, move the peer to the added desktop, request a shrink while
occupied, move the peer back and shrink. A later changed publication on
the manager connection provides a FIFO witness for each preceding shrink
request. The observations compare the resulting state with the expected
unchanged count. They do not directly report a separate refusal event.
Initial and final checks require viewport and workarea arrays with two
and four elements per desktop respectively, alongside the count and
desktop assignments. Recovery attempts restoration separately and does
not turn a failed test into a pass.

The authorized offline run requires both terminal prompts, the focused
F8 sequence and a complete result with all eight checks and restoration
set, stage and failure zero, and matching initial and final state. It
also requires normal Quit, the original live serial shell and clean
export. A failure or incomplete observation must remain a failure. The
selected two-client fixture does not establish general desktop protocol
conformance. Stock and the network trial remain separate.

## Offline installed result

On December 29 the frozen pair passed one offline install and cold
session. The installed diagnostic completed all eight checks with
restoration set and no reported failure. Its initial and final snapshots
both contained desktop count 1, current desktop 0, each terminal on
desktop 0, two viewport elements and four workarea elements. This covers
the selected R07, R08 and R12 request sequence and its restoration for
this fixture. The shrink observations have the FIFO-witness limitation
described above.

Both original terminal prompts appeared after restoration. The observer
raised the diagnostic terminal for readback before recording the result.
The rendered Quit item returned control to the original serial shell,
which answered the live-shell check with the same PID. The install and
cold exports completed. The [result record](XCB-DESKTOPS-2026-12-28/result.json)
retains hashes, observations and the phase results. Captures show the
[initial terminals](XCB-DESKTOPS-2026-12-28/windows1.png),
[diagnostic readback](XCB-DESKTOPS-2026-12-28/desktops.png),
[restored terminals](XCB-DESKTOPS-2026-12-28/returned.png) and
[Quit menu](XCB-DESKTOPS-2026-12-28/menu1.png).

The shared slot was acquired at 13:13:14 UTC and released after verified
teardown at 13:26:01 UTC. Three quiet preflight samples passed. All 62
runtime samples recorded AC power, the slot held, sleep assertions and
three parked NewLang guests, with no other active guest or listed worker.
No sample errors were recorded. This was an emulated offline check using
one CPU, 512 MiB and no NIC. It does not establish general protocol or
native-CPU qualification. The stock package and network trial remained
outside this run.
