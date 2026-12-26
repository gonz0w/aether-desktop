# Supervised GNU tar, December 26

[Desktop #81](https://github.com/gonz0w/aether-desktop/issues/81)
compares the [frozen workload](../decisions/FILE-CANDIDATES-2026-12-26.md#frozen-archive-workload)
against the [Go adapters](ARCHIVE-GO-2026-12-26.md). GNU tar can
create the four USTAR fixtures and recover their bytes. **It cannot
supply the required ordered names and lengths alone in this harness.**
Its printed listing is diagnostic. Extraction to stdout concatenates
members and needs an independent source of boundaries. No ZIP support
was credited. The browser remains unchanged.

## Scope and controls

The [Linux test](../../tests/archive_eval/gnu_linux_test.go) runs
/usr/bin/tar directly with only LC_ALL=C, a four-second deadline per
launch, a 250 ms pipe wait limit and at most 4096 bytes of diagnostics.
Any diagnostic, nonzero exit, cancellation or overflow fails the call.
Each child is waited for. No idle process remains between operations.

- Create uses fresh private regular files, NUL-delimited names in
  fixture order, no recursion, USTAR with one-block records, mode
  0600, epoch time and numeric owner and group zero. A fresh launch
  must reproduce the independently checked bytes. Output is capped at
  8 MiB.
- List and extract first apply the [strict USTAR reader](../../tests/archive_eval/ustar.go)
  and [shared limits](ARCHIVE-MANIFEST-2026-12-26.md). List also requires
  a successful GNU listing within 25,856 output bytes. It discards that
  text and returns Go metadata without hashing the bodies.
- Extract uses only stdout, capped at the declared total (at most 4 MiB).
  Split the complete stream at the validated lengths and compare ordered
  SHA-256 manifests. This establishes equality for the known fixtures.
  It cannot independently identify member boundaries or authenticate
  arbitrary input. No filesystem extraction or metadata restoration.

All four GNU outputs passed Python tarfile readback. GNU tar also
recovered all four Go outputs. Encoded sizes matched the Go sizes
of 1024, 3584, 263168 and 4197376 bytes in fixture order. Controls
rejected a link, excess size, bad checksum, truncation, a gzip marker
and oversize input before utility launch. A missing creation source,
a 12-byte output cap on 13 bytes, cancellation and an open empty pipe
at a 500 ms deadline produced no successful partial results. The
deadline test required a signalled, reaped child.

## Measurements

[Raw samples](ARCHIVE-TAR-2026-12-26.tsv) include five fresh launches
per cell. Medians below are microseconds. Startup runs --version with
no fixture input. Total includes command preparation, any Go preflight
and result comparison, excluding fixture setup and Python readback.
Run covers the supervised command including pipe copies and wait.
CPU sums child user and system time. Linux child Maxrss ranged from
36680 to 47712 KiB and tracked the launching process across operations.
It can include pre-exec memory and cannot isolate tar's own peak.

| Fixture | Operation | Total µs | Run µs | Child CPU µs |
| --- | --- | ---: | ---: | ---: |
| empty | startup | 611.4 | 598.4 | 527.0 |
| empty | create | 816.3 | 813.6 | 506.0 |
| empty | list | 610.1 | 602.3 | 457.0 |
| empty | extract | 609.7 | 601.6 | 467.0 |
| mixed | startup | 558.2 | 555.3 | 474.0 |
| mixed | create | 626.9 | 623.4 | 530.0 |
| mixed | list | 773.4 | 756.3 | 470.0 |
| mixed | extract | 722.5 | 696.1 | 500.0 |
| count | startup | 610.2 | 607.0 | 476.0 |
| count | create | 1888.2 | 1874.8 | 1712.0 |
| count | list | 1933.5 | 977.3 | 726.0 |
| count | extract | 1388.8 | 801.0 | 728.0 |
| bytes | startup | 695.8 | 691.6 | 561.0 |
| bytes | create | 11137.2 | 10987.6 | 9593.0 |
| bytes | list | 2403.4 | 2366.7 | 1764.0 |
| bytes | extract | 7321.8 | 5632.3 | 2511.0 |

For the mixed set the 627 µs create median was near the cost of a
fresh launch. Four 1 MiB files took 11.14 ms to create and 7.32 ms to
extract, versus 1.41 and 1.74 ms in the in-memory Go USTAR trial.
The utility pays for process launch, pipes and file reads on creation.
These different boundaries preclude a library-speed comparison.

## Reproduction and remaining evidence

Offline Linux arm64, two-CPU quota, 3 GiB RAM, private 4 GiB tmpfs,
unprivileged user, read-only root and no host mounts. Ubuntu tar
1.35+dfsg-3ubuntu0.4 reports GNU tar 1.35, GPLv3 or later. The
472600-byte binary has SHA-256
`241a4105e9efc361cbb54aa314b7449540f85bd1d97637b4db2dae6191033dc5`.
Observed dynamic dependencies include libacl, libselinux, libc,
libpcre2-8 and the arm64 loader. Go 1.27.2 and Python 3.12.3 were
test inputs. From tests/archive_eval run

```sh
set -eu
export GOTOOLCHAIN=local GOPROXY=off GO111MODULE=off CGO_ENABLED=0
go version
python3 --version
go vet .
ARCHIVE_GNU=1 ARCHIVE_CROSSCHECK=1 timeout 60 go test -count=1 -timeout=30s -v .
```

All eleven staged source hashes matched. Vet, 18 top-level tests
and 113 subtests passed. The inventory also found no installed
libarchive13t64 in this lab. The next comparison needs matching
development headers and runtime. Keep private destination tests,
complete deployment costs, licensing review, Aether qualification and
product decisions open. This experiment needs no OS change.
