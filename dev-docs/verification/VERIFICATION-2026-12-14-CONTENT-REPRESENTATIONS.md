# Original clipboard representations, 2026-12-14

The lead continued [#63](https://github.com/gonz0w/fvwm-x/issues/63)
from PR488 (`f160184bc2051aa8d56ab818ed8d395679283e3c`) with the
[#71](https://github.com/gonz0w/fvwm-x/issues/71) capture path,
[#74](https://github.com/gonz0w/fvwm-x/issues/74) memory accounting
and [#62](https://github.com/gonz0w/fvwm-x/issues/62) metadata readers.
Cam selected three originals under one [shared budget](../decisions/CLIPBOARD-PRIMITIVES-2026-10-06.md).
The installed session still leaves capture off. Idle locking stays
disabled and coordinated suspend remains refused under [#225](VERIFICATION-2026-12-14-LOCKER-RETRY.md).

## What passed

The [adapter](../../libs/content_selection.c) snapshots the target plan
and takes responsibility only for a matching empty reservation. A single
source generation, sensitivity decision, timeout and encoded limit cover
all targets. Each conversion uses a private requestor. The owner publishes
once after the final source and prefix checks. On failure the reservation
retires and keeps its charges until cleanup. No transaction with the X
server or guarantee about Xlib's internal copies follows.

| Check | Observed result |
| --- | --- |
| Native policy and payload | Discovery, numeric limits, lifetime, protected storage, faults, lease and cleanup tests passed. |
| [Independent X source](../../tests/test_content_selection_x.c) | 12 set cases and 13 invalid preflights passed alongside the original single-target tests. Direct UTF-8, a complete 1×1 PNG and a literal URI matched every byte through scoped reads. Mixed INCR, later malformed data, source loss, generation change, expiry, clock failure, common timeout, hint mismatch, capacity and combined overflow exercised retirement and stale access. No memlock skip. |
| [Native child](../../tests/test_clipboard_capture_x.c) | Observed masks 1, 2, 4, 6 and 7, including a 12,288-byte incremental image target. Reordered duplicates preserved the pinned reference. The sensitivity marker prevented payload requests. Wrong later type and 32,768 plus one byte left all slots empty. Lock, clear, expiry, EOF, delayed preparation and forced cleanup failure behaved as expected. |
| Physical versus logical capacity | With 64 KiB total, eight metadata slots and spare physical capacity, a three-format item used 122,880 mapped and 98,304 locked bytes on 4 KiB pages. A PNG-only second item brought locked usage to 131,072 bytes. A third source was inspected without requesting its payload. Each occupied item conservatively costs its maximum logical size through cleanup. |
| Metadata | 72 passing Go test and subtest records across five packages, including the actual child in unknown state, all seven masks, 32 KiB and 1 MiB boundaries, page refusal, lock barriers and cancellation. Three commands linked and five packages passed vet. Asciidoctor rendered the [manual](../../doc/fvwm-clipboard.adoc) with warnings fatal. |

## Corrections and limits

The first desktop test staging lacked default-config/palettes.json.
Adding the 34 tracked default-config inputs and repeating the desktop
package fixed the fixture. The first native set run expected TOO_LARGE
for ten bytes with nine remaining. The server can return ten bytes
within the rounded three-word request. FProperty then rejects the exact
length as INVALID. The corrected test requires that result and zero
delivery for the offending target. Both word-aligned overflow cases
still require TOO_LARGE. The first assertion left a defunct producer
under the lab's PID 1. No live workers remained at shutdown. Docker
confirmed the lab stopped. Xvfb reported nonfatal keysym warnings.

These are isolated Linux ARM64 results with public fixtures. The
interactive native view fixture was excluded. The actual desktop,
third-party applications, other platforms, native sanitizers, provider
qualification, independent protection review and release costs remain
separate. No decoder, preview, selection restoration, paste, export,
filesystem access from URIs or persistence was added. Configured clients
and the native child should be updated together. See the
[capture contract](../decisions/CLIPBOARD-CAPTURE-2026-11-02.md).

## Reproduction and evidence

Use the existing Ubuntu ARM64 GCC 13.3.0 profile with XFixes, assertions,
`-D_DEFAULT_SOURCE=1` and `-Werror`. Reuse PR481's configured library
and compile the affected sources from this revision first on the include
path. The 1,280-entry base manifest differs only at the eight overlaid
C/header inputs and the unused PR484 selection-observer test. The
[Meson fixtures](../../tests/meson.build) identify the corresponding
programs. Run the policy, payload and discovery tests, then the content
and capture probes as an unprivileged user with core dumps disabled,
one fresh private Xvfb at a time and a 25-second bound per process.
Use the [child driver](../../tests/live_x/clipboard_capture_live.py)
argument shapes for normal, cleanup-failure and deadline probes.
Never point the fixtures at a user display.

Run in bin/FvwmPrompt with the tracked default-config directory present,
Go 1.27.2, vendored dependencies, local toolchain, offline and two CPUs.

```sh
go vet -mod=vendor ./internal/clipboard ./cmd/fvwmclipboard ./internal/sessionservice ./internal/sessionowner ./internal/desktopcontroller
go build -mod=vendor -o /dev/null ./cmd/fvwmclipboard ./cmd/fvwmsession ./cmd/fvwmdesktop
go test -mod=vendor -count=1 -v ./cmd/fvwmclipboard
go test -mod=vendor -count=1 -v -run Clipboard ./internal/sessionservice ./internal/sessionowner ./internal/desktopcontroller
go test -mod=vendor -c -o "$stage/clipboard.test" ./internal/clipboard
```

Under that same private display set FVWM_TEST_PRIVATE_X=1 and
FVWM_TEST_NATIVE_CLIPBOARD to the absolute child path. Run the compiled
test with `-test.v -test.skip='^TestNativeClipboardViewFixture$'`.

Lead receipts in `builddir/r1-content-representations-20261214` retain
the commands, failed logs, rendered manual, successful output and
source bindings through review. SHA-256 identifiers follow.

| Manifest | Digest |
| --- | --- |
| GCC configuration and archive | `aed2aac08261f0468e533ebfc4440b060779d67e4000512c42d4cf3cc208f29b` |
| Final overlay and drivers | `17f71d081721012335700d05ff23a129ce576fc91db0fe27fb91d9a974c6ecfe` |
| Go tree and driver | `7d8a148aa3a01a9c58f81e41d48b388ae66b6d950cb3d4171b247dd6a5c8ff33` |
| Desktop defaults | `a6e62527eb2e15b9798bac9b9812f4f692b403392c62e38236d19e33fd6bf297` |
| Nine linked products | `70054cfa83855dcb35035ad37715d3a68ac6107253eb8d01b25d0f0256f88539` |
