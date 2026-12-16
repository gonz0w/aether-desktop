# Optional encrypted clipboard storage

**Architecture, credentials and saved retention approved, December 16, 2026.**
Cam selected [KEYSTORE-01](KEYSTORE-01-2026-12-16.md) for key custody
and authorized operations. The clipboard is the first consumer. STORE-01
owns the encrypted records and recovery under the same
[#74 work record](../PROJECT-TRACKER.md#r1-clipboard-persistence-and-keys--74).
No installed feature, credential prompt or dependency changes here.

## What stays in the session

Keep the [capture defaults](CLIPBOARD-PRIMITIVES-2026-10-06.md).
Persistence starts off. Copying, pinning, enabling storage and unlocking
it never write existing history to disk. Capture uses CLIPBOARD only.
Reject recognized sensitive items before fetching their contents.
An application can omit the password hint, so any item may be private.

Ordinary history ends at logout. Its shared ten-minute window can expire
soon after a copy. Neither pinning nor saving restarts that clock. During
desktop lock or uncertain state, pause capture and block access. Keep
existing session items subject to their original expiry. Require
[verified desktop state](https://github.com/gonz0w/fvwm-x/issues/225)
before resuming. Installed capture remains off pending that work and
installed acceptance. Keep [today's controls](../../doc/fvwm-clipboard.adoc)
metadata-only. Saving grants no permission to restore, paste or export.

## Saved item retention

Cam chose explicit saves with **a user-selected expiry for each save**.
This replaces the suggestion to keep saved copies until removed. An item
can survive logout only through that deadline. Copying or pinning never
saves it. Refuse a missing, invalid or elapsed expiry. The session
original stays on its existing clock. Clearing either collection affects
only that collection.

Give saved items their own **32 items, 1 MiB total encoded originals,
32 KiB per item** across all formats. At capacity, automatically remove
the oldest saved item on a successful save. This replaces the proposed
full-store refusal. Count by successful save order, independent of
capture time, access, pins and expiry order.

Every time the user disables storage, ask whether to **keep or delete**
the saved items. This replaces automatic retention on disable. Keeping
relocks the store and preserves the encrypted file with its deadlines.
Deleting requires a clear destructive choice for this store only.
Revoke access and recheck the target before removal. Explain
the deletion limits below. Cancellation leaves the setting and contents
unchanged. A failed or uncertain deletion must be reported as such.
Disabling storage never changes the user's OS login or other stores.

Apply the [approved credential and recovery policy](KEYSTORE-01-2026-12-16.md#credentials-and-recovery)
to any saved items. A dedicated keystore passphrase authorizes optional
storage independently of the OS login password. Do not collect OS login
credentials or fall back to third-party applications. If authorization
fails, keep the store closed and preserve it. A normal passphrase change
requires the current passphrase. Setup offers a store-specific offline
recovery key to set a new passphrase. If both are lost, require a confirmed
reset of that store.

## Implementation and acceptance checks

Keep saved items separate from session history. Identify the destination
and lifetime before saving. Check the exact live item and generation,
eligibility, expiry, capacity and both unlock states before committing.
Refuse stale or incomplete requests. Never queue a save for later unlock.
Preserve the original UTF-8, PNG and literal URI representations together.
Do not decode images or follow links. Account for simultaneous session,
save and replacement costs separately.

Authenticate save order and expiry inside the encrypted snapshot. On
opening, filter expired items before exposing even a count. While locked,
disabled or offline, expiry still runs. Never unlock the store to purge
items. Remove expired ciphertext from the live snapshot at the next
authorized rewrite. Refuse access if expiry cannot be established.
Specify clock rollback, restart and overflow handling before adoption.
An older valid snapshot can be replayed, as discussed below.

Discard expired entries before choosing a live victim. Validate a new
item before eviction and commit both changes in one replacement. At
32 items of 32 KiB each, both limits are reached together. Verify these
cases with synthetic data before enabling storage.

| Situation | Required result |
| --- | --- |
| The original expires while authorization is pending | Refuse the save. No eviction. |
| The oldest save was read most recently and a later save expires first | Evict the oldest live save if all 32 are still live. Otherwise use the expired slot first. |
| An oversized save or a pre-commit failure at capacity | Keep every prior live save. |
| A saved deadline passes during lock, logout or disable with keep | Hide the expired item on return. Never restart its lifetime. |
| Disable, re-enable, then disable again | Ask both times. Verify keep, delete, cancellation, a changed target and an interrupted delete. |

Coordinate relock and commit so a cancelled write cannot publish later.
If replacement already happened, preserve its outcome for reconciliation
after unlock. A credential binding and a file can change independently.
Exercise interruption on both sides of the replacement and verify which
binding can open the committed file before cleanup. Never treat an
unreadable store as a first run.

## File and recovery requirements

Use one versioned, authenticated snapshot in a private owned directory.
Validate ownership, permissions and file type through trusted directory
descriptors. Refuse links, unsafe paths and conflicting writers. Bound
file size, format, lengths and key derivation costs before expensive work.
Authenticate the public header, including version, algorithm, nonce
binding and any derivation parameters. Encrypt item boundaries, formats,
metadata and payloads.
Expose no item until the entire snapshot authenticates and validates.
Exclude plaintext staging files, journals, thumbnails and search indexes.

Write only an exclusive private encrypted temporary file in the same
directory. Sync and verify it before atomic replacement, then sync the
directory. Preserve the old file on failure before replacement. After an
uncertain commit, report uncertainty and reopen the committed name for
verification before further changes. Never promote an abandoned temporary
file automatically. Apply this rule to saved item removal, key changes
and migration. For reset, verify the target again, discard only that
file and confirm directory sync before reporting success.

Start with no imports. Reject unknown versions without altering the file.
Any future migration needs an explicit request, a supported authenticated
source and verified replacement. Wrong credentials, tampering and truncation
must leave the store closed and intact. Never fall back to plaintext.

The file can reveal existence, size and update times. An older valid file
can be replayed. Rotating credentials cannot revoke old copies.
Removal cannot promise physical
erasure from SSDs, journals, backups or snapshots. This protects stored
content within those limits. X11 peers, compromised input and inspection
of a running unlocked process remain outside that protection.

## What to compare before selecting a backend

The [allocator comparison](CONTENT-ALLOCATOR-COMPARISON-2026-11-01.md)
retained native mappings. It settled no encryption choice. Start the
comparison with a single authenticated snapshot to bound recovery work
and avoid multiple independently replaceable records. Measure the cost
of rewriting it on each change.

- Evaluate libsodium [XChaCha20-Poly1305](https://doc.libsodium.org/secret-key_cryptography/aead/chacha20-poly1305/xchacha20-poly1305_construction)
  with a fresh random nonce per write. Compare password derivation only
  if the chosen design needs it. For example, libsodium's interactive
  [Argon2id baseline](https://doc.libsodium.org/password_hashing/default_phf)
  uses 64 MiB. The [capture lab](../verification/VERIFICATION-2026-12-15-CLIPBOARD-PRODUCTION-PROTECTION.md)
  allowed 4 MiB of locked memory. These measure different resources.
  Neither establishes whether derivation scratch is protected.
  [Guarded allocation](https://doc.libsodium.org/memory_management)
  can succeed when locking fails. Require checked protection.
- Check available C libraries per target. [OpenSSL added Argon2 in 3.2](https://docs.openssl.org/3.2/man7/EVP_KDF-ARGON2/).
  [OpenBSD exposes XChaCha20-Poly1305](https://man.openbsd.org/EVP_AEAD_CTX_init.3).
  Verify a complete interoperable suite and packaging on each profile.
- Compare Go [Argon2id](https://pkg.go.dev/golang.org/x/crypto/argon2)
  and [authenticated encryption](https://pkg.go.dev/golang.org/x/crypto/chacha20poly1305).
  Account for managed copies and [failed decryption output](https://pkg.go.dev/crypto/cipher#AEAD).
  Keep original bytes with the [native payload owner](CONTENT-PAYLOAD-OWNER-2026-11-01.md)
  and keys inside KEYSTORE-01.

Before adoption, fix numeric limits for stored data, keys, input, scratch,
concurrent allocations and work. Audit every copy, including library
workspace. Require locking, dump exclusion and wiping for protected bytes
or refuse the feature. Keep derivation and file I/O off the WM loop.
No custom cryptography, automatic dependency or weaker fallback.

Require separate key lifecycle review and repeated comparison on Linux,
FreeBSD and OpenBSD for AMD64 and ARM64. Record native, emulated and
unavailable results separately. Compare identical workloads for startup,
latency, CPU, RSS, idle work, integration complexity and direct, transitive,
build, runtime and install costs. Exercise lock races, refusal, corrupt
input, wrong keys, full disks, interrupted writes, rotation, reset,
migration refusal and cleanup with synthetic data. Prior
[regional dump evidence](../verification/VERIFICATION-2026-12-15-CLIPBOARD-REGIONS.md)
covers the tested mappings only.
