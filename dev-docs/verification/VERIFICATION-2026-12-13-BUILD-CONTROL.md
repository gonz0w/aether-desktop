# R1 build compatibility manifest and Meson control

December 13, 2026 · [#182](https://github.com/gonz0w/fvwm-x/issues/182) · Linux ARM64

The offline archive built and staged all 111 desktop files. The
representative targets passed both tests and rebuilt selectively.
Keep Meson authoritative while the Muon and CMake comparisons run.

The [machine-readable manifest](R1-BUILD-COMPATIBILITY-2026-12-13.json)
pins [PR451](https://github.com/gonz0w/fvwm-x/pull/451) at
`5627c153ac976252bc098a4b907a15030cc94cf3`. It covers 26 Meson files
plus the option file, 8,024 lines including tests and comments, 34
project options with defaults and ranges, probes, generated defines,
manuals and catalogs. The control records actual settings, dependency
versions, source counts, installed paths and modes, ELF dependencies
for the sample, test inventory and measurements. The option defaults
and control settings are separate.

## Compatibility requirements

Use these rows and the manifest together. Check the representative
subset first. An adoption must cover every row, including profiles
absent from the control. Reuse the [six profile comparison](VERIFICATION-2026-12-13-REDUCED-COSTS.md)
for its own artifacts. Keep the [package requirements](../../INSTALL.md)
and [platform gates](../SUPPORT.md) in force.

| Area | What a replacement must preserve |
| --- | --- |
| [Entry points](../../meson.build) | Direct Meson ≥1.5.1 and Ninja are the reference. Map the supported `./build` options, prefix and directory overrides, distributor flags, C11, PIE, optimization, debug, sanitizer, LTO and PGO choices. Preserve disabled, auto and required feature behavior and reject missing required capabilities. |
| Compiler | Test warning and hardening flags, existing fortify level before probing 3 then 2, Linux stack clash, RELRO, immediate binding and non-executable stack. Check libm, byte order, 18 headers, 20 function-loop entries, closefrom, POSIX signals and XKB key translation. Preserve platform macros and the six fixed definitions. |
| Native libraries | Require the nine listed dependencies including libevent ≥2.0 and XRandR ≥1.5. Keep header discovery separate from target linkage. Preserve SM/ICE, Xcursor, Xfixes, Xpm, Render, FreeType and FriBidi ≥0.19.2 choices. Keep the private module accessibility archive and optional D-Bus ≥1.14 and threads out of core dependencies. |
| Locale and input | Check matched iconv and gettext headers and libraries including BSD ports, libcharset and locale queries. Form graphemes need libgrapheme 3.0.0 and CODESET. NLS needs intl and msgfmt. Compile the 11 [LINGUAS](../../po/LINGUAS) catalogs from PO without fuzzy translations, skip when disabled. |
| Images and evaluation | Keep the libpng 1.6.59 or verified backport gate, librsvg ≥2.52 with Cairo API link check, optional system or explicitly selected gzip, worker paths, resource units and worker-specific sanitizer exception. Preserve optional graphics and layout evaluation targets outside installed production. |
| Generation | Read `.current-version` and VCS or archive version. Combine generated configtemp.h and [config_defines.h](../../config_defines.h) through [conf-cmd.sh](../../meson-scripts/conf-cmd.sh) without rewriting unchanged bytes. Keep path substitution, executable modes, Python selection, Perl shebangs and metadata, sed, module configuration and X session entry. |
| [Go](../../bin/FvwmPrompt/meson.build) | Enforce the [SDK policy](../../tools/maintenance/go_version.py) with local toolchain selection. Preserve sorted Go inputs, module files, vendored sources, command metadata, per-build cache, version injection where used and offline builds. Keep all twelve installed Go programs and private test binaries distinct. |
| [Manuals](../../doc/meson.build) | With either documentation option, require Asciidoctor and the Python renderer. Track [manuals.json](../../tools/maintenance/manuals.json), Prompt pages, shared section extraction, split sources and include dependencies. Preserve independent man and HTML outputs and destinations. Both options were off here. |
| Packaging | Preserve DESTDIR separate from prefix, versioned libexec modules, bin, data, locales, session files, tags, optional Lucide assets, notifications and portal metadata. Inspect installed RPATH and RUNPATH for build paths and verify loader resolution on each OS. Exercise the [distribution filter](https://github.com/gonz0w/aether-desktop/blob/c6d55c1f62e31dd854d9b4bff3dcf398e2068bc3/meson-scripts/dist-tarball.sh) separately from Git archives. |
| [Tests](../../tests/meson.build) | Keep native assertions, Python drivers, Go tests, readelf or llvm-readelf where required, worker environment, serialization and timeouts. Preserve conditional live-X, optional service and evaluation suites, Xvfb and relevant Xorg or Xenocara checks. A registered test is not a pass. |

## Measured control

One LinuxKit ARM64 guest with two CPUs and 3 GiB, network disabled
and no host mounts. The build used GCC 13.3, Go 1.27.2, Meson 1.7 and
Ninja 1.11.1. Use a fresh `git archive --format=tar.gz` of the pinned
commit, extract under `src` without Git metadata, select PR444's
desktop library paths and set `CFLAGS=-ffile-prefix-map=$PWD/b=/build`.
Use local Go, proxy and checksum database off, `GOMAXPROCS=2` and
`GOFLAGS=-p=2`. Run the manifest's setup and sample commands in order.
A fresh build directory and local Go cache define cold here. The OS
page cache was uncontrolled. Values are single wall-clock samples in
milliseconds, including process launch.

| Operation | Ninja actions | ms |
| --- | ---: | ---: |
| Configure, no downloads | — | 2400.61 |
| fvwm3, FvwmButtons, FvwmCommand and test-graphics-eval-policy | 222 | 17660.83 |
| Repeat those four | 0 | 20.32 |
| Meson test with no rebuild, command-client and graphics-eval-policy | — | 5322.05 |
| Complete the default build with two jobs | 720 | 29434.17 |
| Repeat the default build | 0 | 19.18 |
| Meson install with no rebuild into a fresh stage | — | 181.55 |
| Change Buttons packet header, build four targets | 3 | 490.49 |
| Change command-client Go source, build four targets | 1 | 173.03 |
| Final repeat after both restores | 0 | 20.92 |

Append a comment to `modules/FvwmButtons/buttons_packet.h` and then,
separately, `bin/FvwmPrompt/cmd/fvwmcommand/main.go`. Restore and rebuild
between probes. Only buttons_packet.c, FvwmButtons.c and their link
ran for the header. Only FvwmCommand ran for Go within the four selected
targets. Other Go targets share inputs. This does not test full-graph
Go invalidation. All 3,981 regular source files matched the archive
after restoration. Reconfiguring preserved the config.h hash and
timestamp and left the four targets clean. For each sample input
digest, concatenate sorted relative input paths as SHA-256 hex,
two spaces, path and LF, retaining duplicates, then hash the result.

Meson reported 251 targets and 221 registered tests. Both selected
tests passed. The compiler emitted warnings, including existing
fallthroughs in FvwmButtons. No warning cleanup or full test run here.
The staged prefix contained 90,560,468 bytes. None of 36 ELF files
carried RPATH or RUNPATH. Runtime testing with system-only libraries
remains separate. The generated header and 99 installed files matched
PR444 byte for byte. All 12 Go outputs differ, totaling 168 fewer
bytes. Their `go version -m` output matched after removing the binary
path. Each contained its own absolute source root. Do not infer
reproducibility or savings from this path-dependent comparison.

## Alternative tools and remaining work

Neither alternative executable was present. The retained Ubuntu
24.04 ARM64 package index gave these incremental estimates with
`apt-get -s --no-install-recommends install` for each tool separately.
The manifest pins the candidates from that index. They overlap on
libarchive. No package was fetched or installed.

| Candidate | Additional packages including tool | Download bytes | Installed KiB |
| --- | ---: | ---: | ---: |
| muon-meson 0.2.0-1build3 | 2 | 623502 | 1524 |
| cmake 3.28.3-1build7 | 6 | 13137684 | 45159 |

Next, explicitly stage verified tools outside the project build.
Try Muon on the same definitions and a separate CMake/Ninja subset
on the same sources. Record unsupported probes and setup failures.
Compare cold and incremental work, tests, install, bootstrap, offline
distribution, packaging, license and maintenance cost on Linux and
both BSDs. Defer AMD64 to finishing checks. Keep #182 open for that
evidence and an adopt, defer or reject decision. The Python wrapper,
configuration and test helpers, documentation tooling and Perl
requirements remain. No #55 retirement, production switch or release
qualification follows from this control.
