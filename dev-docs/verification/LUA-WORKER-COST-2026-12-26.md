# Cost of a complete disposable Desktop palette worker

[Desktop #50](https://github.com/gonz0w/aether-desktop/issues/50) remains
open. Shopify had lower median launch times and CPU use on this Linux
host. The framed callback was faster with Shopify in six of ten pairs.
The ranges overlap. Do not choose an engine on this timing difference
alone. Official Lua supports a per-state allocation ceiling and produced
the smaller executable. Both still require [native process controls](https://github.com/gonz0w/Aether/issues/481).

## Matched results

These are medians of ten observations per engine from the
[raw samples](LUA-WORKER-COST-2026-12-26.json). Each timed request
launched a fresh process with an empty environment and included input,
execution, output collection and exit. Wall time includes startup.
CPU is child user plus system time. The fixed request runs the embedded
rule. Preflight checks all twelve input combinations. The callback
carries a copy of the same rule in the source frame.

| Request | Official wall µs | Shopify wall µs | Official CPU µs | Shopify CPU µs |
| --- | ---: | ---: | ---: | ---: |
| Fixed | 1,673 | 1,429 | 1,702 | 1,357 |
| Preflight | 1,305 | 1,229 | 1,434 | 1,007 |
| Framed callback | 1,261 | 1,078 | 1,258 | 922 |

The callback ranges were 785–1,590 µs for official Lua and 684–1,299 µs
for Shopify. Engine order alternated by pair. Request order stayed fixed.
Cache warmth and scheduling can affect these short samples. This measures
standalone workers. It excludes the Desktop supervisor, IPC and rendering.
The [earlier batch comparison](LUA-COST-2026-12-26.md) reused one VM for
10,000 calls. Its timing answers a different question.

## Memory and idle work

| Observation | Official | Shopify |
| --- | ---: | ---: |
| Unstripped worker bytes | 3,800,192 | 4,597,314 |
| Callback child high-water RSS, KiB | 7,436 | 7,580 |
| Live RSS with input held, KiB | 4,212 | 2,978 |
| EOF through exit, µs | 800 | 560 |
| CPU ticks in each held interval | 0 | 0 |

Linux child high-water RSS can include resident pages from before exec.
Do not use it as a Lua heap measurement. The separate [held samples](../../tests/lua_eval/worker_cost/idle_linux.go)
wrote a full frame, held stdin open for 50 ms, read live RSS from
smaps_rollup and observed process CPU ticks over another 250–256 ms.
No interval advanced the tick counter at 100 Hz. Sub-tick work is
possible. This is the cost of waiting for EOF before evaluation. There
is no resident worker between requests in the disposable design. The
timed requests above contain no artificial wait.

The official worker embeds the static Lua archive through cgo. Its
direct dynamic dependencies were libm.so.6, libc.so.6 and
ld-linux-aarch64.so.1. The Shopify binary had no dynamic section.
These are Linux build observations. Full installed closure, native
costs and an engine decision remain open.

## Reproduction

Use the [snapshot build](LUA-SNAPSHOT-2026-12-26.md#reproduction) and
verify both worker hashes there before running the [sampler](../../tests/lua_eval/worker_cost/main_linux.go).
The isolated Linux ARM64 lab used two CPUs, 3 GiB RAM, Go 1.27.2 and
no network. CPU execution mode was unverified. Use a private scratch
environment with only the trusted workers at the named paths. From
tests/lua_eval/worker_cost run the following.

```sh
set -eu
export CGO_ENABLED=0 GO111MODULE=off
go vet .
go test -v -count=1 -timeout=10s .
go build -trimpath -o /tmp/worker-cost .
sha256sum /tmp/worker-cost
getconf CLK_TCK
timeout 45 /tmp/worker-cost >samples.json
```

All 80 processes returned the exact expected bytes, empty stderr and
zero status. The sampler rejects excess output and limits each child
to two seconds. Tests covered framing, capture bounds and process
accounting. Module verification, C warnings and Go vet passed. The
checked-in JSON changes whitespace only. Group Samples by Engine,
take each field's median and divide nanoseconds by 1,000 for µs.
