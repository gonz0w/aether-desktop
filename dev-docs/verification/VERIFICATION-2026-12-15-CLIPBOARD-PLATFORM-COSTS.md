# Clipboard capacity on five more profiles, December 15, 2026

**All 50 children filled 32 slots, preserved every reference on
refusal, cleared to zero and reused slot zero.** At the same 1 MiB
of encoded data, three formats took more median fill time and child
CPU than one format on each profile. These guests establish the cost
of this workload under the conditions below. They set no desktop
performance threshold.

[STORE-01 #74](https://github.com/gonz0w/fvwm-x/issues/74) follows the
[Linux ARM64 measurement](VERIFICATION-2026-12-14-CLIPBOARD-CAPACITY-COSTS.md).
The [individual observations](VERIFICATION-2026-12-15-CLIPBOARD-PLATFORM-COSTS.csv)
cover the other five profiles.

## Results

All guests used 4 KiB pages. Each original reserves a full 32 KiB
region plus two guard pages, even when the original is shorter.
One format charged 1 MiB locked within 1.25 MiB mapped. Three charged
3 MiB locked within 3.75 MiB mapped. The peer checked these amounts
at each insertion. Linux also reported matching locked memory at
capacity and zero before fill and after clear.

Times are in microseconds. Each row gives five-run medians, with
minimum and maximum for fill and full RSS. Switches are voluntary
and involuntary context switches during the idle interval.

| Guest | Formats | Start | Fill | Fill range | Clear | Lifetime CPU | Idle CPU | Switches V/I | Full RSS, KiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Linux AMD64 | 1 | 13375 | 337208 | 303348–361382 | 35827 | 242592 | 7744 | 46/0 | 3532–3632 |
| Linux AMD64 | 3 | 13686 | 613789 | 570643–707674 | 57836 | 416013 | 8341 | 46/0 | 5620–5716 |
| FreeBSD AMD64 | 1 | 13564 | 230335 | 223857–260544 | 39494 | 222672 | 5610 | 44/0 | 5052–5068 |
| FreeBSD AMD64 | 3 | 13294 | 356056 | 329636–377956 | 62160 | 335190 | 5520 | 44/0 | 5012–5028 |
| FreeBSD ARM64 | 1 | 1222 | 24650 | 23128–29152 | 26525 | 15479 | 702 | 41/0 | 4944–4976 |
| FreeBSD ARM64 | 3 | 1222 | 35553 | 30455–58522 | 27796 | 21911 | 728 | 41/0 | 4916–4944 |
| OpenBSD AMD64 | 1 | 32180 | 769505 | 639891–821696 | 72711 | 590000 | 0 | 33/0 | 2268–2404 |
| OpenBSD AMD64 | 3 | 32355 | 1057328 | 852862–1136592 | 150865 | 850000 | 0 | 33/0 | 2360–2380 |
| OpenBSD ARM64 | 1 | 3735 | 42548 | 34821–47337 | 49352 | 40000 | 0 | 33/0 | 2112–2152 |
| OpenBSD ARM64 | 3 | 5282 | 67745 | 50319–70475 | 50050 | 80000 | 0 | 33/0 | 2072–2124 |

## Guests and file sizes

All five QEMU guests had two virtual CPUs. AMD64 ran under TCG
emulation and ARM64 under HVF. Linux used Debian 13.7 with GCC 14.2.
FreeBSD 15.1-RELEASE-p4 used Clang 19.1.7 and OpenBSD 8.0 used
Clang 22.1.6. We ran one workload at a time. Other guests could
be booting or shutting down.

| Guest | RAM, GiB | Child bytes | Runtime files | Runtime bytes |
| --- | ---: | ---: | ---: | ---: |
| Linux AMD64 | 2 | 325,672 | 7 | 3,802,672 |
| FreeBSD AMD64 | 4 | 315,808 | 9 | 4,118,448 |
| FreeBSD ARM64 | 2 | 337,456 | 9 | 4,007,832 |
| OpenBSD AMD64 | 4 | 310,000 | 9 | 7,470,184 |
| OpenBSD ARM64 | 4 | 341,888 | 9 | 8,834,448 |

The [manifest](VERIFICATION-2026-12-15-CLIPBOARD-PLATFORM-COSTS.json)
records kernel and compiler versions, hashes and per-file lengths.
The child includes debug information. Runtime bytes sum the unique
absolute file paths printed by `ldd`, including the loader where
listed. Many of those files are shared with other programs. These
figures describe files on disk. Package increments and resident
memory require different measurements.

Linux and FreeBSD ran on private overlays of stopped guests.
OpenBSD used pinned offline images with the
[BSD runner](https://github.com/gonz0w/aether-desktop/blob/f460bb85e79c035e38234fe2216cfcde968a9d6e/tools/maintenance/qemu_bsd.py). Each successful job
returned ten records. Guest input hashes matched the source bundles,
and sample hashes matched the guest logs. All guests exited cleanly.
The warm bases and backing chains retained their recorded identities.

## What the peer checks

Each pair starts a fresh [capture child](../../bin/clipboard_capture.c)
for text, then another for UTF-8, PNG and URI originals. Five pairs use
the same public patterns on a private 800×600 Xvfb. The first byte
changes with each item. Each item carries 32,768 bytes, split into
10,923, 10,923 and 10,922 bytes for the three-format case. The formats
are labels. No decoder or URI resolver runs.

The [peer](../../tests/test_clipboard_capture_x.c) verifies each new
slot's identifier, nonzero generation, mask, length and charges. After
the 32nd slot, an extra selection must trigger discovery alone. The
peer waits 1.1 seconds past discovery without sending commands, verifies
no payload requests and rereads every original reference. It then
clears the history, waits for zero item, mapping and lock charges,
checks that item 33 can use slot zero and requires a clean exit without
diagnostics.

## Reading the measurements

Startup spans pipe setup through the first status reply. Fill spans
the first owner change through the last slot check. Clear includes
the barrier and polling until the last charge retires. Elapsed time
includes producer and control work, scheduling and any 1 ms retries.
Lifetime CPU is the difference in cumulative reaped child CPU across
each run. The producer stays alive. Idle covers a separate quiet
interval of about a second with a full history.

Linux uses process status and the child CPU clock. The BSD peer reads
RSS pages, context switches and cumulative user and system time from
the child's kernel process record. RSS is a snapshot. OpenBSD can
report less RSS than the child's lock charge and zero idle CPU despite
observed context switches. Treat those readings as the OS reported
them. Do not infer zero idle work or reconstruct a lock total from
RSS. The BSD snapshots lack Linux's VmLck counter. When
`os_locked_available` is zero the raw `full_locked_kib` field is an
unavailable placeholder. The separate model fields give the checked
reservation amounts on every OS.

## Build and reproduction

Use PR492 `4930d311f442b7ee076d40737ec7e4c9a0010383` for production
sources. The five new jobs built the child from those sources with
the XFixes observer, the base memory owner and ordinary X transport.
To keep the offline jobs small, they linked the needed library sources
directly with section garbage collection. The earlier Linux ARM64 job
used a configured static archive. Compare the workloads within a
profile. Compiler, linker, guest scheduling, fixed order and CPU
emulation limit comparisons between profiles.

The direct build used a private `config.h` with `#pragma once`,
the following `HAVE_` suffixes defined to 1 in this order, then
`#include "config_defines.h"`.

```text
STRING_H STRINGS_H MEMORY_H STDLIB_H FCNTL_H UNISTD_H STRCHR MEMCPY
MEMMOVE STDINT_H INTTYPES_H GETPWUID X11 XFIXES XRANDR STRLCPY
STRLCAT ASPRINTF
```

Run as a nonroot user in a private source copy with that header at
its root. Set `out` to a fresh private directory. The guest launcher
and the Python driver below provide equivalent private X displays.

```sh
libs="-lX11 -lXfixes -lm"
case $(uname -s) in
  Linux) flags="-D_GNU_SOURCE" ;;
  FreeBSD) flags="-I/usr/local/include"; libs="-L/usr/local/lib $libs" ;;
  OpenBSD) flags="-I/usr/X11R6/include"; libs="-L/usr/X11R6/lib $libs" ;;
esac
common="-O2 -g -std=c11 -D_DEFAULT_SOURCE=1 $flags -I. -UNDEBUG -Wall -Wextra"
cc $common -Werror -o peer tests/test_clipboard_capture_x.c \
    bin/clipboard_policy.c $libs
cc $common -Wno-unused-parameter -Wno-sign-compare -Werror \
    -ffunction-sections -fdata-sections -Wl,--gc-sections -o capture \
    bin/clipboard_capture.c bin/clipboard_policy.c libs/content_policy.c \
    libs/content_selection.c libs/content_payload.c libs/selection_source_policy.c \
    libs/selection_observer.c libs/FProperty.c libs/FEvent.c libs/FSelection.c \
    libs/safemalloc.c libs/log.c $libs
python3 -B tests/live_x/clipboard_capture_live.py --probe "$PWD/peer" \
    --capture "$PWD/capture" --capacity-costs --artifacts-dir "$out"
```

For a configured build with XFixes, compile the peer and child using
the [test](../../tests/meson.build) and [production](../../bin/meson.build)
targets. From the checkout, set `build` to the configured directory
and `out` to a fresh private output directory. Use a nonroot account
with sufficient memory lock allowance and access to its own child
process accounting.

```sh
ninja -C "$build" tests/test-clipboard-capture-x bin/fvwm-clipboard-capture
python3 -B tests/live_x/clipboard_capture_live.py \
    --probe "$build/tests/test-clipboard-capture-x" \
    --capture "$build/bin/fvwm-clipboard-capture" \
    --capacity-costs --artifacts-dir "$out"
```

The [driver](../../tests/live_x/clipboard_capture_live.py) starts a
private display. Exit 77 means the peer could not use this profile.
The measured guests used the same peer directly with an isolated
server, TCP disabled and an ownership check on the X lock. A guest
launcher set a 4 MiB soft and hard memory lock ceiling for the
fixture only, dropped to the existing nobody account, then started
the server and peer. These limits do not establish ordinary login
defaults. No host limits, packages or installed policies changed.

## Setup corrections and source checks

FreeBSD ARM64 lacked `xdpyinfo`. Its first setup stopped with 127.
A small Xlib client checked display readiness and XFixes in the
remaining jobs. The first FreeBSD AMD64 build stopped on three signed
comparisons involving `rlim_t`. The peer now compares the required
allowance in the limit's type. Two assertions in the separate
memory-limit control compare replies with the selected limit as an
unsigned 64-bit value. The strict peer build kept `-Werror`.

Linux and OpenBSD AMD64 used the earlier peer. The only change on
their executed path converts the representable 3 MiB threshold to
`rlim_t` before comparison. All production source hashes matched.
The manifest identifies each archive and peer separately.

Preflight also caught a changed writable firmware image for the
FreeBSD AMD64 base. The job used a private copy after checking
the bytes against two earlier guest records. The first OpenBSD AMD64
estimate exceeded the storage budget. Reducing the boot timeout
from 900 to 360 seconds kept the 384 GiB aggregate limit intact.
Neither preflight launched a guest.

## Scope

Keep installed capture off pending #225 and protection qualification.
The workload checks the current metadata-only profile with synthetic
data. Independent protection review, optional persistence decisions,
the supported Ubuntu AMD64 baseline, native hardware and release
qualification remain separate. No keys, real selections, previews,
exports or disk history participated.
