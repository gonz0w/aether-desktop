# Full Linux package inspection

For #52, the [full stage](LINUX-PACKAGE-2027-01-01.json) contained
134 files totaling 84,657,174 bytes. The [runtime tag](LINUX-PACKAGE-2027-01-01-runtime.json)
contained 16 files totaling 15,468,153 bytes. Two full inspections
produced identical JSON. Independent reads checked every reported SHA-256
and mode against disk. Both inventories matched the planned members.
This covers #747 through #749 on Linux ARM64. It does not qualify
installed Aether, executable behavior, manual text or the release.

## Reproduction

Extract `git archive 4f0814a2aa93aa099ff032b99a5626e508b85588`
under /tmp/work/src. The tar SHA-256 was
`b3a37484d09895af3370a58c7003567fd7a00257b8be2f7e667812d57ca261b6`.
Use the [previous lab image](LINUX-STAGE-2027-01-01.json) in Docker
without networking, as UID 1000. The image was unavailable in Podman.
Use Ubuntu 24.04.5, GCC 13.3, Ninja 1.11.1, Python 3.12.3,
Asciidoctor 2.0.20, Go 1.27.2 and the [pinned Meson 1.9.1 wheel](R1-OFFLINE-2026-12-27.json).
Copy the bundled SDK to /tmp/work/go. Use /tmp/work as HOME and
working directory. Set GOPATH to /tmp/work/gopath and use two jobs.

Build the verified libpng 1.6.59 tar with
`python3 src/tools/maintenance/ci_png.py build --source png.tar --output png`.
All 36 upstream tests passed. Put png/prefix/lib/pkgconfig on
PKG_CONFIG_PATH and png/prefix/lib on LD_LIBRARY_PATH using absolute
paths. Follow the [full package procedure](../../tools/maintenance/AETHER-PACKAGING.md#build-and-inspect-a-linux-development-stage)
from /tmp/work with `meson setup b src` and the documented options.
Prefix tool paths with `src/`. Repeat inspection and compare with
`cmp`. Use the same build for the [runtime installation](../../tools/maintenance/AETHER-PACKAGING.md#inspect-the-c-runtime-before-target-go-is-available)
under cstage. GCC reported 13 fallthrough, 73 missing initializer
and two unused value warnings.

## Corrections and controls

The original build used the default GOPATH, which coincided with
GOROOT. Go warned during the build and inspection rejected stderr
from the first Go reader. Setting GOPATH separately for inspection
cleared the warning without rebuilding or relaxing the check.

On private copies change one file at a time by toggling the low bit
of its final byte. Restore the original after each rejection.
For Go executables use the first byte of the ELF .text section
from `readelf -W -S`. The initial final-byte change in fvwm-session
caused Go metadata parsing to fail before the digest comparison.
Restore the copy and confirm it matches the stage before restarting
the controls.

The corrected full controls covered fvwm-perllib, Module.pm,
FileSystem.pm, fvwm3commands.1, FvwmAnimate.1, fvwm-session,
FvwmDesktop and fvwm-script-ComExample. The runtime control changed
fvwm-perllib. Each exited 1 with the expected path and digest mismatch
and no JSON. Both restored reports matched the originals byte for byte.

After export the lab had only sleep running, no mounts beyond private
scratch, 881,020 KiB in tmpfs and 57,344 writable layer bytes. The
container was removed. Shared host free space changed from 815,517,040
to 815,192,220 KiB across removal. This is not a disk savings estimate.
