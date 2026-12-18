# R1 local verification and review

Use this recipe for CI-01 (#17) and when assembling the evidence for #5
and #79. The [support register](../SUPPORT.md) identifies required profiles
and the [release contract](../decisions/RELEASE-PLAN-2026-10-26.md) owns
acceptance. Use one clean, reviewed candidate and a fresh evidence
directory for each combined checkpoint.

## Freeze the inputs

From the clean checkout, set `run` to a new private output directory
outside the source archive. Record the full commit and tree and keep
one epoch for all candidate jobs.

```sh
umask 077
mkdir "$run"
candidate=$(git rev-parse HEAD)
git status --porcelain
git log -1 --format='%H%n%T%n%B' "$candidate" > "$run/source-identity.txt"
epoch=$(git show -s --format=%ct "$candidate")
python3 tools/maintenance/source.py archive --ref "$candidate" \
    --epoch "$epoch" --output "$run/distribution"
git archive --format=tar.gz "$candidate" > "$run/verification-source.tgz"
```

Require an empty status listing before freezing. The distribution archive
and its `archive.json` belong to the offline source qualification. Use the
separate Git archive for QEMU jobs that need the committed developer
recipes and pin files. Record SHA-256 for the exact archive and script
bytes used by each job.

Use the release, compiler, package and X prerequisites in
[SUPPORT](../SUPPORT.md) and [INSTALL](../../INSTALL.md).
Stage installed outputs privately. Record architecture, acceleration,
compiler, SDK, effective features, installed paths and binary hashes.
Emulated results keep their execution labels.

## Run the Linux development profiles

On each selected Linux host, use the admitted Go SDK and patched PNG
environment from the [Linux preparation recipe](README.md). Run the
standard and Go-client profiles in separate owned build directories:

```sh
sh tests/run_on_linux.sh "$run/linux-standard"
sh tests/run_native_gate.sh --go-clients "$run/linux-go"
```

Set the selected compiler in the environment and use isolated directories
for GCC and Clang. Run `sh tests/run_on_linux.sh --sanitizers "$run/linux-sanitizers"`
on the required native CPU. Keep native sanitizer results distinct from
VM-enabled or emulated profiles.

## Qualify the Aether OS candidate

Use the [installed session checks](../decisions/AETHER-DESKTOP-2026-12-18.md#delivery-across-the-two-repositories)
on x86_64 Aether OS. Record the QEMU image, package manifest, X.Org and Go
versions, visible input and recovery observations alongside #52 and #5.
Keep this gate open until the target is available. Use the same candidate
for feature, package, manual, standards and resource checks. Record physical
hardware and toolkit results separately.

## Compose and review the receipts

For each row record the issue, exact command and exit status, source and
artifact identities, environment, result, and evidence path. Use
**passed**, **failed**, **skipped**, **unavailable**, or **not applicable**.
For a reused result cite the old revision and show why the relevant files,
toolchain and conditions still apply. Use staged hashes for installed
execution. Build-path hashes describe a different artifact when install
fixups change it.

Keep failed output, partial results and unavailable reasons with the
affected gate. A later pass links the original failure and the correction.
Use the [artifact retention rules](../WORKFLOW.md#current-artifacts-and-retention)
for the compact handoff. Physical #222 evidence stays with its issue.

Create signed author-DCO commits using `git commit -S -s`. Attach the
source-bound results to the PR and obtain a separate review against the
exact head. Verify the canonical merge tree and signature. Reconcile tracker,
GitHub issue/milestone and Project Status together using the
[review workflow](../GITHUB-WORKFLOW.md) and
[contribution instructions](../../CONTRIBUTING.md). CI-01 delivers this
recipe. #5 and #79 own the candidate acceptance and maintainer verdict.
