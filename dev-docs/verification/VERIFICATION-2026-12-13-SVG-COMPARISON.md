# LunaSVG and the FVWM-X SVG worker on Linux ARM64

December 13, 2026 · [#46](https://github.com/gonz0w/fvwm-x/issues/46)

**Keep librsvg and Cairo in production.** The isolated LunaSVG sample
used less CPU and memory on two small inputs. It also returned success
with an unshifted shape where a filter should move it and an empty
image where a sibling PNG should appear. Changing the default would
risk losing visible content. Keep the platform comparison open.

The [measurement record](svg-eval-46/linux-arm64.json) contains the
source and binary hashes, arguments, frame digests, exit codes, timing
ranges, library files and separate memory controls. The
[fixture](svg-eval-46/compare.py) generates all inputs locally.

## Frame comparison

Each trial passed the same bytes on stdin and the same name, scale
in quarters and requested size. Check the private 16-byte FSVG header,
dimensions and complete native ARGB payload. Count a visible pixel
when its alpha is nonzero. All six invocations per input and program
produced stable results. An exact match applies to that fixture only.

| Input | Result |
| --- | --- |
| Red half rectangle, 64 × 32 | Exact at 1×, 1.25× and 2×, including transparent pixels. |
| Half opacity | All 1,024 red pixels differed by one alpha level. The first pixel was 0x80ff0000 in the reference and 0x7fff0000 in the sample. |
| Linear gradient | 1,024 of 2,048 pixels differed. No perceptual score assigned. |
| Horizontal offset filter | 512 pixels differed. The reference drew 768 visible pixels after clipping. The sample matched its unfiltered solid frame exactly with 1,024 visible pixels. |
| DejaVu Sans text | 229 pixels differed. The reference drew 375 visible pixels and the sample drew 389. |
| Sibling PNG | Both drew the same 1,024 visible pixels when started in the image directory. Both returned transparent frames for a missing PNG. See the directory control below. |
| SVGZ | The reference matched the uncompressed frame. The sample refused the gzip bytes. |
| 64 × 64 target | The reference preserved aspect ratio. The sample stretched the rectangle to fill the height. 1,024 pixels differed. |
| Mirror and 90° rotation | The reference rendered both. The adapter explicitly returned 2 for FVWM path options. This measures an adapter gap. |
| Incomplete input and width 32,769 | Both refused each request with exit 1 and empty stdout. |

For the directory control, keep sample.svg beside blue.png, change
the working directory to an empty sibling and pass the absolute
sample.svg path and the same bytes. The reference kept its blue
pixels. The candidate returned the missing-image hash and zero
visible pixels. The [existing renderer](../../libs/image_svg.c)
uses the source path as the base. The sample loads a byte buffer.
The [pinned image loader](https://github.com/sammycage/lunasvg/blob/83c58df8103dc7dca423dfd824992af94d49bed6/source/svgelement.cpp#L908-L911)
passes a file reference to PlutoVG. A replacement would need
explicit resource resolution consistent with the existing worker.

## Measured cost

One offline Ubuntu 24.04.5 ARM64 LinuxKit guest, kernel 6.12.76,
glibc 2.39, GCC/G++ 13.3.0 and GNU ld 2.42, two CPUs and 3 GiB.
Each program ran in a fresh process. Alternate the order by pair.
Keep the first invocation separate, then report the median of five.
Elapsed time includes launch, decode, rendering, file-backed stdio
and exit. CPU is child user plus system time. OS caches were
uncontrolled. The launcher bypasses the desktop, X server and
asynchronous client transport. No in-process reuse or idle service.

| Input | Program | Elapsed µs (min–max) | CPU µs | Peak RSS KiB |
| --- | --- | ---: | ---: | ---: |
| Solid | Installed worker | 3,725 (3,624–4,559) | 3,633 | 17,864 |
| Solid | LunaSVG sample | 796 (607–896) | 715 | 3,628 |
| Text | Installed worker | 7,925 (7,228–9,257) | 7,934 | 20,716 |
| Text | LunaSVG sample | 1,618 (1,331–2,043) | 1,533 | 4,496 |

Discard the first driver's RSS column for comparisons. Its child
peaks showed a 16,336 KiB floor across the candidate cases. Repeat
only solid and text five times with the small [C launcher](svg-eval-46/rss.c)
and use its child wait4 peaks above. Each output hash matched the
corresponding original. No allocation counts or general speedup claim.

| Linux ARM64 artifact | Executable bytes | Direct entries | Resolved files | Resolved bytes |
| --- | ---: | ---: | ---: | ---: |
| Installed worker | 177,536 | 9 | 50 | 62,529,736 |
| Static LunaSVG and PlutoVG in sample | 5,926,928 | 5 | 5 | 5,285,608 |

Count NEEDED entries with readelf. Deduplicate resolved ldd paths,
including the loader. Both executables carry debug information.
The installed worker also handles backgrounds and effects. The
sample links the two renderer archives statically and loads the C++
runtime. These file sums exclude fonts, later dynamic loads and
package overhead. Other processes may still need the libraries.
No desktop installation savings follow from this comparison.

The 116-line [C++17 adapter](svg-eval-46/probe.cpp) removes zero
production lines. It reuses the C size guard, scale conversion and
frame header. It adds C++ ownership, exception handling and pixel
conversion. A full port would also need gzip handling, transforms,
aspect and filter parity, font review and the current process, I/O
and teardown limits. Both upstream root licenses are MIT. The bundled
PlutoVG sources include FreeType code with FTL.TXT and stb headers
with separate notices. Record those in any redistribution review.
No external source or binary ships with this fixture.

## Reproduction

Use the [PR452 control](VERIFICATION-2026-12-13-BUILD-CONTROL.md)
at `5627c153ac976252bc098a4b907a15030cc94cf3`. Set `src` to its
absolute source root. Copy its generated config.h and the three
fixture sources into a private working directory. Use the installed
fvwm-image-svg-worker as `reference`. It matches the install receipt.
The build copy has a RUNPATH absent from the stage. Their build IDs
and .text dumps matched. Use librsvg 2.58.0, Cairo 1.18.0, the private
libpng 1.6.59 and the recorded DejaVu Sans file.

Stage [LunaSVG 3.5.0](https://github.com/sammycage/lunasvg/tree/83c58df8103dc7dca423dfd824992af94d49bed6)
in `luna` with bundled PlutoVG 1.3.1. All 68 source files matched
the pinned Git tree by path and blob ID. This verifies identity only.
Use CMake 3.28.3 and Ninja 1.11.1 from the existing lab.

```sh
cmake -S luna -B b -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_CXX_FLAGS_RELEASE="-O2 -g -DNDEBUG" \
    -DCMAKE_C_FLAGS_RELEASE="-O2 -g -DNDEBUG" \
    -DLUNASVG_BUILD_EXAMPLES=OFF -DUSE_SYSTEM_PLUTOVG=OFF \
    -DBUILD_SHARED_LIBS=OFF
ninja -C b -j2
for name in image_svg_protocol ImageSafety monitor_scale; do
    gcc -std=gnu11 -O2 -g -ffunction-sections -fdata-sections \
        -I. -I"$src" -c "$src/libs/$name.c"
done
g++ -std=c++17 -Wall -Wextra -O2 -g -I. -I"$src" -Iluna/include \
    probe.cpp *.o b/liblunasvg.a b/plutovg/libplutovg.a \
    -Wl,--gc-sections -o candidate
gcc -I"$src" -std=gnu11 -O2 -Wall -Wextra rss.c -o rss
```

Run `python3 -B ../compare.py` without privileges in a fresh
directory containing reference and candidate. Use an offline guest,
a writable private HOME, no host mounts, the private PNG loader path,
a 1 GiB address limit and five seconds per invocation. Only use the
generated inputs. The sample accepts at most 64 KiB and integral
intrinsic dimensions. For memory checks, feed the same bytes to
`../rss ./candidate --stdio "$path" 4 0 0` and the equivalent
reference command. Compare the frame payloads after the header.

The first C++ compile hit C macros in config.h. Undefine min, max
and abs locally before including C++ headers. The memory helper
needed the project include path. The focused Python driver could
not import the fixture through the private parent directory, so
both scripts ran together in the unprivileged run directory.
The loader check initially found system PNG under that account.
A readable private copy restored the pinned library before testing.

## Remaining targets

Reuse the [earlier SVG-off refusal](VERIFICATION-2026-10-25-M4-SVG.md)
at its original scope. Keep #46 open. Compare the same frozen inputs
on the BSD ARM64 targets where available. Keep AMD64 deferred.
An adoption decision still needs the full platform, toolchain,
package and license comparison. Preserve the existing worker.
