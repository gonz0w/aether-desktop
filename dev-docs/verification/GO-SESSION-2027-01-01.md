# Go panel and worker on Aether session pipes

For [Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52)
and [Aether #411](https://github.com/gonz0w/Aether/issues/411), Desktop
012d77f9e with this change exercised Aether's unchanged
[desktop owner](https://github.com/gonz0w/Aether/blob/5c007dd835926bd4557694ee1f5f540bb3d14e82/sys-init/prototypes/native-filesystem-session/fork_streams.rs)
on macOS arm64. The [host command](../../tools/maintenance/AETHER-PACKAGING.md#exercise-the-go-session-pipes)
pins seven Rust inputs. Rust 1.98.0 compiles the existing owner and
a test driver. Go 1.27.2 builds the panel and worker test programs.

## Observed exchange

The controller test used the panel's request builder and result decoder.
It started a separate Go test process in a new process group for each
generation. Each ran the stock worker's one-shot function over the
descriptor adapter. The parent relayed whole frames to the Rust owner.
The fixture supplies identities and process events. Only the host
starts and waits for real processes. No kernel exec or guest ran.

| Generation | Request bytes | Reply bytes | Result |
| --- | ---: | ---: | --- |
| 1 | 52 | 89 | Exact Aether status, EOF and child reaped |
| 2 | 52 | 89 | Previous reference refused, same result and child reaped |

The owner encoded the four pipe sources, staged child inheritance and
checked the surviving descriptors through desktop_exec::prepare.
Swapped directions failed. The worker retained only its read and write
ends. A write through the removed parent endpoint failed. The controller
closed its duplicate ends, wrote the complete request and closed input.
Both messages fit the 256-byte buffers, with at most 16 data bytes per
32-byte frame. The worker closed output and the controller checked EOF.
The test does not model pending reads or large application menus.

The amd64 object check found calls only to the framing helper and
runtime.panicBounds. Focused Go checks passed for invalid sources,
short transfers, malformed replies, duplicate completion, worker
requests, result decoding, Aether status and one-shot processing.
Tagged go vet passed for the three affected package groups.

## Installed constraint

[Installed module exec](https://github.com/gonz0w/Aether/blob/5c007dd835926bd4557694ee1f5f540bb3d14e82/sys-init/prototypes/native-filesystem-session/desktop_exec.rs)
selects FvwmMFL and requires two distinct pipes. The fixture confirmed
a third pipe returned -23 and the child lost pipe creation rights
after exec, returning -13. The successful exchange uses the parent
and child positions in isolation. A live manager and module already
occupy both pipes. Keep those roles unchanged. A separate profile
must provide the panel and worker with distinct authorized endpoints,
process lifetime and file access before installed boot can pass.
