# Installed activation diagnostic on Aether

The single offline guest check for Desktop
[#16](https://github.com/gonz0w/aether-desktop/issues/16) and
[#18](https://github.com/gonz0w/aether-desktop/issues/18) failed its
activation diagnostic. The candidate is
[draft Aether #601](https://github.com/gonz0w/Aether/pull/601). The
[result record](XCB-ACTIVATION-2026-12-28/result.json) identifies the
inputs, captures and observed serial output.

Desktop was `d6843ed9c6efc616ec6254c58730b811e4f555b0` and Aether
was `e2169a663eb68449200fd56b3b17df0d4a667111`. The Origins manifest
SHA-256 was
`04eb0766e3571c305037f34e0640c757b7f8dbf1a6def104c265ec6080072f98`.
The separate activation receipt SHA-256 was
`9d2a164aebab47496bd6313e7e25cb29eb0bb3d3fb490e7a52ebdcbeeffb927c`.
The pair SHA-256 was
`a56265cf8a8f20c0d10df6a4e8e2ad4c65f0461e42dad1a9019a4d7bbfb6ab16`.
The stock terminal and both earlier diagnostic terminals rebuilt byte for
byte. The staged package had 131 files and only the diagnostic terminal
differed from stock. Scripted XCB controls, ten package-tree tests, 74
program and provider cases, and the launch and fit checks passed on the
host before the guest. These checks do not establish guest behavior.

After [both prompts](XCB-ACTIVATION-2026-12-28/windows1.png), the
observer in [slot 5](XCB-ACTIVATION-2026-12-28/lower.png) and then
[slot 7](XCB-ACTIVATION-2026-12-28/upper.png) showed ten green swatches
for the earlier property and geometry observations. All five activation
swatches were pink on each terminal. The first timed application
activation was not confirmed. The marker alone does not distinguish an
unmet guard or precondition, a send failure, or a failure to observe the
expected focus and active-window publication. The sequence stops on that
failure, so the remaining four swatches do not establish whether stale
application, older pager or zero-time application requests work.

Installation passed in 990.0 of 1,500 seconds with one CPU and 512 MiB.
The [root menu](XCB-ACTIVATION-2026-12-28/menu1.png) supplied normal
Quit. Serial output records status 0, the original live shell PID 13 and
its preserved `proof=harbor` value, all 11 reclaims, and the guest
block pass marker. Afterward the driver rejected the diagnostic mismatch,
so no cold result or export receipt was written. The stopped disk hash is
recorded, but the missing receipts leave the cold export unqualified.

The authorized attempt is consumed. No retry was run. Installed
activation behavior and broader protocol and physical qualification
remain open.
