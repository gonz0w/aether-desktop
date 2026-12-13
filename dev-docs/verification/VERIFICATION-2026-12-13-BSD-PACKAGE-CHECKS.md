# FreeBSD packaging and the corrected OpenBSD CMake probe

December 13, 2026 · [#182](https://github.com/gonz0w/fvwm-x/issues/182)

Both outstanding ARM64 guest checks passed. The
[measurements](R1-BSD-PACKAGE-CHECKS-2026-12-13.json) bind the
results to the prepared inputs from [PR #454](https://github.com/gonz0w/fvwm-x/pull/454)
and source `5627c153ac976252bc098a4b907a15030cc94cf3`.
Both guests shut down with exit status zero. The FreeBSD backing
chain retained its recorded file identities, sizes and timestamps.

## FreeBSD 15.1-RELEASE-p4 ARM64

A private overlay booted with external networking restricted. Both
the guest and host verified the source archive. Its 2,742 regular
files matched the filtered inventory from the
[BSD comparison](VERIFICATION-2026-12-13-BUILD-BSD.md).
Use the same Meson options and commands from that report with
Clang 19.1.7, Meson 1.10.2, Ninja 1.13.2 and Go 1.27.2. The
installed PNG package was 1.6.58. The run verified and selected the
private 1.6.59 library through PKG_CONFIG_PATH and LD_LIBRARY_PATH.
The staged window manager resolved that copy under `ldd`.

| Step | Result from one run |
| --- | --- |
| Configure | 3,495.51 ms |
| Build with two jobs | 928 actions in 106,505.91 ms |
| Repeat build | No work in 19.70 ms |
| Focused tests | command-client and graphics-eval-policy passed |
| Full DESTDIR install | 100 regular files, 87,385,068 bytes in 219.30 ms |
| Installed programs | fvwm3 reported 1.1.6 and FvwmCommand passed 27 checks |
| Command-only install | One FvwmCommand matching the full stage |
| Tar archive | 44,675,564 bytes, all hashes and modes matched after extraction |

The shared paths and modes matched the
[Linux control](VERIFICATION-2026-12-13-BUILD-CONTROL.md).
Disabling NLS accounts for the eleven omitted message catalogs.
All 36 ELF inspections succeeded with no RPATH or RUNPATH entries.
Compiler warnings remain, including missing field initializers in
FlocaleCharset.c. These timings describe one VM run. The archive
check leaves native package publication, system-only loader paths
and installed desktop testing outside its scope.

### Installed tools and package estimates

Two queries of the guest's cached catalog agreed on 37,931 records.
The installed inventory stayed at 596 packages and matched byte for
byte before and after the previews. Neither alternative was installed.
Both `pkg install -n -U` previews printed estimates and exited 1.

| Requested tool | Additional packages including tool | Download | Extra space |
| --- | ---: | ---: | ---: |
| Muon 0.6.0 | 1 | 437 KiB | 1 MiB |
| CMake core 3.31.12_3 | 5 | 14 MiB | 52 MiB |

These are incremental estimates for this guest. The earlier quarterly
snapshot listed CMake core 3.31.12_4 and counted the full dependency
sets with Ninja. Keep those figures separate. Neither preview proves
installation or execution of the FreeBSD alternatives.

## OpenBSD 8.0 ARM64

The previous CMake sample failed to compile because it omitted
local headers included by config.h. Copy `libs/strlcat.h` and
`libs/strlcpy.h` from the filtered source alongside the policy
implementation, its header and its test. Reuse the earlier config.h
and CMakeLists.txt. Their hashes and those of CMake 4.3.5, CTest
and Ninja matched the original guest. Guest preparation used the
signed package path for CMake and Ninja and the pinned Go SDK.
Build FvwmCommand separately from vendored sources with Go tool
downloads disabled and put the result in the probe directory.

```sh
cmake -S probe -B build-cmake -G Ninja -DCMAKE_INSTALL_PREFIX=/usr/local
ninja -C build-cmake -j2
ninja -C build-cmake -j2
ctest --test-dir build-cmake --output-on-failure
DESTDIR="$PWD/stage-cmake" cmake --install build-cmake
cmp probe/FvwmCommand stage-cmake/usr/local/bin/FvwmCommand
```

Clang 22.1.6 compiled the test and policy. Ninja linked them
and found no work on the second invocation. CTest passed the one
policy test. The empty DESTDIR received exactly one regular file,
`usr/local/bin/FvwmCommand`, mode 0755. All 4,750,225 bytes matched
the input. This covers CMake's install rule for a prebuilt client.
The production feature probes, Go build rules and the rest of the
desktop remain outside this fixture.

## Decision boundary

Reuse the [Linux prototypes](VERIFICATION-2026-12-13-BUILD-PROTOTYPES.md)
and the passing OpenBSD Meson run. Retain Meson as the authoritative
build while #182 awaits the backend decision and deferred AMD64
comparison. The alternatives have partial coverage and the owned
Python and Perl tools remain under #55. Physical docking stays
flagged under #222. Keep #43 and #80 parked.
