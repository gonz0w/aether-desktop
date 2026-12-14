# Saved preferences, image restoration and session recovery

December 13, 2026 · [#70](https://github.com/gonz0w/fvwm-x/issues/70)
and [#72](https://github.com/gonz0w/fvwm-x/issues/72) · PR469 base
`6b38fb1f472d92a3876b3e9c013e29f64d4dff23`

A writable MFL settings action can request one typed appearance choice.
The desktop retains the operation and the native dialog owns Save.
The core retains the original resources throughout its existing lease.
The session parent separately reports missing readiness and launch outcomes.
No configuration migration, new image loader, remote Save or service
ownership change.

## Focused checks

Used the offline two-CPU LinuxKit ARM64 lab with the existing PR452
[build control](VERIFICATION-2026-12-13-BUILD-CONTROL.md), PNG support and
PR469 Go cache. The lead keeps the compact logs, manifests and generated
manuals under `builddir/r1-preference-preview-20261213` through shared
review. The guest workspace under `/tmp` uses the same basename.

- Compiled the [request test](../../tests/test_mfl_request.c) and new
  enum declaration with the original parser. The first valid preview
  failed at the parse assertion. Replayed the retained Meson compile
  and link commands for test-mfl-request and FvwmMFL against the new
  sources with private outputs and unchanged library dependencies.
  The updated parser passed. Rebuilt the parser and test translation
  units with GCC 13, `-fsanitize=address,undefined -fno-omit-frame-pointer
  -fno-sanitize-recover=all`. The test passed with leak detection and
  halt-on-error enabled. This covers those units in the guest only.
- Go 1.27.2 built FvwmDesktop with PNG enabled and fvwm-session.
  Vet, ordinary tests and race tests passed across the four affected
  packages. The [controller cases](../../bin/FvwmPrompt/internal/desktopcontroller/preference_operation_test.go)
  cover busy, stale and full admission, expiration, cancel across a poll,
  single-key persistence, an external file change, lost replies, a wrong
  generation, conflict and mismatched opacity leases. The
  [owner cases](../../bin/FvwmPrompt/internal/sessionowner/observation_test.go)
  cover failed readiness, preservation of a probe, policy or observed
  locker, and six application outcomes. These are policy and directed
  reply checks. The new owner methods have no unchanged-base test run.
- Rendered FvwmMFL, FvwmDesktop and fvwm-session with Asciidoctor
  `--failure-level WARN -b manpage` and formatted each with `mandoc -Tascii`.

Equivalent package selection from `bin/FvwmPrompt` with the repository
default-config available and a private cache follows.

```sh
export GOTOOLCHAIN=local GOPROXY=off GOFLAGS=-mod=vendor GOMAXPROCS=2
set -- ./internal/desktopcontroller ./internal/sessionowner \
    ./cmd/fvwmdesktop ./cmd/fvwmsession
go vet "$@"
go test -count=1 "$@"
GORACE=atexit_sleep_ms=0 go test -race -count=1 "$@"
```

## Private X observations

Use the retained control as B, the three candidate executables as MFL,
DESKTOP and SESSION, and a fresh output directory as OUT. Run from the
repository root with Xvfb and xwininfo available.

```sh
export FVWM_IMAGE_SVG_WORKER="$B/bin/fvwm-image-svg-worker"
export FVWM_IMAGE_EFFECT_WORKER="$FVWM_IMAGE_SVG_WORKER"
export FVWM_DESKTOP_WORKER="$B/bin/FvwmPrompt/fvwm-desktop-worker"
set -- --fvwm "$B/fvwm3" --mfl "$MFL" --desktop "$DESKTOP"
python3 -B tests/live_x/mfl_settings_live.py "$@" --artifacts-dir "$OUT/settings"
python3 -B tests/live_x/mfl_operations_live.py "$@" --artifacts-dir "$OUT/operations"
python3 -B tests/live_x/mfl_preference_live.py "$@" \
    --backer "$B/modules/FvwmBacker/FvwmBacker" \
    --form "$B/modules/FvwmForm/FvwmForm" --worker "$FVWM_IMAGE_SVG_WORKER" \
    --artifacts-dir "$OUT/preference"
python3 -B tests/live_x/session_recovery_live.py "$@" --build "$B" \
    --session "$SESSION" --execution-profile linuxkit-arm64 \
    --cases no-ack normal-stop --observe-inventory --artifacts-dir "$OUT/recovery"
```

- The settings fixture expected 30 keys. The captured snapshot and
  registry had 38. Updated the exact set, schema 12 and compact value
  expansion. Read-only refusal, directed writes, watches, partial replies,
  timeouts and reconnect passed. The operations check now names the
  session targets as well as both worker targets. It passed cancellation,
  retention and rejection of preview through generic operation start.
- The [preview witness](../../tests/live_x/mfl_preference_live.py)
  disconnected after acceptance, retrieved the running record, rejected
  stale cancellation and withdrew its private wallpaper directory.
  Cancellation restored the identical published pixmap, geometry and
  pixel hash. No settings file appeared. A second preview received Return
  in the actual FvwmForm. The new pixmap remained, the file contained
  palette ink and the provider generation changed.
- The [recovery fixture](../../tests/live_x/session_recovery_live.py)
  observed zero scans or applications after a missed startup acknowledgment.
  The core remained usable and the desktop reported unavailable discovery
  without claiming secure readiness. The first mixed case used an absent
  executable. XDG discovery correctly skipped it before launch. A private
  executable with an absent interpreter reached Start and failed there.
  Set the fixture state file to mode 0600 so both consumers could read it.
  Both cases passed. The normal run observed two attempts, one failure
  and one independent child still alive after wrapper shutdown. The fixture
  released its child. Shortened status text to fit the 48-byte public
  detail budget and repeated only affected owner checks and both X cases.

## Repository checks

Repository and link checks, lint, staged storage checks, whitespace,
Go formatting and source matching passed. An additional `make verify`
stopped in the maintenance suite with one error and 21 skips out of
141 tests. The config localization manifest has a stale digest for
`default-config/desktop.fvwm`. Running the exact inventory test with
the original test, tools, manifest and two configuration files archived
from PR469 reproduced the same error. These inputs are unchanged here.
Keep the manifest review with parked #80. The later portable groups in
that command did not execute. The full target remains failing.

## Source and result receipts

The input manifest uses sorted repository paths for the 22 changed source,
test and manual files. Its guest hashes matched the checkout.

| Input or result | SHA-256 |
| --- | --- |
| inputs.sha256 | `8b53e8619bc6f829ddb0cc2fb3a3c85fd1de964429fbedebc5e006af9668d881` |
| FvwmMFL | `58ff700accc0786510b3b43712647644b892a3df2039269f0cb8f94e515ec39f` |
| FvwmDesktop | `afaae984b33e5ab12e51a4e1e09d41abe4be28ab675c8acee0afc7f0baf80a9b` |
| fvwm-session | `f920469c44f1981a55018518c354442f20bc4361b4093e55db1ed48c6665b8ae` |
| Preview evidence | `b5580588765f9e69dbeafbbbdc1f93e69fdd3c9e2154f878a61722771f6ab227` |
| Final recovery evidence | `3fc8f6c2fabcb6d6faf12a5d714900ba5d11beef53658bf3d964cc9a8aa26a29` |

Reuse [PR469](VERIFICATION-2026-12-13-SESSION-REPLIES.md) for unchanged
clipboard and reply checks. Shared provider, restart and logout coverage,
cross-domain review, theme inspection, installed profiles, native sanitizers
and release qualification remain open. No secure locker, real power or
physical hardware test. Keep #222 flagged, AMD64 deferred and #43/#80 parked.
