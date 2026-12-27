# Desktop worker comparison with upstream Lua corrections

For [Desktop #50](https://github.com/gonz0w/aether-desktop/issues/50),
official Lua [febad3d25596](https://github.com/lua/lua/tree/febad3d2559631411aaa9916597617ed5a76a185)
passed the same language and worker checks as the release archive plus
the new regression cases below. This [reviewed comparison target](LUA-MAINTENANCE-2026-12-26.md)
is a development snapshot. Keep it isolated pending a production decision.
The Shopify control remained at [91a00493ef08](https://github.com/Shopify/go-lua/tree/91a00493ef08bdb8d3fd0d21ab137dd5ca7bca5d).

## Linux results

| Check | Official snapshot | Shopify control |
| --- | --- | --- |
| Fixed language and host-call workload | Passed with coroutine | Passed without coroutine |
| Shared protocol and language subtests | 43 passed | 43 passed |
| Go host tests under race detection | 13 passed | 13 passed |
| Unstripped worker bytes | 3,800,192 | 4,597,314 |

The [shared cases](../../tests/lua_eval/palette/main_test.go) added
64 table insertions, twelve tail calls forwarding varargs, and a nested
arithmetic error. The error produced no callback output. A fresh state
returned the exact expected validation reply after each case. This
checks ordinary table growth and error handling. It does not exercise
weak tables or debug inspection.

The [official cases](../../tests/lua_eval/palette/official_test.go)
also checked that a descending loop with a NaN limit skips its body,
subtracting integer zero preserves negative zero, and a hexadecimal
float selects the expected branch. The C11 build used the C library
conversion path. The internal hexadecimal parser remains untested.
The allocation pressure and silent instruction stop checks passed.
Shopify's compile-only and protected-call tests passed.

Host checks included real callbacks, replacement and event delivery
alongside supervisor fixtures. The race detector covered the Go host.
Module verification, vet, C adapter warnings and staged source hash
checks passed. The previous [live X check](LUA-X11-2026-12-26.md)
does not qualify this new worker. No installed run, native CPU claim
or resource comparison follows from these checks.

## Reproduction

Fetch the [pinned source archive](https://codeload.github.com/lua/lua/tar.gz/febad3d2559631411aaa9916597617ed5a76a185)
as upstream.tar.gz. Use the [offline Linux setup](LUA-ENGINES-2026-12-26.md#reproduction)
with Go 1.27.2, ARM64, two CPUs and 3 GiB RAM. Build in a fresh scratch
directory without the interpreter main program, amalgamation or test library.

```sh
set -eu
echo 'dbbc1fcf535b6ff89433a8513af6c21b27426abb7352471b40a0e3310f5e0f07  upstream.tar.gz' | sha256sum -c -
mkdir /tmp/lua
tar -C /tmp/lua --strip-components=1 -xzf upstream.tar.gz
cd /tmp/lua
cc -std=c11 -O2 -c lapi.c lauxlib.c lbaselib.c lcode.c lcorolib.c lctype.c ldblib.c ldebug.c ldo.c ldump.c lfunc.c lgc.c linit.c liolib.c llex.c lmathlib.c lmem.c loadlib.c lobject.c lopcodes.c loslib.c lparser.c lstate.c lstring.c lstrlib.c ltable.c ltablib.c ltm.c lundump.c lutf8lib.c lvm.c lzio.c
ar rcs liblua.a *.o
cc -std=c11 -E -dM lobject.c | grep 'define lua_strx2number'
sha256sum liblua.a
```

Use /tmp/lua in place of lua-5.5.1/src in the language probe commands.
Run each probe once under a four-second timeout in place of the timing
harness. Expect `ok:coroutine` and `ok:no-coroutine` respectively.
Repeat the [worker and host commands](LUA-OFFICIAL-WORKER-2026-12-26.md#reproduction)
with /tmp/lua replacing /tmp/lua-5.5.1/src in both cgo flags. Keep
the standalone language and palette probes in separate scratch modules.

| Artifact | SHA-256 |
| --- | --- |
| liblua.a | `ebab14e69b569b440ae8bfc330b0941df2b16fcfa81e0aed1f34a0c0988f0883` |
| Official worker | `d938001846617746e77c3bf544814797716509a8a7e45312282f0cc7ea2e1726` |
| Shopify worker | `359b35ef102cba8e50909d192e271f7d21634efb528bec4e7b691f062cd65c98` |
