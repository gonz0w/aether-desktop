# Development Go socket pair

[Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52) and
[Aether #411](https://github.com/gonz0w/Aether/issues/411) remain open.
The [offline recipe](../../tools/maintenance/AETHER-PACKAGING.md#build-the-go-socket-pair)
ran on macOS arm64 from Desktop e56c29aff with this change and public
[Aether af22cf6c8](https://github.com/gonz0w/Aether/tree/af22cf6c8b37b1a0ac94a6b89b4a2cc296cd8805).
The [receipt](GO-SOCKETS-2027-01-01.json) binds the toolchain, inputs and images.

## Host exchange

The Rust parent supplies synthetic process identities, descriptor channels
and a committed module. It uses Aether's startup encoder and stock socket
owner. It starts the worker only after observing the panel listener.
The two Go processes use single-byte host I/O and an initial retry.
Their host runtime substitutes the startup stack, process calls and
descriptor transport. Only the target build applies fixed-stack directives.

The manager opens both pipe pairs before fork. The native panel retains
the first read end and second write end (3 and 6), with descriptor
generation advanced by exec. The earlier pipe fixture uses 3 and 4.
The socket worker uses slot 4, a distinct channel and an empty map.
The decoder tests rejected all 12,160 single-bit mutations across five
records, plus wrong roles and generations. Missing and duplicate channels,
bad padding, oversized transfers and malformed retries were refused.
The combined amd64 pipe and startup object retained the existing two
call targets.

The first host test compilation reported an undefined panel constant
despite the generated file being present. The driver now names all three
host sources explicitly. The host clients exchanged the exact 53-byte
status request, 89-byte reply and three-byte acknowledgement. The worker
observed EOF and both exited successfully. The final run passed both
unchanged socket frames and a second session with the harness shortening
send and receive requests to five bytes.

## Target boundary

Go 1.27.2 linked two distinct 27,837-byte amd64 images. Both builds
produced identical bytes per role. The installed runtime checks covered
the linked functions, descriptor calls, traps, fixed stack and TLS.
Zig 0.16.0 admitted both images at 22 pages each and rejected the
unbound and damaged controls. Four existing Go builder tests and
`make check` passed.

No target code executed. The panel validates its inherited pipes but
does not yet send FVWM startup packets, draw UI or enumerate applications.
Manager linkage, a matched four-image supervisor, native scheduling and
a separately authorized installed boot remain open.
