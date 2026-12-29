# Installed focus offer and lifecycle diagnostic

This diagnostic supports Desktop [#16](https://github.com/gonz0w/aether-desktop/issues/16),
[#18](https://github.com/gonz0w/aether-desktop/issues/18) and
[#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246). The separate
terminal in [Aether #630](https://github.com/gonz0w/Aether/pull/630)
probes W11 and W12. The installed result is recorded below.

The public bases are Desktop `2c73c16c42c6345d06f17def0918e415b83804f9`
and Aether `8d3285f4a1934f3765ec8732927fa8cc8f930521`. The diagnostic
terminal SHA-256 is
`b957f27f85817b15591a137e88aafc9ebb7782880ab413b40a27fab16c06a002`.
The separate package receipt SHA-256 is
`f16fffc0bc1d8d6c2487e4565e0950c6e9cbac90ebea405f129c79c667d1a703`.
The terminal requires 66 pages in the measured profile. The stock and
fullscreen terminals rebuilt byte for byte. Conflicting diagnostic CLI
combinations were rejected. The attempted priority adjustment in the
stock build reported that the operation was not permitted.

The scripted manager passed 40 negative controls and eight event
controls. Host checks passed eight lifecycle reader cases, seven
fullscreen, six work-area, four desktop and two activation reader cases,
14 package cases, 11 audit cases and 74 program and provider cases. All
44 local source pins verified. The visible owner fit measured 46,256 of
65,536 code bytes and a static stack estimate of 19,512 of 65,528 usable
bytes. These controls do not establish installed guest behavior.

On one F8 press, the focused terminal moves focus to its peer and requests
focus back. It checks a nonzero `WM_TAKE_FOCUS` timestamp no earlier than
the F8 event, alongside X focus and active-window publication. It requests
iconification, checks `IconicState` and an unmapped client, then remaps
and checks `NormalState`, viewability and restored focus. The peer remains
viewable and normal. Up to 64 received events are deferred for the normal
loop. A full queue stops the observation. The two rows must both read
`[1, 0, 1, 1, 1, 1]`, with all eight checks and restoration set and zero
stage and failure. Recovery does not turn a failed check into a pass.

Independent source review found no blockers on Aether
`ed5933ec75dfa101b8d082d7b8633c9717601106`.
The signed Desktop preflight commit was `769fed5d0ea3ece0a790b04fbca7e70227a77a29`.
Independent frozen media review cleared pair
`51922b4daee5d77de0c50e84d69917a35628e7be66dd94040c8259b306d24edc`
contingent on live X. Both phase manifests cover 5,246 source files and
ten artifacts in total, and the disk was pristine. Preparation first
stopped before supervisor creation because a log directory was missing.
It resumed from the verified writer hash
`eb001e7d4ae89121a8f8920f4ddaaf3168c5404e821b21f2f47c94b8a7be384d`.
No guest launched during preparation.

Live X using the exact probe headers returned snapshot 63, bits `100ff`,
zero stage and failure, and restoration set. Docker was stopped before
the check and restored to the stopped state afterward.

## Installed offline result

The single offline install and cold session passed the functional check.
All eight checks and restoration were set, with zero stage and failure.
Both terminals, normal Quit, the original live serial shell and exports
verified. The [result record](XCB-LIFECYCLE-2026-12-29/result.json) binds
the phase results and host observations. Captures show the
[initial terminals](XCB-LIFECYCLE-2026-12-29/windows1.png),
[baseline](XCB-LIFECYCLE-2026-12-29/baseline.png),
[diagnostic](XCB-LIFECYCLE-2026-12-29/lifecycle.png),
[restored terminals](XCB-LIFECYCLE-2026-12-29/returned.png) and
[Quit menu](XCB-LIFECYCLE-2026-12-29/menu1.png).

The first preflight stopped before launch between 18:46:03 and 18:46:18
UTC after a Spotlight CPU spike. NewLang resumed healthy and rearmed.
The next acquisition was at 18:47:11, followed by a fresh pause at
18:47:12. All 63 samples recorded exclusive ownership, AC, sleep
assertions and three parked guests, with no competing guest. Two samples
recorded workers, including clang, and ten recorded high CPU activity.
These observations do not support timing qualification. Teardown and
release were verified at 19:00:20. NewLang reported healthy endpoints at
19:00:26.

The fixture covers two clients on one desktop. The strip records the
timestamp comparison. It omits the raw timestamp. Withdrawal and
other focus models and clients remain separate. The run retained one CPU,
512 MiB, no NIC, 1500/180 seconds, supervisor limits, stock and the
network trial.
