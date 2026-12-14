# Session replies and clipboard metadata

December 13, 2026 · [#70](https://github.com/gonz0w/fvwm-x/issues/70)
and [#72](https://github.com/gonz0w/fvwm-x/issues/72) · PR468 base
`f0acce1010d726d2e8772905fd2adcd3d0f7063d`

The desktop now follows the operation token issued at each step of a
clipboard request. A session settings save requires a matching owner
acknowledgment for live application. The bus choice still applies at
next login. Explicit owner refusals retain a bounded operation result.
A lost or unconfirmed request cannot establish whether the action ran.

## What failed before the fixes

- The [owner](../../bin/FvwmPrompt/internal/sessionowner/service_control.go)
  consumes a token even for clipboard discovery. The desktop required
  the old token and the fixture returned it. With rotating test replies
  the original view failed a read, a mutation and an acknowledged action
  followed by a lost refresh. It also accepted an unchanged token.
  Cross-built these tests with Go 1.27.0 and ran them on Linux ARM64.
- The [control tests](../../bin/FvwmPrompt/internal/sessionowner/control_test.go)
  reproduced twelve invalid socket replies on the original receiver.
  These included a different owner, a mismatched policy, an operation
  token repeated on success, mismatched notification and provider
  results, contradictory error fields and a false capability outcome.
  The receiver now discards malformed replies before exposing a snapshot.
  A coherent stale refusal still provides the owner's current observation.
- The first controller test lacked the default palettes. Adding the
  unchanged default configuration reproduced four explicit refusals
  classified as lost. Loss itself passed. A further test distinguished
  a returned unconfirmed outcome from a refusal and checked panel text.
- A disabled clipboard read also left the session controller holding a
  consumed token. The focused regression failed before the cache fix.
  Only a matching initial owner and token advance. A newer observation
  wins. Existing confirmation invalidation still applies.

## Linux ARM64 checks

The offline two-CPU LinuxKit lab used the existing Go 1.27.2 SDK and
vendored dependencies. Run from `bin/FvwmPrompt` with default-config
at the repository root. Use a private cache and disable downloads.

```sh
set -- ./internal/sessionservice ./internal/sessionowner \
  ./internal/desktopcontroller ./internal/clipboard \
  ./cmd/fvwmclipboard ./cmd/fvwmsession ./cmd/fvwmdesktop
export GOTOOLCHAIN=local GOPROXY=off GOFLAGS=-mod=vendor GOMAXPROCS=2
go vet "$@"
go test -count=1 -v -timeout 150s "$@"
GORACE=atexit_sleep_ms=0 go test -race -count=1 -v -timeout 180s "$@"
```

The initial vet run found an unkeyed stale clipboard reference in the
CLI test. Naming its epoch, item and generation preserved the assertion.
Vet and all seven packages passed. Ordinary and race runs each recorded
665 passing tests and subtests. Two opt-in X tests skipped in each run
and passed separately without race instrumentation. After the final
uncertainty and message correction, reran vet and both test modes on
desktopcontroller and fvwmdesktop. Each mode passed 457 records there,
replacing 456. The other five packages were unchanged. No race report.

Built FvwmDesktop, fvwm-session and fvwm-clipboard and compiled the Go
clipboard test binary. Rendered the three affected AsciiDoc manuals with
Asciidoctor's manpage backend at warning threshold and formatted them
with mandoc. The MFL manual and desktop were rebuilt after the last change.

## Private X regression

Used Xvfb, the real C capture child, synthetic selections and a private
typed owner fixture. This exercises the client and native history
without enabling installed capture or treating a test lock as secure.
`TestNativeChildMetadata` passed on its own display. Run the
[continuity driver](../../tests/live_x/native_control_continuity_live.py)
with the [PR452 control](VERIFICATION-2026-12-13-BUILD-CONTROL.md)
build as B, the D-Bus-enabled Form as FORM, and the new binaries in OUT.
Set FVWM_IMAGE_SVG_WORKER to the control's bin/fvwm-image-svg-worker.
Use a fresh evidence directory.

```sh
python3 -B tests/live_x/native_control_continuity_live.py \
  --build "$B" --form "$FORM" --desktop "$OUT/FvwmDesktop" \
  --artifacts-dir "$EVIDENCE" --profiles slate-dark --clipboard --atspi \
  --clipboard-fixture "$OUT/clipboard.test" \
  --clipboard-capture "$B/bin/fvwm-clipboard-capture" \
  --clipboard-cli "$OUT/fvwm-clipboard"
```

The control Form received the row but lacked the enabled AT-SPI adapter.
The build-tree background worker also needed an explicit path. The
enabled Form passed discovery. A later F5 reached a retired callback
after removal, before the empty Form opened. Waiting for its actual
empty list and Clear button fixed the driver. No timeout was extended.
The harness reads intermediate pages directly from the fixture's native
owner so the observing CLI cannot consume the view's token. CLI checks
still cover discovery, stale item refusal and the final empty page.

The final Slate run passed paging, pin, stale callback replay refusal,
unpin, removal, refresh, clear cancellation, eight repeated F9 presses,
F10 confirmation, locked and unavailable states, and focus return.
The fixture passed and all six children exited zero. No unexpected X
errors or payload patterns appeared in the checked transcripts. AT-SPI
reported its known missing cache interface and direct queries worked.
Inspection of the 1440 × 1200 capture showed the focused 40-byte item,
all action rows and keyboard help. No payload appeared in the window.

## Reuse and limits

The input receipt lists the twelve changed Go, manual and harness files
in path order using SHA-256. The lead keeps receipts, logs and the
synthetic screenshot in `builddir/r1-session-replies-20261213` through
shared review. The Linux workspace uses the same basename in `/tmp`.

| Input or result | SHA-256 |
| --- | --- |
| inputs.sha256 | `1fc5a4475211ee7cb6f123b8b3f6ebabe58e2694e89aac17f46b8be9fef2ccb0` |
| Enabled Form | `08c136435ec6f4d83284060c6099e63e18c2414fa5272fd82faf6cb5dc58d5ed` |
| Clipboard fixture | `2204ba9c453d1e718d873b6ee2be4ce90ed2866f72f8c3b63f1de4103b4a27c9` |
| Desktop in the X run | `bfa9f921e8ad9e5146ea129cf83689d223691dd64a9d130eb9af89769ef60963` |
| Desktop after provider feedback | `ab77651b7fe6daa6d6e0aba593ddd32cc3a6f707c2152ca250c7ed38b91534b3` |
| X evidence | `b4c3455c89d5f82a11dd2df162b007350a976294d224c22ad1f221502e624db9` |
| Slate capture | `cdd8abbc904363a301c690a7f28b21067c735962206b6902d1b81d1c060d1901` |

The last change affects session operation reporting and panel feedback.
Reuse the unchanged clipboard path at its observed scope. Actual provider
feedback, wider session and logout paths, installed profiles, other
themes, sanitizers and platform qualification remain for the combined
checks. No real power action or secure unlock occurred. AMD64 remains
deferred, physical docking stays under #222 and #43/#80 stay parked.
