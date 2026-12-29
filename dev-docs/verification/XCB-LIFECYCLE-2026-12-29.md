# Focus offer and lifecycle diagnostic preflight

This preflight supports Desktop [#16](https://github.com/gonz0w/aether-desktop/issues/16),
[#18](https://github.com/gonz0w/aether-desktop/issues/18) and
[#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246). The separate
terminal in [Aether #630](https://github.com/gonz0w/Aether/pull/630)
probes W11 and W12. No installed guest result is recorded here.

The public bases are Desktop `2c73c16c42c6345d06f17def0918e415b83804f9`
and Aether `8d3285f4a1934f3765ec8732927fa8cc8f930521`. The diagnostic
terminal SHA-256 is
`b957f27f85817b15591a137e88aafc9ebb7782880ab413b40a27fab16c06a002`.
The separate package receipt SHA-256 is
`f16fffc0bc1d8d6c2487e4565e0950c6e9cbac90ebea405f129c79c667d1a703`.
The terminal requires 66 pages in the measured profile. The stock
and fullscreen terminals rebuilt byte for byte. The attempted priority adjustment in the
stock build reported that the operation was not permitted.

The scripted manager passed 40 negative controls and eight event
controls. Host checks passed eight lifecycle reader cases, seven
fullscreen, six work-area, four desktop and two activation reader cases,
14 package cases and 11 audit cases. All 44 local source pins verified.
These controls do not establish installed guest behavior.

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
Live X, package fit and independent frozen media review remain
before the authorized single offline install and cold session. The run
requires an exclusive shared slot and a fresh NewLang pause. It must check
both terminals, normal Quit, the original live serial shell and exports.
Keep one CPU, 512 MiB, no NIC, 1500/180 seconds, supervisor limits, stock
and the network trial unchanged. The fixture covers two clients on one
desktop and does not establish all focus models or client behavior.
