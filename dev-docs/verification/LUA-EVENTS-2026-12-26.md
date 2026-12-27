# Palette events and explicit shutdown

The [event owner](../../bin/FvwmPrompt/internal/desktopcontroller/palette_events.go)
is an evaluation path for [Desktop #50](https://github.com/gonz0w/aether-desktop/issues/50).
It has no installed subscription. The serial caller supplies snapshots,
selects on the callback and replacement completion channels, and submits
only returned validation requests to the existing settings provider.

## Delivery contract

Keep one observation containing the provider, generation, palette and
appearance. Ignore identical samples. Invalid input clears the observation
and cancels pending delivery. A change retires the active callback but
leaves its slot occupied until collection. Only the newest observation
runs next, even if its values match the retired job. A failed callback
does not retry on identical samples.

A failed [replacement](LUA-RELOAD-2026-12-26.md) leaves delivery alone.
A successful publication samples the latest valid observation once.
Shutdown immediately rejects new work, drops retained state and cancels
both supervisors. Wait for the returned channel before leaving the host.
Repeated shutdown calls return the same completion signal.

## Linux evidence

The [tests](../../bin/FvwmPrompt/internal/desktopcontroller/palette_events_test.go)
submitted 1,000 alternating palette changes before collecting a completed
job. The old reply stayed retired and mutating the original map did not
change the queued value. Checks also covered provider and generation
changes, invalid data, replacement with and without an active callback,
and shutdown with both slots occupied. The provider validated the
proposal without persistence or application.

Thirteen focused tests passed under race detection. Module verification,
worker and host vet, and the source hash comparison passed. No X session
or installed guest ran. Engine selection and native resource limits
([Aether #481](https://github.com/gonz0w/Aether/issues/481)) remain open.

## Reproduction

Use the [disposable worker setup](LUA-DISPOSABLE-2026-12-26.md#reproduction)
with Linux ARM64, Go 1.27.2, two CPUs and 3 GiB RAM. Worker SHA-256 was
`5ee91109e9c57b047b44b0ecb4a35d689cfb66c6036155fc2e9ec2dadab2c489`.
Run from `bin/FvwmPrompt` with cgo enabled for the race detector.

```sh
set -eu
export FVWM_TEST_PALETTE_WORKER=/tmp/palette-worker
timeout 90 go vet -mod=vendor ./internal/desktopsettings ./internal/desktopcontroller
timeout 120 go test -race -mod=vendor -count=1 -timeout=40s -v -run '^Test(PaletteJob(Framing|Cancellation|CancelAfterExit|Lua)|PaletteWorker|PaletteReplacement|PaletteEvents)' ./internal/desktopsettings ./internal/desktopcontroller
```
