# Palette proposal validation for an isolated worker

[Desktop #50](https://github.com/gonz0w/aether-desktop/issues/50) stays open.
The [host policy](../../bin/FvwmPrompt/internal/desktopsettings/palette_worker.go)
supports one callback per serial owner. A successful callback produces
an ordinary settings validation request. It cannot save, preview, run
commands or select a provider. No script engine runs in this check.

## Private message contract

Each direction carries one JSON object of at most 256 bytes. The future
process adapter must enforce the cap while reading and associate the
completion with the original host ticket. An example exchange follows.

```json
{"version":1,"event":"appearance","id":"1","script":"1","palette":"slate","appearance":"dark"}
```

```json
{"version":1,"id":"1","script":"1","action":"validate","palette":"ink"}
```

The script generation and callback ID are opaque strings. Only the host
keeps the settings provider and generation. Begin rejects a second
pending callback. Cancel invalidates one ticket, and publication of a
validated replacement retires the previous generation. Failed script
validation must skip publication. Late completions cannot retire another
ticket. A malformed terminal reply consumes its own ticket to prevent
retries. Counters refuse wraparound.

## Linux checks

The [policy tests](../../bin/FvwmPrompt/internal/desktopsettings/palette_worker_test.go)
passed projection, malformed and oversized input, cancellation, replacement,
duplicate delivery, full-width IDs and exhaustion.

The [controller test](../../bin/FvwmPrompt/internal/desktopcontroller/palette_worker_test.go) sent the
encoded proposal through the provider's hex IPC handler and reassembled
its bounded MFL reply parts. The current generation validated an ink
candidate. Changing the settings generation during the callback yielded
`stale_generation`. Both cases preserved the settings snapshot and state
file, left the work queues empty and emitted only provider replies.

Use the repository's vendored modules and default-config fixtures. From
`bin/FvwmPrompt` on offline ARM64 Linux with Go 1.27.2, run these commands
for each package in turn. The recorded lab used two CPUs and 3 GiB RAM.

```sh
set -eu
export GOPROXY=off GOTOOLCHAIN=local
for pkg in ./internal/desktopsettings ./internal/desktopcontroller
do
    timeout 90 go vet -mod=vendor "$pkg"
    timeout 90 go test -mod=vendor -count=1 -timeout=30s -v -run '^TestPaletteWorker' "$pkg"
done
```

Vet and all five top-level tests passed. These are component checks
using a simulated worker reply and an in-process provider. The next
check needs a real worker with bounded framing, deadlines and process
cleanup. [Aether #481](https://github.com/gonz0w/Aether/issues/481)
tracks native enforcement. No X session or installed acceptance is claimed.
