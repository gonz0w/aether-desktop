# Linux AMD64 build comparison

December 27, 2026 · [#182](https://github.com/gonz0w/aether-desktop/issues/182)

Keep Meson and Ninja. Muon 0.2.0 exited 1 on the original project,
rejecting 18 options starting with mandoc. Both isolated descriptions
built the four requested targets. They cover three installed programs
out of 111 files and freeze feature choices. Neither replaces the
[production probes and packaging rules](VERIFICATION-2026-12-13-BUILD-CONTROL.md).

## Repeating the comparison

Use the [measurements](R1-BUILD-AMD64-2026-12-27.json) for the exact
source, image, archives, package versions, options and file hashes.
The [ARM64 samples](VERIFICATION-2026-12-13-BUILD-PROTOTYPES.md)
use the same source and six [fixture files](build-eval-182/).
This run used emulated AMD64 on an ARM Mac, Ubuntu 24.04, two CPUs,
3 GiB RAM and 5 GiB temporary storage. Meson was 1.9.1 here and
1.7.0 on ARM64. GCC 13.3, Ninja 1.11.1 and Go 1.27.2 were common.

1. Prepare packages separately. Disable networking for the build.
   Use the private Meson wheel and Linux Go archive, local toolchain,
   GOPROXY=off, GOMAXPROCS=2 and separate empty Go caches. Build
   libpng 1.6.59 locally. Prepend its pkg-config and loader paths
   throughout. Library resolution applies to this environment.
2. Extract the retained Git archive of `5627c153` into a private
   `src` per build. Check the 3,981 original file hashes. Map each
   absolute build directory to `/build` with -ffile-prefix-map.
   Use prefix /usr/local. Pass the recorded options and nodownload
   wrap mode to the original Muon probe and Meson control.
3. Place the fixtures beside each prototype's src, copying muon.build
   to meson.build. Configure Muon debugoptimized with wraps offline
   and CMake 3.28.3 RelWithDebInfo with Ninja. Run Ninja -j2 for
   fvwm3, FvwmButtons, FvwmCommand and test-graphics-eval-policy.
   Repeat unchanged. Run command-client and graphics-eval-policy
   with Meson test, Muon test or CTest.
4. Append a C comment to modules/FvwmButtons/buttons_packet.h,
   rebuild and restore. Repeat for bin/FvwmPrompt/cmd/fvwmcommand/main.go.
   Rebuild each restoration, repeat unchanged and verify source hashes.
   Finish the default Meson build separately. Install each build as
   nobody under a separate DESTDIR with writable install logs.

## Observations

| Build | Setup | Cold | No-op | Header | Go |
| --- | ---: | ---: | ---: | ---: | ---: |
| Meson | 14,588 | 86,945 | 39 | 1,129 | 790 |
| Muon sample | 430 | 89,461 | 24 | 1,128 | 840 |
| CMake sample | 2,897 | 85,972 | 146 | 1,088 | 858 |

One wall-clock sample per step in milliseconds. The cold column
excludes setup. CMake checked globs even on idle runs. Compiler
warnings included existing unused parameters and extra semicolons.
These timings cannot rank native performance or estimate a full
migration.

All three performed 222 initial actions and passed both tests.
Every header edit and restoration compiled two Buttons objects
and relinked that module. Go changes regenerated only FvwmCommand.
Both unchanged checks did no target work. The samples matched the
control's 751 Go inputs and 96 configuration preamble definitions.

Meson finished 720 more actions in 172.47 s and repeated idle.
Its 111 installed paths and modes matched the ARM64 inventory.
The AMD64 stage totalled 92,732,823 bytes. Muon staged 12,761,163
bytes and CMake 12,765,283. Each installed client passed 27 cases
and each build-tree policy executable passed again. The three
shared programs matched by mode, direct library names and resolved
library hashes across builds. WM version output and Go build metadata
matched. No staged ELF contained RPATH or RUNPATH.

Each stage survived a gzip tar round trip by regular-file hash and
mode. Separately, the original distribution filter left 2,742
unchanged files in a fresh extraction. It reported an absent .git
directory as expected for a Git archive. The builds used the original
archive. No filtered rebuild or package publication was attempted.

## Tool costs and release scope

On this prepared image the Muon package added 600 KiB of declared
installed size. CMake and cmake-data totalled 47,477 KiB plus
731 KiB for jsoncpp, rhash and libuv. Count libarchive once across
the combined download (905 KiB). The Ubuntu copyright files list
GPL-3.0 for Muon and BSD-3-clause for CMake's main sources.
The measurements separate compressed package bytes from installed
sizes and resolved library bytes per executable. Shared libraries
overlap. The [maintenance and licensing decision](../decisions/R1-BUILD-BACKEND-2026-12-13.md)
stands. Interpreter retirement belongs to #55.

For #226, reuse the [six ARM64 profiles](VERIFICATION-2026-12-13-REDUCED-COSTS.md).
Only the standard Desktop inventory is compared here. Keep installed
Aether profile sizes, memory and release qualification separate.
BSD targets retired under the [platform decision](../decisions/AETHER-DESKTOP-2026-12-18.md).

## Aether handoff

On Desktop `85dd0ee4`, the package plan listed 134 paths and all
58 package, argv and stage unit checks passed on the host. The
visible argv file matched `2e33218b`. verify-visible-argv reproduced
the retained seven-argument receipt for manager.bin byte for byte.
The retained manager, FvwmMFL and both notices matched the prior
[129-file selection](PORT-01-SERIAL-HANDOFF-2026-12-24.md) by hash
and size. The first manual check looked for notices inside the
stage and then assumed installed permissions. Candidate notices
live alongside the binaries' stage and use private mode 0600.
The package installs them as 0644. Both binaries use 0755.

The plan and installed selection describe different inventories.
No package was rebuilt or reselected. The record still says
`qualified: false`. #52 retains the installed session checks.
