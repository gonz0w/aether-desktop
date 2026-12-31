# Static library dependencies in the personal Slate SDK

For #11 and #13, the [host check](slate-684/static_closure.py) queried
all 22 packages in the [pinned client SDK](SLATE-STATIC-2026-12-31.md).
Each static link line contained the expected libraries in dependency
order. The header-only xtrans package returned no flags.

For each of the 21 archives, LLD included every member of that archive
and selected members of its dependencies normally. This exercises
members unused by the [two Slate programs](SLATE-MAPS-2026-12-31.md).
All 21 relocatable links passed without backward reference warnings.
No unresolved name matched a definition in any of the 21 archives.
The [results](slate-684/static-closure.json) record package order and
the number of distinct undefined names outside that set for each link.
These references still need providers at final link. This check does
not establish system library coverage or installed behavior.

An independent scan with LLVM readelf 21.1.8 used global and weak
symbol table entries from each archive. For each consumer, subtract
its own defined names from its undefined names, then intersect the
remainder with each other archive's definitions. All 27 consumer and
provider pairs appeared in the reported dependency lists. The sum
of the per-pair name counts was 498. A name can occur in several pairs.

As a control, linking every member of libpng16.a without zlib left
ten zlib names unresolved, including crc32, deflate and inflate.
The normal libpng check resolved all ten. The [host tests](slate-684/test_static_closure.py)
also reject missing, extra, repeated and misplaced libraries, a host
library path and an unexpected library for a header-only package.

## Reproduction

From the repository root, use the retained Aether SDK and client overlay.
The SDK checks its tool hashes before linking. The host used pkg-config
3.0.7 and LLVM 21.1.8. A different pkg-config version may order independent
providers differently. Compare the version and dependency lists first.

```sh
d=dev-docs/verification/slate-684
python3 -B -m unittest discover -s "$d" -p 'test_static*.py'
python3 -B "$d/static_closure.py" \
    --sdk ../Aether/.deps/native-current/sdk \
    --clients builddir/port52-module/native \
    --pkg-config "$(command -v pkg-config)" | cmp - "$d/static-closure.json"
```

All ten host tests passed and repeating the check reproduced the JSON
byte for byte. Temporary objects were removed on exit. No target binary
ran and no package, SDK pin or build flag changed.
