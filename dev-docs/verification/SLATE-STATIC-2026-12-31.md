# Personal Slate static input checks

This record supports [#11](https://github.com/gonz0w/aether-desktop/issues/11),
[#13](https://github.com/gonz0w/aether-desktop/issues/13) and
[#52](https://github.com/gonz0w/aether-desktop/issues/52). It covers the
separate offline personal candidate described in the
[input inventory](SLATE-INPUTS-2026-12-31.md). The retained
[pair receipt](slate-684/pair.json) identifies its manager and FvwmMFL.

The host check compared the size and SHA-256 of 21 retained source archives
with the inventory, checked the client sysroot with `verify_overlay`, and
checked both staged programs against the pair receipt. The
[static input results](slate-684/static-inputs.json) record target paths,
22 pkg-config files and their private dependencies. The count includes
header-only xtrans. The freetype2 pkg-config version is `26.6.20` and its
source archive version is `2.14.3`.

The first run refused symlinked inputs. Three retained source aliases for
FreeType, libpng and zlib are now resolved under `builddir` before their
sizes and hashes are checked. No pin mismatch was observed.

Using LLVM nm 21.1.8, the check compared globally defined `T` symbol names
unique within the checked archives with defined names in each staged program.
Fourteen libraries had names matching the manager and only libevent had
matching names in FvwmMFL. These are name matches. They do not establish
the exact objects linked, library versions embedded in an executable or
execution on Aether.

A second comparison using nm's default output format confirmed all 42
counts and 21 archive hashes. The archives had 6,274 distinct external
text names with none shared across archives. The manager matched
`XkbGetMap` from the X11 name set and `XRRGetMonitors` from Xrandr.
Its counts for xcb-xkb and xcb-randr were both zero. Other examples
were `XftDrawCreate`, `FT_Init_FreeType`, `FcInit`, `png_read_info` and
`inflate`. FvwmMFL matched `event_base_dispatch`.

The client inputs include XKB and RandR support. Their presence does not
establish installed server capabilities. Font availability, installed behavior,
complete dependency closure, patch provenance, advisory reconciliation and
release qualification remain open.

Six [host controls](slate-684/test_static_inputs.py) covered changed
and missing files, source aliases, symbol filtering and ambiguous names.
The second inventory run reproduced the saved JSON byte for byte.

From the repository root, the retained check can be repeated with the same
local inputs and LLVM tool. It prints the JSON result to standard output.

```sh
python3 -B dev-docs/verification/slate-684/static_inputs.py \
    --nm /opt/homebrew/opt/llvm@21/bin/llvm-nm --builddir builddir \
    --stage /private/tmp/desktop52-684/stage/stage
```
