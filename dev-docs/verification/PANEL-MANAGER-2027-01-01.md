# Development panel manager and socket pair

For [Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52)
and [Aether #411](https://github.com/gonz0w/Aether/issues/411), the
[development manager recipe](../../tools/maintenance/AETHER-PACKAGING.md#link-the-native-module-process-client)
ran on macOS arm64 at Desktop 1d8100686 with public Aether af22cf6c8.
The first runtime command needed the absent `userland/build` parent
created in the extracted tree. The next build reproduced the pinned
desktop runtime. Meson 1.9.1, Ninja 1.13.0 and LLVM 21.1.8 linked
only the x86_64 manager. The SDK emitted shift precedence warnings.

The [receipt](PANEL-MANAGER-2027-01-01.json) records the runtime,
overlay, process adapter and manager hashes. All required linked
definitions and call routes passed. Disassembly showed the call from
`executeModuleDesperate` to `execvp`, then the local helper shown as
`execve+0xe` calling `aefd_desktop_arguments` and `aefd_exec`.
The exact FvwmDesktop path is present. The default MFL command is
absent. The historical IPC diagnostic still contains the MFL path.

## Individual loader results

The [layout check](../../tools/maintenance/AETHER-PACKAGING.md#check-the-development-desktop-images)
used the unmodified Aether desktop ELF parser, address window, launch
layout and backing-page calculation with Zig 0.16.0. The two Go files
matched the [socket receipt](GO-SOCKETS-2027-01-01.json).
Each count includes its own 16 stack pages. The limit is 1,280 pages
per image. These results do not establish simultaneous residency.

| Image | Bytes | Entry | Pages |
| --- | ---: | --- | ---: |
| fvwm3 | 3,762,264 | 0x3b34c4 | 999 |
| FvwmDesktop | 27,837 | 0x2011c0 | 22 |
| fvwm-desktop-worker | 27,837 | 0x2011c0 | 22 |

Five layout tests checked profile selection, module command rejection,
role substitution, symlink refusal and staging. No target was executed.
The supervisor still requires the native Xvfb image. No desktop package,
installed profile or guest was changed.

## Four-image host control

With owner approval, a read-only copy of the installed Xvfb matched
the 1,361,552-byte Desktop selection at SHA-256
`a33d708aa38e4bf23bab7573f6ca7f526facbc059aa11f41597a1c0bc259abbd`.
The [stock supervisor commands](https://github.com/gonz0w/Aether/blob/af22cf6c8b37b1a0ac94a6b89b4a2cc296cd8805/docs/NATIVE-DESKTOP.md#native-stock-launch-development-profile)
used that copy, the manager above and the two reviewed Go files.
All 22 host tests passed. The linked supervisor used 62,000 of 65,536
code bytes, 4,080 runtime bytes and an 11,992-byte entry stack path.
The host mocks service startup and socket traffic. It does not execute
these four programs.

**Do not boot this combination.** This server matches the display-service
build. Its display producer diagnostics are present. During initialization
[devices.c](https://github.com/gonz0w/Aether/blob/af22cf6c8b37b1a0ac94a6b89b4a2cc296cd8805/userland/experiments/x11/devices.c#L124-L134)
requires the shared display generation. The
[kernel](https://github.com/gonz0w/Aether/blob/af22cf6c8b37b1a0ac94a6b89b4a2cc296cd8805/kernel/arch/x86_64/native_c.zig#L6310)
binds the seat only for visible peers. The non-visible supervisor needs
the ordinary installed Xvfb. Preserve the existing visible profiles.
