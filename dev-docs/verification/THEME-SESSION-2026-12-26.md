# Session explanations and disabled rows, December 26

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
follows up both findings from the [Linux matrix](THEME-LINUX-2026-12-26.md).
With no session owner, the panel explains why power actions are
unavailable and says “Session request unavailable. Apps still run.”
The menu and panel share short display reasons. The provider still
supplies the full reason for permission and confirmation checks.

In high contrast the shipped menu uses the same foreground for
enabled and disabled rows. At layout time the core reserves space
before the first column of explicitly greyed labels with matching
foregrounds and a font at least eight pixels tall. The box and cross
use the label ink. They leave the label and keyboard bindings intact.

![Unavailable Session](../../doc/screenshots/theme-session/dune-light-compact-opaque-session-panel.png)
![High contrast Session](../../doc/screenshots/theme-session/ink-dark-compact-high-session-menu.png)

## Reproduction

Use the [offline Linux arm64 setup](THEME-CONTROLS-2026-12-26.md#reproduction)
on this change over `c5a898a05`. Start with the normal in-tree targets
and a fresh artifact directory.

```sh
ninja -j2 -C out75 fvwm3 bin/FvwmPrompt/FvwmDesktop
(cd bin/FvwmPrompt && go test -mod=vendor -count=1 \
  -run 'Session|Power|MenuLocaliz|WorkerLoss|Binding' ./internal/desktopcontroller)
meson test -C out75 -j1 --print-errorlogs \
  menu-interaction-xvfb theme-menu-xvfb theme-gestures-xvfb
python3 tests/live_x/native_surface_acceptance_live.py --theme-matrix \
  --build out75 --artifacts-dir matrix2 --surfaces bar
```

The focused Go tests passed. All three menu suites passed after
correcting the interaction observer. Its initial timeout missed the
timing Echo tags because source provenance preceded each message.
The shared parser recognizes both forms. The initial navigation
probe timed out on Poweroff when sampling a single pixel at text
height. The final probe samples the padding above the lettering.
The prior unmarked Ink high contrast capture failed the new box check
as expected.

## Results and limits

All 48 profiles passed with the same settings as the previous run.
The [manifest](../../doc/screenshots/theme-session/manifest.json)
records tested inputs, accessible labels, zero-based action rows
excluding the title and hashes verified against all 192 frames.
The 32 normal Session menus matched their prior PNGs byte for byte.
All 16 high contrast menus showed complete boxed crosses on Lock,
Suspend and Probe power provider only. Down from Home reached
Settings, Poweroff, Reboot and Log out. Up retraced that path and
Escape restored bar focus. No session operation was invoked.

All 48 panels changed. Direct AT-SPI reads returned the same complete
labels across the matrix. No unexpected observer X errors or surviving
fixture children were recorded. The accessibility bus still warned
about absent cache support and a deprecated action method. This checks
the bar and Session in private Xvfb displays. It leaves screen-reader
speech, real provider operations, physical displays, compositing and
installed Aether qualification open. Keep #52 pinned at `2e33218b`.
