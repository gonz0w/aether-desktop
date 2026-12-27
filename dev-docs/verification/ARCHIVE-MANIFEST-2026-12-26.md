# Archive comparison inputs

[Desktop #81](https://github.com/gonz0w/aether-desktop/issues/81)
starts with a [shared comparison](../decisions/FILE-CANDIDATES-2026-12-26.md).
The [test fixture](../../tests/archive_eval/workload_test.go) supplies
fresh readers and a stable order for each candidate.

| Input | Files | Total bytes | Purpose |
| --- | ---: | ---: | --- |
| empty | 0 | 0 | Distinguish an empty set from an error |
| mixed | 3 | 13 | Preserve a nested name with a space, an empty dotfile and binary content in input order |
| count | 256 | 256 | Reach the entry cap with distinct one-byte payloads |
| bytes | 4 | 4,194,304 | Reach both per-file and total byte caps |

## Comparison environment

The offline Linux ARM64 lab used Go 1.27.2 with cgo disabled, two CPUs
and 3 GiB RAM. The image was fvwm-x-local/text-atspi:20261129-ready.
CPU execution mode was unverified. GNU tar 1.35 was available from
1.35+dfsg-3ubuntu0.4. No zip, unzip or bsdtar executable was found.

The cached ARM64 package libarchive13t64 3.7.2-2ubuntu0.9 had SHA-256
`957be45cc63f6c43e83be561c42bca9d41f11301376fa7b82279eca17935cc72`.
Its control record lists 904 KiB installed and direct requirements on
libacl1, libbz2-1.0, libc6, liblz4-1, liblzma5, libnettle8t64, libxml2,
libzstd1 and zlib1g. These are declared dependencies. Full closure,
incremental cost and actual loaded libraries remain unmeasured.
The package was inspected without installing or loading it.

## Scope

No decoder or filesystem operation ran. Each adapter must separately
validate format and metadata, enforce stream limits before allocating,
and demonstrate cancellation and cleanup. This check cannot establish
safe extraction, utility suitability or installed browser behavior.

## Policy checks

The [manifest builder](../../tests/archive_eval/manifest.go) accepts at
most 256 regular files and validates all supplied metadata before reading
any body. Each relative path has at most 100 bytes and eight components.
Components allow ASCII letters, digits, dots, dashes, underscores and
interior spaces. Refuse empty components, dot and dot-dot components,
duplicates and paths that would require a regular file to be a directory.
This is a case-sensitive synthetic profile.

A body may declare at most 1 MiB. The total may not exceed 4 MiB. Supply
an independent reader per entry. The builder checks the actual length,
probes one byte past the declaration, and returns ordered names, sizes
and SHA-256 digests only on complete success. With a streaming reader,
an adapter must cap entry count and bytes as it decodes. It cannot
retain several readers backed by the same advancing stream.

The [tests](../../tests/archive_eval/manifest_test.go) cover size and
count boundaries, integer extremes, bad paths, links, duplicate and
ancestor conflicts in both orders, cancellation, truncation, excess
bytes, read errors and repeated empty reads. Checks between reads
cannot interrupt a blocking call. Failure discards even earlier records.

Go vet and seven top-level tests with 42 subtests passed. Staged sources
matched the checkout. To repeat from tests/archive_eval in the offline lab
use the following commands.

```sh
set -eu
export GOTOOLCHAIN=local GOPROXY=off GO111MODULE=off CGO_ENABLED=0
go vet .
timeout 60 go test -count=1 -timeout=30s -v .
```
