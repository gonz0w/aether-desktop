# Local verification recipes

Aether OS x86_64 is the production target. Use Linux only for test
coverage until Aether has equivalent checks. Run verification locally as described
in the [R1 recipe](R1-LOCAL-VERIFICATION.md). Historical platform results and
retired CI inputs remain in [verification](../verification/README.md) and
[history](../history/README.md). Hosted CI and retired BSD profiles are not
required for current qualification.

## Focused host checks

From the repository root with Python 3.11 or newer, run `make test-aether`
for package, stage, client and launch checks or `make test-build` for
incremental build reuse. Both use the [retained runner](../../tools/temper/RETENTION.md)
with separate logs. Inspect the test count and skips. Install Meson with Ninja and a C
compiler on the test host for the build integration cases. A skipped case
leaves that coverage open. Neither target boots a guest. Full discovery
still runs under `make test` and `make verify`.

## Linux test preparation

From the source root, use the approved Go SDK and patched PNG requirements in
[INSTALL](../../INSTALL.md). Disposable Linux jobs can run
`sh dev-docs/ci/linux-go-sdk.sh` and source `builddir/go-sdk-environment.sh`.
Configuration and builds do not fetch a compiler. If the selected PNG package
needs a private build, `sh dev-docs/ci/linux-prepare-png.sh` prepares the pinned
source in a private prefix. The builder must verify vendor backport evidence
when asserting a patched package.

Run the applicable profiles in separate owned directories:

```sh
sh tests/run_on_linux.sh builddir/linux-native
sh tests/run_native_gate.sh --sanitizers builddir/sanitizers
sh tests/run_native_gate.sh --go-clients builddir/go-clients
```

The gates install no system packages. The normal gate builds, tests and stages
into its selected directory. The sanitizer gate exercises instrumented Linux
binaries without staging an install. Record the compiler, SDK, dependency,
execution mode and binary identities. Emulated results do not establish native
CPU or physical hardware coverage. Keep failed logs and identify skipped checks.

The normal Linux gate compares the installed session entry with the
configured template and the staged `fvwm-session` with the Go build output.
To repeat this check on a standard stage, run
`python3 -B tests/check_session_entry.py "$build/install-stage" --build "$build"`.
Without `--build`, the checker still requires a nonempty executable launcher
but cannot establish that it came from the current build. Actual login
picker selection remains a separate check.

The Go client gate checks all six programs, the configured Script
example and the desktop menu adapter before it runs any installed
client. It prints one `go_stage_sha256` record only after all eight
staged files match their build outputs. To repeat the comparison, run
`python3 -B tests/check_go_stage.py "$build" "$build/install-stage"`.
Use the Go client build directory. The comparison covers the selected
tags and leaves unrelated files outside this check.

The PNG consumer verifier keeps built-only and installed observations in
separate fresh evidence directories. It records the transitive loader paths and
installed consumers. See `python3 tools/maintenance/ci_png.py --help` and the
[dependency audit](../DEPENDENCY-AUDIT-2026-10-05.md). A passing dependency
build does not establish a passing sanitizer or release gate.

### QEMU storage preflight

The retired BSD runner used the read-only `qemu_storage.py` preflight and the
[pinned Temper helper](../../tools/temper/STORAGE-GUARD.md) to measure allocated
blocks, deduplicate hard links and enforce aggregate budgets and filesystem
reserves. That runner and its command-line options are retired. The helper and
its unit checks remain available for storage policy work.

Before substantial generated output, record the location, maximum size,
owner and retention trigger in the work item. Measure the complete relevant
generated roots and check free space and active holds. Preserve the existing
source, image, virtual geometry, evidence and per-sink limits. Point-in-time
measurements do not reserve capacity or authorize changes to retained assets.
See the [retention rule](../WORKFLOW.md#current-artifacts-and-retention).
