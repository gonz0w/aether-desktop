# Offline Shopify worker input checkpoint

**Resolved for the pinned Linux build.** The [offline manifest](LUA-INPUTS-2026-12-26.sha256)
now includes [official.h](../../tests/lua_eval/palette/official.h).
The 19 inputs total 568,503 bytes. A clean rebuild matched all 4,597,309
bytes of the [Shopify reference](LUA-SHOPIFY-2026-12-26.md) and returned
the exact Ink validation reply. Neither build ID was removed or rewritten.
[Desktop #50](https://github.com/gonz0w/aether-desktop/issues/50) stays
open for installed integration and native qualification.

## Controlled comparison

Go 1.27.2 includes the package's HFiles in buildActionID in
`src/cmd/go/internal/work/exec.go`. The comparison adapter uses
official.h, but the header also appears in the default Go package's
input list with cgo disabled. It does not link the official Lua engine.
The Go sources in both cases were main.go and shopify.go. The only
embedded file was palette.lua. There were no CgoFiles.

The lead replayed the full tree and the original 18-file bundle using
identical `-mod=readonly -trimpath -buildvcs=false` flags and compared
each to the corresponding retained binary. Both reproduced exactly.
Adding just the 269-byte header to the bundle restored the reference
hash and both build ID notes. The module archive, VCS flag and code
stayed fixed across this last comparison.

## Clean confirmation

Use a disposable Linux ARM64 checkout without network access, Go 1.27.2
on PATH and the [offline module cache](LUA-DISPOSABLE-2026-12-26.md#reproduction)
under /tmp/proxy. Run from the checkout root.

```sh
sh tests/lua_eval/verify_worker_inputs.sh /tmp/proxy
```

The [verifier](../../tests/lua_eval/verify_worker_inputs.sh) copies the
manifest to a fresh source tree by staging each listed file. It checks
hashes before and after the build, uses empty build and module caches,
checks the MIT notice and compares the [89 packages](LUA-INPUTS-2026-12-26.txt).
It requires the original worker digest before invoking the dark Slate
callback under a three-second timeout with an empty environment. It
checks the entire response, empty stderr and zero exit status. The
lead also compared the output directly with the retained binary.
Retire the printed scratch directory with the disposable lab. These
hashes describe this toolchain and source revision only.

## Earlier checkpoint

The first comparison used the [source example](LUA-SHOPIFY-2026-12-26.md)
on `a4da2eb97` passed independently. This follow-up used the same
isolated ARM64 Linux lab, Go 1.27.2, cgo off, no network and no mounts.
The reference binary was built from tests/lua_eval/palette with
`go build -mod=readonly -trimpath -o /tmp/palette-worker .`.

| Build | Bytes | SHA-256 |
| --- | ---: | --- |
| Reference | 4,597,309 | `b360936c1447624eb8ade5edcb589e43f433849002934f161b7bc2cf6035ee31` |
| Vendored | 4,597,333 | `f57a1b17f9aabc5699a784721716a1b849c0c0653d41cc08c858f762d0f8026c` |
| Original 18-file bundle | 4,597,309 | `fcc63fa3f94b73113466ffa15a79568e0d66a8816c2f8dee0379e35100e8201a` |

## Evidence

1. Copied the worker files and staged `go mod vendor -o /tmp/bundle/vendor`
   in scratch. Built with empty caches, `-mod=vendor -trimpath -buildvcs=false`.
   The binary had no dynamic section. The dark callback returned the
   exact Ink validation reply. The binary comparison failed. Go build
   metadata omitted Shopify's module checksum in this mode.
2. Switched to a file proxy with the three pinned module download files.
   The first staging command stopped because the earlier lab omitted
   COPYING. Staged the original file and verified its digest.
3. The original 18 inputs totaled 568,234
   bytes. Used a new scratch root, verified the module and MIT license,
   and built with empty caches. Both isolated builds resolved the
   [same packages](LUA-INPUTS-2026-12-26.txt), 86 standard and three
   module packages. The archive build restored the Shopify checksum.
   Comparison failed before its callback could run.

All 60 differing bytes in the archive build were inside ELF build ID
notes. Forty fell within the Go note at file offsets [0xf78, 0xfdc)
and twenty in the GNU note at [0xfdc, 0x1000). The original investigation stopped here. The controlled comparison above
isolates the missing header.
