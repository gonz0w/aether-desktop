# Full clipboard history on Linux ARM64, December 14, 2026

**All ten children filled 32 slots, refused an extra item and reused
the first slot after clearing.** For 1 MiB of originals, Linux reported
1 MiB locked for text alone and 3 MiB for three formats. The median
time to fill the history rose from 47.5 to 71.0 ms.

This [STORE-01 #74](https://github.com/gonz0w/fvwm-x/issues/74) check
uses the [native capture child](../../bin/clipboard_capture.c) at
the [selected limits](../../bin/FvwmPrompt/internal/clipboard/capabilities.go).
The [earlier lock-limit check](VERIFICATION-2026-12-14-CLIPBOARD-MEMORY-LIMITS.md)
covers refusal when a new item cannot obtain enough locked memory.

## Workload

The [private peer](../../tests/test_clipboard_capture_x.c) stands in
for the session supervisor. It uses numeric controls and a separate X
client serving public byte patterns. Each child receives a ten-minute
window, 32 slots, 32 KiB per item and 1 MiB total. In each of five
pairs a fresh child took UTF-8 alone, then another took UTF-8, PNG
and URI data of 10,923, 10,923 and 10,922 bytes respectively per
item. A changing first byte kept items distinct. These are declared
formats. The fixture does no decoding or URI resolution.

The owner reserves a whole region for each advertised original before
learning its actual size. On this guest, each 32 KiB region uses eight
4 KiB data pages and two guard pages. With 32 items the expected charges
are 1 MiB locked and 1.25 MiB mapped for one format, or 3 MiB locked
and 3.75 MiB mapped for three. The mapped figure includes the locked
pages. RSS includes other process memory.

The peer checked the identifier, format mask, length, item count and
both charges at every insertion. At capacity it waited 1.1 seconds
after discovery without sending controls. Each producer saw a single
TARGETS request and no payload request. All 32 item and generation
pairs survived unchanged. After CLEAR, the peer waited for zero charged
items, mapped bytes and locked bytes. Linux also reported zero locked
bytes before filling and after clearing. Each child then accepted item
33 in slot zero and exited cleanly.

## Observations

The [ten samples](VERIFICATION-2026-12-14-CLIPBOARD-CAPACITY-COSTS.csv)
give these medians with the minimum and maximum in parentheses.

| Per child | Text only | Three formats |
| --- | ---: | ---: |
| Startup, ms | 2.062 (0.761–2.600) | 2.001 (1.923–2.039) |
| Fill 32 slots, ms | 47.487 (35.053–48.902) | 70.972 (70.068–71.554) |
| Clear to zero, ms | 29.530 (25.426–34.240) | 31.307 (28.376–35.728) |
| Lifetime CPU, ms | 29.647 (21.724–30.046) | 40.408 (39.730–40.837) |
| Initial RSS, KiB | 2,476 (2,476–2,480) | 2,476 (2,476–2,480) |
| Full RSS, KiB | 3,568 (3,568–3,572) | 5,576 (5,576–5,580) |
| Cleared RSS, KiB | 2,544 (2,544–2,548) | 2,504 (2,504–2,508) |
| Idle CPU, ms | 1.850 (1.704–1.930) | 1.794 (1.649–1.818) |
| Voluntary context switches while idle | 37 (36–38) | 37 (37–38) |

Startup spans pipe setup, fork and exec through the first STATUS reply.
Fill includes X traffic, producer acknowledgements of requestor destruction
and LIST checks. Clear includes the barrier and STATUS polling with a
1 ms delay while charges remain. These monotonic elapsed times include
scheduling and peer overhead. The child alone contributed to the change
in reaped child CPU time during each run. Its producer remained alive.

The peer sampled the child CPU clock and Linux process context switches
around a quiet full-history interval of 1.004–1.012 seconds. There were
no involuntary switches in those intervals. Context switches do not give
an exact wakeup count. RSS and VmLck are snapshots from Linux process
status. The same executable ran first with one format in each pair.
The small sample and fixed order limit timing comparisons. No speed
threshold or estimate for an installed desktop follows.

## Environment and footprint

Ubuntu 24.04.5 LTS, Linux 6.12.76-linuxkit aarch64, two CPUs and 3 GiB
of RAM in the offline lab. Xvfb 2:21.1.12-1ubuntu1.9 ran on one private
display. UID and effective UID were 65534 with no effective capabilities
and unlimited soft and hard lock limits. No packages changed.

The unstripped child occupied 407,136 bytes. Its direct ELF entries were
libX11, libXfixes, libc and the loader. The additional resolved libraries
were libxcb, libXau, libXdmcp, libbsd and libmd. The nine files totalled
3,921,240 bytes, or 4,328,376 with the executable. These file lengths
include shared system components. The measurement excludes package
overhead, build tools and dynamically opened resources. Both workloads
used the same dependency set. This test adds no installed files.

## Reproduction

Use the PR491 base `2bcb4d07f646ffbf45bbd327cb5feca3467dbda1` for
production sources. The [PR489 build](VERIFICATION-2026-12-14-CONTENT-REPRESENTATIONS.md)
supplied the unchanged GCC 13.3 child with XFixes enabled, optimization
level 2 and debug information. The lead checked the build, product and
overlay manifests against that report and matched 286 C and header
inputs in bin and libs against this checkout.

From the repository root, use the configured build directory and the
ordinary capture executable. Set `stage` to a private writable directory.
Run as an unprivileged user with a 4 KiB Linux page size, readable
process accounting, at least 3 MiB of available memory lock allowance
and Xvfb installed. The [driver](../../tests/live_x/clipboard_capture_live.py)
creates a private display.

```sh
cc -std=c11 -D_DEFAULT_SOURCE=1 -I"$build" -I. -Wall -Wextra -Werror \
    -O2 -UNDEBUG -o "$stage/probe" tests/test_clipboard_capture_x.c \
    bin/clipboard_policy.c -lX11
python3 -B tests/live_x/clipboard_capture_live.py \
    --probe "$stage/probe" --capture "$capture" --capacity-costs \
    --artifacts-dir "$stage/out"
```

The strict peer build passed. The driver limits the peer to 90 seconds.
An unsupported OS, page size, root identity or low lock allowance returns
77. Xvfb reported nonfatal keysym warnings. Both exported log hashes
matched and the ten records matched the driver output. No test processes
remained before shutdown. The lab returned to stopped state. Its sleep
process exited with 137 and Docker reported no out-of-memory kill.

Lead receipts in `builddir/r1-clipboard-capacity-costs-20261214` retain
the commands, inputs and logs through review.

| SHA-256 input or result | Digest |
| --- | --- |
| Peer, driver and build input manifest | `1e0d6a8bd5aa64d7f69487910b0f05f9e0bc2dc60508b5b1edcfd7226a467c37` |
| Peer | `8816780d8726cd8ab8dae2e710f3a90154778fc303ace4db9c544e98ba84581a` |
| Production child | `c1559b94fabc3dcf4b5576e5f3c0d893a18d85c226d14d874c2856b7f8941906` |
| Raw observations | `3b9f6210d052bf8efab17e66830bfbe808f16192c326146d3adbf6347b1d556d` |

## Remaining scope

This measures one virtualized Linux ARM64 development profile. The
[six-profile comparison](VERIFICATION-2026-11-01-CONTENT-MEMORY-TARGETS.md)
used allocator probes. Production costs on the other five targets,
independent protection review and optional persistence decisions
remain open. The current controls stay metadata-only. Installed capture
still depends on qualified lock observations under #225. No user
clipboard, key, disk history, preview or installed session participated.
