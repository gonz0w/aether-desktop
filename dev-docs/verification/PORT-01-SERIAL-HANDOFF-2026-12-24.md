# Installed Desktop and the serial filesystem owner

[Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52) uses
the [verified visible selection](PORT-01-TERMINALS-2026-12-24.md#revised-stage-and-packed-manager-record)
for [Aether #246](https://github.com/gonz0w/Aether/issues/246) and
[#249](https://github.com/gonz0w/Aether/issues/249). Desktop remains
at `2e33218b5d92f0536dcf85307ea91d6a11e504c0`. The later renderer
correction is outside this selection.

## Serial-first reservation

The old serial and graphics planners could choose the same usable RAM
when each received the complete firmware map. Aether's host planner
`planVisible` reserves 64 MiB for serial first. It removes that interval
from the map used for graphics, which reserves 128 pages for its own
supervisor and zero pages for a second filesystem engine.

Aether recorded two passing cases under `zig-out/249-disjoint/record.md`
using the `visible serial` filter on `kernel/desktop_vm_tests.zig`.
They cover an unaligned start, the remaining tail, a separate high
range, exact fit, exhaustion and an overlapping map. The planner leaves
the original map unchanged. These results concern physical allocation.
Live boot must also preserve the serial virtual mappings when binding
the graphical supervisor.

## Filesystem contract

The existing AF07 reader looks up an executable name relative to the
verified dataset root. The serial AF09 client receives `/pkg` and
`/home`. Its first binding would resolve the same name under `/pkg`.
This mismatch stopped the initial review. Cam approved a single AF09
provider that resolves the fixed executable roles internally, retaining
both original serial grants. Neither client needs the dataset root.

## Desktop reference for the six roles

The saved Desktop `selection-v2.json` supplies these identities in
the order used by Aether's `check-desktop-program.py`. Two terminal
launches share one executable identity.

| Role | Installed file | Bytes |
| --- | --- | ---: |
| manager | `/usr/local/bin/fvwm3` | 3,749,928 |
| module | `/usr/local/libexec/fvwm3/1.1.6/FvwmMFL` | 328,656 |
| xserver | `/usr/libexec/aether/Xvfb` | 1,361,552 |
| goclient | `/usr/libexec/aether/go-command-client` | 28,410 |
| display | `/usr/libexec/aether/aether-display` | 5,824 |
| terminal | `/usr/local/bin/aether-terminal` | 155,664 |

The six files total 5,630,034 bytes. Each fits the 5 MiB per-image
limit. This sum does not measure resident memory. For an independent
comparison, start with `AEDSK003` and eight zero bytes. Append each
role as eight zero-padded ASCII bytes, its length as a little-endian
64-bit integer, its 32 digest bytes and eight zero bytes. The expected
352-byte record has SHA-256
`baced57737af3eb0f268cc8c82afbcee6f75ce5e8ddc55371047c517aa600e5a`.
This value is derived from the retained stage report. It cannot prove
that the filesystem returned or the graphical owner accepted those bytes.

## Rebuilt package comparison

Aether supplied `zig-out/249-af09/{stage.log,roles.json,roles.bin}`
from the rebuilt pkg-mgr snapshot. The Desktop lead independently
decoded the header and six rows of the 352-byte binary and compared
the tags, sizes, digests and zero padding against the reference above.
Every field matched and the observed SHA-256 equaled the expected
value. The JSON record matched all six role, path, length and digest
tuples. The stage log matched the six-package set, 129-file count
and both original pins. This comparison used the saved reports and
the rebuilt role records. The earlier full stage check remains the
source for the notice and launch-file comparisons.

## AF09 host results

Aether's `zig-out/249-af09/relay.log` records three provider tests,
nine launch controls and five installed program tests. The provider
test used the actual staged executables with a modeled filesystem.
Before delegating the two serial grants, the provider verified all
six images. Reads used role IDs 1 through 6 and aligned offsets.
With a 4,096-byte maximum, the six files require 1,378 reads in total.
The test checked the returned bytes and zero tail, unchanged grants,
no mutations and a clean disconnect.

The other provider tests refused short or changed files, wrong peers
and grants, invalid roles, bad offsets and requests after disconnect.
The Desktop lead compared the new `manager.bin` byte for byte with
the previous packed record. It matched. These checks do not exercise
the cold OpenZFS reader, the graphical supervisor or guest lifecycle.

## Native policy review

Aether stopped before the first native engine build. Production
forbids unsafe Rust in the filesystem policy crate, while the initial
role verifier there called an external digest routine using unsafe
blocks. The host test build omitted the restriction. Its results
establish the modeled transfer only. Native integration requires a
safe policy interface to the existing bridge and checks with the
production restrictions enabled.

## AF09 bridge and seed layout review

Aether moved the digest calls into `filesystem_bridge`. The host
checks and the native build now share the rule forbidding unsafe
Rust in the policy, service and activation crates. The revised host
checks passed all three relay tests, nine controls and five program
tests. Aether recorded these results in `relay.log` under
`zig-out/249-bridge.f7cHQVYC`.

The Desktop lead compared that directory's `roles.json`, `roles.bin`,
`manager.bin`, `visible-stage.log` and `engine.log` against the
[retained selection](PORT-01-TERMINALS-2026-12-24.md#revised-stage-and-packed-manager-record).
The six installed paths, lengths and digests matched. The binary
manifest matched the previous 352 bytes, including role order and
padding. The packed manager record was identical. The 129-file
stage and the engine used the same Origins and pkg-mgr pins.

| Artifact | Size or count | SHA-256 |
| --- | ---: | --- |
| Snapshot including package state | 157 files | `2b349cc0620b4496b0406a2361e250fd01d2f463ec582cf3a707e508e3aabb3a` |
| Linked native development engine | 5,306,704 bytes | `06ec15ab59a25c73e66e27ce6204e9812f7aab99e6bbedfb318690682ad1f2d3` |

The independent provider review found no blocker in the bridge
or the seed layout. The writer and reader target
`testpool_zstd/x86_64`. The package tree uses `/usr` and `/var`.
The six executables use mode `0755`, with directory mode `0700`
and UID and GID 1000. AF09 checks the fixed paths and file identities
inside the provider before it prepares the serial client's `/pkg`
and `/home` grants. The engine retains the limits of 8,192 requests
and 80 mutations. The layout review and native link alone cannot
establish that a cold boot imports the seeded pool.

## Serial supervisor preflight

The native supervisor linked with the relay enabled. Aether recorded
the following sizes in the bridge run's `record.md`.

| Resource | Used bytes | Limit in bytes | Remaining bytes |
| --- | ---: | ---: | ---: |
| Supervisor image | 133,504 | 135,168 | 1,664 |
| Runtime | 24,392 | 32,768 | 8,376 |
| Stack | 15,152 | 16,384 | 1,232 |

The first serial runtime host check stopped during compilation.
Its command supplied the 35,888-byte probe executable where the
host check expected the 32-byte digest of the assembled development
reference. No serial runtime tests ran in that attempt.

## Serial trace reconciliation on 2026-12-25

Aether supplied the raw 32-byte digest of the 337,948-byte development
bundle. The reference SHA-256 was
`e2718e03712440dbb7b78a5b83ba84dff5e6959b345030b3b6658bcc82de043d`.
The host check compiled. In `zig-out/249-playable.bYLLYxYN/record.md`,
28 tests passed and one failed. The missing filesystem loan had
already produced error `-5` and cleared the 4,096-byte workspace.
The test expected only the handoff and abort calls.

The Desktop lead traced the two earlier calls through Aether's
`sys-init/prototypes/native-filesystem-session` sources.
`development_runtime.rs` emits `AETHER DESKTOP CONSOLE v=1` followed
by LF before requesting handoff. In `hash_runtime.rs`, the emitter
splits those 27 bytes into writes of 16 and 11 bytes. The test double
in `development_containment_tests.rs` records zero for each serial
write. The corrected test checks the complete message and the exact
sequence `[0, 0, 0x28018, 0x2801c]`, including a single abort.

Aether's `zig-out/249-handoff.rBboLONI/host.sh` selected the same
digest. Its `host.log` records 29 runtime checks (9 filtered),
18 command and filesystem checks and one installed cache check (7 filtered),
all passing. This resolves the host trace discrepancy. It does
not exercise a live filesystem loan.

## Rebuilt visible selection

Aether rebuilt the visible package in `userland/build/visible249.KfKd7kEe`.
The handoff directory's `stage.log` records the checks for the X server,
descriptor archive, Go client, display service and terminal. Origins
`6d7c6d9a` and pkg-mgr receipt `efbd0eea` selected six packages.

The Desktop lead ran [verify-visible-stage](../../tools/maintenance/AETHER-PACKAGING.md)
from the unchanged `2e33218b` tree against `visible-pkg` and the retained
process pair. All 129 files passed, including notices and the seven
manager arguments. The output matched `builddir/port52-visible/selection-v2.json`
byte for byte (SHA-256
`4321c9e54af484318da4245fd1a9cc7e519f221600df25aca93bcc5d13ba870c`).

The same run's `check.sh` used the staged files. The Desktop lead
checked `relay.log` and the mixed positive and negative cases in
`desktop_installed_tests.rs`. Three AF09 provider checks, ten
control checks and six image checks passed. The model borrowed
one page without a filesystem handle. It staged the six roles,
including two loads of the same terminal image, and rejected short
or altered transfers before sealing. This covers image delivery
on the host. It does not demonstrate two live PTYs.

The pinned Desktop `verify-visible-argv` output matched
`builddir/port52-visible/record-v1.json`. The new 512-byte
`manager.bin` matched the retained `manager-v1.bin` exactly
(SHA-256 `0036e382511b95dce8243e420259891df5157046b8d645932ab52e2992fb3e38`).

## Seed build and launch order

Aether's `seed.py` checked the 157-entry snapshot against the AF09
digest above. In `seed.log` the writer used 8,074,896 of 8,388,608
bytes and the supervisor used 2,448 of 49,152 bytes. The Desktop lead
confirmed the SHA-256 of the assembled 8,089,798-byte `seed/native-c.bin`
as `e26dba5e693928679b841680d63180a1edc8f8bae905d99f1ecdac7bd46fe242`.

The serial owner must finish both terminal image transfers before
either graphical shell acquires a filesystem view. The supervisor
calls `relay_visible` before `begin_dual` in `development_runtime.rs`.
In `userland/experiments/filesystem-service/query-files.rs`,
`visible_read` rejects outstanding child views, pending operations
or an active ticket. Preserve manager acceptance before terminal
startup and keep the AF09 grants limited to `/pkg` and `/home`.

The structural loader reported 2,031 pages in `seed-engine.log`.
In `admission.sh` and `admission.log`, two kernel host tests passed.
`parseDesktop` accepted the assembled seed envelope and `Upload.seal`
accepted all six staged executables. Neither test ran guest code.
Combined kernel integration, independent candidate review, live
pool import, graphical interaction and shutdown remain open.
