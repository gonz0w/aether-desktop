# PORT-01 native event and font libraries

For [#52](https://github.com/gonz0w/aether-desktop/issues/52), the
[offline overlay build](../../tools/maintenance/AETHER-PACKAGING.md#prepare-the-c-image-and-font-overlay)
with `--desktop-libs` used desktop base `12a3d9744952892f40f789c65df0171ebb6e1e98`
plus this change. It used the [same pinned SDK, LLVM tools, runtime and
first three providers](PORT-01-SYSROOT-2026-12-18.md) as #503. The three
additional source digests matched the corresponding Homebrew formulae.
The build ran the verified fontconfig generators with Python 3.14.7 and
Apple Command Line Tools GNU gperf 3.0.3 on macOS. Clang used Aether's
native x86_64 musl headers, including for the object table and the
upstream fontconfig architecture assertions.

| Input | Archive | Members | Archive SHA-256 |
| --- | --- | ---: | --- |
| libevent 2.1.13-stable | libevent.a | 21 | `2b712874c1392f3fc41aa6315baed356f711ac3f06b11d506e9f08179f2bb9e6` |
| Expat 2.11.0 | libexpat.a | 5 | `c31743527500c96dd047a5c53291a0a76dde8171ed411e5e9e2f84357b0ffcb9` |
| fontconfig 2.18.4 | libfontconfig.a | 30 | `17b60e4dbaa8a8bd278525358d4b40a3cfe4e111a51553960d3f67ea4a325011` |

The incremental build reused byte-checked #503 outputs. A clean build
from all six archives reproduced every library and all three probes
byte for byte. llvm-readelf identified all 128 members as x86-64.
All 126 output sizes and hashes matched the receipt. No output embedded
a local user or build directory. Receipt SHA-256 was
`8dc62013ee17c719ca35d488ed91d0669d29af3ed3b06eae72115b0dab1d8997`.
Isolated `pkg-config --static --cflags --libs libevent fontconfig`
resolved `-levent -lfontconfig -lfreetype -lpng16 -lz -lexpat`.
Both new consumers also compiled and linked using the individual
packages' flags from that overlay.

Initial compilation exposed a missing libevent Unix socket header
selection, a misplaced generated case table and a missing stddef include
in the font probe. All three were corrected. Two upstream warnings remain
in fcxml.c where fontconfig calls Expat's deprecated XML_GetCurrentLineNumber.

## Link and loader checks

The event probe links the event loop, buffers, listener and socket
bufferevent code used by FvwmMFL. The font probe links XML parsing,
FreeType, font discovery and matching. Both link the full UTC v3 runtime.
The static ELFs have one TLS segment each, no interpreter, dynamic
dependency or runtime relocation, and no unexpected imports.

The first font probe exceeded the application file limit at 1,696,328
bytes. Optimizing Expat and fontconfig for size with separate function
and data sections produced 1,607,912 bytes. Dropping local symbols at
the final font link brought it below the limit while preserving public
definitions. The helper now rejects oversized links. The unchanged
[Aether parser](https://github.com/gonz0w/Aether/blob/eafeabe2442e383edbbd99b1989e0d2c5dcbf0b2/kernel/native_elf.zig)
also rejected the original file. Each final image has four load segments.
Page counts include the parser's 16-page allowance.

| File | Bytes | Pages | Ordinary | Application trial |
| --- | ---: | ---: | --- | --- |
| event.elf | 252,184 | 71 | accepted | accepted |
| font.elf | 1,523,120 | 370 | rejected | accepted |
| probe.elf | 1,057,584 | 251 | rejected | accepted |

Repeat the structural checks in a fresh private directory with Zig
0.16.0, the absolute output path in `out` and an Aether checkout
containing the public revision in `AETHER`. Only the host checker runs.

```sh
set -eu
git -C "$AETHER" show eafeabe2442e383edbbd99b1989e0d2c5dcbf0b2:kernel/native_elf.zig >native_elf.zig
cp "$out/event.elf" "$out/font.elf" "$out/probe.elf" .
cat >check.zig <<'ZIG'
const loader = @import("native_elf.zig");
pub fn main() !void {
    inline for (.{ "event.elf", "font.elf", "probe.elf" }, 0..) |name, index| {
        const bytes = @embedFile(name);
        _ = try loader.parseApplication(bytes);
        if (loader.parse(bytes)) |_| {
            if (index != 0) return error.UnexpectedAdmission;
        } else |err| {
            if (index == 0) return err;
        }
    }
}
ZIG
zig run -O ReleaseSmall --cache-dir zig-local --global-cache-dir zig-global check.zig
```

The font probe has only 14 pages left in the application profile.
Measure the actual linked desktop programs independently. No guest
program ran. Socket handling, entropy, font files, cache writes, rendering,
installation, license closure and session behavior remain open.
