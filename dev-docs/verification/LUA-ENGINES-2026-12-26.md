# Isolated Lua settings callback comparison, December 26, 2026

[Desktop #50](https://github.com/gonz0w/aether-desktop/issues/50) remains open.
Both engines handled a short synthetic settings callback. Only official Lua
ran a coroutine. Keep callbacks synchronous for the next comparison while
the host handles asynchronous work. Neither probe qualifies an engine for
installation. No dependency was added to the desktop build.

## Inputs and ownership

- [Official Lua 5.5.1](https://www.lua.org/ftp/) released July 24, 2026.
  The archive digest below matched. The [C probe](../../tests/lua_eval/official.c)
  links the static Lua archive and uses libm and libc on the test image.
  Its callback carries a pointer to stack-owned state valid until lua_close.
  A separate C worker would need its own typed IPC adapter.
- [Shopify/go-lua](https://github.com/Shopify/go-lua/tree/91a00493ef08bdb8d3fd0d21ab137dd5ca7bca5d)
  at `91a00493ef08` dated December 17, 2026 implements a Lua 5.2 profile.
  The [Go probe](../../tests/lua_eval/shopify.go) uses a Go closure, no cgo
  and no additional nonstandard modules. The dependency declares Go 1.22,
  above FvwmPrompt's current module directive of 1.21. Its README identifies
  missing coroutines and weak tables. Its library registry omits coroutine.
- Both inputs use MIT terms. Preserve upstream notices if distributing.
  Dates identify the evaluated sources only. Maintenance and security
  review remain adoption gates. See the [engine criteria](../decisions/RUNTIME-GO-LUA-2026-10-06.md#go-lua-adoption-gate).

## Workload and boundaries

The [fixed source](../../tests/lua_eval/workload.lua) uses string and table
operations. Neither adapter opens base, I/O, OS, package or debug libraries.
The native adapter also opens coroutine. The probes reject malformed syntax,
check that text compilation leaves an initialization marker absent, execute
the chunk and verify that marker. A deliberate nil call fails inside a
protected call. Resetting the stack permits the next callback to succeed.

The callback proposes a synthetic dark palette. The host rejects a numeric
generation and a string with an embedded trailing NUL. It accepts one exact
pair of strings (`18446744073709551615` and `9007199254740993`) and rejects
the fourth request even with correct values. The official VM also yields
and resumes both strings. The Go probe verifies the absence of coroutine
support in its selected libraries. No settings are changed.

## Measurements

[Ten fresh processes per engine](LUA-ENGINES-2026-12-26.json) ran in
alternating order. Times include process startup, loading, both calls
and exit. The extra native coroutine work, linkage and default Go debug
information differ. These measurements do not rank steady-state VM speed.

| Probe | Executable bytes | Median elapsed µs | Median CPU µs |
| --- | ---: | ---: | ---: |
| Official | 294064 | 794 | 404 |
| Shopify | 3481091 | 1336.5 | 1080 |

Both median high-water readings were 10948 KiB. The Linux child accounting
includes the pre-exec supervisor footprint. It cannot resolve engine memory
cost. Measure resident memory after exec and idle work in the next trial.

The [measurement harness](../../tests/lua_eval/measure.py) caps address
space at 2 GiB and CPU at five seconds, with a three-second subprocess
timeout. Only the fixed input was run. The host-call counter limits accepted
work, not execution time. Official Lua offers a custom allocator and count
hooks. Shopify/go-lua has count hooks and shares the Go heap. Neither probe
tested instruction exhaustion, protected-call recovery from a budget fault,
allocation pressure or untrusted code. Check these before selection, then
exercise cancellation, reload generations, real IPC and a useful X client.
[Aether #481](https://github.com/gonz0w/Aether/issues/481) tracks worker
limits and termination. No Aether or installed evidence is claimed.

## Reproduction

Use an empty disposable Linux directory. Copy the four files from
[tests/lua_eval](../../tests/lua_eval) and the official archive there.
Stage the pinned module from a verified download cache with the
`github.com/!shopify/go-lua/@v` directory under the working directory.
Use an unprivileged, offline account. The recorded image was
`fvwm-x-local/text-atspi:20261129-ready` (`4c888f9e`), ARM64 Linux,
two CPUs, 3 GiB RAM, GCC 13.3 and Go 1.27.2. CPU execution mode was
not independently established. Generate an empty config.h for this
standalone probe. The shipping Meson configuration is unused.

```sh
set -eu
export GOPROXY="file://$PWD" GOTOOLCHAIN=local CGO_ENABLED=0
echo '1c4b4068d67061f2a2231ad2b5422e77acea1487ea9890f6320af614f4373dce  lua-5.5.1.tar.gz' | sha256sum -c -
tar -xzf lua-5.5.1.tar.gz
make -j2 -C lua-5.5.1/src liblua.a >official.log 2>&1 || { tail -10 official.log; exit 1; }
touch config.h
python3 -c 'from pathlib import Path; print("static const char workload[] = {" + ",".join(map(str,Path("workload.lua").read_bytes())) + ",0};")' >workload.h
cc -std=c11 -Wall -Wextra -Werror -O2 -Ilua-5.5.1/src official.c lua-5.5.1/src/liblua.a -lm -o official
go mod init example.invalid/desktop-lua-eval
go mod edit -require=github.com/Shopify/go-lua@v0.0.0-20261217191530-91a00493ef08
printf '%s\n' 'github.com/Shopify/go-lua v0.0.0-20261217191530-91a00493ef08 h1:buYniz9DbCFJTqCqbMexUnZTABncpivQfYomyeIuseo=' 'github.com/Shopify/go-lua v0.0.0-20261217191530-91a00493ef08/go.mod h1:M4CxjVc/1Nwka5atBv7G/sb7Ac2BDe3+FxbiT9iVNIQ=' >go.sum
go build -mod=readonly -trimpath -o shopify shopify.go
go mod verify
go vet shopify.go
sha256sum workload.lua official.c shopify.go official shopify
wc -c official shopify
timeout 45 python3 -B measure.py >samples.json
```
