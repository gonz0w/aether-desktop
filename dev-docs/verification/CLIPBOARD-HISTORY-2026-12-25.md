# Clipboard history controls on Linux ARM64

This shared Desktop checkpoint covers [#62](https://github.com/gonz0w/aether-desktop/issues/62)
and [#71](https://github.com/gonz0w/aether-desktop/issues/71) after
PR542–544, with History limits added on top of `fa027ba4b`.
The [controller](../../bin/FvwmPrompt/internal/desktopcontroller/clipboard_view.go)
and [live walkthrough](../../tests/live_x/native_control_continuity_live.py)
had SHA-256 prefixes `25eecf45` and `483183a3`. The lead compared the
five changed Go, Python and manual files with the Linux copies by hash.

## What passed

- In each of Slate dark, Dune light and Classic large, the real controller
  and Form displayed the captured text item's identifier, format, size
  and pin state. F6 showed one Text match, then no PNG matches. The
  filtered list hid Clear. The empty result offered no row actions.
- From the empty PNG filter, F11 displayed 32 slots, 32,768 bytes across
  one item's formats, 1,048,576 total payload bytes and a ten-minute
  maximum window. Escape restored the filtered list. F7 returned the
  original row. The independent owner observation matched the starting
  items. The controller tests also checked non-default limits, an
  unsigned maximum window, exact focused row, stale callbacks and
  refusal of actions from the read-only view.
- The keyboard walkthrough exercised empty-page navigation, stale
  callback refusal, pin, unpin, remove, clear cancellation and
  confirmation, lock refusal, unavailable state and caller focus
  recovery. Eight repeated F9 presses left history and the mutation
  count unchanged. The session fixture recorded a single status,
  capabilities and list sequence for the final CLI observation.
- Direct AT-SPI queries checked accessible controls and list children.
  The bus warned that the optional cache was unavailable. No screen
  reader was run. Product review inspected all twelve final captures.
  At the tested size the controls and filter counts fit all three
  profiles. The unfiltered list gives the page count without an All
  label. The unrelated test caller's title was truncated.
- The [independent action test](../../tests/live_x/clipboard_actions_live.py)
  reused slot zero with masks 7, 6 and 7. Stale actions were refused,
  locked metadata was blocked and the child exited cleanly.
- Both modified manuals rendered with Asciidoctor. macOS ARM64 Go
  tests and vet passed for the scoped clients and policy. Linux Go race
  checks passed for the controller, clipboard, CLI, session service and
  owner using `Clipboard|PageValidation|ConfiguredPage|Metadata|ListEnd`.
  No native C ownership change required a new sanitizer run.

## Reproduction and limits

Use the local offline `fvwm-x-local/text-atspi:20261129-ready` Docker
image (`4c888f9e`), Ubuntu 24.04.5, two CPUs and 3 GiB RAM. The initial
Podman lookup had no image. The first Docker invocation repeated its
sleep entry point. Both were retired. Use the unprivileged account, a
copy of the image's Go 1.27.2 SDK, vendor mode, system Python for GI
and Meson 1.7.0 from the image's virtual environment. Use a separate
`out71` directory because `build` is a source file. Meson refused
system libpng 1.6.43. The [offline helper](../../tools/maintenance/ci_png.py)
verified and built cached 1.6.59. Select its prefix for pkg-config and
the loader. GCC 13.3 reported existing initializer warnings.

Use `--wrap-mode=nodownload -Dauto_features=disabled -Dlive-x-tests=true`
with session-dbus, freetype, xrender, xfixes, xcursor, bidi, iconv, nls
and png enabled. Build fvwm3, FvwmForm, FvwmMFL, FvwmDesktop,
fvwm-desktop-worker, fvwm-clipboard, fvwm-desktop-capture and
fvwm-clipboard-capture. From bin/FvwmPrompt build the fixture with
`go test -mod=vendor -c -o ../../out71/clipboard.test ./internal/clipboard`.
Run the following from the repository root, with core dumps disabled.

```sh
set -- --clipboard-fixture out71/clipboard.test \
  --clipboard-capture out71/bin/fvwm-clipboard-capture \
  --clipboard-cli out71/bin/FvwmPrompt/fvwm-clipboard
timeout 120 /usr/bin/python3 -B tests/live_x/clipboard_actions_live.py "$@"
timeout 210 /usr/bin/python3 -B tests/live_x/native_control_continuity_live.py \
  --build out71 --atspi --clipboard "$@" --artifacts-dir shared71 \
  --profiles slate-dark dune-light classic-large
```

The first walkthrough captured only the list and limits. The final
driver also captured both filters and checked unchanged items. The
lead verified the exported receipts under `builddir/clipboard71` before
removing the disposable container. SHA-256 prefixes are `8b76d169`
(Slate), `7e3131ad` (Dune) and `a06232df` (Classic). The controller
binary was `3da8c2ed`, Form `d405d4f8` and native capture `ffb386fe`.

The test uses an isolated Xvfb, native child and private typed session
fixture. Installed capture stays disabled. Actual OS lock and unlock,
installed Aether rendering, configured source exclusions and broader
retention qualification remain open.
