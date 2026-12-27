# Two-terminal Slate session on Aether, December 27

Desktop [#52](https://github.com/gonz0w/aether-desktop/issues/52) and
[#541](https://github.com/gonz0w/aether-desktop/issues/541) track installed
integration. This development profile starts FVWM with two Aether
Terminals and no personal settings. It leaves the previous visible and
headless profiles, personal VM pins and release defaults unchanged.

[Observed inputs and results](SLATE-AETHER-2026-12-27.json) bind the
screenshots, stopped-disk digests and serial logs to this pair. The
merged Aether commit `da64b077d1cc4902411a7cba33bc5f77d814ae9a`
has the same tree as the guest source. Screenshot state lists the
upper frame first. A null title means the raised frame obscured it.

## Reproduce the selection

1. Use [Desktop #638](https://github.com/gonz0w/aether-desktop/pull/638)
   at `563e0a220ae6faac5cd05d46c9ec9d6bb7598bbf`, tree
   `7253ef2ab657b7815491a032379f8f0b47b46adf`. Follow the
   [Slate process build](../../tools/maintenance/AETHER-PACKAGING.md#build-and-verify-the-slate-manager).
   Rebuilding from merged main reproduced the manager and FvwmMFL.
   The process reads a compiled copy of the exact installed fragment.
   Changing that file alone cannot change the running style.
2. Combine [Origins #80](https://github.com/gonz0w/Aether-origins/pull/80)
   at `7d57ee8094c4cc9bf81fc1e7993af4e73614f042` with
   [Aether #580](https://github.com/gonz0w/Aether/pull/580) reviewed at
   `22aa5d61d46aa571c37e59af844f312dcb14fb39`, tree
   `6af54fd9a15fee59f1bcc689756a15018288c427`. Follow the
   [OS stage instructions](https://github.com/gonz0w/Aether/blob/22aa5d61d46aa571c37e59af844f312dcb14fb39/docs/NATIVE-DESKTOP.md#two-terminal-slate-development-session).
   The stage verified six packages, 131 files and nine arguments in
   the 512-byte record. The package snapshot includes 159 files.
3. Freeze the current OS owner and both images together. Rebuild when
   the PTY implementation changes, as it did in Aether #579. Use a new
   reviewed offline pair and a fresh disk. Require clean export and
   a stopped seed before cold boot. Never reuse claimed media.

| Input | SHA-256 |
| --- | --- |
| fvwm3 | `3cc5a999f502cfd0a085beb3b07356704b36a4414bd273df41ef5c1e65fe9d2e` |
| FvwmMFL | `f408c1c22c39baace374a59e5547dbbf044d663dd15a0f880d5821c9b5ca879c` |
| Launch record | `02251d9d6d192fb26e8d6c2e958aa108ad5b6f3b33cdc94ac597d10e47cf6fa5` |
| Snapshot | `dbd93860648642012634a78abd21638038470a19ff742a145576a3496cdc7500` |
| Offline pair | `d32965b1d9869f3c2181050790f1cf7d5220863e86f41068281e07c6924f035c` |

## First launch

The offline x86_64 Aether guest used 512 MiB of RAM. The seed passed
in 878.90 seconds. Cold boot used the exported disk with SHA-256
`fecf93acea2950e88f5ac1c76132831dc7fb5059cb5f8ad08ed081c3c8038656`.
Serial Zsh PID 13 set a shell-local variable before launching the desktop.

![Slate title bars and both Zsh prompts](SLATE-AETHER-START.png)

The 320×240 display placed two 268×196 frames at (0, 0) and (20, 40).
The full 800×600 scanout shows the doubled display and its margins.
The lower frame overlaps the upper one, leaving both title bars and
prompts visible. Each title has menu, minimize, maximize and close
controls. Choosing Quit in the root menu returned status 0 to the same
serial shell. The local variable survived.

## Same-boot relaunch and input

The harness queued a stray z with no graphical session running. The
next launch acknowledged the keyboard and mouse. Both initial captures
had the same RGB digest. The observer matched the rendered titles to
the two PTY slots before sending input. A click at (90, 210) selected
the lower terminal. A click at (106, 38) raised the upper terminal.

| PTY 5 returned blue | PTY 7 returned red |
| --- | --- |
| ![Lower terminal with blue and a fresh prompt](SLATE-AETHER-BLUE.png) | ![Upper terminal with red and a fresh prompt](SLATE-AETHER-RED.png) |

The active title and border moved together from the lower frame to
the upper frame. Active samples were `#26343d` and `#63b7bb`. Inactive
samples were `#202a31` and `#536570`. Both shells displayed fresh prompts.
The second root-menu Quit also returned `BACK 0 13 harbor`. A serial
command confirmed `LIVE harbor 13` after each return.

Serial exit, all 20 process outcomes, cleanup, export and QEMU stop
passed. The cold trial took 153.13 seconds of its 180-second budget.
The stopped disk SHA-256 was
`a521bf13e760d9fd5f858f4bfebb6be224dd0e000019712c459154c4ebbd07b2`.

Keep #541 open. The [Linux checks](SLATE-DECORATIONS-2026-12-27.md)
cover maximize, restore, iconify, close and an explicit later override.
This guest checked focus and Quit. It did not exercise those title
buttons, read a trusted personal file or repeat the headless boot.
Keep #52 open for the broader installed runtime and release checks.
This result applies to the frozen revisions above, before Desktop
PRs #639 and #640.
