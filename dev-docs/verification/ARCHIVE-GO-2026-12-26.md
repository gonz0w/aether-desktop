# Go archive comparison, December 26

Desktop [#81](https://github.com/gonz0w/aether-desktop/issues/81)
tests the [frozen workload](../decisions/FILE-CANDIDATES-2026-12-26.md#frozen-archive-workload)
in isolation. The browser still has no archive action. All data is
synthetic and stays in memory. No installed package or OS change.

## What the adapters accept

The [shared policy](ARCHIVE-MANIFEST-2026-12-26.md) validates all names,
file and parent conflicts, counts and declared sizes before copying bodies.
Both [adapters](../../tests/archive_eval/adapter.go) cap encoded input and
output at 8 MiB. Listing reports ordered names and sizes. Extraction
streams into SHA-256 sinks and compares the full ordered manifest.
Creation fixes metadata and requires repeatable bytes per adapter.
No ownership, permissions or timestamps are restored.

- [USTAR](../../tests/archive_eval/ustar.go) requires explicit regular
  headers, a single name field, zero body padding and exactly two final
  zero blocks. Check raw types before Go can consume extensions. A
  same-length body change passes the header checksum. Comparison with
  the expected digest detects it.
- [ZIP Store](../../tests/archive_eval/zip.go) checks the end record
  and count before opening the directory, then requires matching local
  and central data with contiguous members. No compression, encryption,
  descriptors, extras or comments. Creation buffers one bounded body
  for its CRC. Extraction verifies even an advertised zero CRC. Listing
  does not prove integrity.

These narrow readers need not accept arbitrary output from other tools.
[Independent Python readback](../../tests/archive_eval/readback.py)
receives only generated positive fixtures via stdin. It checks the same
names, sizes, order and hashes with tarfile and zipfile.

## Reproduction

Use the offline Linux arm64 lab with two CPUs, 3 GiB RAM, 4 GiB scratch,
no mounts, Go 1.27.2 and Python 3.12.3. From tests/archive_eval run

```sh
set -eu
export GOTOOLCHAIN=local GOPROXY=off GO111MODULE=off CGO_ENABLED=0
go version
python3 --version
go vet .
ARCHIVE_CROSSCHECK=1 timeout 60 go test -count=1 -timeout=30s -v .
timeout 100 go test -run '^$' -bench '^BenchmarkArchive$' -benchmem -benchtime=10x -count=5 -timeout=90s .
```

An early copy caught an unfinished ZIP test at EOF during vet.
After restaging the completed sources, all ten file hashes matched,
vet passed, and 16 top-level tests with 109 subtests passed. All eight
generated archives matched independent readback. Refusals cover malformed
headers, unsupported members, inconsistent lengths, conflicts, truncation,
output errors and limit violations. Cooperative cancellation discards
partial results. A separate test blocks each creator in a source read,
checks entry into that read and requires supervisor termination and reap
at a one-second deadline. This tests the harness only.

## Measurements

[Raw samples](ARCHIVE-GO-2026-12-26.tsv) record five batches of ten
operations per cell. The table shows median microseconds per operation
and median allocated bytes per operation in the same order. Fixture
generation and independent verification are outside the timed section.
The lab used a two-CPU quota. Go reported parallelism 18. These are
in-process costs including validation. Allocations include buffer growth
and are cumulative, not a peak memory measurement.

| Format | Input | Encoded bytes | Create µs | List µs | Extract µs | Allocated bytes, create / list / extract |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| ustar | empty | 1024 | 8.76 | 0.42 | 2.47 | 35288 / 0 / 32768 |
| ustar | mixed | 3584 | 16.16 | 8.93 | 10.58 | 41760 / 4899 / 38531 |
| ustar | count | 263168 | 438.61 | 659.85 | 694.95 | 1124115 / 341076 / 447562 |
| ustar | bytes | 4197376 | 1408.34 | 14.78 | 1744.25 | 10479555 / 6035 / 39955 |
| zip | empty | 22 | 12.23 | 3.22 | 3.75 | 37104 / 4712 / 37480 |
| zip | mixed | 337 | 16.86 | 3.64 | 7.42 | 38960 / 6584 / 40504 |
| zip | count | 26390 | 148.66 | 101.10 | 181.10 | 253776 / 155384 / 286456 |
| zip | bytes | 4194686 | 2865.81 | 4.78 | 2450.13 | 11634721 / 7696 / 42000 |

For 256 one-byte files ZIP took about one tenth the space of USTAR
and less time for each operation. With four 1 MiB files USTAR creation
took about half the time of ZIP creation. The ZIP path also buffers
bodies and computes CRCs. These figures compare the specific adapters.
They do not predict Aether performance.

Keep #81 open for GNU tar and libarchive comparisons, startup and
end-to-end costs, CPU, peak memory, idle work, build and installed
closure, licensing and integration review. Private filesystem conflict,
overwrite, cancellation and cleanup checks remain separate. No product
choice or native qualification follows from these results.
