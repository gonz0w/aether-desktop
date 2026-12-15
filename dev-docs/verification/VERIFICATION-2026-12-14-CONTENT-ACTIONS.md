# Content actions and slot reuse, December 14, 2026

[CONTENT-01 #63](https://github.com/gonz0w/fvwm-x/issues/63) covers typed
originals, bounded transfer, identity, leases and sensitivity. The four
criteria in the [R1 contract](../decisions/RELEASE-CONTRACTS-2026-10-26.json)
have linked results below. The new action run uses PR489
`93f647497a2d3bb37d0a087c72254afb793fb8a1` unchanged. Only the test
driver, its independent source and documentation change in this batch.
Cam chose to keep controls metadata-only. No Restore, paste or installed
capture is enabled.

## Evidence by criterion

| Criterion | Result and scope |
| --- | --- |
| 1. Identity and admission | [Policy](../../tests/test_content_policy.c) and [native owner](../../tests/test_content_payload.c) check epoch, item, generation, distinct representations, arithmetic, reserve-before-use, domain offsets and publication sizes. [PR489](VERIFICATION-2026-12-14-CONTENT-REPRESENTATIONS.md) adds complete UTF-8, PNG and URI originals under one item limit, separate from presentation. The capture profile reserves no decoded or derived bytes. |
| 2. Lease, replacement, action and callback lifetime | Policy replacement holds both charges, invalidates the old generation and waits for its lease. Native tests cover failed consumers, callback reentry, pause, expiry and replaced comparison continuations. [Independent X delivery](../../tests/test_content_selection_x.c) checks hint mismatch, source loss, scoped reads and delayed cleanup. The [earlier Form checkpoint](VERIFICATION-2026-11-30-NATIVE-CONTROL-CONTINUITY.md) refused a retired callback. The CLI exercise below refused old IDs and a wrong generation against live multi-format rows. |
| 3. Deduplication and pinning | [Native comparisons](VERIFICATION-2026-11-01-CONTENT-DEDUP-PINNING.md) require compatible deadlines and sensitivity and match original domains. [Actual capture](../../tests/test_clipboard_capture_x.c) preserves the pinned survivor across reordered duplicates and refuses a full history before fetching more bytes. The fresh observation after the test lock retained the same item, pin state and deadline. |
| 4. Bounds, late work and teardown | Policy cancellation and replacement reject stale finishes and releases after slot reuse. [Selection qualification](VERIFICATION-2026-12-14-SELECTION.md) covers missing terminals, late replies and owner death. PR489 adds 12 set cases, 13 invalid plans, malformed later INCR, timeout, aggregate overflow, repeated cleanup, expiry and loss. The scoped sanitizer runs below also exercised the repeated native launches, shutdown and slot reuse. |

## Consumer observation

The [driver](../../tests/live_x/clipboard_actions_live.py) runs the real
CLI and native capture child, with the [private typed fixture](../../bin/FvwmPrompt/internal/clipboard/native_view_fixture_test.go)
in place of a logged-in session. Its [independent producer](../../tests/live_x/native_control_continuity_live.py)
uses public bytes on a new private Xvfb. It reports requested targets
and lengths. The CLI sees metadata only. The driver checks the order of
conversions and compares each row with the original total. No endpoint
credentials or payloads were exported in the receipts.

1. The initial text row in slot zero was removed. The same slot then
   held UTF-8/PNG/URI, PNG/URI and UTF-8/PNG/URI in succession. The
   four references were distinct. The final item reused original bytes.
2. Each round refused pin, unpin and remove with the previous identity
   and remove with an incorrect current generation. The CLI returned
   exit 1 and native STALE each time. The current row and its pin state
   survived. Pinning and unpinning the current reference succeeded.
3. Simulated lock blocked listing and removal and hid usage. After the
   fixture restored admission, a fresh four-request observation retained
   the same row. Clear emptied history and the last pin was stale. The
   fixture confirmed a clean child exit.

## Execution and reproduction

Ubuntu 24.04.5 Linux ARM64 guest, GCC 13.3, offline Go 1.27.2,
two CPUs, 3 GiB RAM, no new packages. Source manifests and retained
PR489 products were verified before use. Use the [PR489 recipe](VERIFICATION-2026-12-14-CONTENT-REPRESENTATIONS.md)
for the test binary and capture child. From bin/FvwmPrompt run
`go build -mod=vendor -o "$stage/fvwm-clipboard" ./cmd/fvwmclipboard`.
From the repository root run as an unprivileged account with core dumps
disabled and a 120-second outer deadline.

```sh
python3 -B tests/live_x/clipboard_actions_live.py \
    --clipboard-cli "$stage/fvwm-clipboard" \
    --clipboard-fixture "$stage/clipboard.test" \
    --clipboard-capture "$stage/capture"
```

The separate scoped ASan/UBSan check used the PR489 flags with
`-O1 -fno-omit-frame-pointer -fno-sanitize-recover=all -fsanitize=address,undefined`.
Policy, payload, direct and incremental content transport and actual
capture all exited zero. Fresh instrumented objects included both X
probes, FProperty, FSelection, observer and source policy, native owner,
adapter, child and clipboard policy as applicable. The remaining
configured support archive was uninstrumented. Leak detection was off.
These runs do not prove OS memory protection. Xvfb emitted nonfatal
keysym warnings. A defunct xkbcomp under PID 1 remained before shutdown.
No live fixture remained and Docker confirmed the lab stopped.

Lead receipts under `builddir/r1-content-actions-20261214` include
commands, source bindings, outcomes and the 103 reused archive member
hashes. SHA-256 identifiers follow.

| Input or result | Digest |
| --- | --- |
| 228 Python sources | `0974291c183cdf3587814484c8c66a471b83620074892ec5eed297e780923720` |
| CLI | `e3ce1ec30dcba498d472742b32349c40df3bbcc3be8bc42270c837597139f0a7` |
| Archive member manifest | `bbf20e1d2d080450b749834049077fa651a27abaace4817c5f2cbf5a86229c1c` |
| Five instrumented products | `abf98a40fdc7a076e76241c4fe392271e329bbf6022b52536202c32adebb9017` |

This checkpoint covers the frozen primitive in one Linux profile. It
does not qualify other CPUs or operating systems, the full native release
sanitizer matrix, real lock observations, application interoperability,
decoder or UI copies, persistence, or installed configuration. Keep
those gates with #225, #74, #71, #62 and release qualification.
