# System providers for the personal Slate client SDK

For #11 and #13, all 21 client libraries linked separately with the
[#684 system inputs](slate-684/pair.json). This follows the
[private dependency checks](STATIC-CLOSURE-2026-12-31.md). The
[results](slate-684/system-links.json) record the 21 probe sizes,
hashes and primary archive member counts. No probe ran.

The [host checker](slate-684/system_links.py) supplies an empty main,
the Aether TLS word, startup objects, desktop runtime, libc and three
compiler builtins. Each link includes the entire primary library and
selects members of its dependencies in the recorded order. Section
garbage collection is off. None of the probes includes the manager,
module, process client or personal configuration.

LLD's archive statistics omitted the whole archives. Comparing its
input trace with LLVM ar instead confirmed all 703 primary members,
including repeated names by count. The existing
[static ELF checks](../../tools/maintenance/aether_c_deps.py) passed.
Each executable had one TLS segment, no interpreter, no required shared
libraries, no remaining relocations and no unexpected imports. Removing
libc from the first link failed on missing symbols including
`__libc_start_main` and `__errno_location` in the Expat probe.

## Size and scope

Three whole-library probes exceeded the 1,572,864-byte application
limit used by the [dependency probes](../../tools/maintenance/aether_c_deps.py).

| Primary package | Bytes |
| --- | ---: |
| fontconfig | 1,614,392 |
| xft | 2,860,616 |
| xt | 1,694,896 |

These are synthetic link checks. Do not install them or use their
sizes to estimate package cost. The [actual program links](SLATE-MAPS-2026-12-31.md)
select fewer members. Loader acceptance, runtime services, installed
profiles and candidate dependency qualification remain open.

## Repeat on the host

Use the same pinned inputs as the program links, with pkg-config on
PATH for the [cross-file helper](../../tools/maintenance/aether_wm.py).
Clang, LLD, LLVM ar, nm and readelf came from the verified SDK tool
list at version 21.1.8. The retained runtime path can be replaced by
a copy with the same digest.

```sh
d=dev-docs/verification/slate-684
python3 -B -m unittest discover -s "$d" -p 'test_*links.py'
python3 -B -m unittest discover -s "$d" -p 'test_static*.py'
python3 -B "$d/system_links.py" --sdk ../Aether/.deps/native-current/sdk \
    --runtime /private/tmp/desktop52-replay.ieffhJ22/os/userland/build/desktop-runtime/libaether_runtime.a \
    --builddir builddir | cmp - "$d/system-links.json"
```

The [three trace tests](slate-684/test_system_links.py) and ten prior
host controls passed. Repeating the check reproduced the receipt.
Temporary objects and probes were removed at exit.

A separate host pass decoded the little-endian ELF64 headers directly.
All 21 were x86_64 EXEC with load segments, exactly one TLS segment and
no dynamic or interpreter segment. LLVM readelf symbol tables confirmed
no named undefined imports beyond the permitted `_DYNAMIC` marker.
The initial macOS ar comparison counted the GNU index and long-name
table as members. Excluding only the exact `/` and `//` metadata rows
from its listing confirmed every primary count.
