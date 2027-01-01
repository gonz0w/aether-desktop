# Stock Go panel and worker startup

[Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52) on
e513bc673 with this change. The [stock C and data build](STOCK-SLATE-2027-01-01.md)
still lacks two native Go executables. This exercise used Linux arm64
with Go 1.27.2, offline vendored dependencies and CGO disabled.

## Worker and panel

The previous fvwm-desktop-worker exited 1 with "unsupported system"
for `{"operation":"status","system":"Aether","version":1}`.
The same stdin request now returns version 1 with null CPU, memory and
battery and network "Unavailable". The panel selects Aether on the
aether GOOS path. It never needs to select a Linux status backend
to tell whether the helper responded. Volume and direct power requests
for Aether still fail. An owned session retains its own policy.

Build ./cmd/fvwmdesktop and ./cmd/fvwmdesktopworker from bin/FvwmPrompt
as FvwmDesktop and fvwm-desktop-worker. All eight independent
[pipe tests](../../tests/test_desktop_worker.py) passed with
FVWM_DESKTOP_CONTROLLER and FVWM_DESKTOP_WORKER pointing to those
binaries. The new control waits for both a desktop entry in the launcher
and CPU and RAM status, beyond the initial menu and startup marker.

For the Aether selection control, generate the [stock data stage](../../tools/maintenance/AETHER-PACKAGING.md#stage-stock-slate-configuration-and-artwork).
Both the plan and data receipt matched #759. In a private copy of
cmd/fvwmdesktop/main.go, replace only `switch runtime.GOOS` with
`switch "aether"` and omit the unused runtime import. Use go build
with a temporary -overlay mapping this copy over the entry file.
Put both Linux programs in the staged usr/local/libexec/fvwm3/1.1.6.
Set FVWM_DATADIR to the staged usr/local/share/fvwm3, set
FVWM_DESKTOP_CONTROLLER to the staged panel and remove the test
FVWM_DESKTOP_ROOT and FVWM_DESKTOP_WORKER overrides.

The startup peer observed StartupWitness in SlateLauncherMenu,
`CPU --  RAM --`, `Network: Unavailable` and a disabled sound row.
No volume command was offered. The panel found the adjacent worker.
The peer supplied module packets, including a fragmented end of
configuration. This checks generated commands, without rendering X.
The Linux control binary hashes were

- FvwmDesktop with the selector overlay
  `34dd5732963e26da71f70d010ef079a85e143ca22efaa0cb1af32fd0fa656f21`
- fvwm-desktop-worker
  `cad05a51f2a59723c07cb49a4fb4f003a786ff76858df6349ddc230b7947eee9`

## Native port boundary

From bin/FvwmPrompt with Go 1.27.2 on macOS arm64, run
`GOARCH=amd64 go tool compile -S -o startup.o internal/desktopstart/request.go`
with a private output path. The first recognition routine referenced
runtime.morestack_noctxt. The final fixed-request routines compile
without stack growth, with three calls to runtime.memequal and no
other call relocations. This is an amd64 object check. It does not
establish Aether linking, ABI compatibility or execution.

[Aether #411](https://github.com/gonz0w/Aether/issues/411) still needs
the runtime for the full Go programs. The panel needs nonblocking
module pipes, timers, palette and settings access, worker creation,
two-way I/O and child reaping. The worker needs process group isolation,
application directory access and a bounded reply. Keep installed
launch and recovery with [Aether #246](https://github.com/gonz0w/Aether/issues/246).
