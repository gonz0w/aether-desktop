# Replacing a palette rule while a callback is pending

[Desktop #50](https://github.com/gonz0w/aether-desktop/issues/50) remains
open. A failed replacement preserved the working rule and its queued
reply. A successful replacement retired that reply and the next callback
used the new rule. No installed entry point or preference changed.

## Host and worker contract

The [serial host](../../bin/FvwmPrompt/internal/desktopcontroller/palette_job.go)
copies at most 4,096 bytes of explicitly selected, trusted Lua source.
One replacement check may run alongside one callback. The caller must
collect both completions, including after cancellation. A second check
is refused while the first is outstanding. Only the owner publishes a
new generation after an exact acknowledgment and successful exit.
The candidate and its executable path stay together. The trusted
executable itself must remain stable at that path.

The [disposable probe](../../tests/lua_eval/palette/main.go) accepts
two private modes in addition to its fixed no-argument rule.

- `--preflight-v1` reads source through EOF. This **executes** the
  candidate against all four palettes and three appearances, in a
  fresh interpreter per combination. Only valid palette strings are
  accepted. The only success response is the five bytes `ready`.
  Never use this mode for data-only preferences or CFG validation.
- `--callback-v1` reads a two-byte big-endian source length, the exact
  retained source bytes, then one [appearance event](LUA-PALETTE-2026-12-26.md)
  through EOF. The separate 256-byte event and reply limits still apply.
  A callback can propose validation only. No source comes from settings.

Each invocation runs with an empty environment, a two-second supervisor
deadline and no opened Lua libraries. Each evaluation has a 1,000-instruction
hook. These controls do not bound all memory or provide a sandbox.
[Aether #481](https://github.com/gonz0w/Aether/issues/481) tracks native
resource limits and termination.

## Linux evidence

The [host tests](../../bin/FvwmPrompt/internal/desktopcontroller/palette_reload_test.go)
published a Grove rule and changed the caller's source buffer immediately
after submission. Syntax failure, wrong type, a bad result confined to one
input pair, a runtime error and instruction exhaustion each preserved the
pending Grove result at generation 1. A valid replacement discarded the
old completion and proposed Dune at generation 2. Redirecting the callback
to a different executable path failed.

A separate Go test process wrote `ready` and then panicked. The supervisor
discarded its output. Missing executable, wrong or extra acknowledgment
bytes, nonzero exit, cancellation after success and timeout also failed
closed. This checks process containment, not recovery within a panicking VM.

The [worker tests](../../tests/lua_eval/palette/main_test.go) included
one deliberately invalid rule per input pair. All twelve were refused.
Five probe tests with 53 subtests passed, plus 11 host tests across two
packages with the race detector. Module verification and vet passed.
No X11 walkthrough or installed run was repeated at this boundary.

## Reproduction

Use the [disposable Linux setup](LUA-DISPOSABLE-2026-12-26.md#reproduction)
with Go 1.27.2 on ARM64, two CPUs and 3 GiB RAM. After building the worker
in the scratch module, run the probe command there with cgo disabled.
Run the remaining commands from `bin/FvwmPrompt` outside that subshell.

```sh
timeout 60 go test -mod=readonly -count=1 -timeout=30s -v -run '^Test(CompileOnly|DisposableBudget|Palette)' .
```

```sh
set -eu
export FVWM_TEST_PALETTE_WORKER=/tmp/palette-worker
timeout 90 go vet -mod=vendor ./internal/desktopsettings ./internal/desktopcontroller
timeout 120 go test -race -mod=vendor -count=1 -timeout=40s -v -run '^Test(PaletteJob(Framing|Cancellation|CancelAfterExit|Lua)|PaletteWorker|PaletteReplacement)' ./internal/desktopsettings ./internal/desktopcontroller
```

Worker SHA-256 was
`d18f7c7c98cd93e7ec203b845b8e7979b71105925a444a56b9569b0af06d8fb7`.
