# R1 settings replies and transport, 2026-12-13

The lead checked [#70](https://github.com/gonz0w/fvwm-x/issues/70)
against PR479 (`8b20550e4`) on LinuxKit ARM64 in the offline two-CPU lab.
Reuse the [file and clipboard audit](VERIFICATION-2026-12-13-FILE-CLIPBOARD-OPERATIONS.md)
and prior settings and session checks within their original scope.

## Cause and correction

A diagnostic copy of the settings driver queried the unchanged desktop.
The single palette query completed. The original `jobs all` sequence
delivered 27 rows through desktop_font, then timed out. The core recorded
`command is too big (1013), limit is 1000`. An independent sender trace
identified desktop_density as the 1013-byte command. Repeating all the
component roles pushed the record past MAX_MODULE_INPUT_TEXT_LEN.
The core disconnects that producer in module_receive_checked. Waiting
longer cannot recover its remaining records.

FvwmDesktop now checks every command in registry order before publishing.
It counts the whole prefix and encoded JSON, preserves literal strings
with `-Echo` and marks reduced records with `"brief":true`. It first omits
the repeated component roles. If necessary it keeps the documented
standalone metadata and state without optional diagnostics. An unencodable
or still oversized record fails the query before any row is sent.
Completion follows the last row. The typed settings query still supplies
full details. No change to core limits, module ABI or configuration syntax.

An initial long omission marker left the escaped application font at
1006 bytes. The shorter marker fits even with the 64-byte token and
distinct maximally escaped saved and effective values. An initial
negative fixture still fit after compaction. Pairing its synthetic
505-byte persistence error with an escaped font now proves that a
later failure suppresses even the otherwise valid first row.

## Focused checks

- Go 1.27.2, vendored and offline. The focused settings regressions,
  vet, ordinary and race tests passed for the affected controller,
  desktopsettings and cmd/fvwmdesktop packages. The Meson input list
  includes both new sources for existing build directories.
- The real X settings driver observed all 38 records with the jobs
  token (two brief), all 12 desktop records with a maximum length
  token (six brief) and the exact application font containing
  `$[desk]`, quotes, angle brackets, ampersand and UTF-8 after restart.
  Each sequence matched the typed fields and completed before the same
  producer's barrier. Further typed queries succeeded.
- The original PR478 file_jobs_live.py ran unchanged against the
  corrected desktop and reused PR479 browser. All eight Slate operations
  and the worker lifetime checks passed using the legacy query. The
  current typed consumer remains covered by PR479.
- The stream driver passed the 4096/1000 byte boundaries, 192-command
  continuation, 32-client cap, slow reader and core backpressure
  isolation, partial deadline and idle subscription. The request driver
  passed fragmented/coalesced input, 96-request continuation, barriers,
  read-only admission, eight pending slots, ID reuse, late replies,
  disconnect and file provider ownership, cancellation and replacement.
- Replayed the existing GCC recipes into an isolated directory with
  ASan, UBSan, no recovery, frame pointers and leak detection. Both
  native C stream/request tests and all three X drivers passed with
  instrumented FvwmMFL and no sanitizer report. Instrumentation covers
  the module and test translation units. Shared libraries, the core
  and the Go helper retain their ordinary builds. This is guest evidence
  only. Native release qualification remains open.
- Rendered FvwmDesktop.1 with Asciidoctor at WARN failure level and
  checked the brief record contract in mandoc output.

Run in a private nested X test environment with the matching workers
and separate artifact directories. Repeat the three MFL drivers with
the instrumented module for the scoped sanitizer check.

```sh
(cd bin/FvwmPrompt &&
    set -- ./internal/desktopcontroller ./internal/desktopsettings ./cmd/fvwmdesktop &&
    go vet "$@" && go test -count=1 "$@" && go test -race -count=1 "$@")
python3 -B tests/live_x/mfl_settings_live.py --fvwm "$B/fvwm3" \
    --mfl "$MFL" --desktop "$DESKTOP" --artifacts-dir "$OUT/settings"
python3 -B tests/live_x/mfl_stream_live.py --fvwm "$B/fvwm3" \
    --mfl "$MFL" --check-timeouts --artifacts-dir "$OUT/stream"
python3 -B tests/live_x/mfl_request_live.py --fvwm "$B/fvwm3" \
    --mfl "$MFL" --artifacts-dir "$OUT/requests"
```

## Evidence retained through review

The lead matched all seven source, test, build definition and manual
hashes and the result hashes in `builddir/r1-settings-echo-20261213`.
The original timeout, first failed unit log, probes and instrumented
build commands are retained there too. Retired the duplicate guest
source and returned the idle lab to its stopped state.

| Input or receipt | SHA-256 |
| --- | --- |
| Seven-file manifest | `442d10f393a71114bd87650803f9e8dd4c51f0adf0ed11c2aff878c6a90ca53e` |
| Reused core | `b8efb45f2308343cefd429c3782b160d47a787a16a6778bbfb33b6b6e1be7f71` |
| Reused MFL | `58ff700accc0786510b3b43712647644b892a3df2039269f0cb8f94e515ec39f` |
| Unchanged desktop | `f218fe47f7290f5a5e968b9f28cfc7f37bf611750d9ea3a8074f5e9e69da2bf5` |
| Corrected desktop | `382986cacdefdc48de8eabb920a8e62c419cfd1007b13cde187695d615f9a78c` |
| Instrumented MFL | `10ce8e6c9f64aea77d27f4ac25ebdad5d9d0fe0ae5b430a708f0008e3bb78bf2` |
| Baseline partial settings | `3f1844ff7f28f74d2c3b6cbc217c96198eef17a66c4c4be3922cb050296a805c` |
| Settings | `48524e05bc21e29e6219a728dae015d49808a684f2545bce459871319a36d519` |
| Instrumented settings | `ed7f848398d4b0abfb14c0a4323aaffdf87adcdd6041d2ea625ab7d6beda1a35` |
| Streams, both runs | `95c326782d41da336c0b279bcf74d52952133a1bccfb33c41ee04b609b1eaddd` |
| Requests | `afd3022c9265c671aad3520b96199278612215cada2b876c3418138d846d020d` |
| Instrumented requests | `a707f872747d5753f786e78b396bee33bc3493c149a171a12102d54ce8b78aec` |
| Original Slate job driver result | `827eefa024858110ac60d6299040cae87ff117f243d9a892e02c26d6f092dea6` |

Keep #70 open for installed schema, example and manual evidence with
#72 installed profiles. The extra `make verify` localization failure
reproduced in PR477 remains recorded. Physical hardware stays flagged
under #222, AMD64 deferred and #43/#80 parked.
