# Linux session and Go client installs

The [receipt](LINUX-STAGE-2027-01-01.json) covers #52 and #5 on
`5a9e8aa68`. One build supplied two empty destinations. The full
install passed the session entry, icon and launcher checks with
`--build`. The tagged install contained precisely eight files.
Independent sha256sum results matched the report and cmp matched
each file to the full install. Changing the first byte of each of
the eleven files in a private copy, one at a time, caused the relevant
checker to fail without a report. Each restored copy matched again.

## Directory menu failure and correction

The initial installed sequence failed the help comparison and the
`--i` ambiguity diagnostic. The temporary wrapper sourced the commands
in a shell conditional, so the last successful test masked both errors
in its exit status. The individual tracebacks establish the failure.
The project gate already uses immediate failure propagation.

The original Perl fixtures predate [#263](https://github.com/gonz0w/aether-desktop/pull/263).
The [directory menu manual](../../doc/fvwm-menu-directory.adoc)
documents four additional options. The corrected tests require the
four exact help lines and the sorted additions for `--i` and `--icon`.
The native description must also match. The original fixtures and
binaries stayed unchanged. Only the two tests in the receipt changed
for the second run. All eight commands passed under strict shell
error handling, covering 163 cases including 52 directory cases.

## Reproduce

Use the [offline ARM64 setup](LINUX-SESSION-2026-12-31.md#repeat-this-checkpoint)
with Go 1.27.2, GCC 13.3, Ninja 1.11.1, Meson 1.9.1 and Python 3.12.3
on Ubuntu 24.04.5. Extract the Git archive under /tmp/work/src.
Use the corrected tests. From /tmp/work run

```sh
set -eu
meson setup off src --prefix=/usr/local --wrap-mode=nodownload \
  -Dauto_features=disabled -Dlive-x-tests=true -Dsession-dbus=enabled \
  -Dfreetype=enabled -Dxrender=enabled -Dxfixes=enabled -Dxcursor=enabled \
  -Dbidi=enabled -Diconv=enabled -Dnls=enabled -Dpng=disabled
```

Build the Ninja outputs listed by Meson for installation with two
jobs. This selected 48 targets. Exclude already configured files.
GCC reported missing initializer warnings in FlocaleCharset.c.

```sh
meson install -C off --no-rebuild --destdir "$PWD/full"
python3 -B src/tests/check_session_entry.py "$PWD/full" --build "$PWD/off"
build_dir="$PWD/off"
stage_dir="$PWD/tagged"
python_bin=python3
cd src
```

Run the tagged install and installed client commands from
[run_go_clients.sh](../../tests/run_go_clients.sh), starting at
`meson install` and ending after the XDG provider test. Run directly
under `set -e`. This focused check excludes the live X suite, race
run, sanitizer profiles, login picker, installed Aether and release
qualification.

The disposable lab had no mounts and only sleep running at retirement.
Tmpfs used 719,700 KiB and the writable layer used 12,288 bytes.
Shared host free space went from 816,000,000 to 815,973,540 KiB.
