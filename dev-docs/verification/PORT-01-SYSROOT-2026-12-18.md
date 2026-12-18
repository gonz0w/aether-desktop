# PORT-01 native image and font libraries

For [#52](https://github.com/gonz0w/aether-desktop/issues/52), the
[offline build](../../tools/maintenance/AETHER-PACKAGING.md#prepare-the-c-image-and-font-overlay)
produced these static libraries for x86_64 Aether. The desktop source was
`d69703ce3feb1c04c911191d7ce0e404649732c9` plus this change. All 72
archive members reported x86-64. The three archives matched byte for byte
on a second clean build.

| Input | Output | Members | SHA-256 of archive |
| --- | --- | ---: | --- |
| zlib 1.3.2 | libz.a | 15 | `b916cac3018ad70868c9fc551fa32a590a52d931ea2eb6b3bf9dcf2c9f42e1f9` |
| libpng 1.6.59 | libpng16.a | 15 | `1f8ebd41f34ee02ad2e1acc0c3a18afb863b1e97e307f4be2316a5dba039d20b` |
| FreeType 2.14.3 | libfreetype.a | 42 | `e636427b4394414bd9a5e43862d3d3621acc8ff8ee7600bade3a5a2f232daa93` |

## Build inputs and checks

The Aether [SDK and runtime pins](https://github.com/gonz0w/Aether/blob/eafeabe2442e383edbbd99b1989e0d2c5dcbf0b2/scripts/home_runtime.py#L19-L23)
selected the native musl 1.2.6 SDK and UTC v3 service runtime. The helper
verified all 231 stage files, the tool lock, Clang, llvm-ar, ld.lld,
llvm-readelf, llvm-nm and the runtime archive. These local LLVM 21.1.8
executables run on macOS. The compiler uses Aether's Linux-musl target
spelling, explicit SDK headers and no default includes. The link uses
the SDK startup objects and libc with the runtime archive in
[Aether's link order](https://github.com/gonz0w/Aether/blob/eafeabe2442e383edbbd99b1989e0d2c5dcbf0b2/scripts/service_runtime_smoke.py#L1821-L1824).

The primary zlib URL returned 404. The upstream archive matched
[Aether's package pin](https://github.com/gonz0w/Aether/blob/eafeabe2442e383edbbd99b1989e0d2c5dcbf0b2/pkg-mgr/recipes/zlib/source.kv).
The cached libpng release matched the desktop source pin. FreeType from
Savannah matched the installed Homebrew 2.14.3 formula's source digest.
The helper never runs upstream configure scripts or target programs.

The output contains 75 overlay files plus a link probe. All 76 byte
counts and hashes matched the receipt. No output embedded a local user
directory. Receipt SHA-256 was
`aabc2591635aba1d07c6bf7934a9583ec277025cdc391601897b1783f84967b0`.
Isolated pkg-config reported 26.6.20, 1.6.59 and 1.3.2 for freetype2,
libpng and zlib. Static flags used only overlay directories and
`-lfreetype -lpng16 -lz`. Reusing an existing output failed. Passing
libz in place of the runtime failed without publishing an output.

## Native image check

The probe links the real desktop PNG decoder and size checks, FreeType
initialization, libpng, zlib, sigaction and sigemptyset. The first static
link succeeded but Aether rejected the image because it lacked PT_TLS.
The probe now checks an initialized C11 thread-local value like
[Aether's native consumers](https://github.com/gonz0w/Aether/blob/eafeabe2442e383edbbd99b1989e0d2c5dcbf0b2/user/native-command/program.c).
The corrected relink and clean build both produced SHA-256
`7c1730c3b404f513af2c336131f0fab1fa68ad088c9223c9c29a589d34639b2f`.
There was no interpreter, dynamic dependency or runtime relocation.
The only undefined name was the local hidden `_DYNAMIC` startup marker.

Zig 0.16.0 on the host applied the unchanged
[Aether ELF parser](https://github.com/gonz0w/Aether/blob/eafeabe2442e383edbbd99b1989e0d2c5dcbf0b2/kernel/native_elf.zig).
The application trial profile accepted 1,057,584 bytes, four load
segments, entry `0x224b40` and 251 pages including the parser's 16-page
allowance. The ordinary profile rejected the same file. It exceeds both
the 1 MiB file limit and 128-page budget. The trial allows 1.5 MiB and
384 pages. No OS limits changed.

To repeat that structural check in a fresh private directory, set
`AETHER` to a checkout containing the public commit and `out` to the
absolute build output. Only the host checker runs.

```sh
set -eu
git -C "$AETHER" show eafeabe2442e383edbbd99b1989e0d2c5dcbf0b2:kernel/native_elf.zig >native_elf.zig
cp "$out/probe.elf" probe.elf
cat >check.zig <<'ZIG'
const loader = @import("native_elf.zig");
pub fn main() !void {
    const bytes = @embedFile("probe.elf");
    _ = try loader.parseApplication(bytes);
    if (loader.parse(bytes)) |_| return error.UnexpectedOrdinaryAdmission else |_| {}
}
ZIG
zig run -O ReleaseSmall --cache-dir zig-local --global-cache-dir zig-global check.zig
```

This is a link and file-format result. Guest execution, service startup,
signal behavior, image and font operations, license closure and installation
remain open. The dependency overlay still needs libevent, fontconfig and
its providers, and Cam's X.Org client stack for the desktop build.
