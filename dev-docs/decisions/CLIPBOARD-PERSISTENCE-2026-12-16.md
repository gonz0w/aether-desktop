# Optional encrypted clipboard storage

**Architecture approved, storage policy proposed, December 16, 2026.**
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

## Proposed choices

Cam has yet to select the retention, credential and recovery policies.
The sections below describe one design to compare.

| Decision | Recommendation | Consequence |
| --- | --- | --- |
| Which items survive logout? | Save one eligible item only on an explicit request. Retain that copy until removed or cleared. | A missed secret hint cannot cause an automatic disk write. Automatic storage through the original expiry would often provide little time to reopen an item. |
| Who unlocks storage? | The user enters a separate passphrase. Start locked after every restart and relock when the desktop locks or its state becomes unknown. | More prompts than retaining a session key. Desktop authentication alone cannot open saved items. No keyring or login secret is needed. |
| What if the user forgets it? | Require the old passphrase for a change. Offer a separate confirmed destructive reset for loss. | No escrow or second recovery credential. Loss means the saved contents cannot be recovered through FVWM-X. |

## Proposed behavior

Keep saved items separate from session history. Identify the destination
and lifetime before saving. Check the exact live item and generation,
eligibility, expiry, capacity and both unlock states before committing.
Refuse stale or incomplete requests. Never queue a save for later unlock.
Preserve the original UTF-8, PNG and literal URI representations together.
Do not decode images or follow links. For comparison, cap a saved snapshot
at 32 items, 1 MiB of originals and 32 KiB per item across formats.
Refuse a full store without evicting another saved item. Account for
simultaneous session, save and replacement costs separately.
Give session and saved removal and clear operations distinct scopes.
Disabling storage relocks it and leaves the encrypted file intact.
Explain how to discard it separately.

If selected, deliver a passphrase to KEYSTORE-01 only through a
separately reviewed input path. Keep it out of arguments, environment,
configuration, logs, clipboard, ordinary command channels and Go or Lua
heaps. Wipe input after derivation, failure or cancellation. Keep only
the working key for the unlocked interval. On manual relock, desktop
lock, loss of trusted state, service loss or logout, revoke access and
invalidate outstanding requests. Discard decrypted views and wipe keys
and scratch. Report unconfirmed cleanup honestly. Reject late unlock
results even if the desktop has since unlocked again. Order relock and
commit so a cancelled write cannot publish later. If replacement already
happened, preserve its outcome for reconciliation after unlock.

For a passphrase change, have KEYSTORE-01 authenticate the current
snapshot with the old credential and encrypt the replacement with a
fresh salt and new key. STORE-01 requests verification from KEYSTORE-01
before committing. Keep the old file usable with the old credential until
replacement succeeds. Scope rotation and reset to the intended store.
No silent reset on authentication failure. A separate reset must identify
the store, warn of permanent loss and require confirmation before discard.
Never treat an unreadable store as a first run.

## File and recovery requirements

Use one versioned, authenticated snapshot in a private owned directory.
Validate ownership, permissions and file type through trusted directory
descriptors. Refuse links, unsafe paths and conflicting writers. Bound
file size, format, lengths and key derivation costs before expensive work.
Authenticate the public header, including version, algorithm, cost, salt
and nonce binding. Encrypt item boundaries, formats, metadata and payloads.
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
can be replayed. A copied file permits offline passphrase guesses. Changing
the passphrase cannot revoke old copies. Removal cannot promise physical
erasure from SSDs, journals, backups or snapshots. This protects stored
content within those limits. X11 peers, compromised input and inspection
of a running unlocked process remain outside that protection.

## What to compare before selecting a backend

The [allocator comparison](CONTENT-ALLOCATOR-COMPARISON-2026-11-01.md)
retained native mappings. It settled no encryption choice. Start the
comparison with a single authenticated snapshot to bound recovery work
and avoid multiple independently replaceable records. Measure the cost
of rewriting it on each change.

- Evaluate libsodium [Argon2id](https://doc.libsodium.org/password_hashing/default_phf)
  and [XChaCha20-Poly1305](https://doc.libsodium.org/secret-key_cryptography/aead/chacha20-poly1305/xchacha20-poly1305_construction)
  with a fresh random nonce per write. Its interactive derivation baseline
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
