# KEYSTORE-01 cryptography comparison

December 16, 2026 · [#74](https://github.com/gonz0w/fvwm-x/issues/74) ·
[Credential policy](../decisions/KEYSTORE-01-2026-12-16.md#credentials-and-recovery) ·
[Measured samples and input identities](VERIFICATION-2026-12-16-KEYSTORE-CRYPTO.json)

**Defer adoption.** Both implementations produced the same public
passphrase-wrapped bytes in every run. Neither establishes protection
of the memory used during derivation. Keep storage disabled and ordinary
clipboard history independent of KEYSTORE-01. No user input, credential
application or live store was involved.

## What ran

The [C probe](../../tests/keystore_crypto_probe.c) used libsodium 1.0.22.
The [Go probe](../../tests/keystore_crypto_probe.go) used x/crypto v0.57.0.
Each derived 32 bytes with Argon2id v1.3, two passes, 64 MiB, one lane
and a 16-byte salt. Each wrapped 32 public bytes using XChaCha20-Poly1305
with a 24-byte nonce and authenticated context, then verified the original
bytes. The 48-byte result matched across all 36 processes. These fixed
inputs are public test vectors. Never reuse them in storage. The trial
parameters are for comparison only. They do not select the production
cost or claim an [RFC 9106](https://www.rfc-editor.org/rfc/rfc9106.html)
recommended profile.

Every run rejected a wrong wrapping key, changed associated data,
damaged tag, one-byte truncation and input shorter than a tag. Each
also reopened a separate recovery wrapping with its own public key,
nonce and purpose, and rejected the wrong purpose. Only the primary
wrapping was compared byte for byte. This does not exercise enrollment,
password changes, recovery transactions or an on-disk parser.

## Measurements

Three fresh processes per implementation, ordered C/Go, Go/C, C/Go.
The [measurement helper](../../tests/keystore_crypto_measure.c) times
fork through wait, including startup, derivation, wrapping, controls
and exit. CPU sums child user and system times. Each column is a
separate median. RSS is raw wait4 ru_maxrss. Compare within a row
only. These are small guest samples with variable host load.

| Guest | Wall ms C / Go | CPU ms C / Go | Peak RSS C / Go | Binary bytes C / Go |
| --- | ---: | ---: | ---: | ---: |
| Linux ARM64 | 60.0 / 89.4 | 60.0 / 89.6 | 66,488 / 69,912 | 997,992 / 2,666,085 |
| Linux AMD64 | 111.2 / 118.2 | 110.8 / 123.1 | 70,032 / 103,572 | 1,969,216 / 2,896,346 |
| FreeBSD ARM64 | 78.6 / 116.3 | 78.6 / 116.7 | 68,376 / 68,632 | 1,225,752 / 2,578,167 |
| FreeBSD AMD64 | 601.8 / 941.0 | 600.7 / 969.9 | 68,608 / 68,820 | 1,490,160 / 2,823,465 |
| OpenBSD ARM64 | 144.8 / 181.2 | 150.0 / 160.0 | 66,628 / 69,084 | 1,307,912 / 2,760,717 |
| OpenBSD AMD64 | 1049.8 / 1538.2 | 1060.0 / 1350.0 | 66,980 / 69,408 | 1,381,416 / 2,991,130 |

Linux used Ubuntu 24.04.5 containers in a LinuxKit VM. FreeBSD
15.1-RELEASE-p4 and OpenBSD 8.0 used QEMU with HVF on ARM64 and
TCG on AMD64. All AMD64 results are emulated. No native AMD64,
physical hardware, sanitizer or release performance claim follows.
The C median wall time was lower on all six profiles. The measurements cannot
resolve the protection requirement or predict interactive latency.

## What the interfaces establish

| Facility | Observation on both architectures | Disposition for this design |
| --- | --- | --- |
| Ubuntu OpenSSL 3.0.13 | No development header at the checked path. The runtime lists showed neither Argon2id nor XChaCha. | No complete combination demonstrated in these images. |
| FreeBSD OpenSSL 3.5.6 | The default provider listed [Argon2id](https://docs.openssl.org/3.5/man7/EVP_KDF-ARGON2/). No XChaCha listing or checked EVP_AEAD declaration. | A derivation candidate only. No combination executed. |
| OpenBSD LibreSSL 4.4.0 | The [XChaCha API](https://man.openbsd.org/EVP_AEAD_CTX_init.3) linked. The CLI list queries were unavailable. | Wrapping symbol only. Argon2id support remains unverified. |

The two complete lab combinations used the same algorithm suite.
The base library checks examined public interfaces and listings.
An unavailable listing is inconclusive. No weaker fallback or
OS-specific storage format follows.

### Why a successful lock does not qualify a backend

Each unprivileged launcher successfully locked and unlocked one page
and a separate 64 MiB anonymous mapping before the trials. Linux had
no effective capabilities. The BSD test identity inherited the lab
launcher's limits. The [receipts](VERIFICATION-2026-12-16-KEYSTORE-CRYPTO.json)
record the limits, sizes and errno values. They are not desktop defaults.
These mappings were released before either child ran. The previous
4 MiB capture fixture remains a separate experiment.

- **Defer the tested libsodium derivation path.** In the retained
  [1.0.22 source](VERIFICATION-2026-11-01-CONTENT-MEMORY-TARGETS.md),
  follow `pwhash_argon2id.c` into `argon2.c` and `argon2-core.c` in
  `src/libsodium/crypto_pwhash/argon2`. The library allocates its own
  matrix. The raw hash uses `ARGON2_DEFAULT_FLAGS`, zero in `argon2.h`.
  The full workspace wipe in `argon2_free_instance` depends on
  `ARGON2_FLAG_CLEAR_MEMORY`. Neither the caller's output wipe nor
  [locking the caller's buffer](https://doc.libsodium.org/memory_management)
  proves checked locking, dump exclusion and clearing of this workspace.
  Retain [XChaCha wrapping](https://doc.libsodium.org/secret-key_cryptography/aead/chacha20-poly1305/xchacha20-poly1305_construction)
  as a candidate subject to its own copy review.
- **Keep Go as a comparison implementation.** In x/crypto v0.57.0,
  [Argon2](https://pkg.go.dev/golang.org/x/crypto/argon2) allocates
  the block slice inside `initBlocks`. The caller cannot supply a
  protected workspace to `IDKey`. The [AEAD](https://pkg.go.dev/golang.org/x/crypto/chacha20poly1305)
  object, output slices and runtime copies also require accounting.
  Do not route keys or entry through the Go session supervisor.

Next evaluate whether an established native implementation with
[caller allocation callbacks](https://github.com/P-H-C/phc-winner-argon2/blob/master/include/argon2.h)
can enforce lock, dump and wipe requirements before use and on every
failure. Callbacks for the matrix alone leave auxiliary memory and stack
copies to verify. This is a proposed direction, with no library adoption.
The [protected entry proposal](../decisions/KEYSTORE-ENTRY-2026-12-16.md)
has its own trusted input, display and revocation gates.

## Reproduction and limits

Use clean, disposable guests. Build the Go file alone in an isolated
module with Go 1.27.0, x/crypto v0.57.0 and x/sys v0.48.0. Verify module
sums against the receipt. Use the matching GOOS and GOARCH, CGO_ENABLED=0,
`go build -trimpath -mod=readonly -buildvcs=false` and output `go-probe`.
Only the AMD64 builds reported x/sys in the Go binary metadata.
Do not modify the shipped Go modules.

Use the exact per-target static archive and matching headers from the
[earlier SDK builds](VERIFICATION-2026-11-01-CONTENT-MEMORY-TARGETS.md).
Check the retained before and after hashes. Stage the two C sources,
headers under `include`, archive and Go binary together. For these
standalone fixtures create a local config.h containing only `#pragma once`.
Build in that directory and run the helper as a non-root test identity.

```sh
set -eu
ulimit -c 0
flags="-std=c11 -O2 -Wall -Wextra -Werror"
if test "$(uname -s)" = Linux; then flags="$flags -D_GNU_SOURCE"; fi
cc $flags -Iinclude keystore_crypto_probe.c libsodium.a -pthread -o sodium-probe
cc $flags keystore_crypto_measure.c -o measure
GOMAXPROCS=2 ./measure
```

The BSD labs built as root and dropped groups and identity to nobody
before measurement. Linux built and ran as UID 65534.
Use the external guest deadline of 600 seconds. Verify six zero exits
per profile, the exact public output and the alternating sample order.
Check `openssl version`, `openssl list -kdf-algorithms` and
`openssl list -cipher-algorithms` separately. Inspect the base EVP header
and link a reference to `EVP_aead_xchacha20_poly1305()` where declared.
No credential provider or third-party application is required.

The C archive is linked into the probe. Binary sizes include the chosen
build flags and runtime. Loader results, compiler versions, fixture hashes
and samples are in the receipt. Loader addresses are omitted. The
retained SDK costs belong to the
earlier study. No installed size, idle service, full dependency cost,
production startup, secret cleanup, complete store or prompt was measured.
Keep those [acceptance checks](../decisions/CLIPBOARD-PERSISTENCE-2026-12-16.md#what-to-compare-before-selecting-a-backend)
open. No storage backend is selected.
