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
shipped defaults. Full inspection also compares the 30 configuration
files and two desktop entries with the source snapshot. The session
launcher and communication example must use the configured paths under
`/usr/local`. Inspect the package before applying local customizations.
Full inspection also checks 20 compatibility files. Keep the source and
build directories used for installation available. The inspector compares
15 Perl library files and the desktop menu adapter to their source bytes.
It compares `Module.pm`, `fvwm-perllib`, `FvwmPerl` and `FvwmTalk` to
their configured Meson outputs because substitutions depend on the build.
Both runtime subsets include only `fvwm-perllib` from this group. These
comparisons establish file identity, without running the installed scripts
or validating the configured interpreter on the target.

Full inspection compares each of the 34 installed section 1 manuals
with the matching file under `b/doc/`, including the three split pages.
Keep the original build outputs until inspection finishes. This catches
substituted pages but cannot assess the rendered text. Neither runtime
subset stages manuals.

Inspect the full stage before stripping or repackaging binaries. Each
of the 12 Go executables must match its output under `b/bin/FvwmPrompt/`.
An older executable can have the same Go package and target settings.
The inspector compares file digests as well as checking those settings.
Neither runtime subset includes Go programs.

The report includes SHA-256, byte counts, ELF dependencies,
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

## Plan Slate startup

From the Desktop source root, print the proposed stock Slate startup
selection without building or staging files.

```sh
python3 -B tools/maintenance/aether_package.py slate-plan
```

The JSON identifies the manager, the stock `FvwmMFL`, `FvwmBacker`,
`FvwmDesktop`, `FvwmButtons` as `SlateBar`, and two `FvwmEvent` instances
for topology and workspace events. It includes the adjacent
`fvwm-desktop-worker`, default configuration data and source notice
identities. It also accounts for the other Go outputs in the full
inventory. These identities describe source inputs and do not supply
installed notices or establish license closure.

FVWM reads `ConfigFvwmDefaults` during core initialization.
The stock `default-config/config` reads `desktop.fvwm`, whose
`StartFunction` launches the panel and its modules. `FvwmDesktop` reads
`palettes.json` during initialization and requests application and status
data from the worker. If the worker cannot start or return valid data, the
application binding becomes unavailable and the panel reports status as
unavailable. The startup selection alone does not provide every menu action.
For example, search and command forms use `FvwmForm`, the workspace menu
uses `FvwmPager`, and the file browser is a separate executable. The
[display manager entry](../../contrib/xsession/fvwm3.desktop.in) invokes
`fvwm-session` before FVWM. This plan assumes sys-init starts the manager
directly. The stock `StartFunction` does not launch the session wrapper.

The [pinned visible manager arguments](#verify-the-visible-manager-launch)
use explicit `-c` commands.
They do not select this stock configuration or launch its panel. Treat the
plan as input to package and launch review, and keep the installed selection
and Desktop source pin unchanged until their owners select a replacement.
The plan does not test execution, qualify an installed session, or select
the OS grants and external display, fonts and terminal needed to run it.

### Link the stock Go startup exchange

Use Python 3.12 or later on macOS arm64 with Zig 0.16.0. Set
`os_src` to a stationary public [Aether source tree](https://github.com/gonz0w/Aether/tree/3b8e45488014aec6c6dad99d33346695bfc3f4fe),
`go_sdk` to the official go1.27.2.darwin-arm64.tar.gz archive and
`go_out` to a fresh directory outside both source trees. The builder
checks the compiler archive and copied runtime and loader inputs.
It uses only local files. Allow 1 GiB for temporary builds and caches.

```sh
python3 -B tools/maintenance/aether_go.py --aether "$os_src" \
    --sdk "$go_sdk" --output "$go_out"
```

The two outputs are `aether.elf` and `receipt.json`. Keep this
development image separate from the installed selection. It links
the shared Go request code into one ordinary application with a
single bounded stdout write and exit. The host checks the application
with Aether's test I/O and admits the target image with the kernel
ELF parser. It never executes the ELF. See the [runtime result](../../dev-docs/verification/NATIVE-GO-2027-01-01.md)
for the remaining work before either stock executable can start.

### Build the one-shot status worker

Use the same pinned inputs and a different fresh output directory.

```sh
python3 -B tools/maintenance/aether_go.py --status-worker --aether "$os_src" \
    --sdk "$go_sdk" --output "$status_out"
```

This development ELF needs Aether's [supervised byte streams](https://github.com/gonz0w/Aether/blob/3b8e45488014aec6c6dad99d33346695bfc3f4fe/docs/NATIVE-IO.md).
Feed the exact stock Aether status request on stream 0 without a newline
and seal input. Stream 1 returns the stock unavailable metrics record
with a newline. A rejected request or failed transfer exits nonzero.
The fixed input buffer and bounded retries apply only to this operation.
Keep the ordinary stdout profile and installed worker selection unchanged.
See the [status result](../../dev-docs/verification/GO-STREAM-2027-01-01.md).

### Pair the status worker with a supervisor

Use the status output above, a host C11 compiler and a fresh directory
outside both inputs. The builder pins the worker ELF, Aether kernel
layout sources and supervisor linker script. It runs host controls
before publishing `supervised.bin` and `receipt.json`.

```sh
python3 -B tools/maintenance/aether_go_supervisor.py --aether "$os_src" \
    --worker "$status_out" --output "$pair_out"
```

Keep this [supervised stream](https://github.com/gonz0w/Aether/blob/3b8e45488014aec6c6dad99d33346695bfc3f4fe/docs/NATIVE-IO.md)
fixture separate from installed packages. It uses fixed development
bootstrap bytes and needs no entropy. The [handoff](../../dev-docs/verification/GO-SUPERVISOR-2027-01-01.md)
records the expected two generations and native acceptance still owed.

### Build the Go socket pair

Use the [stock Go toolchain](#link-the-stock-go-startup-exchange),
Rust 1.98.0 and a stationary public
[Aether #684 tree](https://github.com/gonz0w/Aether/tree/af22cf6c8b37b1a0ac94a6b89b4a2cc296cd8805).
Choose a fresh `pair_out` outside both trees.

```sh
python3 -B tools/maintenance/aether_go_sockets.py --aether "$os_src" \
    --sdk "$go_sdk" --output "$pair_out"
```

This produces two development executables, `FvwmDesktop` and
`fvwm-desktop-worker`, plus `receipt.json`. Only the separate
[panel manager](#link-the-native-module-process-client) and Aether
`--stock-pair` supervisor supply the matching launch contract.
The panel listens on the session-local `/tmp/w`. The worker connects
after launch. Both use fixed newline-terminated records. The panel
sends the Aether status request and acknowledges an exact reply with
`OK` and a newline before closing. The worker requires that confirmation
and EOF before it exits. The supervisor then drains the session.

The host test runs separate Go processes against the pinned Rust
socket implementation. The kernel loader checks both target images
without executing them. These one-shot programs do not draw the panel,
discover applications or replace the installed desktop.
See the [socket verification](../../dev-docs/verification/GO-SOCKETS-2027-01-01.md).

### Build the persistent module pair

Use the same toolchain with public
[Aether #708](https://github.com/gonz0w/Aether/tree/c30f4e3e4123a56da51668ae917e09f18245d311)
and a separate empty destination.

```sh
python3 -B tools/maintenance/aether_go_live.py --aether "$os_src" \
    --sdk "$go_sdk" --output "$live_out"
```

The panel accepts the worker and closes its listener. At the end of
FVWM configuration it requests status, acknowledges the reply, connects
to the private X server and requests a small refresh window before
signalling startup. A primary button press inside the control or
`SendToModule FvwmDesktop status` repeats the worker exchange. Clean
manager EOF ends the session.

The [display fixture](../../dev-docs/verification/PANEL-DISPLAY-2027-01-02.md)
checks protocol traffic with scripted peers. Real display and input
checks remain open.

### Build the bounded panel readback

For the offline development check, use the same Aether #708 sources
and Go archive as the persistent pair. Choose a fresh `pair_out`.

```sh
python3 -B tools/maintenance/aether_go_readback.py --aether "$os_src" \
    --sdk "$go_sdk" --output "$pair_out"
```

This build requests two pixel samples after the first exposure and
drawing. It requires the expected foreground and background before
a second acknowledged status request and clean shutdown. The worker
requires exactly two exchanges. See the [host evidence](../../dev-docs/verification/PANEL-READBACK-2027-01-02.md).
Keep these executables separate from the persistent session and
historical one-shot socket pair.

### Check the development desktop images

Build the [readback pair](#build-the-bounded-panel-readback) and
[development manager](#link-the-native-module-process-client) above.
Keep both build directories stationary. Set `manager_out` to the
manager output containing `receipt.json` and `stage`.

```sh
python3 -B tools/maintenance/aether_go_layout.py --aether "$os_src" \
    --manager "$manager_out" --pair "$pair_out"
```

The check compares the local manager against its own build receipt,
requires the development adapter and module selection, and pins the
Go files to the reviewed readback receipt. It checks all three with
the desktop ELF loader and prints their hashes, entries and backing
page counts. It does not execute or install the files. See the
[manager link result](../../dev-docs/verification/PANEL-MANAGER-2027-01-01.md).

### Check the ordinary four-image supervisor

Use the reviewed manager from [#770](https://github.com/gonz0w/aether-desktop/pull/770)
and the [readback pair](#build-the-bounded-panel-readback).
Set `xserver` to the ordinary installed `Xvfb.elf` and `server_receipt`
to the [reviewed #449 build receipt](../../dev-docs/verification/CORRECTED-XVFB-2027-01-01.md).
Use the matching corrected binary. The display-service build requires
seat mappings that this profile lacks. Use stationary absolute paths.
Run from the Desktop root with a fresh private scratch directory and
the [Aether #708 host tools](https://github.com/gonz0w/Aether/blob/c30f4e3e4123a56da51668ae917e09f18245d311/docs/NATIVE-DESKTOP.md#native-stock-launch-development-profile).

```sh
set -e
manager="$manager_out/stage/usr/local/bin/fvwm3"
check_layout() {
    python3 -B tools/maintenance/aether_go_layout.py --aether "$os_src" \
        --manager "$manager_out" --pair "$pair_out" --xserver "$xserver" \
        --server-receipt "$server_receipt" "$@"
}
check_layout
(
    cd "$os_src"
    set -- --desktop-manager "$manager" --desktop-xserver "$xserver" \
        --stock-pair "$pair_out/FvwmDesktop" "$pair_out/fvwm-desktop-worker"
    python3 -B sys-init/scripts/check-desktop-program.py "$@"
    python3 -B sys-init/scripts/measure-desktop-owner.py --desktop-entry joint \
        "$@" > "$scratch/owner.json"
)
check_layout --owner-measurement "$scratch/owner.json"
```

The final comparison requires matching role hashes, byte counts and
successful supervisor size and stack checks. Keep both command exit
statuses and the [host result](../../dev-docs/verification/CORRECTED-XVFB-2027-01-01.md).
These checks neither install the files nor execute the target programs.

### Collect the host-only stock payloads

Start with the [four-image check](#check-the-ordinary-four-image-supervisor).
Keep the same stationary manager, pair, server and original server
receipt. Use the public Aether #708 checkout. Set `licenses` to the
matching client overlay's `sysroot/usr/share/licenses` directory.
Set `x_notices` to the reviewed X.Org notice tree with versioned
subdirectories such as `libX11-1.8.12/COPYING`. Use `COPYRIGHT.musl`
from the SDK and `go/LICENSE` from the pinned Go archive.
Choose an absent output directory outside the input trees.

```sh
python3 -B tools/maintenance/aether_stock_payloads.py \
    --aether "$os_src" --manager "$manager_out" --pair "$pair_out" \
    --xserver "$xserver" --server-receipt "$server_receipt" \
    --licenses "$licenses" --x-notices "$x_notices" \
    --musl-notice "$musl_notice" --go-notice "$go_notice" \
    --output "$stock_out"
```

The collector uses the reviewed ordinary server selection for all
four programs. It takes only notice hashes from Aether's pinned
`installed.json`. Both Go programs share `notices/go-desktop/LICENSE.go`
and the Desktop license in `notices/fvwm/aether-desktop/COPYING`.
The output contains `receipt.json` and a `payloads` tree. Its
`installed` directory holds the four non-executable host inputs by
basename. Its `notices` directory holds 122 verified files. Missing,
changed or extra staged files fail the read-back before publication.
This tree is for host verification only. It does not select an OS
package, make an installation image or authorize execution.

### Stage the four stock programs

Use the [collector output](#collect-the-host-only-stock-payloads) and
the same Aether #708 sources. Keep the inputs stationary. Choose fresh
absolute paths `records` and `pkg_root` in a private workspace outside
the bundle with no symlink ancestors. Check the printed digests against
the two pins below before staging.

```sh
python3 -B tools/maintenance/aether_stock_stage.py \
    --bundle "$stock_out" --output "$records"
python3 -B "$os_src/pkg-mgr/tools/desktop-development.py" \
    --manifest "$records/origins.json" \
    --manifest-sha256 8c2d1587f10aa282c044c5fd5a8d7befdced99c291a19534851d5f1e4d57beb8 \
    --payload-receipt "$records/payloads.json" \
    --payload-sha256 79add265435de024b4233f6571645d8580ee312420158f7ca9a3beb42f0196b1 \
    --bundle "$stock_out/payloads" --root "$pkg_root"
python3 -B tools/maintenance/aether_stock_stage.py \
    --bundle "$stock_out" --verify-root "$pkg_root"
```

The local advisory manifest gives each executable its own package.
All four depend on a shared package containing 122 notices. The
manager requires the server and panel. The panel requires the adjacent
worker. These are package dependencies only. Aether checks registered
owners and dependencies during staging. Desktop regenerates both records
from the pinned collector receipt and checks every staged path, mode,
digest and executable header without running the programs.

This private stage supplies neither Origins provenance nor an installed
image. Use only a stock runner pinned to this exact stage.
Do not substitute these records into an existing installed profile.

### Exercise the Go session pipes

Use a stationary [public Aether tree](https://github.com/gonz0w/Aether/tree/5c007dd835926bd4557694ee1f5f540bb3d14e82)
with Python 3.12+, Go 1.27.2 and Rust 1.98.0 on the host. The Rust
compiler is used only to run the existing Aether owner implementation
for this check. No additional application dependency is installed.

```sh
python3 -B tools/maintenance/aether_go_session.py --aether "$os_src"
```

The [session result](../../dev-docs/verification/GO-SESSION-2027-01-01.md)
covers a status request through the two available pipes, with a
separate worker process. It does not replace installed boot checks.

For the stock pair use [Aether #681](https://github.com/gonz0w/Aether/tree/28cd6e57ddad25cc46383e9434afc32a7750b231)
and add `--stock` to the command above. The driver instruments a pinned
private copy of the host fixture to expose each full startup record.
Require the manager acknowledgement followed by two worker generations.
The [descriptor check](../../dev-docs/verification/GO-DESCRIPTORS-2027-01-01.md)
explains which parts of startup remain simulated.

### Cross-build the stock Slate C programs and data

Follow [the process client instructions](#link-the-native-module-process-client)
through the desktop runtime build. Use the same SDK, client overlay,
compiler runtime and pinned Aether source. Choose a fresh output path.

```sh
python3 -B tools/maintenance/aether_wm.py --stock \
    --sdk "$AETHER/.deps/native-current/sdk" \
    --runtime "$rt/libaether_runtime.a" \
    --clients "$stage" --compiler-rt "$compiler_rt" \
    --process-sources "$os_src" --output "$stock_stage"
```

Use `$stock_stage/stage` for the five C programs and thirteen stock
data files. Both event instances share one executable. Compare
`plan_sha256` in `$stock_stage/receipt.json` with the digest of the
exact `slate-plan` output. The two paths in `pending_go` still need
native Go programs. Keep this partial stage separate from the registered
manager pair. Do not combine `--stock` with the visible decoration
option `--slate`, personal configuration or either diagnostic option.
The [cross-build report](../../dev-docs/verification/STOCK-SLATE-2027-01-01.md)
records the remaining launch requirements.

### Stage stock Slate configuration and artwork

Save the exact `slate-plan` output, including the final newline, and
review its paths and hashes. Set `plan_sha256` to the SHA-256 of that
file and `data_out` to a fresh output directory name.

```sh
python3 -B tools/maintenance/aether_package.py stage-slate-data \
    --plan-sha256 "$plan_sha256" --output "$data_out"
```

Use `$data_out/stage/usr/local/share/fvwm3` for the package data.
It contains `ConfigFvwmDefaults`, the two stock configuration files,
the palette definitions, logo and eight wallpapers. Directories below
the private output root use 0755 and the data files use 0644.
The command checks the current plan and the copied bytes before
publishing the stage. It prints the same JSON it saves to
`$data_out/receipt.json`. Keep that receipt outside the package tree.

The stage supplies data only. The manager, modules, Go worker,
notices and installed launch selection still require integration
with [Aether #246](https://github.com/gonz0w/Aether/issues/246).

## Compare an Aether development stage

For the installed desktop work in [Aether #246](https://github.com/gonz0w/Aether/issues/246),
use a private, stationary staging root. It contains
`desktop-evidence/origins.json`, `desktop-evidence/payloads.json` and package
files under `stage/<package>/usr/`. Set `root` to that directory and set
`manifest_sha` and `payload_sha` to the independently reviewed SHA-256
digests of the Origins manifest and payload receipt. Run from the source root.

```sh
python3 -B tools/maintenance/aether_package.py compare-stage \
    --stage-root "$root" --manifest-sha256 "$manifest_sha" \
    --payload-sha256 "$payload_sha"
```

The comparison checks the pinned receipts, the Desktop plan hash, and staged
file hashes and modes. Its report lists matched and missing planned paths,
additional staged paths and counts by kind. A match means the target path and
mode agree with the plan. It does not establish ABI compatibility, equivalent
builds or source identity, runtime behavior or package qualification. The
comparison does not execute staged files. The older visible profile places
`go-command-client` at `/usr/libexec/aether/go-command-client`. Personal
Slate instead installs that package's `FvwmCommand` at
`/usr/local/bin/FvwmCommand`.

`compare-stage` requires the hash of the full Desktop `plan` output in the
manifest. Aether #603's [personal Slate plan](https://github.com/gonz0w/Aether/blob/af7f83715db704e99c2d652a64dedcd9372f1ae9/pkg-mgr/fixtures/desktop-development/personal-slate-plan.json)
has a different schema and digest, so the planned personal selection does
not satisfy this comparison. For that selection, use the `--slate` visible
stage and launch checks below together with the [Aether host audit](https://github.com/gonz0w/Aether/blob/af7f83715db704e99c2d652a64dedcd9372f1ae9/docs/DESKTOP-AUDIT.md).

## Inspect the C runtime before target Go is available

Use the same Meson setup above. The patched host Go SDK is still required
for setup. Target Go can wait until the full build. From the source root,
use a POSIX shell and a fresh `cstage` directory.

```sh
set -eu
targets=$(python3 -B tools/maintenance/aether_package.py c-targets)
meson compile -C b -j2 $targets
meson install -C b --no-rebuild --tags runtime --destdir "$PWD/cstage"
python3 -B tools/maintenance/aether_package.py inspect \
    --build b --destdir cstage --linux-development --runtime-only
```

The unquoted `$targets` deliberately splits the 24 executable selectors.
Meson's runtime tag stages 15 C programs including `fvwm3` and `FvwmMFL`,
plus the `fvwm-perllib` script. The receipt marks this incomplete tree with
`observed.runtime_only`. The planned headless probe also needs the Go
`FvwmCommand` client. Keep this tree separate and inactive. Continue with
the full install above using a fresh `stage` when target Go is ready.
Both inspections check Meson's reported versions for 14 C dependencies.

Optionally add `--sysroot PATH` and repeated `--libdir /target/path` arguments
to audit the ELF loader and recursive shared libraries. Resolution uses only
the explicitly ordered directories, with no host fallback. Keep the trusted
sysroot stationary during inspection. Symlinks must resolve within it. Host `/`
is allowed only for Linux development, for example with
`--libdir /usr/lib/aarch64-linux-gnu` and matching libraries including libpng.
Check the selected paths and hashes in `libraries` against the intended
providers. The audit does not verify patch levels of runtime libraries,
symbols, dynamically loaded plugins, script interpreters, licenses or ABI
acceptance. Omit both options to skip the recursive check.

A native stage requires a real cross file selecting `host_machine`, compiler,
sysroot and pkg-config paths. Obtain those settings from the Aether SDK
owner before attempting the cross build.

### Inspect the Aether measurement runtime

The [native C measurement](../../dev-docs/verification/PORT-01-C-2026-12-24.md)
retains a separate Aether x86_64 build directory. To inspect its runtime tag,
set `work` to that absolute build path and `stage` to a fresh absolute
directory. Keep the stage private and inactive. Put an Aether-capable
`readelf` on `PATH`. The recorded inspection used the pinned SDK's
`llvm-readelf` through a local `readelf` symlink.

Run the commands from the Desktop source root.

```sh
meson install -C "$work" --no-rebuild --tags runtime --destdir "$stage"
python3 -B tools/maintenance/aether_package.py inspect \
    --build "$work" --destdir "$stage" --measurement-runtime
```

This profile requires `mandoc=false`, `default_library=static` and
`prefer_static=true`. It checks the 100 Meson install declarations without
manuals and the exact runtime stage of 15 C programs and one Perl script.
The C programs must have no dynamic dependencies. The standard full and
`--runtime-only` inspections retain their manual requirements. Do not
combine `--measurement-runtime` with `--runtime-only` or
`--linux-development`.

This inspection does not establish runtime or ABI compatibility, package
qualification, or the provenance of process-enabled images. It does not
authorize execution of the staged programs.

## Prepare the C image and font overlay

Use the candidate native musl SDK and UTC v3 runtime selected by
[Aether's runtime pins](https://github.com/gonz0w/Aether/blob/eafeabe2442e383edbbd99b1989e0d2c5dcbf0b2/scripts/home_runtime.py).
The public repository identifies these inputs. Obtain the actual SDK and
runtime from the OS build owner and keep them stationary. This first recipe
uses the exact Homebrew LLVM and lld 21.1.8 binaries in the SDK's
`tools.lock.json` on macOS. Before the offline build, place these files
in a separate source directory.

- `zlib-1.3.2.tar.gz` from <https://zlib.net/fossils/zlib-1.3.2.tar.gz>,
  pinned by Aether's `pkg-mgr/recipes/zlib/source.kv`.
- [libpng-1.6.59.tar.xz](https://download.sourceforge.net/libpng/libpng-1.6.59.tar.xz)
  pinned in [ci_assets.py](ci_assets.py).
- `freetype-2.14.3.tar.xz` from
  <https://download.savannah.gnu.org/releases/freetype/freetype-2.14.3.tar.xz>.

From the desktop source root, set `AETHER`, `inputs` and `out` to absolute
paths. Choose a fresh output directory outside the inputs. If a digest
or tool check fails, restore the pinned inputs before retrying.

```sh
python3 -B tools/maintenance/aether_c_deps.py \
    --sdk "$AETHER/.deps/native-current/sdk" \
    --runtime "$AETHER/.deps/native-utc-v3/runtime/libaether_runtime.a" \
    --sources "$inputs" --output "$out"
```

The static overlay under `$out/sysroot/usr` supplies headers, archives,
notices and pkg-config entries. Keep the base SDK separate. FreeType uses
the portable stdio backend and the staged PNG and zlib providers. Its
pkg-config version 26.6.20 is the interface version of release 2.14.3.
Query only the overlay with the following command.

```sh
PKG_CONFIG_LIBDIR="$out/sysroot/usr/lib/pkgconfig" \
PKG_CONFIG_SYSROOT_DIR="$out/sysroot" PKG_CONFIG_PATH= \
    pkg-config --static --cflags --libs freetype2 libpng zlib
```

Check `$out/receipt.json` for the input and output hashes. The helper uses
Aether's `x86_64-linux-musl` compiler convention with the SDK headers,
startup objects, runtime and libc. It links the desktop's `image_png.c`
and `ImageSafety.c` into `$out/probe.elf` and inspects the ELF and symbols.
Do not run the probe on the host. Guest startup, font rendering, PNG
decoding and the full desktop build still need separate checks.

To include the desktop libraries, place these additional pinned source
archives in the same input directory.

- [libevent-2.1.13-stable.tar.gz](https://github.com/libevent/libevent/releases/download/release-2.1.13-stable/libevent-2.1.13-stable.tar.gz)
- [expat-2.11.0.tar.xz](https://github.com/libexpat/libexpat/releases/download/R_2_11_0/expat-2.11.0.tar.xz)
- [fontconfig-2.18.4.tar.gz](https://gitlab.freedesktop.org/fontconfig/fontconfig/-/archive/2.18.4/fontconfig-2.18.4.tar.gz)

The build runs Python generators from the verified fontconfig archive
and GNU gperf 3.0.3 from `/Library/Developer/CommandLineTools/usr/bin/gperf`.
The receipt records the host Python and gperf hashes. Use a fresh output
directory for the six-library build.

```sh
python3 -B tools/maintenance/aether_c_deps.py \
    --sdk "$AETHER/.deps/native-current/sdk" \
    --runtime "$AETHER/.deps/native-utc-v3/runtime/libaether_runtime.a" \
    --sources "$inputs" --output "$out" --desktop-libs
```

The overlay adds static libevent, Expat and fontconfig. Libevent uses
poll and select with threads and OpenSSL disabled. Fontconfig uses Expat
and FreeType. The overlay includes their headers, notices and pkg-config
entries, plus `/etc/fonts/fonts.conf` and its DTD. Query the static
dependencies using only the staged metadata.

Before staging, the builder checks the generated `fonts.conf` search order.
Font directories are `/usr/share/fonts`, `/usr/local/share/fonts`, the XDG
`fonts` directory and `~/.fonts`, in that order. Cache directories are
`/var/cache/fontconfig`, the XDG `fontconfig` directory and `~/.fontconfig`.
The system include `/etc/fonts/conf.d` is optional. A changed order, prefix
or include fails the check. Installed delivery and font behavior still need
their own evidence under #13 and #52.

```sh
PKG_CONFIG_LIBDIR="$out/sysroot/usr/lib/pkgconfig" \
PKG_CONFIG_SYSROOT_DIR="$out/sysroot" PKG_CONFIG_PATH= \
    pkg-config --static --cflags --libs libevent fontconfig
```

The build links `$out/event.elf` and `$out/font.elf` alongside `probe.elf`.
Do not execute them on the host. The helper checks the 1.5 MiB application
file limit. Repeat the [Aether parser checks](../../dev-docs/verification/PORT-01-EVENT-FONTS-2026-12-18.md)
for mapped pages and address limits. No fonts or caches are supplied.
The guest still needs configuration, font files and runtime checks.

## Prepare the client SDK and partial module build

Keep the six-library overlay from the desktop-libs build separate. Place
these pinned archives in a client source directory before the offline build.

- From <https://xorg.freedesktop.org/archive/individual/lib/>, obtain
  `libX11-1.8.14.tar.gz`, `libXext-1.3.7.tar.gz`,
  `libXrender-0.9.13.tar.gz`, `libXrandr-1.5.5.tar.xz`,
  `libXfixes-6.0.2.tar.xz`, `libXcursor-1.2.3.tar.xz`,
  `libXft-2.3.9.tar.xz`, `libXt-1.3.1.tar.xz`,
  `libICE-1.1.2.tar.xz`, `libSM-1.2.6.tar.xz`,
  `libXau-1.0.12.tar.xz` and `xtrans-1.6.0.tar.xz`.
- From <https://xorg.freedesktop.org/archive/individual/proto/>, obtain
  `xorgproto-2026.1.tar.xz`.
- From <https://xcb.freedesktop.org/dist/>, obtain
  `xcb-proto-1.17.0.tar.xz` and `libxcb-1.17.0.tar.xz`.

Obtain the current #415 XCB build recipe with the development SDK from the
OS owner. Its `build.py` includes the Unix socket address fix and has
SHA-256 `a1fe1dd990112e82d548bdf0b8d22e426493ababf6f3cea13dc6080c5edb857b`.
The earlier #247 recipe at `523bce1f12cc7ea7aaf622baafe5655fa6212c15`
is historical and does not satisfy this pin. The builder checks the contents
of `build.py`, `authority.c` and `xcb-link.c` before running the recipe in
a private copy. Set `x11_src`, `clients` and `stage` to absolute paths.
Choose a fresh output directory. Keep inputs stationary. Host generators use
Python 3.11 or newer and `/usr/bin/clang`.

```sh
python3 -B tools/maintenance/aether_clients.py \
    --sdk "$AETHER/.deps/native-current/sdk" \
    --runtime "$AETHER/.deps/native-utc-v3/runtime/libaether_runtime.a" \
    --overlay "$out" \
    --x11-recipe "$x11_src/userland/experiments/x11" \
    --sources "$clients" --output "$stage"
```

The client overlay in `$stage/sysroot` includes the six earlier libraries,
X11 client archives, headers, Xlib locale data and notices. Retain the
base SDK for libc and startup objects. Use the staged metadata for static
links, keeping host search paths empty.

Before publishing the SDK receipt, the builder checks the generated libX11
1.8.14 locale tables. It requires both plain and colon-suffixed lookup
spellings to contain the same ordered entries. It checks referenced locale
databases and Compose files, and validates Compose include paths and cycles.
An empty Compose placeholder is accepted. Malformed or inconsistent tables,
missing referenced files, empty indexed locale databases and invalid or cyclic
includes fail the build.

These checks cover data in the client SDK. The retained personal #684 stage
lists none of its 191 Xlib data files and has no `/etc/fonts/fonts.conf` entry.
That comparison does not establish what other Aether packages provide. See
the [Xlib data evidence](../../dev-docs/verification/XLIB-DATA-2026-12-31.md)
for the exact inputs and remaining installed checks.

```sh
PKG_CONFIG_LIBDIR="$stage/sysroot/usr/lib/pkgconfig" \
PKG_CONFIG_SYSROOT_DIR="$stage/sysroot" PKG_CONFIG_PATH= \
    pkg-config --static --cflags --libs x11 xt ice xtrans xext xft xrandr \
        xcursor xrender xfixes libevent fontconfig freetype2 libpng
```

Only the command module is staged under `$stage/runtime`. The builder
uses a private configuration for this module and records the installed
path in `$stage/receipt.json`. The module requires the window manager's
arguments and pipes. Never run the target files on the host.

Check the images with the [host parser procedure](../../dev-docs/verification/PORT-01-CLIENTS-2026-12-18.md#repeat-the-loader-check).
The combined X11 and Xft diagnostic exceeds the trial limits. Keep all
four probes out of the runtime package. Go, the X.Org server and guest
session checks remain separate.

## Build and measure the native window manager

Use the pinned SDK and runtime above and the client output containing
`sysroot`. Set `stage`, `compiler_rt` and `wm` to absolute paths, with a
fresh `wm` output directory. The compiler runtime source is
[compiler-rt-21.1.8.src.tar.xz](https://github.com/llvm/llvm-project/releases/download/llvmorg-21.1.8/compiler-rt-21.1.8.src.tar.xz),
SHA-256 `dd54ae21aee1780fac59445b51ebff601ad016b31ac3a7de3b21126fd3ccb229`.
The host needs Meson 1.9.1, Ninja 1.13.0, pkg-config, Perl, Python and gzip.
The project-supported host Go is needed only for the configure check.

```sh
python3 -B tools/maintenance/aether_wm.py \
    --sdk "$AETHER/.deps/native-current/sdk" \
    --runtime "$AETHER/.deps/native-utc-v3/runtime/libaether_runtime.a" \
    --clients "$stage" --compiler-rt "$compiler_rt" --output "$wm"
```

The outputs include `$wm/stage/usr/local/bin/fvwm3`,
`$wm/stage/usr/local/libexec/fvwm3/1.1.6/FvwmMFL`, `$wm/receipt.json`
and `$wm/compiler-rt-LICENSE.TXT`. This stage replaces the earlier
standalone module for the probe. The host and target gzip path is
`/usr/bin/gzip`.
Do not execute the target programs on the host.

To repeat the host-only loader check with Zig 0.16.0, use a fresh scratch
directory and an unchanged Aether checkout at
`eafeabe2442e383edbbd99b1989e0d2c5dcbf0b2`. Set `scratch` and `os_src`
to absolute paths and run these commands from the desktop source root.

```sh
mkdir -p "$scratch/arch/x86_64"
cp tools/maintenance/aether_wm_check.zig "$scratch/"
cp "$os_src/kernel/native_launch.zig" "$os_src/kernel/native_elf.zig" "$scratch/"
cp "$os_src/kernel/arch/x86_64/native_fs_roles.zig" \
    "$os_src/kernel/arch/x86_64/native_import_roles.zig" "$scratch/arch/x86_64/"
cp "$wm/stage/usr/local/bin/fvwm3" "$wm/stage/usr/local/libexec/fvwm3/1.1.6/FvwmMFL" "$scratch/"
(cd "$scratch" && zig run -O ReleaseSmall --cache-dir zig-local \
    --global-cache-dir zig-global aether_wm_check.zig)
```

See the [manager build and loader measurements](../../dev-docs/verification/PORT-01-WM-2026-12-18.md).
These checks do not establish guest execution or full package acceptance.

### Link the native module process client

For the process trial, use the same host tools, SDK, client overlay and
compiler-rt source as above. Set `os_src` to the absolute path of the public
Aether checkout at [8e58516](https://github.com/gonz0w/Aether/commit/8e58516fdcd9838de9cbf69e17e6cc6e1fc81ced).
Set `process_stage` to a fresh absolute output path. The
[#52 pair](https://github.com/gonz0w/aether-desktop/issues/52#issuecomment-8035050551)
is historical and used the earlier client overlay. The #415 selection uses
the repaired overlay above with the same descriptor client at `8e58516`.
The historical replay used `$PWD/builddir/port52-installed/candidate`
and the inputs linked in that record.
The version script emits `released` from a clean source archive or linked
worktree. In a checkout with a `.git` directory it can embed a Git
description instead. Changing the output depth can change source paths
embedded in the manager. The SDK must include
its sealed musl 1.2.6 archive. Build the desktop runtime in a fresh directory
under `userland/build`. The manager needs its memory grant before any pthread
service starts. After fork the child must use its own grant.

```sh
rt="$os_src/userland/build/desktop-runtime"
python3 -B "$os_src/userland/experiments/native-service-runtime/build.py" \
    --sdk "$AETHER/.deps/native-current/sdk" --desktop --output "$rt"
python3 -B tools/maintenance/aether_wm.py \
    --sdk "$AETHER/.deps/native-current/sdk" \
    --runtime "$rt/libaether_runtime.a" \
    --clients "$stage" --compiler-rt "$compiler_rt" \
    --process-sources "$os_src" --output "$process_stage"

(cd "$os_src" && python3 -B tests/check_desktop_loader.py \
    "$process_stage/stage/usr/local/bin/fvwm3" \
    "$process_stage/stage/usr/local/libexec/fvwm3/1.1.6/FvwmMFL")
```

The recorded loader check used the Aether test fixture with the missing
`total_ticks` constant set to zero. If the unmodified loader fails to compile,
report that separately from a failure to admit either image.

For the separate development manager, use the same `aether_wm.py`
command with `--panel-manager`, a fresh output directory and
`--process-sources` pointing to public Aether
[af22cf6](https://github.com/gonz0w/Aether/commit/af22cf6c8b37b1a0ac94a6b89b4a2cc296cd8805).
This stages only `/usr/local/bin/fvwm3`. Keep the pinned runtime and overlay
inputs. The two-image loader command above does not apply here.
The development supervisor supplies the module directory and starts
`FvwmDesktop` through StartFunction. This manager omits the built-in
MFL launch and refuses other module paths. Use a separate output for
the existing `--stock` C and data build. Neither output is a complete
installed desktop.

For startup diagnostics, use a separate fresh output directory and add
`--startup-diagnostics` to the `aether_wm.py` command above. The option
requires `--process-sources`. Keep this diagnostic output separate from the
selected package pair. The default process build returns status 1 for the
failure branches below. Both builds retain status 101 for the existing RandR
initialization failure.

The diagnostic manager reports these startup failures as exit statuses.

| Status | Observed failure |
| --- | --- |
| 102 | `XOpenDisplay` returned no display |
| 103 | Setting close-on-exec on the X descriptor failed. This check is present only with `HAVE_X11_FD`. |
| 104 | The root window was `None` |
| 105 | Allocating visual black and white colors failed |
| 106 | Initializing asynchronous image loading failed |

These statuses identify the branch reached. They do not establish the
underlying cause. Other statuses, including 1, can have multiple causes.
Linked Xlib and XCB call-site checks do not establish a successful display
handshake. Preserve the run evidence and use the applicable guest review
and execution limits before another attempt.

The process build verifies the desktop runtime pin and checks that
`aether_wait_syscall` calls `getauxval` in both installed binaries.
Omit `--process-sources` and use the original runtime for the measurement build.
The helper checks the client source and header digest, compiles the
descriptor adapters and stages musl's `_Fork` with Aether's child rebind
and musl's own thread repair. It checks linked call sites in both programs
and records the client digest in `receipt.json`. The Owner check needs
Rust 1.98.0 with the `x86_64-unknown-none` target, Zig 0.16.0 and the
macOS tools listed in Aether's `docs/NATIVE-DESKTOP.md`.

This trial accepts only the installed FvwmMFL path and the six-argument
module invocation. The installed kernel lacks `access(X_OK)`. The process
build resolves the exact installed FvwmMFL path, or the bare name when
ModulePath is exactly `/usr/local/libexec/fvwm3/1.1.6`. Other lookups
retain the usual search. Selection does not grant execution. The client
validates the arguments and the Owner checks the sealed image and inherited
pipes. The client routes descriptor I/O to the native service.
For the earlier separate cold entries see the
[process checks](../../dev-docs/verification/PORT-01-PROCESS-2026-12-18.md).
For the four-program Aether #246 selection, use client digest
`970c40af2e1cb4e3b33f7b9d47bad1649573174ef7917bad14ca929df16a3f70`.
Both programs wrap ioctl so Xlib and libevent can query FIONREAD.
For Aether #415 rebuild the client overlay with the pinned X11 recipe.
The updated libxcb initializes the complete Unix socket address before
connect. The manager link checks follow XOpenDisplay through XCB to the
wrapped connect, setup request (poll and writev) and reply (recv and poll).
After setup, Xlib asks for the maximum request length. On a fresh
connection with ordinary resource IDs, XCB queries `BIG-REQUESTS` before
Xlib creates the default graphics context. This 20-byte QueryExtension
request and 32-byte reply each exceed the installed 16-byte transfer
limit. Check both the request flush and the queued reply reader. A
setup write alone does not establish that the manager received the reply.

Before the default module launch, `FScreenInit` requires RandR 1.5 or
later and a committed initial topology. It exits with status 101 on
failure. A root-sized fallback can satisfy this check. The manager link
checks cover the version query and reply, topology refresh and event
selection. They also follow key binding lookup through XKB extension
and map requests to their reply readers. A successful startup cannot
tell us which keyboard map was used or demonstrate input delivery.

The checks require direct calls or tail jumps in the pinned x86_64
disassembly. For musl startup they check the manager or module entry
callback address in the first argument register and the transfer to
`__libc_start_main`. These checks do not establish a live display.
Keep `cJSON-LICENSE.txt` beside the compiler runtime notice for pkg-mgr.
Use the installed package pins with `--joint` to start FVWM on display :0.
The installed services profile supplies `FVWMMFL_SOCKET_PATH=/tmp/f`
without `AETHER_IPC_CHECK`. In this process build, the exact value names
the Owner's socket. FvwmMFL binds it directly without pre-unlinking or
opening a directory lock. The Owner enforces exclusive bind and role
checks. The module sets mode 0600 and uses the poll backend.

Each of X11 and the module service needs one listener and two connected
endpoints. That consumes all six slots. The installed module has no
signal subscriptions, so its pinned libevent adapter skips signal
initialization. Recheck the initial invalid signal descriptors, teardown
and signal usage before changing the backend or enabling subscriptions.
Ordinary desktop builds retain their directory and lock handling.

### Installed session teardown

The installed Go client selects read-only mode. That connection cannot
issue `Quit`. Preserve the four replies and client close. Any subsequent
shutdown needs an authorized session action. The ordinary FVWM `Quit`
command enters `Done` synchronously. Keep the X server available through
display close. Do not expect a barrier reply after Quit.

The manager retires its modules before exiting. When a module command
is still executing, the input reference can defer pipe closure past
`module_cleanup`. The process owner must release the manager's pipe ends
on exit. FvwmMFL needs the resulting input EOF and permission to remove
its socket during teardown. The installed module skips signal handlers.
Its event loop can also stop on an error or timeout and return zero
after cleanup. Check EOF and resource retirement independently of exit
status. Linked cleanup calls alone cannot establish a clean shutdown
or filesystem export.

### Two-program diagnostic

Run this diagnostic only without the four-program package pins.

For the joint check, supply `--joint` when preparing the installed pool
in Aether's `tests/check_desktop_vm.py`. Follow its native desktop guide
for single-use media, review and boot. Only this process build links the
headless diagnostic. Sys-init selects `fvwm3 --aether-ipc-check` and sets
`AETHER_IPC_CHECK=1` for the module. The manager forks and execs the
installed module with two inherited pipes and a socket pair. The module checks
that one socket survives exec and the close-on-exec socket does not. It uses
its regular libevent listener and buffered callbacks. The manager dispatches
startup frames through FVWM's module command engine and checks the environment
and masks before connecting. It submits `SetEnv` and a barrier, checks the
environment change and receives the normal `Send_Reply` response. It requires
the correlated processed result, both EOFs and child status.

The diagnostic uses Aether's nonblocking stream FDs and poll backend.
Its internal socket pair leaves both inherited pipes available for module
traffic. Timers use CLOCK_MONOTONIC. FvwmMFL initializes wall-clock
samples on failure because the current runtime lacks CLOCK_REALTIME.
The listener creates a socket node in the volatile session `/tmp` filesystem,
sets mode 0600 and unlinks it on exit. The manager checks the node's type and
mode, then confirms its removal. Joint mode skips filesystem locks and signal
setup.

To check short transfers and errors without a guest, use a fresh directory
in `scratch` and the same public checkout in `os_src`.

```sh
touch "$scratch/config.h"
clang -std=c11 -Wall -Wextra -Werror -DAETHER_DESKTOP_IPC \
    -I"$scratch" -I. -I"$os_src/userland/experiments/filesystem-service" \
    fvwm/test_aether_ipc_check.c -o "$scratch/transfer"
"$scratch/transfer"
```

Repeat with `-DAETHER_STARTUP_DIAGNOSTICS` in the compiler flags to check
the diagnostic statuses alongside the same transfer and error cases.

The Owner allows six endpoints in this session. Socket names are restricted
to single-component `/tmp` paths of up to 16 bytes. The authenticated manager
and its first module can inherit socket descriptors across fork and exec.
The headless diagnostic admits only its selected commands because it has no
display context. General clients, Go, graphical startup and release
qualification retain separate acceptance.

### Verify the installed process pair

Compare the process build's two staged programs and two notices with the
installed selection before handing them off. Use a private, stationary
`process_stage` from the build above. Set `manifest` and `payload` to the
installed Origins manifest and payload receipt. Set `manifest_sha` and
`payload_sha` to their independently reviewed SHA-256 digests. The
[Aether #246 selection](https://github.com/gonz0w/Aether/issues/246#issuecomment-8035404875)
records one such pair of digests. Run from the Desktop source root.

```sh
python3 -B tools/maintenance/aether_package.py verify-pair \
    --candidate "$process_stage" --manifest "$manifest" \
    --manifest-sha256 "$manifest_sha" --payload "$payload" \
    --payload-sha256 "$payload_sha"
```

The command checks the installed launch profile and the selected files'
package owners, target paths, modes and hashes. On success it prints a JSON
report with `qualified: false`. It checks the staged `fvwm3` and `FvwmMFL`
and the cJSON and compiler runtime notices. It does not execute those files
or verify the build receipt. Other packages, license approval, guest behavior
and release qualification need their own checks.

Both `verify-pair` and `verify-visible-stage` require little-endian
x86_64 ELF64 programs with type `EXEC` for the current installed profile.
The development `compare-stage` check also accepts `DYN` to allow
position-independent executables. The header type alone cannot establish
static linkage or confirm that the loader can start a program.

If the command fails, read its diagnostic and check the selected manifest,
independent pins and candidate paths. Restore the intended inputs or rebuild
in a fresh output directory before retrying. A failure produces no report.
Use `compare-stage` above for a development package tree and its Desktop
plan pin. The installed launch manifest has a different contract.

### Verify the installed visible stage

Set `stage_root` to the separate installed visible pkg-mgr root. It must
contain `desktop-evidence/origins.json`, `desktop-evidence/payloads.json`
and `stage`. Use the retained `process_stage` and independently approved
manifest and payload SHA-256 values as `manifest_sha` and `payload_sha`.
Run from the Desktop source root.

```sh
python3 -B tools/maintenance/aether_package.py verify-visible-stage \
    --candidate "$process_stage" --stage-root "$stage_root" \
    --manifest-sha256 "$manifest_sha" --payload-sha256 "$payload_sha"
```

The v2 report checks the process pair and every selected staged member,
including notices. It requires the v1 launch input under `aether-desktop`
at `/usr/local/share/fvwm3/aether-visible-manager.argv` with mode `0644`.
The earlier 128-file stage lacks this input and fails the current check.
The six executable roles are Xvfb, fvwm3, FvwmMFL,
go-command-client, aether-display and aether-terminal. The visible
session launches the terminal twice. A successful report has
`qualified: false`. This inspection does not qualify a guest, endpoint
behavior or Zsh.

Both visible layouts require notice inputs under `notices/` and their
installed copies under `/usr/share/licenses/` with mode `0644`.
A matching digest alone cannot establish that a notice went to the
right directory. The check covers placement and file identity. Review
notice sources and distribution requirements separately.

To inspect static linkage as well, add `--static-linkage` to the command.
The option works with the v2 selection and with `--slate` for v3. Keep the
private stage stationary during verification and put a trusted host `readelf`
on `PATH`. LLVM 21.1.8 `llvm-readelf` was checked under the name `readelf`.
The check requires at least one `LOAD` segment in each of the six programs.
It rejects `INTERP`, `DYNAMIC`, `NEEDED`, `RPATH` and `RUNPATH` entries.
Each `programs` entry gains a `linkage` object with `interpreter`, `needed`
and `load_segments`. Failure produces no report. Without the option the
existing report and checks are unchanged. This host inspection does not
execute the programs or establish their behavior on Aether.

Both the v2 and Slate v3 reports include `staged_bytes`. Read `total`
for the sum of file lengths. Use `by_package` for the owning packages
or `by_kind` for programs, configuration and notices. Each breakdown
sums to the same total. Two targets that install the same notice each
consume its length. Launch arguments and the separate Slate fragment
count as configuration. Embedded data counts within the program.
These totals exclude directory metadata, filesystem allocation and
other system packages. They do not measure memory or incremental disk
use after installation.

Add `--package-costs` to either visible stage check to compare selections.
For each package, `package_costs` lists its direct requirements in
`depends` and the complete selection including itself in `includes`.
The `file_count` field counts installed paths in that selection. The
`by_kind` fields give program, configuration and notice bytes, including
dependencies. They sum to `bytes`. Count shared requirements once per
selection and distinct copies of a notice once per target. To measure
the increment over an existing selection, look up the existing package
in the new package's `additional_bytes_after` table. For example,
`package_costs.go-command-client.additional_bytes_after.aether-desktop`
includes FvwmMFL on the [personal Slate stage](../../dev-docs/verification/SLATE-COSTS-2026-12-31.md).
Shared packages count once. Do not sum the rows, which can overlap.
The graph describes declared package requirements only.

For notice provenance, compare the staged files with the sources
selected for the package. The client SDK can contain older notices.
In the [personal #684 comparison](../../dev-docs/verification/SLATE-NOTICES-2026-12-31.md),
the refreshed Desktop notice matched the selected revision while
the SDK copy predated the Shopify/go-lua entry. Preserve the pinned
SDK and verify the separate packaging inputs before staging.

### Verify the visible manager launch

The Desktop-owned `tools/maintenance/aether-visible-manager.argv` is the
118-byte v1 launch input. It is inert ASCII with seven LF-terminated lines.
Each line is one literal argument. Do not parse it as a shell command. The
v1 SHA-256 is recorded in `aether_package.py`.

```text
/usr/local/bin/fvwm3
-d
:0
-c
ModulePath /usr/local/libexec/fvwm3/1.1.6
-c
Style * TileCascadePlacement, ClickToFocus
```

This input is for the visible session. FVWM starts one FvwmMFL from
`SetRCDefaults`, so the arguments do not add another module launch. The
headless launch retains its existing arguments. The
[compact Linux regression](../../dev-docs/verification/PORT-01-TERMINALS-2026-12-24.md#compact-placement-regression)
records the placement and focus results and their limits.

Set `record` to a private, stationary 512-byte sys-init
`launch.queryArguments` dump. Run from the Desktop source root.

```sh
python3 -B tools/maintenance/aether_package.py verify-visible-argv \
    --record "$record"
```

The check compares the complete packed record with the v1 arguments and the
environment values `DISPLAY=:0`, `FVWM_USERDIR=/tmp/f` and
`FVWMMFL_SOCKET_PATH=/tmp/f`. It checks counts, offsets, terminators and
zero padding. Success prints a JSON report with `qualified: false` and
the argument-file and record digests. Failure prints a diagnostic and no
report. Check the record and the pinned argument file before retrying.
This check does not run the manager or qualify an installed guest session.

### Preview visible decorations

Run `python3 -B tools/maintenance/aether_package.py visible-decorations`
to print an offline JSON proposal for [#541](https://github.com/gonz0w/aether-desktop/issues/541).
The default verifier still requires the seven v1 arguments.
The proposal appends a single `-c` and an absolute Read command. It
leaves automatic placement, click focus and the headless launch alone.

For a private test stage write the ASCII `config` field exactly once,
including its final newline, at `path` relative to the stage root after
removing the leading slash. Set mode 0644. Check `sha256` against those
bytes. The nine literal `argv` strings each take one line with a final LF
for `argv_sha256`. Compare `record_sha256` with the complete packed record
using the same three environment values as v1. A changed selected rule
requires review of the generated fragment before updating its digest.

The fragment reuses the stock window menu and buttons. It omits workspace
actions and keeps icons available without a panel. Apply trusted personal
rules after the fragment. Never source commands from the temporary socket
directory. No package, default or launch changes follow from this command.
See the [Linux captures and native gates](../../dev-docs/verification/SLATE-DECORATIONS-2026-12-27.md).

### Build and verify the Slate manager

For [Origins #80](https://github.com/gonz0w/Aether-origins/pull/80)
add `--slate` to the process build above. The process descriptor client
rejects absolute filesystem opens. The builder embeds the reviewed ASCII
bytes in the manager. Only an exact Read of the installed decoration path
uses a read-only memory stream. It has no file descriptor to inherit.
Ordinary files and pipes retain their close-on-exec checks. Later commands
still override the stock rules. Changing the fragment requires rebuilding
the manager and replacing the two package inputs together.

Use the new 131-file selection with FvwmCommand. Keep the package pins
and pass `--slate` to both checks. Do not apply the historical command
client patch to this profile.

```sh
python3 -B tools/maintenance/aether_package.py verify-visible-stage --slate \
    --candidate "$PAIR" --stage-root "$PKG_ROOT" \
    --manifest-sha256 "$ORIGINS_SHA256" --payload-sha256 "$RECEIPT_SHA256"
python3 -B tools/maintenance/aether_package.py verify-visible-argv --slate \
    --record "$RECORD"
```

Stage verification requires the exact bytes of both the decoration
fragment and `fvwm/ConfigFvwmDefaults` in the manager. Use the Desktop
source revision selected for the build. A matching package digest alone
cannot establish that the manager contains both inputs. The verifier
also checks the installed fragment and argument data. Record verification
compares all 512 bytes exported by sys-init. Neither command executes
the guest or establishes that the manager applied the defaults.

### Core defaults on installed Slate

The Slate manager embeds the shipped `fvwm/ConfigFvwmDefaults` as a
second immutable input alongside the decoration fragment. The builder
requires 1 to 8192 bytes without NULs, verifies the bytes in the linked
manager and records `defaults_sha256`. The existing core Read uses its
exact compiled data path. Each memory stream closes independently. No
directory, general absolute-path access or extra launch argument is needed.

Before command-line configuration the manager requires the activation
function defined by that file. The later explicit ClickToFocus style
overrides MouseFocus. Decorations follow and the personal snapshot runs
last. When qualifying a new pair, move the pointer to the other client
without pressing a button and check that input stays with the clicked
terminal. Then click the other window, check its active color and repeat
in reverse. Rebuild and pin both programs together when the defaults change.
The full stock panel remains a separate selection.

### Personal configuration on Aether

For the personal profile add `--personal-config` to the manager build
with `--slate --process-sources`. The original fixed-defaults bundle used
Origins `04eb0766e3571c305037f34e0640c757b7f8dbf1a6def104c265ec6080072f98`
and the [defaults receipt](https://github.com/gonz0w/Aether/blob/af7f83715db704e99c2d652a64dedcd9372f1ae9/pkg-mgr/fixtures/desktop-development/installed-visible-personal-r1-defaults.json)
`a9e282a498a861e4f1dbc6bec32087bc530b883049f7d088d9ec8c4952047827`.
The earlier `installed-visible-personal.json` receipt belongs to a prior
manager selection.

For Aether #603's planned offline stage, the [stager](https://github.com/gonz0w/Aether/blob/af7f83715db704e99c2d652a64dedcd9372f1ae9/scripts/stage_desktop_network.py)
starts from that fixed-defaults bundle and binds the personal plan. The
[offline selection](https://github.com/gonz0w/Aether/blob/af7f83715db704e99c2d652a64dedcd9372f1ae9/scripts/desktop_selection.py)
uses Origins `7df74bde303863772dde119e5cc30d898bfd4cad7225afcda7bbef71e2f02aab`
and payload `8a5bf3e37fc7cfd5dea3e34c0168584ce8d6aab73b90690194c58d35a65a4145`.
Use these derived pins for that stage and run both Slate checks above.
The manager's nine arguments stay the same. Older managers and the headless
profile stay separate.

From serial Zsh, before starting the next desktop session, a user with
no existing config can try the following command. Redirection replaces
any existing rules, so save those first.

```sh
print -r -- 'Colorset 2 fg #e5edf0, bg #883366' > /home/fvwm/config
```

The user owns this directory. The manager can only read a startup
snapshot of this one file. Missing or empty input leaves Slate in place.
Use at most 4,095 bytes without NULs. Only use trusted configuration
because FVWM interprets it as commands. Restart the session to refresh
the snapshot. The socket directory never supplies personal rules.

### Terminal source for the visible selection

The [terminal sources](../../aether/terminal) and their BSD license came
from Aether commit `5e75e06936dfed49740eef7de61d9e873def11ba` under
`userland/experiments/x11` and the repository root respectively.
Desktop maintains the XCB frontend, font, terminal state and state test.
Origins builds the terminal against Aether's descriptor and PTY interfaces.
The selected executable at Desktop `2e33218b5` still shows fragments of
Zsh's bracketed-paste controls in the compact lab. The
[renderer correction](../../dev-docs/verification/PORT-01-TERMINALS-2026-12-24.md#bracketed-paste-display-follow-up)
is a separate source revision. Keep the selected executable and its
original source pin together until Origins selects a replacement.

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

### Check two graphical Zsh sessions on Linux

Use a private Linux development installation with Xvfb, XTEST, xterm,
Zsh, `tee`, procfs and the X11 test dependencies. Build FVWM with an
absolute prefix for this test. Install FvwmMFL in the compiled module
directory under that prefix. The default module starts before the
command-line `ModulePath` setting, so a relocated stage alone is
insufficient. Run from the Desktop source root with a fresh output
directory and set `prefix` to the configured installation prefix.

```sh
timeout 75 python3 -B tests/live_x/aether_terminal_live.py \
    --fvwm "$prefix/bin/fvwm3" \
    --mfl "$prefix/libexec/fvwm3/$(cat .current-version)/FvwmMFL" \
    --zsh "$(command -v zsh)" --artifacts-dir "$PWD/terminal-check"
```

The default display is 1280×800. For the installed Xvfb test geometry,
repeat with `--compact` and a different output directory. That test
stacks the windows on a 320×240 display. Both use built-in X fonts.
Check `evidence.json` for a pass and `terminals.xwd` for two complete
frames. Compare the two managed IDs with the `window_name` events in
`window-events.jsonl` for
`Aether Terminal` and `Aether Terminal 2`. A repeated title update for
one window cannot establish the second session. Verify input in both
shells and continued use of the survivor after the first shell exits.
If startup fails, check the module path and X server log before running
again. This test uses Linux PTYs and xterm. Aether still needs its own
terminal, display and input owners, installed Zsh and serial recovery.

### Development image boundary

The Aether development image's [AETC0003 ALP1 description](https://github.com/gonz0w/Aether/blob/eafeabe2442e383edbbd99b1989e0d2c5dcbf0b2/sys-init/docs/DEVELOPMENT-IMAGE.md)
describes a single program, not a multi-file package. The
[offline base profile](https://github.com/gonz0w/Aether/blob/eafeabe2442e383edbbd99b1989e0d2c5dcbf0b2/pkg-mgr/docs/OFFLINE-BASE.md)
is closed; package and session integration remain with their owners.
