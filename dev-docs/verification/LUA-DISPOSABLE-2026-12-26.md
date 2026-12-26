# Disposable Lua palette worker on Linux

[Desktop #50](https://github.com/gonz0w/aether-desktop/issues/50) remains open.
A [fixed Lua rule](../../tests/lua_eval/palette/palette.lua) ran in a
fresh process for each appearance event. The provider validated ink for
dark, dune for light and the current grove palette for automatic mode.
The test supplied these events and dispatched the proposals through the
existing in-process settings IPC handler. No preferences were saved.

## Ownership and limits

The [serial host](../../bin/FvwmPrompt/internal/desktopcontroller/palette_job.go)
reserves one slot through collection, including after cancellation.
An asynchronous job uses the existing [child supervisor](../../bin/FvwmPrompt/internal/desktopcontroller/jobs.go)
with a host-selected absolute executable, no additional arguments and
an empty environment. Other desktop helpers keep their usual environment.
Each direction carries one [palette message](LUA-PALETTE-2026-12-26.md)
of at most 256 bytes, terminated by EOF. Reads allow one extra byte to
detect overflow. Only the owner can accept the result. It checks for
cancellation again at collection, even when the process has exited.
Owners must drain completions during shutdown.

The [test executable](../../tests/lua_eval/palette/main.go) validates
the JSON, passes only two enum strings to a fixed chunk, opens no libraries
and installs a 1,000-instruction hook. The program uses the previously
[pinned Go interpreter](LUA-ENGINES-2026-12-26.md) in a scratch module.
There is no installed helper or active controller startup path.

## Evidence

Ten top-level tests passed with the Go race detector on the two host
packages. The worker executable was built separately without race
instrumentation. Module verification and vet passed.

- [Process tests](../../bin/FvwmPrompt/internal/desktopcontroller/palette_job_test.go)
  checked all three proposals and refusal of malformed input. Peers
  exercised absent, truncated, repeated and oversized output, a failed
  exit after a reply and cancellation after successful exit.
- Cancellation, publication of a replacement and the two-second deadline
  stopped a sleeping peer. Each case observed the leader PID gone after
  collection and admitted another job. The shared supervisor tests
  covered a descendant retaining stdout and a leader closing output early.
- The previous policy and settings IPC checks passed, including stale
  generation refusal. No X server or guest was involved.

An empty environment and a fixed script do not establish a sandbox.
The deadline bounds normal worker supervision. It cannot preempt
a blocked OS launch or guarantee a hard memory cap. Native termination
and resource limits remain with [Aether #481](https://github.com/gonz0w/Aether/issues/481).
Engine selection and user-script loading remain open.

## Reproduction

Use a disposable offline ARM64 Linux checkout with Go 1.27.2, GCC,
two CPUs and 3 GiB RAM. Stage the verified Shopify download cache
under `/tmp/proxy/github.com/!shopify/go-lua/@v`. Start at the checkout
root. The first subshell creates module files only in the disposable
copy of the probe directory.

```sh
set -eu
export GOTOOLCHAIN=local GOPROXY=off
(
cd tests/lua_eval/palette
set -eu
export GOPROXY=file:///tmp/proxy CGO_ENABLED=0
go mod init github.com/fvwmorg/FvwmPrompt/paletteprobe
go mod edit -require=github.com/fvwmorg/FvwmPrompt@v0.0.0 -replace=github.com/fvwmorg/FvwmPrompt=../../../bin/FvwmPrompt
go mod edit -require=github.com/Shopify/go-lua@v0.0.0-20261217191530-91a00493ef08
printf '%s\n' 'github.com/Shopify/go-lua v0.0.0-20261217191530-91a00493ef08 h1:buYniz9DbCFJTqCqbMexUnZTABncpivQfYomyeIuseo=' 'github.com/Shopify/go-lua v0.0.0-20261217191530-91a00493ef08/go.mod h1:M4CxjVc/1Nwka5atBv7G/sb7Ac2BDe3+FxbiT9iVNIQ=' >go.sum
go build -mod=readonly -trimpath -o /tmp/palette-worker .
go mod verify
go vet -mod=readonly .
sha256sum /tmp/palette-worker
)
cd bin/FvwmPrompt
set -eu
export FVWM_TEST_PALETTE_WORKER=/tmp/palette-worker
timeout 90 go vet -mod=vendor ./internal/desktopsettings ./internal/desktopcontroller
timeout 120 go test -race -mod=vendor -count=1 -timeout=40s -v -run '^Test(PaletteJob|PaletteWorker|ChildDuplex)' ./internal/desktopsettings ./internal/desktopcontroller
```

The measured executable SHA-256 was
`2edde51f3c5993652c8880492c1be8e5ae44a82f2272ce3fd1879f5da27e6f6b`.
