# Bounded panel readback · January 2, 2027

Desktop #52 and Aether #411. The [bounded pair](../../tools/maintenance/AETHER-PACKAGING.md#build-the-bounded-panel-readback)
used public Aether #708. The [builder receipt](PANEL-READBACK-2027-01-02.json)
includes the three program hashes for the manager and both Go images.

## Protocol

The offline Xvfb has no seat. The separate diagnostic waits for the
FVWM configuration end, acknowledges status, requests its X window
and signals startup. On exposure it draws the arrow, then requests
two one-pixel ZPixmap images. Sequence 5 must return white at (15, 6)
on the arrow and sequence 6 black at (15, 12) inside it. Both must
match depth 24, reply size and the root visual. Only then does the
panel acknowledge a second status exchange and close the display
and worker sockets. The worker requires exactly two complete exchanges
and EOF. This lets the development supervisor stop after worker exit.

The scripted server and manager passed ordinary and short transfers.
The worker channel carried 112 panel bytes and 178 worker bytes.
Invalid pixel values, sequences, lengths, visuals and errors were
refused. The first target inspection expected persistent event handlers
that the compiler removed. The diagnostic now requires the readback
calls and excludes those handlers. The persistent build separately
passed its four exchanges, including the scripted primary click.

## Host stage

The [four-image result](READBACK-LAYOUT-2027-01-02.json) binds the
reviewed manager and Xvfb with the diagnostic pair. All 23 stock
program checks and joint supervisor fit passed. All 126 staged
files passed read-back. Only the panel and worker changed from the
corrected #779 stage. The manifest and all 122 notices were unchanged.

These host checks used scripted pixel replies. They cannot establish
what a running X server drew. The bounded build does not exercise
physical input, keyboard operation, sustained idle or the full panel.
No installed selection changed.

## Offline candidates

[Aether #715](https://github.com/gonz0w/Aether/pull/715) pins the
150-file reconstruction and both complete filesystem payloads.
The writer contained all 114 compressed chunks. Decompressing the
two Go entries reproduced both reviewed executables. The cold reader
contains none of the four complete application images. The runner
rejected both #703 envelopes and a one-byte change to each new one.

The host passed 14 package, 16 package-tree, 8 seed and 40 disk-free
pool and VM controls. The last 40 and the envelope checks passed again
at signed Aether commit `945444db77eaa8e98bca82bde5c003e83280f68a`.
With Cam's approval the [separate stock runner](https://github.com/gonz0w/Aether/blob/945444db77eaa8e98bca82bde5c003e83280f68a/docs/NATIVE-DESKTOP.md#separate-stock-runner)
prepared one new offline OpenZFS fixture and both installed candidates.

| 512 MiB candidate | Payload bytes | Required observation |
| --- | ---: | --- |
| `package-seed` | 7,876,774 | Installed package lookups and clean export |
| `stock-services` | 5,295,742 | FVWM startup, pixel checks, second worker exchange and clean drain |

The [pair receipt](READBACK-PAIR-2027-01-02.json) records the manifest
and image hashes. Both candidates matched the same 5,332 source files,
tools and firmware. ISO extraction confirmed the kernels, complete
payloads, bootloaders and configuration. The pristine 1 GiB filesystem
region and two 4 KiB guards passed validation.

Pair SHA-256 is
`dc7dca47e8e64dd400f5e46bd6001b35740505aedda86c83de9b988ae7bc727b`.
Neither candidate ran. A separate decision is required for that pair.

## Installation and interrupted cold boot

Cam authorized one offline installation and cold boot of the pair
above. The pinned Aether #715 runner used one x86_64 TCG CPU, 512 MiB
RAM and no network or visible display. The [attempt record](READBACK-ATTEMPT-2027-01-02.json)
contains the candidate, command and serial digests and both clocks.

| Stage | Wall seconds | Monotonic seconds | Limit in seconds | Result |
| --- | ---: | ---: | ---: | --- |
| Installation | 1363.06 | 926.82 | 1500 | Passed |
| Cold boot | 284.86 | 46.35 | 180 | Timed out |

Installation reached the final package marker, all four lookups and
clean export. The writer halted with one reclaim. The stopped disk
passed the cold handoff check. Host replay verified the complete
writer trace, both serial hashes, candidate identities and export
receipt against the reviewed pair.

Cold boot started at 14:45:11 UTC and admitted the filesystem in slot
0 with 1,337 pages. The Mac power log recorded maintenance sleep at
14:45:55 UTC for 241 seconds. This interval alone exceeded the wall
limit. The last guest clock sample was about 42.79 seconds. The runner
reported timeout at 14:49:55 UTC. QEMU stopped and no media handles
remained open. There was no verified cold export.

The trace ended before manager or X server admission. It supplies no
result for panel startup, drawing, input or worker exchange. The pair
is consumed. Keep both deadlines unchanged and use a confirmed awake
host window for any separately approved fresh attempt.

## Installed drawing and worker exchange

Cam authorized one fresh offline pair and one run with temporary
sleep prevention. The [new receipt](READBACK-AWAKE-2027-01-02.json)
identifies both candidates. All 40 disk-free checks passed. Independent
review confirmed the same 5,332 source hashes and the same files
inside both fresh ISOs as in the original pair. The pristine OpenZFS
hash matched. The runner used the same Aether commit, one emulated
x86_64 CPU, 512 MiB per guest, no network and no visible display.

On AC power the host confirmed both idle and system sleep assertions
before launch. Installation took 907.99 seconds of the allowed 1,500.
All package lookups passed and the exported disk hash matched the
cold reader's starting hash. Cold boot took 101.31 seconds of 180.
Both wall times agreed with monotonic time within three milliseconds.

FVWM launched the panel. The installed diagnostic can exit successfully
only after startup, the first worker exchange, drawing, both Xvfb pixel
checks described above and the second exchange. The serial trace
records exits, not pixel data. Panel slot 2 returned zero at tick 9,311
and worker slot 4 returned zero at 9,312. The supervisor stopped FVWM
and Xvfb, reclaimed all five slots and halted at tick 9,723.

Both serial traces passed complete host replay. The final disk matched
the cold export receipt. QEMU exited, no media handles remained and
the temporary sleep assertions were released. The pair is consumed.
There was no retry. This checks the two specified pixels and bounded
exchange only. Persistent idle, interactive input, full panel services
and visible output remain unverified on the installed desktop.
