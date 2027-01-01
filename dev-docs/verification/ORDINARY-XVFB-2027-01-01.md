# Ordinary Xvfb and the native Go pair

[Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52) and
[Aether #411](https://github.com/gonz0w/Aether/issues/411) remain open.
The [host procedure](../../tools/maintenance/AETHER-PACKAGING.md#check-the-ordinary-four-image-supervisor)
used the [linked manager](PANEL-MANAGER-2027-01-01.md), the
[Go socket pair](GO-SOCKETS-2027-01-01.md) and the ordinary installed
X.Org server. The [compact receipt](ORDINARY-XVFB-2027-01-01.json)
records the revisions, four image hashes and supervisor result.

## Input verification

The existing server verification record matched the original build
receipt SHA-256. It records 243 compilation units, no compile failures,
`desktop-runtime-v1`, `aether-installed-af-unix-v1` and both display
service and five-worker mode disabled. The original ELF and installed
copy matched byte for byte. Only a verified temporary copy went into
the supervisor check. The retained selection and build outputs stayed
read-only.

| Role | File | Bytes | Individual backing pages |
| --- | --- | ---: | ---: |
| Manager | fvwm3 | 3,762,264 | 999 |
| Panel | FvwmDesktop | 27,837 | 22 |
| X server | Xvfb | 1,358,576 | 382 |
| Worker | fvwm-desktop-worker | 27,837 | 22 |

Zig 0.16.0 checked each image through Aether's desktop parser, launch
layout and backing-page count. The original three-image result remained
identical. Each count includes the startup stack. Combined live resource
use remains unmeasured.

## Supervisor result

On macOS arm64 with Rust 1.98.0, the stock host suites passed 9, 4, 1,
6 and 2 tests. The linked supervisor used 62,000 of 65,536 code bytes,
4,080 of 4,096 runtime bytes and an estimated 11,992 of 65,528 usable
stack bytes. Only 16 runtime bytes remain. Recheck every link.
The new comparison refused the #770 measurement with the visible
server. All 19 Go maintenance tests passed, including altered receipt,
role substitution, display-service and size-limit controls.

The host tests model launch and transport. No guest ran. The existing
[Aether bundle](https://github.com/gonz0w/Aether/blob/af22cf6c8b37b1a0ac94a6b89b4a2cc296cd8805/pkg-mgr/fixtures/desktop-development/bundle.py#L50-L53)
still collects FvwmMFL and a command client. The separate stock
supervisor needs FvwmDesktop and fvwm-desktop-worker at its immutable
root, with matching program pins and licensing records. Keep that work
separate from the installed profiles. A native run would still test a
one-shot status exchange. FVWM module startup packets, drawing and
persistent desktop operation remain open.
