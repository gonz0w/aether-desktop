# SVG rendering on Linux AMD64

December 27, 2026 · [#46](https://github.com/gonz0w/aether-desktop/issues/46)

**Keep librsvg/Cairo.** LunaSVG 3.5.0 used less CPU and memory on
the two timed examples. It also returned success with missing content.
This completes the comparison under the [current platform scope](../decisions/AETHER-DESKTOP-2026-12-18.md).
The [decision and conditions for reconsideration](../decisions/R1-SVG-RENDERER-2026-12-13.md)
stand. No production code, shipped dependency or #52 input changed.

## What rendered

All 180 invocations completed with stable outcomes. For each renderer,
every exit status, size and successful frame digest matched its own
[Linux ARM64 result](svg-eval-46/linux-arm64.json). The
[AMD64 record](svg-eval-46/linux-amd64.json) includes both sets of
program results on AMD64, plus 28 separate memory and directory checks.

| Input | Installed worker and isolated sample |
| --- | --- |
| Solid at 1×, 1.25× and 2× | Exact matches including transparency |
| Relative image | Exact in the asset directory. From another directory the worker drew 1,024 pixels and the sample drew zero, identical to its missing-image result. |
| Missing image | Both empty |
| Offset filter | 512 pixels differed. Sample returned the unshifted solid shape. |
| Square request | Worker preserved aspect with 1,024 visible pixels. Sample filled 2,048. |
| Half opacity | First alpha byte 128 versus 127. All 1,024 painted pixels differed. |
| Gradient and text | 1,024 and 229 pixels differed respectively. Both drew text. |
| SVGZ | Worker rendered. Sample exited 1. |
| Mirror and rotate | Worker rendered. Adapter exited 2 for unsupported FVWM options. |
| Malformed and oversize | Both refused with exit 1 and no frame |

## Time and memory

Emulated Ubuntu 24.04.5 AMD64 on an ARM Mac, two CPUs and 3 GiB RAM.
Each row shows medians of five fresh children after one initial run.
Elapsed time includes launch, stdio, decode, rendering and exit.
CPU sums child user and system time. The separate C launcher measures
peak RSS with wait4. Ignore the Python launcher's inherited RSS floor.
Emulation and uncontrolled caches limit comparisons to this run.

| Input | Program | Elapsed µs | CPU µs | Peak KiB |
| --- | --- | ---: | ---: | ---: |
| Solid | Worker | 70,308 | 69,925 | 26,072 |
| Solid | Sample | 14,305 | 14,017 | 7,156 |
| Text | Worker | 117,342 | 124,132 | 32,632 |
| Text | Sample | 17,752 | 17,497 | 8,348 |

## File costs and #226

Both executables carry debug information. The sample embeds LunaSVG
and PlutoVG statically and omits worker functions including effects
and backgrounds. It adds 5,841,800 executable bytes. There is no
qualified replacement or measured installed Aether saving.

| Program | Bytes | Direct dependencies | Resolved files | Resolved bytes |
| --- | ---: | ---: | ---: | ---: |
| Worker | 148,104 | 8 | 50 | 61,677,400 |
| Sample | 5,989,904 | 4 | 5 | 6,093,904 |

Reuse the [#182 standard install](VERIFICATION-2026-12-27-BUILD-AMD64.md).
Remove only the worker from its inventory for the calculation.
Resolve each remaining ELF NEEDED name and its ldd dependencies,
including the loader. Deduplicate by real path. The 110 remaining
files share 29 libraries. Add each renderer separately to that set.
The second row below models file costs only. No sample was installed.

| Profile | Stage bytes | Additional library bytes | All library files | Stage plus libraries |
| --- | ---: | ---: | ---: | ---: |
| Measured standard files | 92,732,823 | 54,432,640 | 59 | 155,213,047 |
| Modeled sample | 98,574,623 | 2,775,248 | 31 | 109,397,455 |

Counts exclude fonts outside the stage, later dynamic loads and
package overhead. Reuse [ARM64 profiles](VERIFICATION-2026-12-13-REDUCED-COSTS.md)
at their original scope. #226 retains installed Aether qualification.

## Toolchains and notices

The record maps each library to bytes, SHA-256 and package. For each
Ubuntu root set, use `apt-cache depends --recurse --installed --important`.
Sum dpkg Installed-Size once per listed installed package. These
overlapping sets include installed alternatives and dependencies
beyond the linked files. They describe the packages available in this lab.

| Ubuntu roots | Packages | KiB |
| --- | ---: | ---: |
| Worker library owners | 60 | 90,301 |
| Sample library owners | 4 | 16,853 |
| All library owners across both models | 70 | 91,584 |
| Common compiler, build and test tools | 79 | 254,374 |
| librsvg and Cairo development packages beyond common tools | 115 | 123,946 |
| G++ and CMake beyond common tools | 43 | 159,746 |

The 240 package rows give version, KiB and the SHA-256 of the
Ubuntu copyright file. License headings are indexed by notice digest
where present. Keep the complete notices for file-specific terms.
The initial inventory missed six library owners outside the renderers.
The final inventory includes all Desktop library owners. The private
PNG build uses the PNG Reference Library License v2. The separate
Meson wheel and Go toolchain follow #182. The inputs entry named
LICENSE is Go's license. Go is available during configuration.

- librsvg lists LGPL-2+ and bundled component notices. Cairo offers
  LGPL 2.1 or MPL 1.1. Keep the DejaVu font notice.
- LunaSVG and PlutoVG have MIT root notices. The embedded FreeType
  sources require the FreeType notice. Preserve all three stb
  headers with their license choices. The sample also loads GCC
  runtimes with the GCC Runtime Library Exception. Review these
  obligations before redistribution. No third-party binaries ship here.

## Reproduction and limits

Use the [AMD64 build inputs](R1-BUILD-AMD64-2026-12-27.json) and
the [ARM64 recipe](VERIFICATION-2026-12-13-SVG-COMPARISON.md#reproduction).
Build only bin/fvwm-image-svg-worker from the frozen Meson control.
Apply Meson's install RPATH removal to a copy. Its SHA-256 matches
the #182 installed worker. The 68 LunaSVG files matched the retained
Git tree. Use GCC/G++ 13.3, CMake 3.28.3, Ninja 1.11.1, librsvg 2.58.0,
Cairo 1.18.0 and the private libpng 1.6.59. Run the
[driver](svg-eval-46/compare.py) offline as nobody with 1 GiB address
space and five seconds per child. For the separate [RSS helper](svg-eval-46/rss.c),
keep the SVG and blue.png together and launch from a sibling directory.
Repeat solid and text five times each and relative, alpha, filter and
square once per program.

The image's shell entrypoint initially prevented setup. An explicit
sleep entrypoint fixed startup. After the corpus ran, the memory
driver could not read the private config.h copy. Granting read access
to that generated copy allowed the focused checks to proceed without
repeating the corpus. No native CPU, installed session or X test ran.
Reuse the [SVG-disabled result](VERIFICATION-2026-10-25-M4-SVG.md).
BSD AMD64 retired unmeasured. Earlier [BSD ARM64 limits](VERIFICATION-2026-12-13-SVG-BSD.md)
on FreeBSD RSS and OpenBSD CPU remain unresolved.
