# Installed Slate normal Quit

The offline personal Slate candidate passed one install and one cold
session on emulated x86_64 Aether. The [bound result](SLATE-QUIT-2026-12-27/result.json)
records the source, payload, driver and media identities. This result
supports [Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52)
and [Aether #246](https://github.com/gonz0w/Aether/issues/246).

The frozen Desktop commit was `d6843ed9c6efc616ec6254c58730b811e4f555b0`,
tree `60d96cbee8bef00c70702a93b1ba11d8d57d9939`. Aether was
`10e6016b0850d8f0840ecf4261a48e47d86028b9`. The Origins manifest
SHA-256 was `04eb0766e3571c305037f34e0640c757b7f8dbf1a6def104c265ec6080072f98`
and the Aether payload receipt was
`08e96a6ab83833f34984f666015b3754d58133201e5628f920d41c6ffddc19d2`.
The manager and FvwmMFL were built together and packaged with refreshed
notices. The installed launch record matched
`02251d9d6d192fb26e8d6c2e958aa108ad5b6f3b33cdc94ac597d10e47cf6fa5`.

An initial host Owner build stopped with `wrong visible grep/cut build
root or profile`. The utility receipts bind their build directories.
The corrected development-profile utility inputs passed the host build
before the guest attempt. The offline graphical Owner used 46,240 of
65,536 code bytes, 2,360 runtime bytes and a measured 19,536 of 65,528
stack bytes. These are cross-link and static measurements.

The private QEMU pair used one emulated CPU, 512 MiB and no network.
Installation passed in 805.8 of 1,500 seconds. The cold session passed
in 78.0 of 180 seconds. The [two-terminal capture](SLATE-QUIT-2026-12-27/windows1.png)
shows both Zsh prompts. The driver opened the root menu, captured the
[Quit item](SLATE-QUIT-2026-12-27/menu1.png), and selected it. FVWM
exited normally and returned to the original serial shell, PID 13,
with status 0 and `proof` still set to `harbor`. The follow-up command
printed `LIVE harbor 13`. The trace recorded seven graphical
reclaims, four serial-owner reclaims and a clean export. QEMU stopped
and was reaped.

This run did not probe the #16 or #18 protocols, private networking,
the stock panel, physical hardware or release acceptance. It does not
replace the separate installed and physical qualification those items
require.
