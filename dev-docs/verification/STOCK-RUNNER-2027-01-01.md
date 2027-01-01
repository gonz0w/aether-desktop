# Installed stock runner host checkpoint

[Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52) and
[Aether #411](https://github.com/gonz0w/Aether/issues/411) remain open.
The [private stage](../../tools/maintenance/AETHER-PACKAGING.md#stage-the-four-stock-programs)
from Desktop `838bc17e7ba495f2671c80a9dea2930748d5cd66` supplies the
[ordinary Xvfb, manager and Go pair](ORDINARY-XVFB-2027-01-01.md).
The installed profiles still select their existing programs.

## From packages to boot inputs

The four programs and 122 notices matched the collector receipt.
Aether reconstructed 150 files including package state. Both tables
contained 218 entries with launch indices 70, 71, 69 and 72 for the
manager, panel, X server and worker respectively. All 114 distinct
writer chunks round-tripped. The reader held none of those compressed
chunks or complete program images.

| Host check | Installation | Cold session |
| --- | ---: | ---: |
| Filesystem ELF bytes | 7,856,144 | 5,221,448 |
| Structural loader pages | 1,978 | 1,337 |
| Supervisor bytes | 2,288 | 62,000 |
| Complete payload bytes | 7,870,886 | 5,295,902 |

The cold Owner used 4,080 of 4,096 runtime bytes and 11,992 of 65,528
stack bytes. Check the complete envelopes against the
[reviewed pins](https://github.com/gonz0w/Aether/blob/c342c840e529ea021de5304d77b0613c5569e8e6/tests/desktop_vm/stock.py).
Both hashes matched after assembly and read-back.

## Runner checks

[Aether #699](https://github.com/gonz0w/Aether/pull/699) merged at
`c342c840e529ea021de5304d77b0613c5569e8e6`. From the public Aether
source root the following command passed 63 host tests.

```sh
PYTHONPATH=tests python3 -B -m unittest test_desktop_pool test_desktop_vm \
    test_desktop_seed test_desktop_package_tree
```

Zig 0.16.0 `kernel-check` passed for both installed probe configurations,
with the extended seed budget only on the writer. This compiles the
kernel without consuming the payload. Mocked calls verified both command
selections, changed payload refusal, one-attempt custody and handoff
of the stopped disk. The stock trace requires successful panel and
worker exits, controlled manager and X server stops, five reclaims
and clean filesystem shutdown.

Follow the [separate runner instructions](https://github.com/gonz0w/Aether/blob/c342c840e529ea021de5304d77b0613c5569e8e6/docs/NATIVE-DESKTOP.md#separate-stock-runner).
No guest ran in these checks. The [Go socket probe](GO-SOCKETS-2027-01-01.md)
ends after a single acknowledged status exchange. Persistent drawing,
input and a complete interactive desktop remain unverified.

## Offline pair preparation

Using the merged Aether #699 tree, the stock runner prepared one
guarded 1 GiB OpenZFS fixture and two 512 MiB installed-probe candidates.
The first preflight rejected a dependency directory symlink as a
nonregular source input. Using a real dependency directory with the
pinned boot files resolved that check before any fixture was created.

| Candidate | Payload bytes | Verified role |
| --- | ---: | --- |
| `package-seed` | 7,870,886 | Filesystem writer and stock lookup supervisor |
| `stock-services` | 5,295,902 | Cold reader and one-shot socket Owner |

Both candidate records matched the same 5,329 source files, tool versions
and firmware pins. Reading both ISOs back confirmed the embedded kernels,
bootloader files and exact payloads. The boot configuration selects
`/boot/native-c.bin`. Both guard regions and the pristine filesystem
region matched the expected bytes. Independent review confirmed the
pair and artifact hashes and found no claim or execution records.

The private pair manifest binds the two candidate digests and pristine
disk identity. Keep that manifest with the original prepared files.
Preparation did not install the packages or launch a guest. A separately
approved run must verify the stopped writer disk before cold dispatch.

## Offline installation and cold boot

Cam approved one run of the prepared pair on January 1. QEMU 11.1.1
used x86_64 TCG on arm64 macOS with one CPU, 512 MiB RAM, no display
and no network. The pair is consumed.

| Stage | Wall time | Result |
| --- | ---: | --- |
| Installation | 1,054.47 s | Passed through marker 218, one reclaim and native block pass |
| Cold boot | 98.28 s | Xvfb exited with status 1 at tick 9,418 |

The writer installed the 218 entries and the supervisor checked the
four program lookups. The runner verified the stopped disk against
the seed export before cold dispatch. Cold admission reached the
manager and Xvfb. The first server accept marker (221) was absent.
The runner stopped and reaped QEMU after the following terminal record.

```
NATIVE terminal slot=3 generation=1 kind=1 detail=1
NATIVE desktop exit slot=3 ticks=9418
```

Host read-back verified both candidate records, attempts and serial
hashes. Replaying the serial observations passed the seed check and
reproduced `missing X11 setup or first reply` on cold boot. The disk
digest changed during cold boot. There was no clean cold export.
Neither Go process was admitted. The exchange, cleanup and interactive
desktop remain unverified.

The [earlier installed run](https://github.com/gonz0w/Aether/issues/247#issuecomment-8035411858)
reported the same exit status with the same ordinary server digest.
Its build receipt identifies an older startup source than
[Aether #449](https://github.com/gonz0w/Aether/pull/449), which includes
the descriptor limit wrapper and X11 progress markers. This older
binary cannot establish which listener or setup step failed. Verify
the corrected ordinary server and repeat host checks before considering
any fresh pair.
