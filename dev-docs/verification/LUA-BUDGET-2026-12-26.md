# Lua callback limits and recovery on Linux

[Desktop #50](https://github.com/gonz0w/aether-desktop/issues/50) remains open.
Both probes recovered from an instruction stop. Official Lua also rejected
an allocation and ran another callback within its original limit. Prefer
official Lua for the next worker prototype if the worker can carry a
separate C adapter. Keep the engine decision open until the remaining
[adoption checks](../decisions/RUNTIME-GO-LUA-2026-10-06.md#go-lua-adoption-gate).

## Results

Five fresh processes per adapter ran the same [finite chunk](../../tests/lua_eval/budget/budget.lua)
with no standard libraries opened. A count hook set to 1,000 instructions
interrupted a 100,000-iteration loop. Each probe required exactly one hook
hit and its specific error. With the hook removed, the same state had to
return the exact string `9007199254740993` before and after the memory test.

- [Official Lua](../../tests/lua_eval/budget/official.c) capped live
  Lua allocator requests at 256 KiB from state creation through close.
  Filling a table with 131,072 entries triggered allocator refusal and
  `LUA_ERRMEM`. Collection and recovery succeeded within the cap. The
  allocator recorded zero live bytes after close and no system failure.
- [Shopify/go-lua](../../tests/lua_eval/budget/shopify.go) retained the
  full table until the second sample. Recovery followed a successful
  allocation. This adapter has no equivalent per-state memory ceiling.
  In a separate control, the supervisor killed and reaped one such worker
  at the allocation checkpoint before starting the comparison. This tests
  disposal at a cooperative boundary only.

[Recorded RSS samples](LUA-BUDGET-2026-12-26.json) come from each blocked
worker's Linux `smaps_rollup` after exec, excluding the Python parent.
The [supervisor](../../tests/lua_eval/budget/measure.py) alternated order.

| Adapter | Median after compilation | Median at second checkpoint |
| --- | ---: | ---: |
| Official Lua 5.5.1 | 1,356 KiB | 1,696 KiB after refusal |
| Shopify/go-lua 91a00493ef08 | 2,616 KiB | 8,900 KiB holding the table |

RSS includes runtime and shared pages. These snapshots measure different
allocation outcomes and cannot establish peak usage or process ceilings.
The instruction check excludes blocking host calls and nested scripts.
Keep process-level limits and cancellation with [Aether #481](https://github.com/gonz0w/Aether/issues/481).
No installed execution, untrusted input, IPC or production dependency.

## Reproduction and limits

Use the offline ARM64 Linux image, verified Lua archive and module cache
from the [first comparison](LUA-ENGINES-2026-12-26.md#reproduction).
Copy only the four [budget files](../../tests/lua_eval/budget) into the
empty test directory alongside those inputs. Run the previous reproduction
block with every `workload.lua` filename changed to `budget.lua`. Keep
the C array name `workload`. The driver uses a three-second alarm per
worker, five CPU seconds and 2 GiB address space, under the outer 45-second
timeout. The only inputs to the workers are newline acknowledgments.

The initial macOS cross-build could not access the Go cache. An extra
sleep argument also prevented the first disposable lab from starting.
Neither ran a probe. The corrected offline lab used the image's sleep
entry point and verified Linux Go 1.27.2 archive. Go warned that its
default GOPATH shared the disposable toolchain directory. Module checks,
Go vet, strict C compilation and all eleven worker runs passed. No build
or execution on Aether was attempted.
