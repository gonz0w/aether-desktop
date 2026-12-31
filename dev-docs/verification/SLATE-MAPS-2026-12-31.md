# Personal Slate archive contributions

This host comparison supports [#11](https://github.com/gonz0w/aether-desktop/issues/11),
[#13](https://github.com/gonz0w/aether-desktop/issues/13) and
[#52](https://github.com/gonz0w/aether-desktop/issues/52). It extends the
[static input checks](SLATE-STATIC-2026-12-31.md) for the two programs in the
[offline #684 candidate](SLATE-OFFLINE-684-2026-12-29.md). The
[member record](slate-684/link-members.json) retains the comparison.

The private host cross-build used Desktop source
`08e239042b8877de7c508edef0785f48858a0e5c`, the retained SDK, client sysroot,
runtime, process client and compiler-rt inputs pinned in the #684 records.
It used Clang and LLD 21.1.8 and Meson 1.9.1. The retained virtual environment
could no longer import Meson, so a temporary copy came from
`/private/tmp/script54/tools`. Ninja completed 208 steps with compiler warnings
about precedence and missing initializers.
The first receipt comparison raised an assertion because the in-memory builtins
value was a tuple and the JSON value was a list. A byte comparison of the
serialized receipt then passed with SHA-256
`f052c8d7c3656597c2d1ad628bc916ff2489eec468920bc9e3f2b4cb302e8195`.

The fresh ordinary manager and FvwmMFL matched the retained staged programs
byte for byte. Relinking with LLD's map, archive statistics and why-extract
options produced two outputs that also matched their ordinary executables and
the stage byte for byte. The host did not execute either target program.

For the pinned client sysroot, LLD recorded 402 extracted members from 14
libraries for the manager. The map named a positive-size section for 397 of
them, including text for 393. Three libX11 and two libXft extractions had no
named positive-size section. FvwmMFL extracted 16 members from libevent, all
with named text sections. Extraction and map sections describe this reproduced
link. The member record groups triggering symbols by text, other sections and
no named section. Merged internal strings have no member attribution here.

Matching binaries do not establish the full provenance of the original link.
The comparison does not cover other programs, system archives, the X server
or release qualification. Installed behavior and advisory reconciliation
remain open.

## Repeat the comparison

The original build directories were temporary. Use a private working
directory with a fresh Git archive of the Desktop commit above in
`src` and empty `work` and `out` directories. Put the matching Meson,
Ninja, pkg-config and Go tools on PATH. Use the retained inputs below
or their verified equivalents. The following is the host build call
with the comparison performed on the serialized receipt. Run with
`python3 -B` in the private directory.

```python
import json
from pathlib import Path
import sys

root = Path.cwd()
repo = Path.home() / 'DEV/fvwm3'
build = repo / 'builddir'
sys.path.insert(0, str(root / 'src/tools/maintenance'))
import aether_wm as wm

result = wm.build(
    (repo.parent / 'Aether/.deps/native-current/sdk').resolve(),
    Path('/private/tmp/desktop52-replay.ieffhJ22/os/userland/build/desktop-runtime/libaether_runtime.a'),
    build / 'port52-module/native',
    build / 'port52-native-wm-20261218/compiler-rt-21.1.8.src.tar.xz',
    root / 'out', root / 'work',
    process_sources=Path('/private/tmp/desktop52-684/process'),
    slate=True, personal=True)
receipt = repo / 'dev-docs/verification/slate-684/pair.json'
if (json.dumps(result, sort_keys=True, indent=2) + '\n').encode() != receipt.read_bytes():
    raise ValueError('different pair receipt')
```

For `fvwm3` and `modules/FvwmMFL/FvwmMFL`, inspect the final Clang
line of `ninja -C work -t commands "$target"`. Run that link in
`work` with a separate output after `-o` and append the following flags,
using a different absolute file stem for each program.

```sh
-Wl,--Map="$stem.map" -Wl,--print-archive-stats="$stem.stats" -Wl,--why-extract="$stem.why"
```

Compare the ordinary and mapped programs directly with their corresponding
files under the retained stage. Stop on any difference. To check the
[archive identities](slate-684/static-inputs.json), hash each client
archive and list its members with `llvm-ar t`. Member names were unique
within each archive. Use only the client sysroot paths for the following
comparison.

1. Match each archive's member count to LLD's statistics. Read the
   extracted object and triggering symbol from columns two and three
   of the tab-separated why-extract output. Check one row per extracted
   member and reconcile each archive's extraction total.
2. Match the map's `archive(member):(.section)` inputs by full archive
   path and member name. Use the third column as a hexadecimal size.
   Ignore zero sizes. Count a member once even if several sections match.
3. Group members with a named `.text` or `.text.*` section first,
   then members with other named sections only. Keep the remaining
   extractions separate. A second scan by individual member name
   confirmed all 418 classifications and triggering symbols.
