# BSD ARM64 comparison of the SVG worker and LunaSVG

December 13, 2026 · [#46](https://github.com/gonz0w/fvwm-x/issues/46)

**Keep the existing worker.** On FreeBSD and OpenBSD the LunaSVG
sample returned success with no visible text or, in the directory
control, no visible PNG. Both guests reproduced the Linux offset
filter and aspect ratio differences. The smaller library set and
shorter launch times do not outweigh missing content.

The [BSD record](svg-eval-46/bsd-arm64.json) binds the source, cases,
guest exports, binaries, configuration, tools, loaded files, results
and both failed attempts. Reuse the [Linux ARM64 comparison](VERIFICATION-2026-12-13-SVG-COMPARISON.md)
and its [input generator](svg-eval-46/compare.py). Both ARM64 guests
used QEMU with HVF. These are development measurements.

## Results

Each guest ran each program six times on 15 inputs plus the
separate-directory control, for 384 fresh child processes in total.
The input hashes, sibling PNG, options, scales and requested sizes
match the Linux cases. Both BSDs produced the following results.

| Case | Reference worker | LunaSVG sample |
| --- | --- | --- |
| DejaVu Sans text | 375 visible pixels | Zero visible pixels with exit 0 |
| Sibling PNG from the source directory | 1,024 visible pixels | Exact match |
| Same PNG from another directory | Same 1,024 visible pixels | Zero visible pixels with exit 0 |
| Offset filter | 768 visible pixels | Same frame as the unfiltered shape |
| Square target | 1,024 visible pixels | 2,048 visible pixels |
| Solid at 1×, 1.25× and 2×, missing PNG | Expected shape or transparent frame | Exact matches |
| Alpha and gradient | Reference ARGB frames | 1,024 differing pixels in each case |
| SVGZ | Rendered | Refused compressed bytes |
| Mirror and rotation | Rendered | Adapter declined the path options |
| Incomplete input and oversized target | Refused | Refused |

The [pinned font cache](https://github.com/sammycage/lunasvg/blob/83c58df8103dc7dca423dfd824992af94d49bed6/plutovg/source/plutovg-font.c#L1027-L1041)
scans Windows, Apple and Linux system directories. Neither BSD
has a branch there. This sample relies on automatic discovery.
An explicit font registration experiment would need its own fallback
and resource policy. These results apply only to the tested adapter.

## Process and file costs

Report medians after the first invocation. A C parent measured
monotonic time across fork, exec, rendering and wait4. Both
programs received stdin and returned frames through pipes. Alternate
launch order in each pair. The [Linux run](VERIFICATION-2026-12-13-SVG-COMPARISON.md)
used a different launcher and file-backed stdio. Compare within a
guest. No core dispatch or installed X session ran.

| Guest and input | Program | Elapsed µs | CPU µs | Peak RSS KiB |
| --- | --- | ---: | ---: | ---: |
| FreeBSD solid | Reference | 3,484 | 3,385 | Unavailable |
| FreeBSD solid | Sample | 839 | 786 | Unavailable |
| FreeBSD text | Reference | 6,628 | 6,550 | Unavailable |
| FreeBSD text | Sample | 859 | 809 | Unavailable |
| OpenBSD solid | Reference | 14,740 | 10,000 | 8,800 |
| OpenBSD solid | Sample | 3,781 | Unresolved | 2,204 |
| OpenBSD text | Reference | 29,522 | 30,000 | 13,864 |
| OpenBSD text | Sample | 3,402 | Unresolved | 2,244 |

FreeBSD returned intermittent or continuous zero peaks. Keep the
raw readings and exclude them from memory conclusions. OpenBSD
sample CPU readings for these inputs fell at 0 or 10,000 µs with a
zero median. Treat the cost as unresolved. A blank text frame cannot
establish a rendering speedup.

| Guest and program | Binary bytes | Direct entries | Resolved files | Resolved bytes |
| --- | ---: | ---: | ---: | ---: |
| FreeBSD reference | 147,048 | 9 | 46 | 24,398,216 |
| FreeBSD sample | 4,519,688 | 7 | 8 | 3,728,544 |
| OpenBSD reference | 132,984 | 8 | 41 | 49,338,600 |
| OpenBSD sample | 4,055,208 | 5 | 6 | 15,890,808 |

Count ELF NEEDED entries. Sum file sizes once per resolved ldd
path, excluding the main executable. OpenBSD listed its loader.
FreeBSD did not. The reference includes background and effect code.
The sample embeds LunaSVG and PlutoVG. OpenBSD resolved private
libpng16 and a separate system libpng in the reference process.
No package or system-wide savings are claimed.

## Build and controls

Use the [filtered archive and Meson options](VERIFICATION-2026-12-13-BUILD-BSD.md)
with the [previous guest dependencies](VERIFICATION-2026-12-13-BSD-PACKAGE-CHECKS.md).
Build only `ninja -C b -j2 bin/fvwm-image-svg-worker`. Use that
build-tree program as reference. The earlier full staging and
[SVG-disabled checks](VERIFICATION-2026-10-25-M4-SVG.md) retain their
original scope.

| Guest | Compiler | Meson and Ninja | PNG, librsvg and Cairo |
| --- | --- | --- | --- |
| FreeBSD 15.1-RELEASE-p4 | Clang 19.1.7 | 1.10.2 and 1.13.2 | 1.6.59, 2.62.3 and 1.18.2 |
| OpenBSD 8.0 GENERIC.MP #1 | Clang 22.1.6 | 1.12.1 and 1.11.1 | 1.6.59, 2.63.2 and 1.18.6 |

Use the same [probe](svg-eval-46/probe.cpp) and LunaSVG 3.5.0 source
with bundled PlutoVG 1.3.1. Compile 11 PlutoVG C sources and ten
LunaSVG C++ sources directly with the system compilers. Use GNU C11,
C++17, `-O2 -g -DNDEBUG -fvisibility=hidden -pthread` and upstream
static build defines. Define HAVE_THREADS_H when the header exists.
Link the three project helper objects as in the Linux recipe, adding
the system X include directories, pthreads, libm and, on FreeBSD,
libstdthreads. No candidate installation.

Run the frozen cases as an unprivileged account. Use the same
absolute source path for the working-directory control. Limit each
child to a five-second alarm and the driver and children to 1 GiB of address
space on FreeBSD or data on OpenBSD. Validate the frame header,
length and pixels, and keep exit status distinct from visual output.

The first FreeBSD direct link missed four mutex symbols. Adding
`-lstdthreads` as provided for by the bundled build fixed the link.
The first OpenBSD launch omitted `--png-bootstrap` and stopped before
compilation. The corrected launch passed the pinned PNG archive to
the unchanged guest script. All four guests exited cleanly. Both
FreeBSD overlays left the recorded backing chain unchanged.

## Handoff

Defer this candidate. Keep #46 open for the maintainer decision and
remaining costs. The AMD64 comparison stays deferred. Retain the
existing SVG, SVGZ and disabled profiles. No production code, build
options or runtime dependencies changed.
