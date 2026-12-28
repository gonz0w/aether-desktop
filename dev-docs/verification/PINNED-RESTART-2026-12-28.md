# Pinned restart host verification

This host-only checkpoint supports Desktop #18 and #52 and Aether #246.
It uses Desktop base `f1b361cd` and Aether base `254a86ff`, each with
the working changes selected for this checkpoint. Only the diagnostic manager
binds F9 without modifiers to plain Restart after reading the selected
configuration. This overrides a personal F9 binding for this test.
The ordinary package retains its own pins.

The paired x86_64 Aether manager and FvwmMFL build receipt records manager
SHA-256 `e6ff8db557d6c30ff12d953f9c040adda5f66d77251aa8ae5a4bcd4c26ed4877`
and module SHA-256
`cfd9450c2b4bb4655b404251ac8074f95efe4834844ede14141afb3b4c020746`.
The launch check retained the nine Slate arguments. The visible-owner host
fit recorded 52,848 of 65,536 code bytes and a passing static stack check.
These checks do not establish execution on Aether.

The separate package has receipt
`659064a62c83d550174e18d5c42367f66bcb6b64501c7db9c117f1ee17ed1392`.
Of 131 files, only fvwm3 and FvwmMFL changed from the
[activation diagnostic](XCB-DEFAULTS-2026-12-28.md). The first build
refused the newer four-file process adapter revision. The diagnostic
pins that revision and its extra transport separately. Stock keeps the
original pin. The new owner uses 3,504 of 4,096 resident bytes and
20,584 of 65,528 usable stack bytes by static estimate.

The gated Linux Xvfb build compiled the manager and module with
`AETHER_PINNED_RESTART` and the host transport double. The live fixture
recorded reserve, save, replace, load and ready for the same manager PID,
1196. FvwmMFL changed from PID 1197 to 1202. The 1,075-byte
record restored opening order 6291457 then 8388609. Stacking and the
root tree showed the reverse before and after Restart. A second
request was refused and normal Quit returned zero. The broader EWMH inventory completed. The initial host attempt
required a harness correction before the recorded passing run. The
transport double does not verify Aether's native handoff.

To repeat the target build, add `--pinned-restart` to the paired
`tools/maintenance/aether_wm.py` build with `--slate --personal-config`
and the matching Aether process sources. Verify the 512-byte launch
record and stage against the receipt above. Run `make test-aether`
(116 tests passed). For the Linux control, compile the transport double
with a generated config.h, C11 and GNU extensions, then pass its object
to Meson as `c_link_args` and `-DAETHER_PINNED_RESTART` as `c_args`
with the [inventory profile](RESTART-SIZE-2026-12-28.md). Pass absolute
paths for `--fvwm`, `--mfl`, `--ewmh-source` and a fresh
`--artifacts-dir` to the driver.

The Linux build and test use `tests/live_x/aether_restart_live.py` and
`tests/live_x/aether_restart_transport.c` with the pinned-restart compile
flag and a nested X server. Captured build, fixture and result records are
retained under `/private/tmp/pinned18/desktop/results` for this checkpoint.
No guest was launched. Installed restart, full protocol acceptance and
physical qualification remain open.
