# Source and instruction limits for one palette callback

[Desktop #50](https://github.com/gonz0w/aether-desktop/issues/50) remains
open. The [disposable probe](../../tests/lua_eval/palette/main.go) now
exits with status 70 at its 1,000-instruction hook. This prevents a Lua
error handler from converting exhaustion into a palette proposal. Only
the worker exits. The controller already treats a failed child as a
failed job and owns cleanup. Do not use this exit policy in a resident
host or a process that owns pending writes.

## Evidence

The [tests](../../tests/lua_eval/palette/main_test.go) ran in a scratch
module on offline ARM64 Linux with Go 1.27.2 and the same pinned
Shopify/go-lua revision as the [first worker check](LUA-DISPOSABLE-2026-12-26.md).

- Ten compiler cases passed. Two valid 4,096-byte chunks compiled,
  including one with a marker that stayed unset. Empty input, 4,097
  bytes, a binary signature, NUL, invalid UTF-8 and incomplete syntax
  were refused. The parser rejected 256 nested parentheses and 220
  locals within the byte cap.
- Eight child cases passed. Direct exhaustion, protected calls with and
  without an error handler, a retry loop and cumulative short calls all
  exited 70 with empty output. An ordinary unhandled error exited 1.
  A handled ordinary error and a fresh normal callback each returned
  the expected proposal with ID `9007199254740993`. The three-second
  parent timeout was never needed.
- Only the test binary opens the base library for protected-call cases.
  The rebuilt standalone executable still opens no libraries. All
  three [controller checks](../../bin/FvwmPrompt/internal/desktopcontroller/palette_job_test.go)
  for dark, light and automatic appearance passed with that executable.

The 4 KiB limit is a probe choice for fixed source. No user script
channel or shipped dependency was introduced. Byte counts cannot cap
parser allocations, and a hook cannot interrupt a blocking host call.
Keep [Aether #481](https://github.com/gonz0w/Aether/issues/481) open for
native process limits. Neither engine selection nor installed startup
is qualified by this result.

## Reproduction

Follow the [previous setup](LUA-DISPOSABLE-2026-12-26.md#reproduction)
through the scratch module build, verification and vet. Inside its
subshell after `sha256sum`, run the probe tests. Then leave the subshell
and run the focused provider check from the same checkout.

```sh
# Inside the probe subshell
timeout 45 go test -mod=readonly -count=1 -v -timeout=30s -run '^Test(CompileOnly|DisposableBudget)$' .
# Outside the subshell, from the checkout root
cd bin/FvwmPrompt
set -eu
export FVWM_TEST_PALETTE_WORKER=/tmp/palette-worker
timeout 90 go test -mod=vendor -count=1 -timeout=30s -v -run '^TestPaletteJobLua$' ./internal/desktopcontroller
```

Worker SHA-256 was
`2a54cc2e863fdaae4a6631017f2869d70131ef0c3c6500697ae4749a6a729142`.
