# Partial panel reservations on Linux, December 27

[Desktop #18](https://github.com/gonz0w/aether-desktop/issues/18)
extends [R11 and W06](VERIFICATION-2026-10-21-WORKAREA.md) with W07
from the [protocol register](STANDARDS-2026-10-21-PROTOCOL-REQUIREMENTS.md).
The [receipt](EWMH-PARTIAL-2026-12-27.json) records tested inputs,
binary hashes, atom inventory and actual-pixel observations.

## Results

An independent Xlib client found one `_NET_WM_STRUT_PARTIAL` in
`_NET_SUPPORTED`. Both a pre-map pair and runtime mutations selected
the partial value over legacy. The root rectangle tracked desk moves,
stickiness and the current legacy value on partial deletion. Short,
long, wrong-type, wrong-format, reversed, out-of-root and overflowing
replacements preserved the accepted edges. Zero removed the dynamic
reservation. Removing both properties or destroying the client released
the reservation.

The second fixture combined X root reads and the core's read-only
workspace query on Xorg dummy. Two adjacent outputs measured 1920×1080
and 1280×1024. Both started at y = 0. These are top insets in pixels.

| Observation | First output | Second output |
| --- | ---: | ---: |
| Span 0–1919 | 33 | 0 |
| Span 1920–3199, same depth | 0 | 33 |
| Ignore hints, then use hints | 0 → 0 | 0 → 33 |
| Span 1919–1920 | 33 | 33 |
| All zero, static / dynamic | 33 / 0 | 33 / 0 |
| Second-output span, then unplug | 0 | disconnected |
| Reattach with unchanged hint | 0 | 33 |
| Destroy client | 0 | 0 |

The root advertises one conservative rectangle per desktop. Per-monitor
snapshots use inclusive spans and depth relative to each output. An
admitted record outside a smaller root is dormant until it fits again.
A partial change refreshes active monitors through existing window walks.
The core keeps eight coordinates and a flag per window. Admission checks
the partial property first, so legacy-only clients incur a missing-property
read before the legacy read. No new event loop, service or dependency.

## Reproduction and limits

Use the [offline Ubuntu arm64 GCC setup](THEME-CONTROLS-2026-12-26.md#reproduction)
with build directory out18, Xorg dummy and xrandr. Base is merged #612
at 164f001bf plus the changes recorded in the receipt.

```sh
set -e
ninja -C out18 -j2 fvwm3 modules/FvwmMFL/FvwmMFL tests/test-property-policy tests/test-ewmh-workarea-policy tests/fvwm-ewmh-state-fixture
meson test -C out18 -j1 --print-errorlogs property-policy \
  monitor-ownership ewmh-state-policy ewmh-desktop-policy ewmh-workarea-policy \
  ewmh-state-xvfb ewmh-inventory-xvfb desktop-publication-count-xvfb \
  desktop-publication-current-xvfb desktop-publication-arrays-xvfb \
  workarea-publication-xvfb workarea-revocation-xvfb \
  workarea-bounds-xvfb workarea-partial-xvfb
timeout 48 python3 tests/live_x/workarea_live.py --fvwm out18/fvwm3 --mfl out18/modules/FvwmMFL/FvwmMFL \
  --case outputs --artifacts-dir outputs
cc -I. -Iout18 -std=c11 -g -fsanitize=address,undefined -fno-sanitize-recover=all \
  tests/test_ewmh_workarea_policy.c -o out18/workarea-san
ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 out18/workarea-san
asciidoctor -b manpage -o out18/fvwm3.1 doc/fvwm3.adoc
```

Thirteen tests passed immediately. The initial shrink assertion used
horizontal endpoint 599 as a vertical threshold. The highest y endpoint
is 449. Only the test changed to require acceptance at height 450 and
refusal at 449. It passed normally and under ASan and UBSan. The manual
rendered with literal property names. All recorded work-area children
exited zero.

These focused checks do not qualify physical hardware or installed
Aether. W08 fullscreen monitor requests remain unadvertised. Keep #18
open for that work and the remaining adopted protocol rows. Optional
hints in the historical register are not automatically selected.
