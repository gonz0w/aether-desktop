# PORT-01 desktop C client libraries and native command module

For [#52](https://github.com/gonz0w/aether-desktop/issues/52), the
[offline client build](../../tools/maintenance/AETHER-PACKAGING.md#prepare-the-client-sdk-and-partial-module-build)
used desktop base `1dea8e5f3a9e67c0afbe5281edd2f3f8693c585d` plus this
change. It reused the [six-library overlay](PORT-01-EVENT-FONTS-2026-12-18.md),
Aether's x86_64 musl SDK, LLVM 21.1.8 and UTC v3 service runtime.
The command module linked from the three FvwmMFL sources and their
desktop support objects. A native-only TLS word supplies the required
initialized TLS segment. The sole file under `runtime` was executable
`/usr/local/libexec/fvwm3/1.1.6/FvwmMFL` with mode 0755 and SHA-256
`4e838d76b114ccc30e0350ec35116961f89e9ab8affe31eb008e361a860c6aa8`.

## Inputs and reproduction

The local Aether #247 development checkout at
`523bce1f12cc7ea7aaf622baafe5655fa6212c15` supplied the Xau and XCB
recipe and five source archives including protocol and transport inputs.
The recipe was unavailable on public main during verification. Its three
files are digest-pinned and required separately. No OS checkout was changed.
The ten additional client archives matched Homebrew formula source hashes.
The [builder](../../tools/maintenance/aether_clients.py) records the pins.
Host Python generated XCB bindings and host Clang built the upstream
keysym and Xt string generators. The selected SDK compiled the target code.

All 14 requirements in the first C package profile resolved using only
overlay pkg-config metadata. Separate static consumer links also worked
with the flags from that metadata. The inventory contains 703 x86-64
members in 21 static archives, 22 pkg-config entries including header-only
xtrans and 191 Xlib data files. The clean reproduction matched all 653
file identities from the integrated build and corrected probe links.
The receipt SHA-256 was
`85dc244da08cb206aead32d1f2a736753cd17cb89ef3bea18396278068b5012c`.
No installed file contained the local home or build path.

Early component checks exposed missing Xcms and thread definitions,
an unstaged Xpoll header and missing background-plan and monitor objects.
The initial X11 metadata check pulled in Xft headers unconditionally.
Correcting the probe's includes let each consumer compile with its own
package flags. Scratch component builds used differing object names
and one preliminary Xlib target spelling. Only the two integrated
builds used the complete pinned toolchain and matching archive layout.
Upstream diagnostics remain for Xlib macro redefinitions, character
conversion, two expressions and preprocessor handling of locale comments.
Apple's compiler shim also reported sandbox cache and event-stream warnings.

## Loader results

The Zig 0.16.0 host check used the unmodified Aether kernel parser.
Each link passed static ELF, TLS, relocation and required-symbol checks.
Pages include the parser's startup allowance. The end address is exclusive.

| File | Bytes | Pages | End | Ordinary | Application |
| --- | ---: | ---: | --- | --- | --- |
| FvwmMFL | 326,448 | 87 | 0x246de4 | accepted | accepted |
| x11.elf | 1,052,880 | 262 | 0x2f5a64 | rejected | accepted |
| xt.elf | 1,035,224 | 258 | 0x2f1e4c | rejected | accepted |
| xft.elf | 1,442,776 | 355 | 0x352d60 | rejected | accepted |
| combined.elf | 2,454,384 | 587 | 0x43abc8 | rejected | rejected |

The combined diagnostic opens a display and an Xft font and links
the extension calls from the X11 probe. Even with section collection
and local symbols discarded, this small consumer exceeds 1,572,864 bytes,
384 pages and the 0x400000 application window end. Its size is evidence
for [Aether #417](https://github.com/gonz0w/Aether/issues/417). Measure
the actual window manager separately. The wider parser only measures
the rejected file. No admission rule changed.

## Repeat the loader check

From the desktop source root, use the absolute output directory in
`stage`, an Aether checkout in `os_src` and a fresh private scratch
directory. The kernel source hash below also matches the
[public parser](https://github.com/gonz0w/Aether/blob/eafeabe2442e383edbbd99b1989e0d2c5dcbf0b2/kernel/native_elf.zig).

```sh
set -eu
check=$(mktemp -d)
cp tools/maintenance/aether_client_check.zig "$check/"
cp "$stage"/*.elf "$stage"/runtime/usr/local/libexec/fvwm3/*/FvwmMFL "$check/"
cp "$os_src/kernel/native_elf.zig" "$check/"
cd "$check"
echo '50fc61154228fa9623d8ce1a6f552d04536b9788207ca86a5ddacdb3de8ea098  native_elf.zig' | shasum -a 256 -c -
zig run -O ReleaseSmall --cache-dir zig-local --global-cache-dir zig-global aether_client_check.zig
```

Only the host checker ran. The four diagnostic files stay outside
the module package. No guest launch, service initialization, X11 connection,
font rendering, keyboard, authentication or runtime transport behavior
was verified. The remaining desktop executables, fonts, keymaps, license
closure, installation and recovery still require integration.
