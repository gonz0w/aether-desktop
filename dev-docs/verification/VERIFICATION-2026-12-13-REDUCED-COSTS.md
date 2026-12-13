# Reduced build and optional feature costs

December 13, 2026 · Linux ARM64 · #209, #210, #29 and #226

The reduced install saved 2,230,087 bytes. Its core used 408 KiB less
RSS at the median of three paired idle peaks. Startup and resize timings
overlap. Keep the current defaults and measure active optional services
separately before accepting their runtime costs.

The [measurement record](VERIFICATION-2026-12-13-REDUCED-COSTS.json)
contains the build inputs, file hashes, dependency versions, probe
results, per-run observations and provisional limits. Start with the
reduced file list and apply each child's added and changed pins to its
named parent. No files disappeared and no symlinks were present.
Each pin gives content length and SHA-256.

## Six offline stages

| Profile | Regular files | Installed bytes | ELF files | GNU text | Data | BSS | Library files | Library bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Reduced (min) | 100 | 88,330,549 | 36 | 45,524,137 | 1,493,725 | 238,533,856 | 22 | 8,115,160 |
| Desktop (std) | 111 | 90,560,636 | 36 | 46,108,470 | 1,519,469 | 238,536,696 | 59 | 63,666,368 |
| Graphemes (txt) | 111 | 90,570,460 | 36 | 46,118,461 | 1,519,493 | 238,536,696 | 60 | 64,128,680 |
| D-Bus (bus) | 112 | 92,543,788 | 37 | 46,628,055 | 1,534,653 | 238,547,616 | 66 | 67,108,624 |
| Lucide (ico) | 131 | 90,579,797 | 36 | 46,108,470 | 1,519,469 | 238,536,696 | 59 | 63,666,368 |
| Portal (por) | 114 | 92,644,924 | 37 | 46,664,899 | 1,536,629 | 238,547,736 | 66 | 67,108,624 |

Count each unstripped file once. Sum GNU `size -B` over ELF files.
Text includes read-only data. BSS describes zero-initialized storage.
It does not consume that many file bytes or establish resident memory.
Read direct dependencies with `readelf -dW`. Resolve each executable
with an interpreter under the test library path using `ldd`. Reject
unresolved dependencies and deduplicate canonical paths including
the loader. This measures the union of resolved files on this guest.
It excludes plugins loaded later, build tools, virtual mappings and
package overhead. Existing system libraries may serve other software.

| Add to parent | Installed Δ | Library Δ | fvwm3 Δ | FvwmForm Δ | FvwmButtons Δ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Desktop over reduced | +2,230,087 | +55,551,208 | +126,248 | +213,488 | +229,984 |
| Graphemes over desktop | +9,824 | +462,312 | 0 | +9,824 | 0 |
| D-Bus over desktop | +1,983,152 | +3,442,256 | 0 | +79,224 | +79,208 |
| Lucide over desktop | +19,161 | 0 | 0 | 0 | 0 |
| Portal over D-Bus | +101,136 | 0 | 0 | 0 | 0 |

All deltas are bytes. Desktop enables all eleven optional features
in the [reference recipes](../decisions/R1-REFERENCE-PROFILES-2026-10-26.json)
and adds eleven catalogs. Reduced keeps Shape, XShm, XRandR and Xft.
Disabling a feature such as direct FreeType use does not eliminate
transitive libraries. Each extra changes one option from its parent.

* Graphemes change only Form, adding libgrapheme 3.0.0.
* D-Bus adds FvwmNotify (1,459,384 bytes) and changes Form, Buttons,
  Tray and fvwm-session-bus. Seven library files join the union.
* Lucide adds 20 files. Nineteen match the
  [earlier pins](VERIFICATION-2026-11-03-DRAWING-GLYPHS.json) exactly.
  The example with the shorter install prefix is 3,092 bytes, down 40.
* Portal adds two registration files (248 bytes) and increases the
  settings portal executable by 100,888 bytes.

## Two separate workloads

Use private 1280×720×24 Xvfb and one fresh launch per observation.
Run min/std, std/min, min/std for each workload with builds finished.
The links below open normalized inputs to
[profile_report.py](../../tools/maintenance/profile_report.py).
Each range spans three launches. Times are milliseconds.

| Core only | [Reduced](R1-2026-12-13-CORE-MIN.json) | [Desktop features](R1-2026-12-13-CORE-STD.json) |
| --- | ---: | ---: |
| Launch to first observed reparent | 19.256–24.155 | 18.358–23.904 |
| Peak sampled idle RSS (KiB) | 7,248–7,252 | 7,656–7,664 |
| Peak sampled idle PSS (KiB) | 5,141–5,145 | 5,546–5,555 |
| Idle polls across runs | 119 | 118 |
| Resize notification p95 | 0.394–0.512 | 0.377–0.546 |

[Core probe](../../tests/live_x/core_cost_live.py) starts the timer
before process creation with a mapped 200×120 client. The endpoint is
its ReparentNotify. It excludes login, full paint and desktop readiness.
After 500 ms settle, sample for two seconds at a nominal 50 ms interval.
All 237 polls contained just the same core PID, start time and executable
within each run. No partial intervals, CPU tick advances (10 ms ticks)
or task switch increments were observed. Kernel wakeups remain unknown.
Paired RSS differences were 416, 404 and 408 KiB. PSS differences were
414, 401 and 405 KiB.

Alternate 240×144 and 200×120 after idle. Time XResizeWindow until an
actual matching ConfigureNotify, then confirm geometry and frame outside
the timed interval. Drop eight warmups and keep 128 per launch.

| Core with MFL | [Reduced](R1-2026-12-13-LATENCY-MIN.json) | [Desktop features](R1-2026-12-13-LATENCY-STD.json) |
| --- | ---: | ---: |
| Idle Echo p95 | 0.378–0.449 | 0.414–0.447 |
| Title load Echo p95 | 0.517–0.714 | 0.727–0.907 |
| Resize load Echo p95 | 0.306–1.781 | 0.326–0.417 |
| Idle Schedule 10 p95 | 14.005–14.278 | 14.004–14.170 |
| Title load Schedule 10 p95 | 12.909–13.476 | 13.159–13.335 |
| Resize load Schedule 10 p95 | 13.701–13.727 | 13.850–13.892 |
| Core VmHWM (KiB) | 7,244–7,256 | 7,636–7,640 |

Use the unchanged [instrumented workload](../../tests/live_x/responsiveness_profile.py)
with each stage's core and FvwmMFL. All 18 cases returned 128 immediate
and 128 scheduled replies each. The timer includes the requested 10 ms.
Workers submitted about 9,987–9,997 requests per second. The first
reduced run reached 1.781 ms p95 under resize load. Retain it alongside
0.306 and 0.393 ms in the next two runs. This variation precludes a
general speed claim. The separate core-only probe measures a different
event and includes no MFL.

The four contexts yield 26 empirical proposals using the maximum plus
the larger of range or quantum (1 µs elapsed, one CPU tick, one switch,
4 KiB RSS or 1 KiB PSS). No existing limit changes. Digest inputs use
sorted compact JSON. Instrumentation covers the recorded observer script
hashes, restricted to the profiler, geometry client and harness for MFL.
Artifact identity uses the measured executable names and staged hashes.

## Build repair and checks

The unchanged [PR443 source](https://github.com/gonz0w/fvwm-x/commit/5292cdd8f6aecfe2c0b2ac879f42c70dd10f87a7)
failed to link test-buttons-picture-owner. Targeting form-scale-refuse-probe
separately exposed the same missing accessibility symbols. Both probes
extract production objects. Their generic dependency list omitted the
adapters used by those objects. Reuse each module's dependency list,
including Form's optional grapheme adapter. Preserve installed link inputs.

Only the two Meson files changed in the 3,953-file measured source.
The new probe ran outside that tree with its live-X helpers on PYTHONPATH.
The reduced tree reused its successful compilation. All four build trees
linked both probes. Their direct library sets matched the corresponding
build and staged modules in all eight comparisons. Keep build-tree and
staged hashes separate. Only reduced matched byte for byte for both modules.

* Meson passed 12 reduced, 14 desktop, three grapheme, seven bus and
  one portal checks with no skips. Lucide reused the artwork checks and
  verified the new install against the prior pins.
* The standalone Ident fixture compilation initially missed ft2build.h.
  Adding `pkg-config --cflags xft` fixed the command. All five Buttons
  picture cases passed in both the reduced and bus-enabled trees with
  balanced releases and zero excess or retained pictures.
* The slate-dark Xorg dummy run verified Form's injected second font
  acquisition failure, retained state and recovery from 1× to 1.25×.
  **The full viewport test failed later.** The browser's first map
  stayed ready at 1× on DUMMY0 (atom 230) for all 185 replies. The
  fixture expected DUMMY1 at 1.25× (231). Preserve the timeout for
  separate placement triage. The fault wrapper had already exited.
  No browser or placement code changed. Cleanup reported no errors.
  One defunct FvwmDesktop child of PID 1 remained before lab shutdown.

## Reproduction and handoff

Use the archived revision plus the two measured Meson files. The
offline Ubuntu 24.04.5 ARM64 LinuxKit guest had two CPUs and 3 GiB.
Use the compiler and dependency versions in the record, Ninja 1.11.1,
cached Go with proxy and toolchain downloads disabled, and the private
libpng 1.6.59 prefix first in pkg-config and runtime library paths.
For each build set `CFLAGS=-ffile-prefix-map=$PWD/b-NAME=/build`.
Pass each profile's recorded requested values as Meson -D options.

```sh
meson setup b-NAME src --prefix=/usr/local --wrap-mode=nodownload OPTIONS
ninja -C b-NAME -j2
ninja -C b-NAME -j2
meson install -C b-NAME --no-rebuild --destdir "$PWD/stage-NAME"
meson test -C b-NAME --num-processes 2 --print-errorlogs TEST_NAMES
```

Use the listed passed tests for each stage. Preserve each stage before
reconfiguring std for Lucide and bus for portal. Use `meson configure`
with the single changed option and repeat the build and staging steps
to new destinations. Every second Ninja invocation reported no work.
Verify requested options via Meson introspection and effective features
via config.h, version output, actual linked libraries and installed files.

```sh
python3 -B tests/live_x/core_cost_live.py --fvwm "$p/bin/fvwm3" \
    --artifacts-dir "$fresh/core"
python3 -B tests/live_x/responsiveness_profile.py --fvwm "$p/bin/fvwm3" \
    --mfl "$p/libexec/fvwm3/1.1.6/FvwmMFL" --samples 128 --rate 10000 \
    --cases idle title resize --artifacts-dir "$fresh/latency"
```

Here p points at a staged usr/local and fresh is unique per pair side.
Both workloads finished within the 180-second bounds. All 348 exported
files verified by SHA-256. Retain the 40 MiB host receipts and source
under `builddir/r1-reduced-costs-20261213` and the 1.8 GiB guest inputs,
builds and stages under the matching /tmp directory through review.
The offline lab returned to stopped. Keep the runnable reference for #29.

| System | ARM64 | AMD64 |
| --- | --- | --- |
| Linux | Native instructions in virtual guest, focused checks above | Deferred |
| FreeBSD | No new run | Deferred |
| OpenBSD | No new run | Deferred |

Reuse [paired desktop extras](VERIFICATION-2026-12-13-SESSION-FEATURES.md)
and the prior support runs within their original scopes. Active optional
service costs, delegated kernel accounting, remaining platform and release
profiles and budget acceptance stay open. The
[Buttons memory and redraw exceptions](VERIFICATION-2026-12-13-BUTTONS-ATTRIBUTION.md)
still require release-layout and uninstrumented disposition. Keep physical
hardware flagged under #222, AMD64 deferred and #43/#80 parked.
