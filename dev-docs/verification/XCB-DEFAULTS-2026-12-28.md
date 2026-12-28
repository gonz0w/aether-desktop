# Installed activation observations with embedded defaults

The corrected offline candidate in
[Aether #601](https://github.com/gonz0w/Aether/pull/601) passed the
selected activation checks for Desktop
[#16](https://github.com/gonz0w/aether-desktop/issues/16) and
[#18](https://github.com/gonz0w/aether-desktop/issues/18). The
[result record](XCB-DEFAULTS-2026-12-28/result.json) binds the inputs,
observations, captures and export receipts.

The candidate used Desktop `f1e6b5b1bd719be3b79728f9e711139c8c7cc616`,
including the embedded ConfigFvwmDefaults from
[Desktop #671](https://github.com/gonz0w/aether-desktop/pull/671), and
Aether `1f3be34b76e9c59bb77698c37d14caf018eed190`. The Origins
manifest SHA-256 was
`04eb0766e3571c305037f34e0640c757b7f8dbf1a6def104c265ec6080072f98`,
the diagnostic receipt was
`17d18e0830477ac5a7ae50232805c011add7273ddeaa18715d3e2b6ffa250022`,
and the sealed pair was
`85a39ee17646929f0c4cf736756ddac1b61bf6ca0d7ce49b1f8f75d128947a51`.
The separate package differed from stock in three of 131 files, the
manager, FvwmMFL and diagnostic terminal. The stock terminal and both
earlier diagnostic terminals rebuilt byte for byte. The manager launch
record retained the same nine arguments.

Host checks passed for scripted XCB replies, 11 package-tree cases, two
result-reader cases, seven engine cases and 74 program and provider
cases. Launch and fit checks passed. The
[earlier guest attempt](XCB-ACTIVATION-2026-12-28.md) left the first
activation unconfirmed. This candidate changes the manager and diagnostic
instrumentation, so the two runs do not isolate a sole cause.

After [both prompts](XCB-DEFAULTS-2026-12-28/windows1.png), F8 on
[slot 5](XCB-DEFAULTS-2026-12-28/lower.png) and then
[slot 7](XCB-DEFAULTS-2026-12-28/upper.png) produced a purple marker,
15 green checks and four pink status squares. The status squares encode
zero, which means the diagnostic sequence completed. The first ten checks
repeat the selected identity, membership, stacking, focus and geometry
observations. The five additional checks cover timed application
activation, refusal of an older application request, acceptance of an
older pager request and zero-time application requests in both directions.
Each compares server input focus with the published active window.

The offline QEMU pair used one CPU and 512 MiB. Installation passed in
772.0 of 1,500 seconds, and the cold session passed in 110.7 of 180
seconds. Normal Quit from the [root menu](XCB-DEFAULTS-2026-12-28/menu1.png)
returned status 0 to the original live serial shell, PID 13, with
`proof=harbor` preserved. The trace records all 11 reclaims and the
guest block pass marker. Both installation and cold export receipts
are present in the result record.

These observations cover the selected two-terminal fixture. They do not
establish every timestamp, configuration or EWMH protocol, mapping order
across restart, or physical and release qualification.
