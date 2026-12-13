# Active notifications, settings portal and browser placement

December 13, 2026 · #209, #210, #29 and #226 · Linux ARM64

**The browser timeout was a fixture placement error.** The full
slate-dark scenario passed on the same executables after the fixture
established the startup pointer position. Three independent launches
of each optional service also passed. No installed code, configuration
or accepted budget changed.

The [measurement record](VERIFICATION-2026-12-13-ACTIVE-SERVICES.json)
includes the placement controls, original failure identity, process
samples, raw response times and proposed limits. It extends the
[PR444 stage inventory](VERIFICATION-2026-12-13-REDUCED-COSTS.json).

## Why the first browser stayed at 1×

The PR444 run got 185 ready replies for DUMMY0 while awaiting DUMMY1.
Its final browser Form sent `Silent Move w-1597p w+0p ewmhiwa`.
Replaying just the browser startup with the same two 2560×2160 outputs,
style, 4,096 entries and binaries reproduced this move.

| Pointer before launch | Core frame origin | Form horizontal move | Observed client origin | Ready |
| --- | --- | ---: | --- | --- |
| (1100, 900) on DUMMY0 | (3533, 688) | −1,597 px | (1940, 720) | 1× on DUMMY0 |
| (3660, 900) on DUMMY1 | (3533, 688) | None | (3538, 728) | 1.25× on DUMMY1 |

The diagnostic pair used `BugOpts ExplainWindowPlacement on` and
sampled the loaded browser after half a second. Both core traces
selected DUMMY1 from the style. For an automatically centered Form,
[OpenWindows](../../modules/FvwmForm/FvwmForm.c) captures the current
monitor before mapping. [Initial scale admission](../../modules/FvwmForm/form_scale.c)
fits the frame within that monitor once, as described in the
[Form manual](../../doc/FvwmForm.adoc). The native module records
confirm the same −1,597 px move in the original timeout and the
DUMMY0 control. The final client right edge was x=2554, inside
DUMMY0's x=2560 boundary.

The [viewport fixture](../../tests/live_x/viewport_scale_live.py)
now moves and queries the pointer **before** starting each browser.
It retains the original style, scale, monitor, epoch, minimum-size and
geometry checks. It never moves a mapped browser to satisfy first
readiness. The first full attempt stopped earlier when the initial
field click hit another window. The module log shows a startup
SlateNoticeForm alongside ScaleWatched. The next run identified the
notice at the same XID on its fresh server. XIDs can repeat, so this
is corroboration only. The fixture now retires that specific module
and checks notice withdrawal before testing pointer hits.

The complete run found the pointer at (122, 170) before the first
launch setup. The browser reached 1.25× at (3538, 728), traversed the
scale and layout checks, and exited. Its successor reached 1× at
(977, 720). The fixture verified 41 pointer hits, font refusal and
recovery, control identities, focus and selection, output removal,
fresh provider identity and old child retirement. All direct child
waits returned zero. No unexpected X errors or fixture cleanup failures
were reported. The private configuration still logged a docking source
diagnostic and SVG background refusals. No docking, wallpaper or new
theme qualification follows. Four defunct FvwmDesktop children of the
container's PID 1 remained across the four Xorg runs until lab shutdown.

## Service measurements

The two columns have different clients and endpoints. Each range spans
three launches. Times are milliseconds. Memory covers the service
process alone except for the explicit broker row.

| Measurement | [FvwmNotify](R1-2026-12-13-SERVICE-NOTIFY.json) | [Direct settings backend](R1-2026-12-13-SERVICE-PORTAL.json) |
| --- | ---: | ---: |
| Readiness, including fixture work described below | 187.440–194.949 | 60.669–63.109 |
| Median response | 41.321–48.056 | 1.472–1.965 |
| Response p95 | 43.941–55.561 | 1.827–2.251 |
| CPU between idle and load samples | 1,310–1,510 | 0–10 |
| Idle CPU per one-second window | 0 | 0 |
| Settled idle RSS (KiB) | 5,536–5,548 | 3,424 |
| RSS after 32 requests or changes (KiB) | 5,784–5,800 | 3,432 |
| Paired RSS increase over settled idle (KiB) | 248–252 | 8 |
| Highest sampled RSS (KiB) | 5,788–5,804 | 3,432 |
| Highest sampled PSS (KiB) | 2,373–2,381 | 1,223 |
| Highest sampled private memory (KiB) | 1,308–1,316 | 420 |
| Highest sampled private broker RSS (KiB) | 4,236–4,244 | 4,224–4,236 |

**Notifications.** Time from fixture start through private Xvfb,
broker, core, MFL, two peers and native readiness. Use one persistent
peer to submit 32 maximum-field notifications with four actions each.
Time the peer request through the validated ID reply, including JSON
and pipe overhead. All 96 IDs were admitted, distinct within each batch.
Verify popup presence and take the load sample after a 250 ms settle.
Dismiss all, verify 16 history items, clear history, submit a recovery
notice and close it on the wire. The module retained 252–256 KiB more
RSS than settled idle after recovery. The first reply took under 1 ms
in each run. Preserve the later latency and CPU cost for matched release
comparison. These timings include no proof of completed display painting.

**Portal.** Measure backend launch through bus owner verification and
a typed read of reduced motion. The private broker and XSETTINGS owner
already exist. Alternate Gtk/EnableAnimations 32 times, starting from
enabled. For each update, measure publication through a matching inverse
uint32 read. All 96 changes returned the expected value. This includes
XSync, dbus-send process startup and any read retries. It covers an
injected XSETTINGS source and direct backend. Public frontend activation,
the desktop settings publisher and application reactions remain separate.

Both probes took one-second idle intervals before and after activity
without protocol polling. All 12 intervals had zero tick increments
for the observed processes at 100 Hz. Ticks cannot establish scheduler
wakeups. The samples retain PID, birth tick and parent under pidfd
ownership. The broker stayed live after each service retired and
released its name. Notification exit uses pidfd observation. The portal
driver also waited for its SIGTERM exit and the broker's zero exit.
RSS includes shared pages. PSS can increase on a surviving process
after another exits. Keep sequential process samples separate. These
runs do not measure whole-session incremental cost or kernel charges.

Use the [profile helper](../../tools/maintenance/profile_report.py)
on each normalized receipt separately. Nine provisional limits per
service use max + max(range, quantum), with 1 µs for elapsed time,
10 ms for CPU, 1 KiB for PSS and 4 KiB for other memory. Each p95
uses sorted zero-based index 29 of 32. Keep all 18 proposals distinct
from the [existing limits](R1-BUDGETS-2026-12-13.json).

## Repeat and retain

Use the [PR444 offline recipes](VERIFICATION-2026-12-13-REDUCED-COSTS.md).
The same Ubuntu 24.04.5 LinuxKit ARM64 guest ran with two CPUs and
3 GiB. The lead verified 3,953 measured source files, 67 library files,
the std, bus and por installs, and the previous viewport binaries.
Only the uninstalled notification test client needed compilation.
The probes ran in isolated source overlays with unchanged helpers.
Use the recorded library paths and fresh output directories.

```sh
ninja -C b-bus -j2 tests/notify-client
python3 -B tests/live_x/viewport_scale_live.py --build "$PWD/b-std" \
    --fault-form "$PWD/b-std/tests/form-scale-refuse-probe" \
    --profiles slate-dark --artifacts-dir "$fresh/viewport"

b="$PWD/stage-bus/usr/local"
m="$b/libexec/fvwm3/1.1.6"
p="$PWD/stage-por/usr/local/libexec/fvwm3/1.1.6"
python3 -B tests/live_x/notify_cost_live.py --build "$PWD/b-bus" \
    --fvwm "$b/bin/fvwm3" --notify "$m/FvwmNotify" --mfl "$m/FvwmMFL" \
    --client "$PWD/b-bus/tests/notify-client" --execution-profile native-cpu \
    --source-revision 5292cdd8f6aecfe2c0b2ac879f42c70dd10f87a7 \
    --artifacts-dir "$fresh/notify"
python3 -B tests/live_x/settings_portal_cost_live.py \
    --helper "$p/fvwm-settings-portal" --artifacts-dir "$fresh/portal"
```

Run notification/portal, portal/notification, notification/portal,
one at a time. Recompute the identity digests over compact, key-sorted
JSON of the binary hashes and script hashes. Exclude the viewport
fixture from service instrumentation and the settings scripts from
the notification scope. The receipt preserves the source revision and
two measured PR444 build-file changes separately.

All 241 regular files exported under `builddir/r1-active-services-20261213`
matched the guest SHA-256 manifest. Retain the 22 MiB receipts and
corresponding private /tmp evidence through review and failure triage.
The offline lab returned to stopped. Keep the runnable PR444 stages.

| System | ARM64 | AMD64 |
| --- | --- | --- |
| Linux | Focused native instructions in a virtual guest | Deferred |
| FreeBSD | No new run | Deferred |
| OpenBSD | No new run | Deferred |

Reuse the [paired module results](VERIFICATION-2026-12-13-SESSION-FEATURES.md)
and prior support passes at their original scope. Remaining service
increments, delegated kernel accounting, reviewed limits and the
[Buttons memory and redraw exceptions](VERIFICATION-2026-12-13-BUTTONS-ATTRIBUTION.md)
remain open. Keep physical hardware flagged under #222 and #43/#80 parked.
