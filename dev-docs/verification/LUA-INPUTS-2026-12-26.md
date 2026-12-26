# Offline Shopify worker input checkpoint

**Blocked on byte identity.** Desktop #50 remains open. No packaging
change is ready. The [source example](LUA-SHOPIFY-2026-12-26.md)
on `a4da2eb97` passed independently. This follow-up used the same
isolated ARM64 Linux lab, Go 1.27.2, cgo off, no network and no mounts.
The reference binary was built from tests/lua_eval/palette with
`go build -mod=readonly -trimpath -o /tmp/palette-worker .`.

| Build | Bytes | SHA-256 |
| --- | ---: | --- |
| Reference | 4,597,309 | `b360936c1447624eb8ade5edcb589e43f433849002934f161b7bc2cf6035ee31` |
| Vendored | 4,597,333 | `f57a1b17f9aabc5699a784721716a1b849c0c0653d41cc08c858f762d0f8026c` |
| Archive bundle | 4,597,309 | `fcc63fa3f94b73113466ffa15a79568e0d66a8816c2f8dee0379e35100e8201a` |

## Evidence

1. Copied the worker files and staged `go mod vendor -o /tmp/bundle/vendor`
   in scratch. Built with empty caches, `-mod=vendor -trimpath -buildvcs=false`.
   The binary had no dynamic section. The dark callback returned the
   exact Ink validation reply. The binary comparison failed. Go build
   metadata omitted Shopify's module checksum in this mode.
2. Switched to a file proxy with the three pinned module download files.
   The first staging command stopped because the earlier lab omitted
   COPYING. Staged the original file and verified its digest.
3. The [18-file inputs](LUA-INPUTS-2026-12-26.sha256) totaled 568,234
   bytes. Used a new scratch root, verified the module and MIT license,
   and built with empty caches. Both isolated builds resolved the
   [same packages](LUA-INPUTS-2026-12-26.txt), 86 standard and three
   module packages. The archive build restored the Shopify checksum.
   Comparison failed before its callback could run.

All 60 differing bytes in the archive build were inside ELF build ID
notes. Forty fell within the Go note at file offsets [0xf78, 0xfdc)
and twenty in the GNU note at [0xfdc, 0x1000). The build ID cause
has not been isolated. Neither binary was normalized or repinned.

## Archive procedure

Start in the staged checkout's tests/lua_eval/palette with the pinned
offline cache under /tmp/proxy. The recorded verification stopped at
the final comparison shown here. The reference is outside the bundle.

```sh
set -eu
export CGO_ENABLED=0 GOWORK=off GOENV=off GOTOOLCHAIN=local
root=/tmp/worker-source
module=tests/lua_eval/palette
parent=bin/FvwmPrompt
policy=$parent/internal/desktopsettings
proxy=proxy/github.com/!shopify/go-lua/@v
version=v0.0.0-20261217191530-91a00493ef08
mkdir -p "$root/$module" "$root/$policy" "$root/$proxy"
cp main.go shopify.go palette.lua go.mod go.sum Shopify-LICENSE.md "$root/$module/"
cd ../../..
cp COPYING "$root/"
cp "$parent/go.mod" "$root/$parent/"
for f in composition metrics palette_worker palettes policy request ui; do cp "$policy/$f.go" "$root/$policy/"; done
for ext in info mod zip; do cp "/tmp/$proxy/$version.$ext" "$root/$proxy/"; done
cd "$root"
find . -type f | LC_ALL=C sort | xargs sha256sum > /tmp/source.sha256
wc -c $(find . -type f) | tail -1
cd "$module"
export GOPATH=/tmp/fresh-path GOMODCACHE=/tmp/fresh-mod GOCACHE=/tmp/fresh-build
mkdir "$GOPATH" "$GOMODCACHE" "$GOCACHE"
GOPROXY="file://$root/proxy" go mod download github.com/Shopify/go-lua
export GOPROXY=off
go mod verify
cmp Shopify-LICENSE.md "$GOMODCACHE/github.com/!shopify/go-lua@$version/LICENSE.md"
go build -mod=readonly -trimpath -buildvcs=false -o /tmp/packed-worker .
go list -mod=readonly -deps -f '{{if .Standard}}std{{else}}module{{end}} {{.ImportPath}}' . | LC_ALL=C sort >/tmp/readonly-packages.txt
cd "$root"
sha256sum -c /tmp/source.sha256
cmp /tmp/packed-worker /tmp/palette-worker
```

The attempt limit is reached. The Desktop lead must replan around the
specific action-ID difference before another build. Compare the two
source sets, compiler inputs and flags, including the omitted files
and explicit VCS setting. Use a controlled single-variable comparison
in a newly scoped checkpoint. Require an exact match and then verify
the callback. Keep installed selection disabled. The retained evidence
under `builddir/lua50/inputs` includes both compared binaries, manifests,
logs and section offsets. No Aether change is indicated by this result.
