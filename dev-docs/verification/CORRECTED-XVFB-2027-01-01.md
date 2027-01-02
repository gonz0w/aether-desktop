# Corrected ordinary Xvfb for the stock session

[Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52) and
[Aether #411](https://github.com/gonz0w/Aether/issues/411) remain open.
The [consumed pair](STOCK-RUNNER-2027-01-01.md#offline-installation-and-cold-boot)
stopped before the first X11 mark. The previous server predates the
installed listener changes. Its original exit remains unexplained.

## Reproduction

Follow the [installed server recipe](https://github.com/gonz0w/Aether/blob/cd5306eb7e557b3c943fe6a9709650fc0507d0cb/userland/experiments/x11/README.md)
at Aether #449. With the pinned SDK and offline archives, the descriptor
archive matched `b3045914e07fe8a014cee7c0c9cfdbe4d6450a423c89f26f0cadaa1206a2e0a8`.
All 243 units compiled. The resulting 1,359,520-byte Xvfb matched
the [installed receipt](https://github.com/gonz0w/Aether/blob/cd5306eb7e557b3c943fe6a9709650fc0507d0cb/pkg-mgr/fixtures/desktop-development/installed.json)
and three retained ordinary build records. The [host record](CORRECTED-XVFB-2027-01-01.json)
pins one of those original receipts. All 566 command records matched
after accounting for the source root and descriptor path. Of 258 outputs,
only the link map differed. Keep the original receipt for staging.

The host abort and threaded listener tests passed. The latter reached
bind and listen and retired the stalled channel without replay. The
collector rejected the earlier binary and receipt separately. The
link check now requires the descriptor limit wrapper.

## Development stage

The [four-image procedure](../../tools/maintenance/AETHER-PACKAGING.md#check-the-ordinary-four-image-supervisor)
passed with public Aether #701. Xvfb needs 383 pages, up from 382.
The supervisor uses 62,000 of 65,536 code bytes and 4,080 of 4,096
runtime bytes. Its estimated entry stack uses 11,992 of 65,528 bytes.

All 51 X.Org notices matched the source archive members and installed
hashes. Of the 126 staged files only Xvfb changed. The private stage
passed read-back for four executables and 122 notices. The payload
receipt changed while the advisory manifest stayed identical.
No disk or guest ran. These results leave cold launch, persistent
drawing, input and the installed Go exchange unverified.

## Fresh offline pair preparation

[Aether #703](https://github.com/gonz0w/Aether/pull/703) binds the
corrected stock package snapshot and both complete payloads. The writer
contains all 114 distinct compressed chunks. Reassembling the five
server chunks reproduced the exact #449 Xvfb. The cold reader must
load programs from the installed package tree.

On January 1, Cam authorized one fresh disposable offline fixture and
both boot candidates. Using the [merged runner](https://github.com/gonz0w/Aether/blob/90811440d073e0f691da17563f7cc3c545e7bf7f/docs/NATIVE-DESKTOP.md#separate-stock-runner),
40 disk-free controls passed before preparation. The new OpenZFS file
has a 1 GiB filesystem region and two 4 KiB guards. The pristine bytes
matched the expected fixture. The [earlier failed pair](STOCK-RUNNER-2027-01-01.md#offline-installation-and-cold-boot)
remains consumed and separate.

| Candidate | Payload bytes | Purpose |
| --- | ---: | --- |
| `package-seed` | 7,871,654 | Write the package tree and check four program lookups |
| `stock-services` | 5,295,902 | Load the installed programs and check the Go exchange |

Both 512 MiB installed probes matched the same 5,331 source records,
tools and firmware. ISO read-back matched the kernels, bootloaders and
complete payloads. Both configurations select `/boot/native-c.bin`.
The checks passed again after removing the temporary compiler caches.

Keep the exact pair digest with the private preparation record. No
claim, installation or guest run occurred. Execution requires separate
approval for this pair. Only a verified stopped writer export can
proceed to cold boot. X11 setup, the panel and worker exchange, and
orderly shutdown remain unverified. This one-shot check cannot qualify
persistent drawing or interactive use.

## Installed socket exchange on January 2

The [prepared pair](#fresh-offline-pair-preparation) passed one approved
offline installation and cold boot. QEMU 11.1.1 used x86_64 TCG on arm64
macOS with one CPU, 512 MiB RAM, no network and no visible display.
The [earlier Xvfb failure](STOCK-RUNNER-2027-01-01.md#offline-installation-and-cold-boot)
did not recur. Its precise cause remains unknown.

| Stage | Wall time | Limit | Observed result |
| --- | ---: | ---: | --- |
| Package installation | 1,037.98 s | 1,500 s | All 218 entries verified, four program lookups, one reclaim and clean export |
| Cold boot | 121.69 s | 180 s | X11 setup, Go exchange, five reclaims and clean export |

The stopped writer disk matched the cold input. Cold admission reached
the filesystem, manager and corrected Xvfb in slots 0, 1 and 3. Xvfb
used 383 pages and reported markers 221 through 237, including the
first accept, completed setup and first reply.

The installed Go panel and worker each used 22 pages. Slot 2 exited
zero at tick 11,065 and slot 4 exited zero at tick 11,066. In the
[pinned programs](../../tools/maintenance/native_go/socket/main.go),
success requires a request, the exact status reply, the panel's
acknowledgement and EOF at the worker. The evidence comes from those
exit conditions and the [runner's lifecycle checks](https://github.com/gonz0w/Aether/blob/90811440d073e0f691da17563f7cc3c545e7bf7f/tests/desktop_vm/persistent.py).
No socket contents were logged.

The manager and X server received controlled stops. Reclamation
completed in slot order 2, 3, 4, 1, 0. Init halted at tick 11,592
with the native block pass. QEMU stopped and was reaped after each
stage. Host read-back verified both candidate and serial hashes,
replayed both complete traces and matched both result digests to
the export chain and final disk. The pair is consumed.

This is a one-shot installed status check. The panel still needs to
send FVWM startup packets, draw its interface and process events
while the worker stays available. The complete interactive desktop
and release qualification remain open.
