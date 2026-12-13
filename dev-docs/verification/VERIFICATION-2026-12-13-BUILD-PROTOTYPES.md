# Muon and CMake on the R1 ARM64 sample

December 13, 2026 · [#182](https://github.com/gonz0w/fvwm-x/issues/182)

Both isolated samples built fvwm3, FvwmButtons, FvwmCommand and the
native graphics policy test. Both passed that test and command-client
and staged the three programs. **Keep Meson authoritative.** The packaged
Muon failed to configure the unchanged project. The CMake sample needs
a separate description of the build. Neither sample covers the full
[compatibility manifest](R1-BUILD-COMPATIBILITY-2026-12-13.json).

The [results](R1-BUILD-PROTOTYPES-2026-12-13.json) bind the fixtures,
tool packages, logs and installed files to the [PR452 control](VERIFICATION-2026-12-13-BUILD-CONTROL.md).
Reuse that run as measured. No production file or build entry point changed.

## What blocked direct Muon use

The Ubuntu package provides `muon-meson` 0.2.0 and reports Meson
compatibility 0.64.99. The project specifies 1.5.1 or later.

1. Configure the unchanged archive with the desktop options in
   `muon_original.argv`. It exited 1 and rejected all 18 project
   options passed after the four built-in build settings.
2. In a private second extraction, also provide `meson.options` as
   `meson_options.txt`. Setup passed option processing and reached
   [dependency selection](../../meson.build#L262). It missed Fontconfig.
3. Append the system pkg-config search directories to the private
   search path. Muon found Fontconfig 2.15.0, then reported that this
   version did not match the requested version `[]`. Meson accepted
   this empty constraint. Preserve this failure for the packaged
   version. No claim about newer Muon releases follows.

The isolated [Muon sample](build-eval-182/muon.build) requests
unconstrained dependencies without a version argument. The
[CMake sample](build-eval-182/CMakeLists.txt) uses pkg-config,
Ninja and CTest. Both perform a real XKB link probe, check selected
library versions, read the archive version and substitute paths into
a [Linux desktop template](build-eval-182/config.h.in). The remaining
feature choices are frozen. Generating the same 96 definitions does
not demonstrate equivalent feature detection. Both samples use a
broad dependency list and rely on the linker to discard unused entries.

## Measurements

One sequential run per candidate in the retained offline LinuxKit
Ubuntu ARM64 lab with two CPUs and 3 GiB. Same source archive, GCC
13.3, Go 1.27.2, Ninja 1.11.1, private libpng 1.6.59 and two jobs.
Each cold run started with an empty build directory and Go cache.
OS caches were uncontrolled. Times include process launch in ms.

| Step | Meson 1.7 control | Muon 0.2.0 | CMake 3.28.3 |
| --- | ---: | ---: | ---: |
| Configure | 2400.61 | 127.52 | 337.64 |
| Four targets, 222 Ninja actions | 17660.83 | 23096.60 | 21217.64 |
| Repeat with unchanged inputs | 20.32 | 11.08 | 19.95 |
| Both tests | 5322.05 | 5166.69 | 5093.74 |
| Buttons header change | 490.49 | 545.15 | 595.64 |
| Go source change | 173.03 | 224.09 | 228.35 |

Meson configured the entire project. The samples configure four
targets plus their dependencies. Warning flags and diagnostic volume
also differ. Muon emitted many warnings with its default warning
settings. CMake did not enable the same warnings. Do not rank build
systems from these single runs. The full 111-file control install
has no comparable three-program timing.

- The first sample builds both stopped at FRender.c because the
  archive target lacked its local include directory. Match Meson's
  target-specific include paths in both fixtures. The corrected builds
  completed from fresh directories.
- The header edit recompiled buttons_packet.c and FvwmButtons.c and
  relinked only FvwmButtons. The Go edit regenerated only FvwmCommand.
  CMake also checks its glob on each invocation. Both graphs include
  751 distinct Go inputs. The control lists 789 including duplicates.
- The initial CMake header probe also ran Go because restoring the
  shared source after the Muon probe advanced main.go's timestamp.
  Keep that four-action result in `cmake.steps.header`. The table
  uses `clean-header` with no work immediately before and after the
  edit and restore. All 3,981 regular source files matched the archive
  after the probes. File additions and deletions remain untested.
- An unprivileged installer staged Muon in 19.91 ms. CMake copied
  the files but could not write install_manifest.txt in the root-owned
  build directory. Give that account write access only to the manifest
  and use a fresh DESTDIR. The corrected install passed in 22.35 ms.
  Both CMake stages had identical file contents.

| Installed file under /usr/local | Meson bytes | Muon bytes | CMake bytes |
| --- | ---: | ---: | ---: |
| bin/fvwm3 | 6106424 | 6094776 | 6178184 |
| libexec/fvwm3/1.1.6/FvwmButtons | 1896624 | 1894680 | 1899416 |
| bin/FvwmCommand | 4692048 | 4692160 | 4692160 |

All paths and modes matched the control. With the prototype tool
paths removed and the control library path retained, each program
matched its direct dependency set and resolved library hashes.
Neither stage contained an RPATH or RUNPATH. Core version output
matched. The two new Go binaries matched each other byte for byte
and both matched the control's Go module metadata. Each staged
client passed 27 checks. The native policy test ran from the build
directory. No installed desktop session or graphical behavior was
qualified.

## Cost and reproduction

Shared fixture inputs contain 213 native source paths in
[library](build-eval-182/library.txt), [core](build-eval-182/core.txt)
and [Buttons](build-eval-182/buttons.txt) lists plus 101 lines of
header template. The Muon description adds 81 lines and CMake 80.
These counts omit the rest of the production graph, option handling
and packaging. Do not extrapolate a full port from them.

Stage the seven distinct Ubuntu ARM64 and architecture-independent
packages separately using the control's pinned versions and hashes.
Verify all 13,383,352 compressed bytes before extraction. Use
`dpkg-deb -x` under a private tools directory, prepend its usr/bin
and usr/lib/aarch64-linux-gnu to the tool and library paths and
append `pkg-config --variable pc_path pkg-config` to PKG_CONFIG_PATH
with a colon separator. Neither build fetches packages.

| Tool | Executable bytes | Resolved files | Resolved bytes | First package license entry |
| --- | ---: | ---: | ---: | --- |
| muon-meson | 604000 | 44 | 59682144 | GPL-3.0 |
| cmake | 10489912 | 46 | 60368112 | BSD-3-clause |
| ctest | 11802184 | 47 | 60566824 | BSD-3-clause |

The loaded library totals include shared system files and the loader.
Do not sum the rows. The result records the copyright file hashes
and first license entries for all seven packages. These are inventory
observations only. Review individual component terms before adoption.

Use a fresh private working directory outside the checkout. Extract
PR452's **input** archive at `5627c153ac976252bc098a4b907a15030cc94cf3`
into `src`. Place only the six files from [build-eval-182](build-eval-182/)
beside `src`. Copy muon.build to meson.build there. Use the control's
offline environment and set the CFLAGS prefix map to the respective
absolute build directory. Run as the build directory owner with a
fresh writable stage for each tool.

```sh
export CFLAGS="-ffile-prefix-map=$PWD/muon-b=/build"
muon-meson setup -Dprefix=/usr/local -Dbuildtype=debugoptimized \
    -Dwrap_mode=nodownload muon-b
ninja -C muon-b -j2
ninja -C muon-b -j2
muon-meson -C muon-b test -R -j 1 -v
DESTDIR="$PWD/stage-muon-b" muon-meson -C muon-b install

export CFLAGS="-ffile-prefix-map=$PWD/cmake-b=/build"
cmake -S . -B cmake-b -G Ninja -DCMAKE_INSTALL_PREFIX=/usr/local \
    -DCMAKE_BUILD_TYPE=RelWithDebInfo
ninja -C cmake-b -j2
ninja -C cmake-b -j2
ctest --test-dir cmake-b --output-on-failure
DESTDIR="$PWD/stage-cmake-b" cmake --install cmake-b
```

For each backend start from a clean no-op. Apply the control's
comment edits individually, build and restore after each, and check
another no-op. Compare `readelf -dW`, resolved libraries, `fvwm3
--version` and `go version -m`. Run the archive's
`tests/test_command_client.py --command` with each staged client.

## Remaining decision

Keep #182 open. Compare FreeBSD and OpenBSD availability and bootstrap,
source distribution and packager workflows, then record a decision
with any migration or deferral work. AMD64 remains deferred to the
finishing window. Python is still used for tests and the production
wrapper, configuration and manuals. Perl and its metadata remain in
the production build. No #55 retirement or release qualification.
