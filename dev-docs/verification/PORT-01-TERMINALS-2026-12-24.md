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

## Follow-up with the selected Aether XCB frontend

For [the seat handoff](https://github.com/gonz0w/Aether/issues/249),
the same Linux manager and module handled two instances of the Aether
terminal frontend without xterm. No change to the packaged FVWM or
FvwmMFL is indicated by this client check. The Aether transport and
seat still need native verification.

The lead used `userland/experiments/socket-libc` from Aether
`c4dd45045afb8c7178cb84186ab1d59cbff351b2`. The original
`xcb-terminal.c` SHA-256 was
`3ead3f569b90c9d378532e8ced0aee892a16cf773ed33be7cb02e1d89476041a`.
The private Linux copy used `AETHER_DUAL_TERMINAL` and
`AETHER_VT_TERMINAL`, without the separate menu grant loop.
It retained the XCB window creation, key handling, drawing, VT state,
font and event loop. The first compilation rejected three unused
selection helpers. The host build then used the Aether test's
`-Wno-unused-function` exception with GCC 13.3, C11, `-O2 -Wall -Wextra
-Werror`, libxcb and libutil.

The adapter used XCB's Linux display connection in place of the
development socket named `x11` and omitted its poll wrapper. Each
process used Linux `forkpty` in place of the native master operation,
propagated the actual X ID through `WINDOWID`, set `TERM=vt100` and ran
Zsh 5.9.2 with `-f -i +m`. It passed terminal size, acknowledged one
input byte at a time and read at most seven output bytes per call.
It checked normal shell exit before reporting end of stream.
The dual entry requires one argument, with `argv[0]` set to
`aether-terminal` or `aether-terminal-2`. An absolute executable path
as that argument would fail its name check.

The adapted #527 test paced XTEST input at five milliseconds per
character and required the focused client to be last in
`_NET_CLIENT_LIST_STACKING` before typing. Each client requested
260×160 pixels. Both decorated frames measured 274×190.

| Screen | Frame origins | Result |
| --- | --- | --- |
| 320×240 | (0, 0) and (20, 40) | Frames overlap. Raising either window exposed its prompt and output. |
| 1280×800 | (0, 0) and (274, 0) | Both frames fit side by side. |

The two sessions reported `0x600000` on `/dev/pts/0` and `0x800000`
on `/dev/pts/1` at both sizes. After the first exit, the second shell
answered again before exiting normally. The read-only observer saw
the first title twice followed by the second. Both raw streams had
SHA-256 `a3d44256f33fed149a5fef4e700bc035fd5de53c55b2e62629bb034a2c5158b2`
and passed the same Go replay. The lead retained `adapt.py`, `host.h`,
the generated host sources, both sets of logs and three captures per
size under `builddir/port52-terminal/xcb`.

The installed `-c ModulePath` profile does not start FvwmDesktop.
The ordinary desktop's Super+Enter binding sends it a terminal action.
Its controller can select an explicit `FVWM_TERMINAL` executable,
but terminal tools append `-e` and arguments. The dual frontend
above does not implement that interface. Keep the initial two clients
under session-owner admission. The earlier development package path
`/usr/local/bin/aether-terminal` does not select an installed image.
The existing first-boot shell uses an owner-supplied argument record
and a sealed Zsh image. No installed `/bin/zsh` lookup was assumed.

## Visible selection and single observer

For [Aether #246](https://github.com/gonz0w/Aether/issues/246) and
[#249](https://github.com/gonz0w/Aether/issues/249), the
[visible stage check](../../tools/maintenance/AETHER-PACKAGING.md#verify-the-installed-visible-stage)
used the retained single-launch candidate and Aether's private
`zig-out/249-session/pkg`. Both evidence records matched their separate
Origins and pkg-mgr source files byte for byte.

| Record | SHA-256 |
| --- | --- |
| Origins installed visible manifest | `4e74ccd58e2cf833579d45cd0fef4b9d3fd45dd7c952024df4558420c6566955` |
| pkg-mgr installed visible payload | `5c7ed54a62838f80ba9757d2d910ecdbc946c77ef6ed7b93ea06faed3d4cb573` |

All 128 paths, modes and digests matched, including six x86_64
executables and 122 notice files. The retained manager, module and
two notices matched both selections with `verify-pair`. The new command
rejected the old pins against the visible stage without emitting a
report. The earlier four-program stage was unavailable for replay.
The four-program rejection used a unit fixture.

The visible socket owner needs exactly ten endpoints. Xvfb listens
on `/tmp/X0` and serves FVWM and two instances of the terminal. MFL
listens on `/tmp/f` and serves the Go observer. Each connection uses
two ends. The two pending slots at Xvfb can hold both terminals once
the manager connection has been accepted. Starting all three together
can exhaust the queue. The display and PTYs do not add X clients.

Reviewed Aether's `desktop_socket.rs` and the eight ordinary and nine
visible host test results in `249-session/{ordinary,visible}.log`.
The ordinary build keeps six endpoints. The visible test accepted
the manager first, queued both terminals, exchanged data on all four
connections and refused an eleventh endpoint. The tests denied sibling
access and exercised retirement of terminal A while B remained usable.
The host test controls call order. Installed startup must enforce it.

### Compact placement regression

Reused the Linux lab above with the basic XCB frontend from Aether
`5e75e06`, a Linux display connection and forkpty adapter, `TERM=dumb`
and Zsh 5.9.2 with `-f -i +m`. Only one MFL connection was open.
It entered read-only mode before subscribing. The extra XTest client
provided host instrumentation. This scene cannot measure guest socket use.

With only `-c ModulePath …` and no installed `ConfigFvwmDefaults`,
FVWM waited for manual placement. The framebuffer showed an outline
at +160 +120 and neither shell started. The 65-second timeout left
the harness waiting. The lead saved the framebuffer and logs and
stopped the isolated container.

Adding a single manager argument pair in the Linux fixture resolved
the wait and allowed the user to raise each client by clicking it.

```sh
-c 'Style * TileCascadePlacement, ClickToFocus'
```

On the 320×240 display the decorated frames measured 274×190 at
(0, 0) and (20, 40). Left clicks at (90, 38) and (106, 202) reached
exposed client areas in this run. Check actual geometry and stacking
before choosing points. Keyboard focus and the topmost window matched
after each switch. Window 0x600000 used /dev/pts/0 and 0x800000 used
/dev/pts/1. Both produced the expected output and exited zero. The
second shell produced another result after the first closed. The
basic renderer showed fragments of bracketed-paste escape sequences
around the commands. Clean prompt rendering remains open.

The lead retained the first capture under
`builddir/port52-terminal/visible/compact` and the corrected run under
`visible/auto` with `visible/auto.log`. Aether paused before the guest
at the placement finding. The proposed argument pair is confined to
the host test. Installed arguments, input, PTYs, rendering, shutdown
and cold export remain unverified for this selection.

## Bracketed-paste display follow-up

[Desktop #530](https://github.com/gonz0w/aether-desktop/issues/530)
reproduced the problem with the C11 state test against the source from
`2e33218b5`. The first line differed from the expected `zsh% print ok`
because the renderer discarded ESC and displayed the following bytes.
The PTY returns at most seven bytes per read. Each eight-byte mode switch
therefore crosses a read boundary.

The terminal now recognizes ESC followed by `[?2004h` or `[?2004l`
without drawing it or moving the cursor. It retains a partial match
across reads and resize in that terminal. On mismatch it sends the
prefix through the existing renderer and checks the next byte for a
new ESC. Plain text containing `[?2004h` still appears. This change
does not implement clipboard transfer or general VT support.

The same test passed after the change with `cc -std=c11 -Wall -Wextra
-Werror`. The offline Linux replay reused the compact fixture above
and the same host adapter with the updated state header. Both windows
received focus and rose on click. Zsh 5.9.2 ran on /dev/pts/0 and
/dev/pts/1. Both exited zero. The second produced survivor output
after the first exited. No unexpected X errors were recorded.

The two shell captures and the survivor capture under
`builddir/port52-terminal/paste/auto` show prompts without the mode
fragments. The narrow view displays only the tail of long command
lines. This Linux check leaves the installed selection pinned to
[Desktop #531](https://github.com/gonz0w/aether-desktop/pull/531).
It does not qualify a new terminal package or guest.

## Revised stage and packed manager record

[Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52) and
[#530](https://github.com/gonz0w/aether-desktop/issues/530) verified
the [Origins #53](https://github.com/gonz0w/Aether-origins/issues/53)
selection for [Aether #246](https://github.com/gonz0w/Aether/issues/246)
and [#249](https://github.com/gonz0w/Aether/issues/249). This host-only
check followed two earlier preflight stops involving a scratch directory
and shell parsing of a Git reference. Neither produced a launch record.
Cam authorized staging and record verification independently of the
remaining OS build.

The Desktop checkout had no tracked differences from
`2e33218b5d92f0536dcf85307ea91d6a11e504c0` and matched its tree
`4c3b6b54f1663535eef74b0e5fbde1654d0a1de4`. Origins supplied the
visible selection at `773f18e7b2978ae1ec176b579281e6baa8bfcb2a`.
Aether supplied `visible-pkg` and the actual sys-init `manager.bin`
from `userland/build/visible249.09T5cHJ1`. The lead ran both
[verification commands](../../tools/maintenance/AETHER-PACKAGING.md#verify-the-installed-visible-stage)
before releasing the temporary stage for cleanup.

| Input | SHA-256 |
| --- | --- |
| Origins visible manifest | `6d7c6d9afaa0de36e5b7f63472b611a53056714b15553ce3d02a1c04b587cb46` |
| pkg-mgr payload receipt | `efbd0eea7f1d682089500313b1fed682142da1bbd21beb540facbb659663997c` |
| Desktop manager argument file | `9e2e8466b558568a0f395e4d14405dd39a2040bcd3f61f0a446ceb9d86dc872a` |
| sys-init packed record | `0036e382511b95dce8243e420259891df5157046b8d645932ab52e2992fb3e38` |

Both staged records matched their independent source files byte for
byte. The v2 stage check passed all 129 files across six packages.
The six executable rows and the four retained Desktop rows matched
the earlier report exactly. The `aether-desktop` package supplied
`/usr/local/share/fvwm3/aether-visible-manager.argv` with mode `0644`.
Its 118 bytes matched the Desktop file.

The v1 launch check matched all 512 bytes, including seven arguments,
three environment entries, offsets, terminators and zero padding.
The second `-c` follows the module path and passes
`Style * TileCascadePlacement, ClickToFocus` as one argument.
There is no additional module startup command.

The lead retained `selection-v2.json`, `record-v1.json` and
`manager-v1.bin` under `builddir/port52-visible`. This check verifies
the host handoff. The selection still uses the terminal from #531.
It excludes the separate #532 renderer correction. No guest ran and
no installed display, input, shell or shutdown result follows from it.
