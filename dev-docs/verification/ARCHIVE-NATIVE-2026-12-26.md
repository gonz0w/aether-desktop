# Bounded libarchive comparison, December 26

[Desktop #81](https://github.com/gonz0w/aether-desktop/issues/81)
compares [libarchive 3.7.2-2ubuntu0.9](ARCHIVE-INPUTS-2026-12-26.md)
with the [Go adapters](ARCHIVE-GO-2026-12-26.md) and
[GNU tar](ARCHIVE-TAR-2026-12-26.md) on the
[frozen workload](../decisions/FILE-CANDIDATES-2026-12-26.md#frozen-archive-workload).
The production baseline still has no archive action and no added dependency.

## Boundaries

The [Go test supervisor](../../tests/archive_eval/native_linux_test.go)
starts a fresh [C worker](../../tests/archive_eval/native/worker.c)
for each operation. A four-second context deadline, 250 ms pipe wait
limit and capped pipes bound each launch. Reject diagnostics, nonzero
exit, truncation, surplus output and any metadata disagreement. Wait for
the child before accepting a result. No service remains idle.

- Create validates the [shared policy](ARCHIVE-MANIFEST-2026-12-26.md)
  and actual source lengths before launch. Each record has a one-byte
  name length, four-byte little-endian body length, name and body.
  The worker writes into memory with fixed metadata. Python tarfile
  and zipfile independently compare every reference output to the
  ordered input hashes. Timed creations must match the reference bytes.
- List and extract consume the same strict Go-generated USTAR and
  stored ZIP inputs. Go validates the container layout, methods,
  names, conflicts and declared budgets before native decoding.
  The worker reports its own ordered records. Listing omits bodies.
  Extraction returns bytes that the supervisor hashes and compares
  with the expected manifest. Neither path accepts arbitrary archives.
- Only synthetic regular files enter this test. No filesystem extraction,
  ownership restoration, desktop integration or configuration changes.
  The worker depends on the supervisor's profile checks. Running it alone
  is outside the comparison.

## Reproduce

Use the offline Linux arm64 lab and [matched package procedure](ARCHIVE-INPUTS-2026-12-26.md)
through header and library verification. Allow two CPUs, 3 GiB memory
and 4 GiB private scratch including Go. Use an unprivileged account,
a read-only root, no host mounts and the [pinned tar](ARCHIVE-TAR-2026-12-26.md).
Run from an isolated copy of tests/archive_eval with Go 1.27.2 and
Python 3.12.3. The generated empty config.h belongs only to this test.

```sh
set -eu
export GOTOOLCHAIN=local GOPROXY=off GO111MODULE=off CGO_ENABLED=0
go version
python3 --version
: > native/config.h
lib=/tmp/local/usr/lib/aarch64-linux-gnu
cc -std=c11 -O2 -Wall -Wextra -Werror -I/tmp/local/usr/include native/worker.c -L"$lib" -Wl,-rpath,"$lib" -larchive -o native/worker
ldd native/worker | grep -F "libarchive.so.13 => $lib/libarchive.so.13 "
go vet .
ARCHIVE_NATIVE=1 ARCHIVE_GNU=1 ARCHIVE_CROSSCHECK=1 timeout 60 go test -count=1 -timeout=45s -v .
```

## Findings

All 13 staged source hashes matched. Vet and the combined suite passed
21 top-level tests with 123 subtests and no skips. All eight native
creations passed Python readback. Native listing and extraction agreed
with the original ordered names, sizes and hashes for all eight Go
archives. **The strict Go reader accepted only the two empty native
archives.** The two directions have different results.

- The first run wrongly expected strict Go acceptance for all native
  USTAR outputs. Three nonempty cases failed. The writer ends size and
  modification time with spaces at header offsets 135 and 147. Go
  1.27.2 archive/tar reports unknown format for numeric fields without
  terminal NULs. A diagnostic copy changing just these terminators and
  recalculating header checksums passed strict readback for each case.
  The corrected test checks both refusal and the controlled copy.
  The original bytes still drive independent readback and repeatability.
- Every nonempty native ZIP had stored regular members with flags 8
  and 24 bytes of central extra data per entry. The strict profile
  excludes data descriptors and extras. Neither Go profile was widened.

Counts, sizes, path limits, links, compression, malformed and truncated
inputs, partial replies, output failure and cancellation were exercised.
The worker rejected a damaged ZIP payload. The USTAR digest changed
when a payload byte changed, so the expected manifest remains essential.
Each format also required a blocked worker to be killed and reaped at
a 500 ms deadline. These controls cover the combined adapter. Raw
header and policy refusals occur in Go before the native call.

## Cost and scope

[Raw samples](ARCHIVE-NATIVE-2026-12-26.tsv) include five launches per
cell. Values are median total elapsed / child CPU milliseconds. Total
includes framing or preflight, launch, transfers, wait and result checks.
Fixture generation and independent Python readback are outside the timer.
Startup launches the version check alone. Run time in the TSV covers
the supervised process including pipe transfers. Child CPU excludes
the supervisor.

| Format | Fixture | Encoded bytes | Startup | Create | List | Extract |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| ustar | empty | 1024 | 1.09 / 0.99 | 1.16 / 1.07 | 1.32 / 1.19 | 1.22 / 1.09 |
| ustar | mixed | 3584 | 1.24 / 1.17 | 1.34 / 1.20 | 1.33 / 1.11 | 1.56 / 1.19 |
| ustar | count | 263168 | 1.38 / 1.25 | 1.79 / 1.45 | 2.31 / 1.46 | 2.35 / 1.42 |
| ustar | bytes | 4197376 | 1.31 / 1.19 | 10.48 / 4.37 | 4.88 / 2.86 | 13.33 / 4.58 |
| zip | empty | 22 | 1.28 / 1.12 | 1.26 / 1.12 | 1.26 / 1.14 | 1.34 / 1.18 |
| zip | mixed | 529 | 1.26 / 1.12 | 1.21 / 1.09 | 1.33 / 1.14 | 1.34 / 1.16 |
| zip | count | 42774 | 1.13 / 1.00 | 1.63 / 1.41 | 2.05 / 1.83 | 2.16 / 1.84 |
| zip | bytes | 4194942 | 1.51 / 1.35 | 12.45 / 5.91 | 5.41 / 3.06 | 11.88 / 5.66 |

For four 1 MiB files, extraction ranged from 9.44 to 13.59 ms for
USTAR and 10.39 to 14.11 ms for ZIP. The earlier in-process Go medians
were 1.74 and 2.45 ms, and supervised GNU tar took 7.32 ms for USTAR.
The native trial pays for full input and output buffers, IPC and Go
preflight. These numbers compare implementations with different process
boundaries. They cannot rank bare library throughput.

The worker reserves two 8 MiB buffers plus one probe byte in addition
to library and supervisor storage. Linux child Maxrss ranged from
55900 to 73808 KiB. It includes possible pre-exec memory inherited from
the supervisor. Isolated peak memory and allocator counts are unknown.

Ubuntu 24.04.5 arm64 ran under LinuxKit 6.12.76 with glibc 2.39,
GCC 13.3.0 and GNU ld 2.42. This is Linux test evidence only.
The worker was 72920 bytes. The private shared library added 853976
bytes. The 16 resolved files including that library and the loader
totalled 42931136 bytes by dereferenced file size. The closure included
ACL, nettle, lzma, zstd, lz4, bz2, zlib, XML, ICU data and code, C,
math, C++ and GCC runtimes. This sum describes file sizes, not resident
pages or a proposed Aether package footprint. No cgo or installed package
was needed. The Ubuntu copyright record lists BSD-2-clause as the
upstream default with file-specific entries. Full redistribution and
update review remains open.

**Recommendation for this workload.** Retain the no-action baseline.
Prefer Go for further private destination tests. It already handles both
frozen formats, has lower measured elapsed costs and keeps the same
admission checks without a C worker or extra shared libraries. GNU tar
still needs metadata parsing and lacks ZIP in this comparison. Libarchive
removed no application policy and adds two output compatibility gaps.
Defer a product choice until destination conflicts, overwrite prevention,
cancellation, partial cleanup, installed costs and target behavior are
reviewed. No Aether change is needed for these experiments.
