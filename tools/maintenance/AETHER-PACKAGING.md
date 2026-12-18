# First Aether package inventory

This guide supports [PORT-01 #52](https://github.com/gonz0w/aether-desktop/issues/52)
and its dependency and packaging work (#11, #13 and #53). It inventories a
staged installation; it does not establish Aether ABI compatibility or package
acceptance. Native staging, dependency and license closure, recovery and the
installed session remain open.

## Build and inspect a Linux development stage

Use a clean checkout or an extracted source archive. Follow the
[build requirements](../../INSTALL.md), including the patched Go SDK,
libpng and Asciidoctor. For the inventory, use Python 3.9 or later.
Inspection also needs GNU `readelf` and the host Go tool for
`go version -m`. The inspector never executes staged files.

Run from the source root with fresh `b` and `stage` directories.
Keep both private and stationary during inspection. The paths embedded
in the binaries use the final prefix. Stage with `DESTDIR` so the prefix
stays independent of the build directory.

```sh
set -eu
umask 022
export GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOTELEMETRY=off
python3 -B tools/maintenance/aether_package.py plan
meson setup b . --prefix=/usr/local --libexecdir=libexec \
    --wrap-mode=nodownload -Dauto_features=disabled -Dmandoc=true \
    -Dpng=enabled -Dfreetype=enabled -Dxrender=enabled \
    -Dxfixes=enabled -Dxcursor=enabled
DESTDIR="$PWD/stage" ninja -C b -j2 install
python3 -B tools/maintenance/aether_package.py inspect \
    --build b --destdir "$PWD/stage" --linux-development
```

Both inventory commands write JSON to stdout. Save the output outside
the stage. `plan` lists expected paths, modes, Go packages, build and
runtime inputs and source notices. In `inspect`, `observed` identifies
the actual platform. Compare both runs against the same source snapshot.
Inspection checks Meson options, destinations, staged files, modes and
shipped defaults. It adds SHA-256, byte counts, ELF dependencies,
interpreters and Go build identities. On failure read stderr, correct the
inputs and repeat with a fresh stage. Do not install an unchecked tree.

Omitting `--linux-development` requires a Meson host of `aether` on
`x86_64`. The first inspector understands little-endian ELF64 and uses
`GOOS=aether`, `GOARCH=amd64` as provisional expectations. Revisit those
checks with the actual toolchain and loader before native use. Static ELF
headers cannot prove an OS ABI. The receipt always says `qualified: false`.

This first software profile leaves SVG, XPM, D-Bus, NLS and other automatic
features off. It still installs refusal helpers for the bus and portal, the
image worker for software effects, and shell and Perl compatibility tools.
The scripts need target interpreter paths. Check any compiled-in gzip path
and supply target fonts, keymaps, X.Org and a graphical terminal separately.
The notice hashes identify inputs for license review. They do not install
the notices or establish complete dependency or license coverage.

## Aether handoff

Cam owns [Go on Aether #411](https://github.com/gonz0w/Aether/issues/411)
and [X.Org on Aether #247](https://github.com/gonz0w/Aether/issues/247).
The first headless probe under [Aether #417](https://github.com/gonz0w/Aether/issues/417)
uses `fvwm3`, `FvwmMFL` and the Go `FvwmCommand`; the window manager starts the
module. This is a first probe, not a minimum package or a claim of Aether test
readiness. [Aether #246](https://github.com/gonz0w/Aether/issues/246) owns the
full package and installed session.

To repeat the command probe against a trusted Linux development build with
Xvfb, use the staged binaries from above and a fresh evidence directory.
This separate test executes programs. The inspector does not.

```sh
prefix="$PWD/stage/usr/local"
python3 -B tests/live_x/command_client_live.py \
    --fvwm "$prefix/bin/fvwm3" \
    --mfl "$prefix/libexec/fvwm3/$(cat .current-version)/FvwmMFL" \
    --command "$prefix/bin/FvwmCommand" --artifacts-dir "$PWD/probe"
```

The fixture sets the module path, starts FvwmMFL through the window
manager and verifies a correlated, read-only topology query. Check
`probe/results.json` and the exit status. It does not exercise the full
configured login session or Aether seat permissions.

The Aether development image's [AETC0003 ALP1 description](https://github.com/gonz0w/Aether/blob/eafeabe2442e383edbbd99b1989e0d2c5dcbf0b2/sys-init/docs/DEVELOPMENT-IMAGE.md)
describes a single program, not a multi-file package. The
[offline base profile](https://github.com/gonz0w/Aether/blob/eafeabe2442e383edbbd99b1989e0d2c5dcbf0b2/pkg-mgr/docs/OFFLINE-BASE.md)
is closed; package and session integration remain with their owners.
