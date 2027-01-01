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
