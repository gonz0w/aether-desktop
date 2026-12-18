# PORT-01 native pipe, fork and exec checks

[Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52) and
[Aether #417](https://github.com/gonz0w/Aether/issues/417) share this host
checkpoint. [Aether #419](https://github.com/gonz0w/Aether/pull/419)
merged with the reviewed tree at `13c0da821f56cf251dc160d58e9178cf1c453930`.
Use the [matched build instructions](../../tools/maintenance/AETHER-PACKAGING.md#link-the-native-module-process-client)
with Aether `d3dc3ba1eb9abed042dfcfc5f2c1b369bd8620e2`.

## Images

Measured on macOS with the pinned Aether SDK, LLVM 21.1.8, Meson 1.9.1 and
Ninja 1.13.0. The desktop sources were the working change on
`39dbcd3ff970d9685cd372b0753fd15b400dec18`. The Git version string can
change the hashes. Counts include 16 stack pages per program.

| Program | File bytes | Pages | Free in slot | SHA-256 |
| --- | ---: | ---: | ---: | --- |
| fvwm3 | 3,742,048 | 994 | 542 | `7ea52ee8cfc435dca9bc5bbd8529a85ee88b4c4e89d8f2920ba00b7d70c39aa7` |
| FvwmMFL | 324,728 | 93 | 1,443 | `a334ec5d44a9ba0389fcaa68faabc37a0250d5fa34bf9ce79677b3246067c3d2` |

The initial relink left musl cancellation-point calls on the runtime's
internal syscall path. The selected build wraps scalar and vectored I/O
explicitly. LLVM disassembly confirmed manager pipe creation, musl fork
and rebind, the module exec adapter, both wrapped main functions and
libevent's references to wrapped readv and writev.

## Native service checks

The C client created two pipes, marked all ends close-on-exec and armed
the copy. The child closed the opposite ends and kept write FD 6 and
read FD 3. The Owner validated the request and rebuilt the invocation
with `none 0 8` after the descriptors. The C replay consumed the Owner's
replies, checked an empty read for EAGAIN and passed ping and pong in
opposite directions. Refused exec, a bad receipt, failed publication
and a changed executable name were exercised separately.

The Zig host harness loaded both real images with the captured arguments
and checked private copy, replacement and publication. Rust 1.98.0 linked
the ABI31 Owner with 47,608 of 49,152 code bytes and 3,656 of 4,096
runtime bytes. Moving the exec buffers into its existing workspace reduced
the conservative stack estimate from 8,976 to 8,032 of 8,184 usable bytes.
Recheck that small margin for any new inputs.

The host injected controls and replayed traffic. The envelope uses module
bytes in place of the filesystem engine and reserved cache. No target
instructions ran. Two local sanitizer test binaries hung before output
and were stopped. The plain C suites passed. Live scheduling, actual
capability delegation, X.Org and socket I/O, the Go query, heap demand
and installation remain open.
