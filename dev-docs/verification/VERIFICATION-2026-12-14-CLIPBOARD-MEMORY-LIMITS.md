# Clipboard admission under memory-lock limits, December 14, 2026

This [#74](https://github.com/gonz0w/fvwm-x/issues/74) check uses the
production capture child from [PR489](VERIFICATION-2026-12-14-CONTENT-REPRESENTATIONS.md),
unchanged at PR490 `7c05107c257c7e56b4a95cbe2b606fe70e0107bc`.
Only the private test peer, driver and documentation change.

## Results

One unprivileged driver started four fresh children. Each child lowered
and read back both RLIMIT_MEMLOCK bounds before exec. The driver retained
its original unlimited bounds. The independent client advertised the same
three targets with public format-8 patterns totalling 15 bytes. Before
conversion the child must reserve space for each possible full-sized
reply. The combined item is still bounded at 32 KiB.

| Soft and hard limits | Three-format attempt | Subsequent observation in that child |
| --- | --- | --- |
| 98,304 bytes | Mask 7, length 15, item 1, 98,304 locked bytes charged | Clean exit |
| 0 | TARGETS only, no item, zero remaining charges | Clean exit |
| 32,768 bytes | TARGETS only, no item, zero remaining charges | PNG, item 2, mask 2, 32,768 locked bytes charged |
| 65,536 bytes | TARGETS only, no item, zero remaining charges | PNG and URI, item 2, mask 6, 65,536 locked bytes charged |

The negative cases waited beyond the conversion deadline without a
parent request. The producer counted one discovery and no requests for
originals. Status showed no charged items or mapped or locked bytes,
and the first slot was empty. The two smaller successful captures each
consumed the full available lock budget. Item 2 confirms an earlier
reservation retired before reuse. Each child exited normally and emitted
no diagnostic. The driver verifies outcomes and model charges. It does
not observe a particular syscall or error number in the child. The
[owner controls](VERIFICATION-2026-11-01-CONTENT-DEDUP-PINNING.md)
separately observed a real lock refusal and native access boundaries.

## Copy boundary and remaining work

The [child](../../bin/clipboard_capture.c) inspects advertised atom IDs
and refuses the recognized sensitive marker before requesting content.
An absent marker cannot classify unmarked private data. The
[owner](../../libs/content_payload.c) prepares all selected mappings
with per-region lock and dump controls before the
[adapter](../../libs/content_selection.c) enters the first conversion.
The [borrowed property reader](../../libs/FProperty.c) forwards bounded
slices from a transient Xlib reply and wipes the accessible reply before
release. Protected mappings hold the original bytes. The child compares
them in scoped native access. The supervisor, CLI and Form see numeric
descriptors and controls. No decoder, preview cache, file, key or export
path participates in this profile.

These observations do not exclude copies in the X server, other clients
or Xlib internals. Model charges are independent of RSS. No claim about
universal swap or dump exclusion, physical memory erasure or unmarked
password detection follows. Keep installed capture off and controls
metadata-only. #74 remains open for independent protection review,
other platforms and cost qualification. Optional authenticated
persistence still requires key, recovery, migration and backend choices.
#225 still lacks a qualified lock observation.

## Reproduction

Ubuntu 24.04 Linux ARM64 guest, GCC 13.3, 4 KiB pages, UID and EUID
65534, effective capability mask zero. The production executable had
no file capabilities or set-ID bits. No package changes, user display,
sanitizer interception or real clipboard bytes. Compile the
[peer](../../tests/test_clipboard_capture_x.c) against the configured
header and clipboard policy with assertions active. Use the ordinary
production capture child. From the repository root, with a private
artifact directory, run as an unprivileged account.

```sh
python3 -B tests/live_x/clipboard_capture_live.py \
    --probe "$stage/probe" --capture "$stage/capture" \
    --memory-limits --artifacts-dir "$stage/out"
```

This manual mode starts its own Xvfb. An ineligible root or low-limit
profile returns 77. The ordinary capture modes do not select it. The
run completed within the 30-second peer limit. Xvfb emitted nonfatal
keysym warnings. No fixture process remained before the lab stopped.
Source, build and log receipts are in
`builddir/r1-clipboard-memory-limits-20261214` through review.

| SHA-256 input or result | Digest |
| --- | --- |
| Source and driver manifest | `515d4fa77c9e96100edc667be41a09b53c222b99633f9a9c5fff670babe7894f` |
| Peer | `355c94b09ca61fa400d3c268a01d57e5145548206006e9ee37528c2adadc03c7` |
| Production child | `c1559b94fabc3dcf4b5576e5f3c0d893a18d85c226d14d874c2856b7f8941906` |
| Four observations | `eec24f7ed66a7372a1f1a827760b1b909044d81c6de316e20512d85ee2fb322e` |
