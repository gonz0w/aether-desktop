# Shopify appearance rule from source

Cam [selected Shopify/go-lua](../decisions/LUA-ENGINE-2026-12-26.md)
for [Desktop #50](https://github.com/gonz0w/aether-desktop/issues/50).
The [guide](../../doc/examples/lua/appearance.adoc) runs a rule on
synthetic settings. A separate [controller test](../../bin/FvwmPrompt/internal/desktopcontroller/palette_example_test.go)
feeds the same source to the event host and checks provider responses.
Neither path starts an installed service.

## Results

- The pinned worker built offline with Go 1.27.2 on Linux ARM64 with
  two CPUs and 3 GiB RAM. Module verification, go vet, go.mod formatting,
  staged hashes and a byte comparison of the Shopify license passed.
  The ELF had no dynamic section. Two builds matched SHA-256
  `b360936c1447624eb8ade5edcb589e43f433849002934f161b7bc2cf6035ee31`.
  The checked-in module now declares Go 1.22. Earlier scratch builds
  inherited the local toolchain's directive. Their hashes and cost
  measurements apply to those builds only.
- Worker and driver tests passed, including source boundaries,
  instruction exhaustion, exact replies, oversized output and refusal
  of symlinks and named pipes. Four focused controller tests passed
  under the Go race detector. All twelve appearance and palette pairs
  produced the expected validated proposal. An invalid replacement
  preserved the edited rule. Restoring the original restored Ink.
  No preview, save, apply or queue change occurred.
- Asciidoctor 2.0.20 rendered the walkthrough without warnings. Its
  shell commands printed `ink`, then `grove` after editing the dark
  choice and `slate` for automatic mode. The first verification shell
  stopped at the intentional invalid choice because it sourced the
  failing command with errexit enabled. Inspection confirmed empty
  stdout and exit status 1 for `violet`. Running the restored copy
  in a child shell printed `ink` again.

The initial repository check flagged the README word limit. The shorter
summary retains the source guide link. No X server or guest ran. Native image fit, process enforcement under
[Aether #481](https://github.com/gonz0w/Aether/issues/481), installed
selection and release checks remain open. No worker is installed.

## Reproduction

Use the [offline cache layout](LUA-DISPOSABLE-2026-12-26.md#reproduction).
Set GOTOOLCHAIN=local and GOPROXY=off. Run the first block from
tests/lua_eval/palette, then the second from bin/FvwmPrompt. Run
the guide separately from the repository root using the populated cache.

```sh
set -eu
export CGO_ENABLED=0
GOPROXY=file:///tmp/proxy go mod download github.com/Shopify/go-lua
go mod verify
cmp Shopify-LICENSE.md "$(go env GOMODCACHE)/github.com/!shopify/go-lua@v0.0.0-20261217191530-91a00493ef08/LICENSE.md"
go build -mod=readonly -trimpath -o /tmp/palette-worker .
go version -m /tmp/palette-worker
sha256sum /tmp/palette-worker
go vet -mod=readonly ./...
timeout 60 go test -mod=readonly -count=1 -timeout=30s -v ./...
```

```sh
set -eu
export FVWM_TEST_PALETTE_WORKER=/tmp/palette-worker
timeout 90 go vet -mod=vendor ./internal/desktopcontroller
timeout 120 go test -race -mod=vendor -count=1 -timeout=40s -v -run '^TestPalette(ExampleLua|EventsLua|ReplacementLua|WorkerSettingsIPC)$' ./internal/desktopcontroller
```
