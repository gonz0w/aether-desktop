# Personal Slate executable layout and build reuse

This record supports [#226](https://github.com/gonz0w/aether-desktop/issues/226)
and [#52](https://github.com/gonz0w/aether-desktop/issues/52). It uses the
private ordinary cross-build from the [archive comparison](SLATE-MAPS-2026-12-31.md)
and the six pinned programs from the [visible linkage check](SLATE-LINKAGE-2026-12-31.md).
The [layout receipt](slate-684/visible-layout.json) records source and
package pins, program hashes and observations.

Four Ninja invocations checked both build targets. The first and last found
no work. Touching `fvwm/add_window.c` in the private source copy rebuilt its
object and the manager. Touching `modules/FvwmMFL/request.c` rebuilt its
object and FvwmMFL. Both program hashes matched the #684 pair after each
invocation. The compiler reported precedence warnings from the SDK header.
No target program ran.

The table counts bytes in each file-backed `PT_LOAD` range by its flags.
Outside-load bytes are file bytes outside those ranges. Zero fill is the
separate sum of each load segment's memory size less its file size.

| Program | File | Executable | Read-only | Writable | Outside load | Zero fill |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Xvfb | 1,361,552 | 1,199,907 | 124,380 | 36,196 | 1,069 | 129,800 |
| fvwm3 | 3,771,816 | 2,190,716 | 1,229,772 | 110,955 | 240,373 | 493,081 |
| FvwmMFL | 328,656 | 251,420 | 34,316 | 1,968 | 40,952 | 20,932 |
| FvwmCommand | 45,555 | 18,801 | 12,368 | 1,280 | 13,106 | 132,448 |
| aether-display | 6,544 | 2,095 | 377 | 0 | 4,072 | 0 |
| aether-terminal | 156,176 | 121,018 | 33,596 | 492 | 1,070 | 27,936 |
| Total | 5,670,299 | 3,783,957 | 1,434,809 | 150,891 | 300,642 | 804,197 |

The layout check compared the program headers with LLVM 21.1.8
`llvm-readelf`, verified hashes and bounds, and rejected overlapping load
ranges. Bytes outside `PT_LOAD` do not establish removable bytes or savings.
These measurements do not establish runtime cost, resident memory, installed
behavior or release qualification.

## Repeat the host checks

Start with the [private build](SLATE-MAPS-2026-12-31.md#repeat-the-comparison).
Run the following in its working directory. Change timestamps only
in that private archive copy. Keep the pinned build tools on PATH.

```sh
set -eu
for change in none fvwm/add_window.c modules/FvwmMFL/request.c none
do
    if [ "$change" != none ]; then
        touch -c "src/$change"
    fi
    ninja -C work -j2 fvwm3 modules/FvwmMFL/FvwmMFL
    shasum -a 256 work/fvwm3 work/modules/FvwmMFL/FvwmMFL
done
```

Compare the fourth tab-separated field of new `work/.ninja_log`
entries with `ninja_steps` in the receipt after each invocation.
Check both hashes against the [pair](slate-684/pair.json) each time.

For each entry in the [visible program list](slate-684/visible-linkage.json),
read the file at `stage_root/stage/<package><path>`. Verify its length and
SHA-256. Run `llvm-readelf -W -l "$file"` and compare the LOAD rows
with the ELF64 headers read directly at `e_phoff` using `e_phnum`
entries of 56 bytes each. Check offsets, addresses, file sizes,
memory sizes and flags. Require disjoint file and virtual ranges,
file ranges within the file and memory sizes at least as large as
the file sizes. Sum FileSiz for each of R E, R and RW separately.
Subtract these three sums from the file length for the outside
column. Add MemSiz minus FileSiz across the rows for zero fill.
The table counts each staged program once, regardless of launch count.
