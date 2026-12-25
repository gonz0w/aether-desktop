# Aether platform retirement checks

[Desktop #537](https://github.com/gonz0w/aether-desktop/issues/537)
removes obsolete target paths from the build, C and Go services,
packaging and verification. The [platform decision](../decisions/AETHER-DESKTOP-2026-12-18.md#platform-retirement-on-december-25)
keeps Linux as a temporary test environment. The installed trial
continues to use the unchanged Desktop tree at `2e33218b`.

## Local verification

- `make verify` passed on macOS. Of 371 cases, 25 skipped for missing
  tools or input. The Linux checks below covered the 24 Meson skips.
  The four XCB patch cases passed separately with
  `XCB_WAIT_SOURCE_ARCHIVE` set to the retained libxcb 1.15 source.
- On Linux, 38 cases passed across the platform, NLS, signal, Xlib,
  build reuse and Go version suites. The Meson target tests exercise
  the actual selection block with synthetic machine descriptions.
  They accept x86_64 Aether and a Linux test host, and refuse ARM64
  Aether and FreeBSD. No cross compiler is involved.
- The first SDK fixture used the BSD machine spelling. The Linux
  fixture now supplies `aarch64`. The asset worker tests now use
  a small pinned fixture in place of retired VM inputs. Both suites
  passed after correction. Five historical links were repaired after
  removing the old recipes and moving their receipts.

## Linux test build

The Desktop lead used the local `fvwm-x-local/text-atspi:20261129-ready`
ARM64 Linux container offline with GCC 13.3, Meson 1.9.1 and Go 1.27.2.
A case-insensitive source mount resolved `strings.h` to `Strings.h`
and hid the declaration of `strncasecmp`. A Go-only source copy omitted
the palettes in `default-config`. Both checks passed using the complete
source layout on the container's case-sensitive filesystem.

Configure with `--wrap-mode=nodownload -Dauto_features=disabled`,
disable both manual outputs, enable `live-x-tests` and enable
`freetype`, `xrender`, `xfixes`, `xcursor`, `bidi`, `iconv` and `nls`.
The final 246-step Ninja build linked the manager, Form, MFL, file
transfer, clipboard capture and three test executables. The content
payload and image process tests passed. The clipboard capture X
fixture and memory and region probes compiled without running capture
or producing a core. The live-X harness self-test and `topology-xvfb`
passed. The Debian cost collector's seven unit checks passed.

In `bin/FvwmPrompt`, `go test -mod=vendor` passed for desktopworker,
sessionprovider, sessionowner, desktopcontroller, filemodel, runtimepath,
fvwmfilebrowser and fvwmdesktop. The offline vendor tree is intact.

These checks leave installed Aether and release acceptance open.
Keep the remaining runtime, sanitizer, race and theme checks on the
[shared cadence](../WORKFLOW.md#implementation-batches-and-test-cadence).
