# Two graphical Zsh sessions on Linux

[Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52) passed
the [two-terminal check](../../tools/maintenance/AETHER-PACKAGING.md#check-two-graphical-zsh-sessions-on-linux)
at both sizes. This is Linux development evidence for
[Aether #246](https://github.com/gonz0w/Aether/issues/246).

## What ran

The lab used an offline Ubuntu 24.04 arm64 container on LinuxKit
6.12.76, GCC 13.3, Meson 1.9.1 and Go 1.27.2. FVWM and FvwmMFL came
from Desktop `f4993856b28f148dc83011eacf3b733ce2927c11`.
The first build failed at `strncasecmp` in Flocale.c. On the macOS
mount, `libs/Strings.h` also matched `strings.h`. The same archive
on a case-sensitive Linux filesystem completed all 206 build steps.
The private prefix was `/work/local` with `libexec` under it. Automatic
features, manuals and HTML were disabled. FreeType, Xrender, Xfixes
and Xcursor were enabled. The test ran the built manager directly
and placed FvwmMFL in the compiled module directory.

Zsh 5.9.2 used Aether's pinned source archive with SHA-256
`36fa734374b44783582cec09bcd67822e2f992c779ec1624ab5596df078d2f81`.
The Linux build disabled dynamic modules, GDBM and PCRE. Each xterm
started Zsh with `-f -i`. Xvfb warned about the non-root socket directory
and unresolved extra XF86 keysyms. Both displays opened and all tested
keys reached the expected PTYs. No observer X errors were recorded.

## Results

The final runs used Xvfb's built-in fonts and one manager-launched
FvwmMFL. A separate control connection focused and raised the windows.
The observer entered read-only mode before subscribing to `window_name`.
Its first two records named the same window. The third identified the
second terminal. Both clients appeared in the root client list with
normal WM state. The viewable frames included the title bars and borders.

| Screen | First frame (x, y, width, height) | Second frame |
| --- | --- | --- |
| 1280×800 | 40, 80, 378, 242 | 660, 80, 378, 242 |
| 320×240 | 8, 3, 294, 112 | 8, 123, 294, 112 |

In both runs the shell outputs identified Zsh 5.9.2, window
`0x60000c` on `/dev/pts/0` and `0x80000c` on `/dev/pts/1`.
XTEST supplied keyboard events. The shells ran `print` and `tee`.
Visual inspection confirmed both titles, outputs and fresh prompts
without overlap or clipping. The compact view wrapped the commands.
After the first exit the second shell answered again on the same PTY
and X ID. Both xterms exited zero, both windows retired and FVWM
exited zero after Quit. The stills precede those exits.

The lead retained the two runs under `builddir/port52-terminal` in
`desktop` and `compact`. The exact event streams shared SHA-256
`6266c4e341edb5dac1e626e3ebace9b7826d882ab9e57c4cce5bf60eaca7335c`.
For each stream the lead used the standalone Go host suite from
Aether `db4e3e984813330749ae5e4898731535c453e277` under
`userland/experiments/go-runtime/mfl/standalone`. Following its
dual-terminal build, the copies of client.go and client_test.go used
`Aether Terminal 2` in place of `Aether Status` and the runtime came
from host.go.in. A fifth test set `runtime.Fail = false`, loaded the
unmodified event bytes into `runtime.Input` and required `windowPair()`
to return zero with no remaining input. All five tests passed with
Go 1.27.4 on macOS arm64. This checks parser interoperability offline.

## Native handoff

The installed service selection still packages four programs.
In Aether `db4e3e9`, the desktop socket owner admits only FVWM to
`/tmp/X0`. The X11 and module listeners and their two connections
use all six endpoints while Go is connected. The installed Go client
finishes after the four replies. It does not observe the two titles.
Keep the package selection and access rules intact until Aether
selects the graphical clients and their resources. Native acceptance
still needs the display and input path, terminal and PTY ownership,
foreground Zsh, persistence and return to serial.
