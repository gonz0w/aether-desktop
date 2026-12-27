# ARM64 BSD bootstrap and package staging

December 13, 2026 · [#182](https://github.com/gonz0w/fvwm-x/issues/182)

The production Meson build passed the OpenBSD 8.0 ARM64 packaging
checks. FreeBSD's quarterly catalog lists both alternatives. A fresh
FreeBSD install check and a corrected OpenBSD CMake probe still need
a VM slot. Keep Meson authoritative and #182 open.

The [measurement record](R1-BUILD-BSD-2026-12-13.json) binds the guest
inputs, tools, build logs and staged files to the
[Meson control](VERIFICATION-2026-12-13-BUILD-CONTROL.md). Reuse the
[Linux Muon and CMake prototypes](VERIFICATION-2026-12-13-BUILD-PROTOTYPES.md)
for the four-target comparison, incremental probes, license inventory
and tool costs. The BSD runs focus on what a packager can actually
prepare and install. No Linux rebuild or AMD64 execution.

## Package availability and bootstrap

| Environment | Production tools | Alternative tools |
| --- | --- | --- |
| Ubuntu 24.04 ARM64 | Meson 1.7.0, Ninja 1.11.1 | Private Ubuntu Muon 0.2.0 and CMake 3.28.3 ran the Linux samples. Unmodified setup failed under Muon. |
| OpenBSD 8.0 ARM64 | Meson 1.12.1, Ninja 1.11.1, Clang 22.1.6 | CMake 4.3.5 and CTest reported versions. The CMake build stopped before testing. The package query for muon returned no match. |
| FreeBSD 15.1 ARM64 | Prior guest used Meson 1.10.2, Ninja 1.13.2, Clang 19.1.7 | Quarterly catalog lists Muon 0.6.0 and CMake core 3.31.12_4. Neither was executed here. |

The OpenBSD runner verified the pinned image and firmware in its
local cache. Guest preparation used the normal signed package path,
the [OpenBSD Meson helper](https://github.com/gonz0w/aether-desktop/blob/f460bb85e79c035e38234fe2216cfcde968a9d6e/dev-docs/ci/openbsd-package.sh), the
[pinned Go SDK](https://github.com/gonz0w/aether-desktop/blob/f460bb85e79c035e38234fe2216cfcde968a9d6e/dev-docs/ci/bsd-go-sdk.sh) and the
[private PNG build](https://github.com/gonz0w/aether-desktop/blob/f460bb85e79c035e38234fe2216cfcde968a9d6e/dev-docs/ci/bsd-prepare-core.sh). Query the guest's
8.0 aarch64 catalog with `pkg_info -Q` for meson, ninja, cmake and
muon. Installing the CMake metapackage in that disposable guest
added twelve packages including the core, manuals and dependencies.
The count is relative to the prepared desktop build environment.
An empty query is evidence only for that catalog. Guest package
preparation used the network. The project build used local inputs.

The [FreeBSD drawing checks](VERIFICATION-2026-12-13-DRAWING-SUPPORT.md)
provide the verified 15.1-RELEASE-p4 compiler and build tools, Go
1.27.2 and PNG 1.6.59. Their source predates the PR444 probe link
changes. The [earlier installed package capture](VERIFICATION-2026-11-06-WAITS-INSTALLED-COSTS.md)
contains 596 packages, including Meson and Ninja. Neither observation
qualifies a fresh FreeBSD stage.

### FreeBSD compiler tools and package costs

The [FreeBSD 15 aarch64 quarterly catalog](https://pkg.freebsd.org/FreeBSD:15:aarch64/quarterly/packagesite.pkg)
snapshot contains 37,235 records. Read packagesite.yaml from the HTTPS
archive as data only. No signature verification or package installation
from that copy. The input digest identifies the snapshot because the
quarterly URL moves. Follow named package dependencies recursively,
checking referenced versions. Include Ninja in each set, count shared
packages once and sum pkgsize and flatsize.

| Selection with Ninja 1.13.2,4 | Packages | Download bytes | Flat bytes | Flat bytes above Ninja and its dependencies |
| --- | ---: | ---: | ---: | ---: |
| Meson 1.12.0,1 | 9 | 41,823,539 | 251,681,156 | 14,717,091 |
| Muon 0.6.0 | 9 | 39,893,729 | 238,218,541 | 1,254,476 |
| CMake core 3.31.12_4 | 15 | 60,474,548 | 317,465,758 | 80,501,693 |
| CMake metapackage 3.31.12 | 18 | 68,000,245 | 357,322,999 | 120,358,934 |

The Ninja package already pulls in python312 on this snapshot.
Changing the generator alone cannot remove that dependency in these
selections. The CMake metapackage adds documentation. Totals exclude
base system files, project libraries and SDKs and make no allowance
for already installed tools. Muon 0.6.0 differs from the failed Linux
0.2.0 configuration. Its compatibility remains untested.

## From source to a staged package

Start with the verified archive of
`5627c153ac976252bc098a4b907a15030cc94cf3`. Exclude the top-level
names in the [distribution filter](https://github.com/gonz0w/aether-desktop/blob/c6d55c1f62e31dd854d9b4bff3dcf398e2068bc3/meson-scripts/dist-tarball.sh).
OpenBSD received the filtered tarball. Its 2,742 regular
files match the original by relative path and SHA-256, including
all 27 Meson definition and option files. The boot helpers, SDK
and evidence collector stayed outside the extracted source.
This exercises distribution contents without Git metadata or
dev-docs. The Meson dist command and publication remain separate.

Use the [BSD dependencies](../BSD.md) and the prepared tool paths.
Set `GOTOOLCHAIN=local`, `GOPROXY=off`, `GOSUMDB=off`,
`GOMAXPROCS=2` and `GOFLAGS=-p=2`. Use fresh directories in the
private guest. The install prefix is /usr/local.

```sh
meson setup b src --prefix=/usr/local --buildtype=debugoptimized \
    --wrap-mode=nodownload -Db_lto=false -Dsession-dbus=disabled \
    -Dnls=disabled -Dmandoc=false -Dhtmldoc=false -Dlive-x-tests=false \
    -Dpng=enabled -Dsvg=enabled -Dxcursor=enabled -Dxrender=enabled
ninja -C b -j2
ninja -C b -j2
meson test -C b --no-rebuild --print-errorlogs command-client graphics-eval-policy
meson install -C b --no-rebuild --destdir "$PWD/stage"
meson install -C b --no-rebuild --tags command-client --destdir "$PWD/tag"
stage/usr/local/bin/fvwm3 --version
python3 src/tests/test_command_client.py --command "$PWD/stage/usr/local/bin/FvwmCommand"
tar czf payload.tgz -C stage usr
mkdir unpacked
tar xzf payload.tgz -C unpacked
```

### Measured OpenBSD results

The full build completed 928 actions. One configure took 9.880 s,
the build 101.888 s, the no-op 77.23 ms and the full stage 697.90 ms.
The no-op ran no build actions. Both focused tests and all 27 staged
client checks passed. Existing linker warnings remain. Compare the
resulting payload with the Linux control at the matching scope.

| Install property | Linux ARM64 control | OpenBSD ARM64 |
| --- | ---: | ---: |
| Regular files | 111 | 100 |
| Bytes | 90,560,468 | 86,864,072 |
| ELF files | 36 | 36 |
| ELF files with RPATH or RUNPATH | 0 | 0 |

The only path differences were the eleven catalogs disabled here
by the BSD NLS selection. All shared file modes matched. Different
OS, compiler and feature settings preclude a size or speed ranking.
The command-client tag staged exactly the same FvwmCommand bytes
as the full install. The 44,000,575-byte compressed tar payload
extracted into an empty directory with matching file hashes and
modes. The checks cover regular files under DESTDIR and a generic
archive. Native package publication, system-only loader paths and
an installed graphical session remain outside this check.

## Alternative package probe

The small CMake fixture uses the guest's generated config.h and
the project's native graphics policy test and implementation. It
tests the platform compiler, Ninja generator, CTest and a single
`install(PROGRAMS)` rule for a prebuilt FvwmCommand. The Go build
and feature probes remain outside this fixture. The Linux template
would hard-code the wrong feature assumptions on BSD.

CMake configured but compilation stopped at the missing
`libs/strlcat.h`. The fixture copied the two policy sources, their
header and config.h without copying both local headers included by
config.h. The production build used the complete source and passed.

For the correction, include `libs/strlcat.h` and `libs/strlcpy.h`
from the pinned source in the fixture. The macOS ARM64 dependency
scan then resolved both paths. A local compile of the OpenBSD header
hit Apple's strlcat and strlcpy macros. This cannot establish the
OpenBSD result. The [measurement record](R1-BUILD-BSD-2026-12-13.json)
includes the fixture and the initial failure. Rerun only the corrected
probe in OpenBSD, including CTest and a fresh DESTDIR install of the
client. Compare its bytes and executable mode to the input.

## Remaining decision

FreeBSD preflight refused before boot while other guests occupied
the lab. A 600-second queue expired. No other VM was changed.
The private FreeBSD overlay and the corrected OpenBSD probe remain
queued for available capacity. Use the same filtered archive in
FreeBSD and check installed tools separately from the catalog. Do
not repeat the passing OpenBSD production build. Record a backend
decision after the remaining comparisons. Keep AMD64 for finishing
checks, physical docking flagged under #222 and #43/#80 parked.
The build, test and metadata helper work remains under #55.
