# Private archive destinations, December 26

[Desktop #81](https://github.com/gonz0w/aether-desktop/issues/81)
follows the [bounded comparison](ARCHIVE-NATIVE-2026-12-26.md) with
a [Linux test fixture](../../tests/archive_eval/destination_linux_test.go).
Only synthetic inputs written by the [Go adapters](ARCHIVE-GO-2026-12-26.md)
enter the fixture. The parent is a new test-owned 0700 directory on
private tmpfs with a single writer and a fixed destination name.

## Observations

| Cases | Result |
| --- | --- |
| Four workloads in USTAR and ZIP Store | All eight passed. Disk contents matched expected SHA-256 digests and lengths. Walking the tree confirmed exactly the expected regular files and directories with modes 0600 and 0700. |
| Existing file, empty directory or symlink | All three exclusive directory creations failed with an existing-name error. The original inode remained. File contents, empty directory and link target were preserved. |
| Cancellation and source read failure in each format | The first file held 1 MiB and the second held 32768 bytes at interruption. Both files and their created directories were removed. |
| Wrong expected digest in each format | The second file failed verification after close. Rollback removed the result tree. |
| Extra file introduced by the fixture in each format | Rollback removed owned files and their subdirectory. The extra file remained and both the original read error and the nonempty-directory error reached the caller. |

Each case checked an unrelated sentinel. The helper validates all declared
members against a known manifest before creating the destination. It
uses os.Root, exclusive file creation and a reverse list of successful
creations. Cleanup never recursively removes an unknown subtree.

These checks rely on the private, single-writer assumption. Files are
visible inside the private parent while copying. The tests establish
neither atomic publication nor cleanup after process death. They do
not address shared directories, replacement races, arbitrary user
names, real storage faults or installed Aether filesystem semantics.
Keep the browser unchanged pending the R1 product decision.

## Reproduction

Use an isolated copy of tests/archive_eval in the same offline Linux
arm64 image as the [input probe](ARCHIVE-INPUTS-2026-12-26.md), with
two CPUs, 3 GiB RAM, 4 GiB private scratch, no host mounts, read-only
root and an unprivileged account. No native archive library is needed.

```sh
set -eu
export GOTOOLCHAIN=local GOPROXY=off GO111MODULE=off CGO_ENABLED=0
go version
go vet .
timeout 60 go test -count=1 -timeout=30s -v -run '^TestDestination' .
```

Go 1.27.2 vet passed. Three focused tests with 19 subtests passed.
All 13 staged Go and Python source hashes matched. This checkpoint
did not repeat the process benchmarks or native library runs.
