# Linux session checkpoint for #52 and #5

**Partial.** Codex tested the #500 transition through #733 at
`b863f3c416225477d0de23c100dfa789970ad34c`. Only the
[desktop fixture](../../tests/live_x/desktop_live.py) changed between runs.
The [tracker](../PROJECT-TRACKER.md#linux-session-checkpoint--52-and-5)
keeps this checkpoint open.

## Passed

- The standard DESTDIR entry passed [check_session_entry.py](../../tests/check_session_entry.py).
  The visible Aether Desktop entry retained the FVWM3 and FVWM IDs,
  executable launcher and byte-identical icon. Entry SHA-256 was
  `9747607a56226fc680785df661b4796f1cd17a38bcf7cac9e9ecb0891cdab810`.
- Standalone capture produced two distinct private PNGs per depth at
  16, 24 and 30 bits. RGB, argument, display, indexed visual and failed
  write checks passed, including preservation of existing files.
- The staged session saved `Aether-Desktop-20261231-172504-6JnssC.png`.
  The copied image SHA-256 was
  `2cc0181efc866f3f1c2cf328e49a8d2179fc3bb243f179bd718a45a77b766a54`.
  Installed utilities, simulated power and lock peers, controller restart
  without power replay and logout passed. The same locker survived both
  retirements and was reaped. Core exit was zero with no observer X errors
  or cleanup errors.
- A separate temper_product inspection found readable panel labels and
  complete locker failure text and Dismiss controls in Slate dark, Dune
  light and the classic large Grove view. The latter used more pixelated
  type. Stills establish neither focus behavior nor real locker protection.

## Desktop baseline stopped

1. The initial check saw 23 choices and expected 58. The all-settings
   query includes four separate pages. The [editor](../../bin/FvwmPrompt/internal/desktopsettings/ui.go)
   opens an eleven-field appearance draft. The corrected test checks its
   exact keys and derives the choice count from their metadata.
2. Grouped apply, defaults, cancel, stale draft, reload and restart passed.
   Explicit opacity rollback then timed out after five seconds.
3. The diagnostic run reproduced the timeout. After opening the launcher
   at 70%, dismissing it and sending Escape to the preview, the dialog
   closed but the final query still read 70% against a 94% baseline.
   Visual inspection confirmed the notice “Preview refused; inspect
   current appearance before retrying.” The timeout PNG SHA-256 was
   `a493e19112286656f4054e28f872373150ab3c9729ac14554864df7d0e216842`.
   No unexpected X errors were recorded.

Stop here. The [controller](../../bin/FvwmPrompt/internal/desktopcontroller/preview.go)
uses that notice for a refused request. It does not identify the cause.
Before resuming, plan a focused observation of the rejected operation,
reply and appearance generation across launcher mapping and dismissal.
Retain the original restoration requirement. The fixture update to use
the current F5 effects chooser and schema 12 remains unexecuted, as do
the later build-tree screenshot and theme checks. No display-manager
selection, native Aether, hardware or release qualification is claimed.

## Reproduction and retention

Offline Ubuntu 24.04.5 ARM64, GCC 13.3, Go 1.27.2, Meson 1.9.1.
[ci_png.py](../../tools/maintenance/ci_png.py) verified the cached
1.6.59 input, passed 36 upstream tests and verified the build and
installed core and SVG worker loaders. Use its prefix for pkg-config
and the loader. From /tmp/work with the source in src, configure with

```sh
meson setup off src --prefix=/usr/local --wrap-mode=nodownload \
  -Dauto_features=disabled -Dlive-x-tests=true -Dsession-dbus=enabled \
  -Dfreetype=enabled -Dxrender=enabled -Dxfixes=enabled -Dxcursor=enabled \
  -Dbidi=enabled -Diconv=enabled -Dnls=enabled -Dpng=enabled -Dsvg=enabled
```

Build the Ninja outputs in Meson's install list with two jobs. Exclude
configure-time copies such as Module.pm from Ninja targets. Then run

```sh
stage="$PWD/off/install-stage"
DESTDIR="$stage" meson install -C off --no-rebuild
python3 src/tools/maintenance/ci_png.py verify --output png --build-directory "$PWD/off"
python3 src/tests/check_session_entry.py "$stage"
meson test -C off --no-rebuild -j1 --print-errorlogs desktop-capture-xvfb desktop-baseline-xvfb
timeout 180 python3 -B src/tests/live_x/desktop_session_live.py \
  --prefix "$stage/usr/local" --version 1.1.6 --artifacts-dir "$PWD/session"
```

Only the baseline was repeated. Codex retired the isolated lab after
checking its sole sleep process, empty mount list, 730,652 KiB tmpfs
usage and 20,480-byte writable layer. Removed the duplicate verified
tar. Shared host free space moved from 690,072,928 to 690,150,236 KiB.
Codex holds 1,060 KiB in /private/tmp/desktop52-ui for refusal diagnosis
and review. Reassess by 2027-01-06 and retire after diagnosis and review.
