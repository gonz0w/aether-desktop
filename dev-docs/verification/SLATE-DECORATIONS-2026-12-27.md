# Visible Slate controls on Linux

[Desktop #541](https://github.com/gonz0w/aether-desktop/issues/541)
needs a recognizable active terminal on the first visible boot.
The [candidate](../../tools/maintenance/AETHER-PACKAGING.md#preview-visible-decorations)
uses flat vector buttons and changes both the title and the border on focus.

| First click | Second click | Later active-title override |
| --- | --- | --- |
| ![First terminal focused](SLATE-FOCUS-1.png) | ![Second terminal focused](SLATE-FOCUS-2.png) | ![Custom active title](SLATE-OVERRIDE.png) |

The compact 320×240 Xvfb screen placed both 268×196 frames automatically
at (0, 0) and (20, 40). The client clicked at (106, 38) rose above the
second one. Clicking (90, 210) raised and focused the second client.
Each Zsh 5.9.2 shell returned its own window ID and PTY. The remaining
shell still worked after the first exited. A later explicit command
`Colorset 2 fg white, bg #883366` replaced the active title background.
This tests override order. The fixture does not source a personal file.

## Reproduction and limits

Use the [#53 final archive](R1-OFFLINE-2026-12-27.json) at `e2809897a`.
The relevant core, library, module and stock config sources matched
`6cfa3dfb5`. Use the same offline arm64 Linux image, two CPUs and 3 GiB.
Start with an empty isolated prefix in the disposable container.

```sh
meson setup out src --prefix=/usr/local --libexecdir=libexec \
    -Dauto_features=disabled -Dmandoc=false -Dhtmldoc=false \
    -Dfreetype=enabled -Dxrender=enabled -Dxfixes=enabled \
    -Dxcursor=enabled --wrap-mode=nodownload
ninja -C out -j2 fvwm3 modules/FvwmMFL/FvwmMFL
```

Stage the manager and FvwmMFL at the proposed paths. Use the
[compact #530 terminal adapter](PORT-01-TERMINALS-2026-12-24.md#bracketed-paste-display-follow-up)
with the candidate file and arguments. Substitute the private display,
user and socket directories. Exercise stock first, then append the
override with another `-c`. Keep the MFL observer read-only.
In a separate control run, click 18 pixels below the frame top and
46 pixels from the right edge for maximize and restore, recomputing
geometry between clicks. The frame reached 320×240 and restored to
its original bounds. Click 74 pixels from the right for minimize.
WM_STATE became Iconic. A separate test connection sent
`WindowId <id> Iconify off`. After Normal state and focus returned,
clicking 18 pixels from the right closed the terminal. Its exit was
zero and its peer accepted input. No unexpected observer X errors.

| Linux input | SHA-256 |
| --- | --- |
| Manager | `545f899c764ed0c14a93b51982608617cb6728e667325d7bb1a598ddce088a95` |
| FvwmMFL | `a65b883ecf33a90e1f19f1ebeea888a03f5476479dd813070b772a81a52566d6` |
| Terminal adapter | `c492de4dc6354cd946c52c5e6bd00231df4f05f30488a8137fbe7d46426e3817` |
| Zsh | `b21be9cad9d25c58461731ed4643560af6984701d7f5d298205c6bbeb2719df3` |

A separate v1 xterm baseline kept focus on the first window after the
second click. Spacing clicks 350 ms apart did not resolve it. The
unchanged baseline used no candidate file. Keep this limitation separate
from the Aether Terminal adapter result. The first control run timed out
waiting for an unsubscribed Echo. Subscribing before the command fixed
the fixture. The extra connection gives no installed endpoint evidence.

Host Zig 0.16.0 checked the generated 512 bytes using Aether
[`queryArguments`](https://github.com/gonz0w/Aether/blob/4804bb5318d467ccf11d4fcbe123f3cb2392d1e2/kernel/native_launch.zig#L47).
The initial parser copy lacked two role imports. With native_elf and
both corresponding arch/x86_64 role files from the same tree, it
accepted nine arguments, three environment values and 231 string
bytes. Setting reserved byte 76 to one failed with InvalidLaunch.
Record SHA-256 was `02251d9d6d192fb26e8d6c2e958aa108ad5b6f3b33cdc94ac597d10e47cf6fa5`.

Origins and Aether still need to select the fragment and arguments
together and verify the installed receipt. Check focus, buttons,
trusted personal settings and the headless control on x86_64 Aether
before closing #541. No guest ran here.
