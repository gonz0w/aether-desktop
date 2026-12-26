# Clipboard actions awaiting acknowledgment, December 26, 2026

[Desktop #62](https://github.com/gonz0w/aether-desktop/issues/62) and
[#71](https://github.com/gonz0w/aether-desktop/issues/71) remain open.
The PR562–565 checkpoint used Desktop `9cd689ba1` with the two fixture
changes in this report's commit. The production binaries were unchanged
during the walkthrough.

## Results

The [private fixture](../../bin/FvwmPrompt/internal/clipboard/native_view_fixture_test.go)
held one Pin acknowledgment after the native owner applied the change and
the fixture released its mutex. The wait expires after three seconds.
The [driver](../../tests/live_x/native_control_continuity_live.py)
inspected the pending Form through direct AT-SPI queries and released
the reply. The owner and the replacement row then both reported pinned.

| Linux profile | Pending button | Evidence SHA-256 prefix |
| --- | --- | --- |
| Slate dark | Close (Esc) | `7a111a34a9fc` |
| Dune light | Close (Esc) | `20223307e837` |
| Classic large | Close (Esc) | `c6a99df7342d` |

Product inspection found the unconfirmed outcome and Close legible,
without overlapping controls. No Refresh or item actions appeared.
The small unrelated window title was truncated. The other 15 captures
matched the [previous walkthrough](CLIPBOARD-FOCUS-2026-12-26.md)
byte for byte. AT-SPI warned that its cache was unavailable. Direct
queries passed. No external screen reader was tested.

Mixed-format owner checks passed slot reuse with masks 7, 6 and 7,
stale references, blocked metadata, clear and clean exit. Race checks
passed in four Go packages. Asciidoctor rendered both manuals with
the updated pending and output failure guidance.

The live pending check observed Pin and allowed it to complete. Tests
in Go covered late completion after closing or replacing a window,
refused Refresh during all four actions, duplicate references, and
uncertain responses versus failed CLI output. No installed capture,
physical seat lock or Aether qualification is claimed. Keep the installed
pin at `2e33218b`. Native dependencies remain [Aether #465](https://github.com/gonz0w/Aether/issues/465)
and [#467](https://github.com/gonz0w/Aether/issues/467).

## Reproduction

Use the [previous build and walkthrough](CLIPBOARD-FOCUS-2026-12-26.md#evidence-and-scope)
with the same offline ARM64 image, two CPUs, 3 GiB RAM, build directory
`out62` and source root `/tmp/s62`. Build the Go fixture after applying
the changes. Run the mixed-format and three-profile commands with
`--artifacts-dir evidence/shared` for the latter. From the source root run

```sh
GORACE=atexit_sleep_ms=0 go -C bin/FvwmPrompt test -race -count=1 -mod=vendor \
  -run '^Test(Clipboard|HistoryReplyMode|OwnerRefuses|OwnerConfirmed|LockedItemSuccess|RepliesBind|Page|StaleAction|UncertainMutation|List|Metadata|RejectedArguments|ActionOutputFailure|ClearOutcomeNeedsReply|ConfiguredPage)' \
  ./internal/clipboard ./internal/sessionservice ./internal/desktopcontroller ./cmd/fvwmclipboard
asciidoctor -b manpage -D evidence doc/FvwmDesktop.adoc doc/fvwm-clipboard.adoc
```

The lead exported 5 MiB under `builddir/pending62`. Seven binary hashes
and both test source hashes verified. SHA-256 prefixes were `932dd5a6710b`
for FvwmDesktop, `51bfc96102ef` for fvwm-clipboard, `0fdf86733a5f` for
the fixture executable and `d98e3e03828c` for the walkthrough.
