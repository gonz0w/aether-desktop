# Official Lua and Shopify through the same palette worker

Both engines passed the same validation-only contract for
[Desktop #50](https://github.com/gonz0w/aether-desktop/issues/50).
Official Lua is the stronger candidate for a per-state allocation ceiling.
It adds a C toolchain and a native library to the worker build. Review
the fixes since 5.5.1 and maintenance of both candidates before choosing
a shipping pin. No installed code or dependency changed.

## What crossed the boundary

The [Go worker](../../tests/lua_eval/palette/main.go) owns framing,
source checks, opaque counters, enum validation and the reply. Both
engines receive a fresh state per evaluation, text only, no libraries
and a 1,000-instruction count hook. The fixed rule, replacement preflight
and callback use the same paths as the [replacement checks](LUA-RELOAD-2026-12-26.md).

The [default adapter](../../tests/lua_eval/palette/shopify.go) uses
Shopify 91a00493ef08 without cgo. With `officiallua`, the
[Go adapter](../../tests/lua_eval/palette/official.go) copies source
and two enum strings into C. The [C evaluator](../../tests/lua_eval/palette/official.c)
keeps protected calls and hook execution in C, copies at most 256 result
bytes by length and closes the state before returning. The Go host never
loads the VM. The 256 KiB ceiling covers live Lua allocator requests only.
Process memory, termination and cleanup on Aether remain with
[Aether #481](https://github.com/gonz0w/Aether/issues/481).

## Linux results

| Disposable worker | Shared protocol subtests | Host tests under Go race detection | Unstripped bytes |
| --- | ---: | ---: | ---: |
| Shopify | 40 | 13 | 4,597,314 |
| Official 5.5.1 | 40 | 13 | 3,800,160 |

The shared cases cover every palette and appearance combination,
malformed frames, exact counters, invalid encodings, embedded NUL and
oversized results. The host runs included actual callback, replacement
and event paths plus common supervisor fixtures. The race detector
covered Go host code only. Module verification, vet for both builds
and host packages, C warnings and source hash comparisons passed.

Official Lua refused a doubling string workload before its valid return,
then accepted the fixed rule in a fresh state. An infinite loop exited
with status 70 and no output. Shopify compile-only and protected-call
regressions passed. No claim of equivalent language support, instruction
cost, installed size or target qualification follows from these checks.
See [language coverage](LUA-ENGINES-2026-12-26.md) and [costs](LUA-COST-2026-12-26.md).

## Reproduction

Use the [offline archive and checksum](LUA-ENGINES-2026-12-26.md#reproduction)
to build `/tmp/lua-5.5.1/src/liblua.a`. Use the [scratch module setup](LUA-DISPOSABLE-2026-12-26.md#reproduction)
through the default worker build and vet. This run used Linux ARM64,
Go 1.27.2, two CPUs and 3 GiB RAM. From the disposable palette directory
with cgo initially disabled, run the following in a subshell.

```sh
set -eu
timeout 60 go test -mod=readonly -count=1 -timeout=30s -v .
touch config.h
export CGO_ENABLED=1 CGO_CFLAGS="-I/tmp/lua-5.5.1/src -O2" CGO_LDFLAGS="/tmp/lua-5.5.1/src/liblua.a -lm"
cc -std=c11 -Wall -Wextra -Werror $CGO_CFLAGS -fsyntax-only official.c
go build -tags officiallua -mod=readonly -trimpath -o /tmp/official-worker .
go vet -tags officiallua -mod=readonly .
sha256sum /tmp/official-worker
wc -c /tmp/palette-worker /tmp/official-worker
timeout 60 go test -tags officiallua -mod=readonly -count=1 -timeout=30s -v .
```

From `bin/FvwmPrompt` with the default Linux cgo environment run

```sh
set -eu
export FVWM_TEST_PALETTE_WORKER=/tmp/palette-worker
timeout 90 go vet -mod=vendor ./internal/desktopsettings ./internal/desktopcontroller
timeout 120 go test -race -mod=vendor -count=1 -timeout=40s -v -run '^Test(PaletteJob(Framing|Cancellation|CancelAfterExit|Lua)|PaletteWorker|PaletteReplacement|PaletteEvents)' ./internal/desktopsettings ./internal/desktopcontroller
export FVWM_TEST_PALETTE_WORKER=/tmp/official-worker
timeout 120 go test -race -mod=vendor -count=1 -timeout=40s -v -run '^Test(PaletteJob(Framing|Cancellation|CancelAfterExit|Lua)|PaletteWorker|PaletteReplacement|PaletteEvents)' ./internal/desktopsettings ./internal/desktopcontroller
```

Worker SHA-256 values were
`359b35ef102cba8e50909d192e271f7d21634efb528bec4e7b691f062cd65c98`
for Shopify and
`87763c28156d4434c6360abf96e8501a5cccc3a41a1e9333a1cfef7572ea2e47`
for official Lua.
