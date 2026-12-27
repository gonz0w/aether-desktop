# Desktop #18 — fullscreen and client protocols on Linux

[Observations and SHA-256 inputs](EWMH-FULLSCREEN-2026-12-27.json)
for the [protocol register](STANDARDS-2026-10-21-PROTOCOL-REQUIREMENTS.md).
The [root publication checks](VERIFICATION-2026-10-21-DESKTOP-PUBLICATION.md)
and [W06/W07 panel checks](EWMH-PARTIAL-2026-12-27.md) remain separate
evidence for their recorded cases.

## Observations

- W08 follows the [EWMH monitor request](https://specifications.freedesktop.org/wm-spec/latest/ar01s06.html)
  with four edge indices and a source. Xorg dummy reported primary
  index 0 on the right and index 1 on the left through Xinerama.
  The client measured a 3200×1080 span, 1280×1024 retarget, return to
  both and restoration. Removing the right output cleared the selection
  and left fullscreen on 1920×1080. This checks server ordering on that
  layout only. Physical hotplug and other server mappings remain open.
- W03 covers the exercised state, activation and monitor requests.
  Invalid selections preserved the valid span. Duplicate state atoms
  and repeated fullscreen adds did not overwrite saved state.
- W01 checked actual translated coordinates on three clients. Extents
  changed from 7/7/26/7 to 2/2/2/2 after restyling.
- W04/W11 used ClickToFocus, activation, X input focus, active-window
  publication and timestamped take-focus offers across four input
  models. Request time remains advisory. This establishes neither stale
  timestamp rejection nor focus theft prevention.
- W12 checked icon geometry, Normal and Iconic states, withdrawal,
  remapping, dead-target recovery and restart adoption.
- W02/W05/W09/W10 remain unselected. Inventory checked non-advertisement
  of user time and its window, ping, sync request and frame requests.
  Wider protocol semantics and installed x86_64 Aether remain open.

## Repairs and limits

The first dual-output probe saw a 1920-wide frame after retargeting
back to the span. Monitor reassignment now preserves the selected
rectangle. A maximized entry then restored directly to 200×120.
The exit path now preserves maximized dimensions and offsets until
unmaximize. Both transitions passed in the final client check.

26 of 27 Meson checks passed together. The startup fixture still
expected three batches. After accounting for the existing four startup
names it also expected eight selection atoms. Checking the ninth
manager acknowledgment explicitly gave a focused pass with zero normal
and four injected fallback calls. No production startup change.
The manual rendered with Asciidoctor. The standalone policy passed
ASan and UBSan. This Ubuntu 24.04 arm64 Linux lab supplies no native
x86_64 sanitizer, installed session or physical display qualification.

## Reproduction

Use the [Linux lab](THEME-CONTROLS-2026-12-26.md#reproduction) with
Xvfb, Xorg dummy, xrandr and test-side libXinerama.so.1. Configure
from a clean tree, or reconfigure after adding the new targets.

```sh
meson setup out18 --prefix=/tmp/desktop/stage --wrap-mode=nodownload -Dauto_features=disabled -Dlive-x-tests=true -Dsession-dbus=enabled -Dfreetype=enabled -Dxrender=enabled -Dxfixes=enabled -Dxcursor=enabled -Dbidi=enabled -Diconv=enabled -Dnls=enabled -Dpng=disabled
ninja -j2 -C out18 fvwm3 modules/FvwmMFL/FvwmMFL
asciidoctor -b manpage -o /tmp/fvwm3.1 doc/fvwm3.adoc
grep '_NET_WM_FULLSCREEN_MONITORS' /tmp/fvwm3.1
meson test -C out18 -j1 --print-errorlogs ewmh-fullscreen-policy \
  ewmh-fullscreen-linux ewmh-focus-linux ewmh-inventory-xvfb ewmh-state-xvfb \
  ewmh-state-policy ewmh-desktop-policy ewmh-workarea-policy property-policy \
  atom-batch atom-batch-xvfb icccm-size-hints monitor-topology \
  monitor-ownership fscreen-topology-adapter topology-event-adapter \
  topology-refresh-policy topology-xvfb geometry-transition \
  geometry-transition-xorg-dummy desktop-publication-count-xvfb \
  desktop-publication-current-xvfb desktop-publication-arrays-xvfb \
  workarea-publication-xvfb workarea-revocation-xvfb workarea-bounds-xvfb \
  workarea-partial-xvfb
cc -I. -Iout18 -std=c11 -g -fsanitize=address,undefined \
  -fno-sanitize-recover=all tests/test_ewmh_fullscreen_policy.c -o /tmp/full-san
ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 /tmp/full-san
```
