#!/bin/sh
# This program is free software under the GNU General Public License,
# version 2 or (at your option) any later version.

# Run from the repository root in the pinned offline Linux ARM64 lab.
# Keep the scratch tree for inspection until the disposable lab retires.
set -eu
export LC_ALL=C CGO_ENABLED=0 GOWORK=off GOENV=off GOTOOLCHAIN=local
export GOPROXY=off GOFLAGS=
test "$(go env GOVERSION GOOS GOARCH)" = "$(printf 'go1.27.2\nlinux\narm64')"
test "$#" -eq 1 && test -d "$1" || exit 2
receipt=$PWD/dev-docs/verification/LUA-INPUTS-2026-12-26
work=$(mktemp -d /tmp/desktop-worker.XXXXXXXX)
echo "Scratch directory $work"
root=$work/source
module=tests/lua_eval/palette
mkdir "$root"
# The checked-in manifest selects the source files, including Go's HFiles.
while read -r sum path; do
	case "$path" in
		./proxy/*) input=$1/${path#./proxy/} ;;
		./COPYING|./bin/FvwmPrompt/*|./tests/lua_eval/palette/*) input=$path ;;
		*) exit 1 ;;
	esac
	case "$path" in */../*|*/..) exit 1 ;; esac
	mkdir -p "$root/${path%/*}"
	cp "$input" "$root/$path"
done < "$receipt.sha256"

cd "$root"
sha256sum -c "$receipt.sha256"
export GOPATH=$work/path GOMODCACHE=$work/mod GOCACHE=$work/cache
mkdir "$GOPATH" "$GOMODCACHE" "$GOCACHE"
cd "$module"
GOPROXY="file://$root/proxy" go mod download github.com/Shopify/go-lua
go mod verify
version=v0.0.0-20261217191530-91a00493ef08
cmp Shopify-LICENSE.md "$GOMODCACHE/github.com/!shopify/go-lua@$version/LICENSE.md"
go list -mod=readonly -deps -f '{{if .Standard}}std{{else}}module{{end}} {{.ImportPath}}' . > "$work/deps"
sort "$work/deps" > "$work/packages"
cmp "$receipt.txt" "$work/packages"
go build -mod=readonly -trimpath -buildvcs=false -o "$work/worker" .
cd "$work"
echo 'b360936c1447624eb8ade5edcb589e43f433849002934f161b7bc2cf6035ee31  worker' | sha256sum -c -
printf '%s' '{"version":1,"event":"appearance","script":"1","id":"1","palette":"slate","appearance":"dark"}' > event
printf '%s' '{"action":"validate","id":"1","palette":"ink","script":"1","version":1}' > expected
timeout 3 env -i ./worker < event > actual 2> diagnostics
test ! -s diagnostics
cmp expected actual
(cd "$root" && sha256sum -c --quiet "$receipt.sha256")
echo 'Worker inputs, binary and callback verified'
