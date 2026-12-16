# Clipboard regional core exclusion, December 15, 2026

**All six guests included the ordinary page and excluded the protected
page.** Each kernel wrote a local ELF core from a nonroot process.
All six supervisors confirmed SIGABRT. Each guest checked the file,
removed it and reported removal of its temporary working directory.
No clipboard contents, core files or page addresses were exported.

| Guest | Execution | Core bytes | Ordinary bytes verified | Protected bytes stored |
| --- | --- | ---: | ---: | ---: |
| Ubuntu 24.04.5 ARM64 | LinuxKit VM | 401,408 | 4,096 | 0 |
| Debian 13.7 AMD64 | TCG | 442,368 | 4,096 | 0 |
| FreeBSD 15.1-p4 ARM64 | HVF | 11,145,216 | 4,096 | 0 |
| FreeBSD 15.1-p4 AMD64 | TCG | 12,177,408 | 4,096 | 0 |
| OpenBSD 8.0 ARM64 | HVF | 8,687,516 | 4,096 | 0 |
| OpenBSD 8.0 AMD64 | TCG | 8,605,280 | 4,096 | 0 |

The [guest records](VERIFICATION-2026-12-15-CLIPBOARD-REGIONS.json)
identify the common source bundle, compilers, binary hashes before
and after each run, waits and verdicts. The first OpenBSD ARM64
storage preflight stopped before boot. The 900-second boot allowance
reserved more log space than the budget allowed. Restoring PR495's
360-second OpenBSD bound admitted the job. No guest test was repeated.

The AMD64 results use CPU emulation. Linux AMD64 ran Debian, leaving
the Ubuntu release baseline separate. These checks do not qualify
physical hardware, installed capture, lock providers or persistence.
All five QEMU guests exited with status zero. The warm parents retained
their recorded identities. The Linux ARM64 test command exited zero
before the lab was stopped. Docker reported container exit 137 with
no out-of-memory kill flag.

## Scope of the result

This completes the regional observation for
[STORE-01 #74](https://github.com/gonz0w/fvwm-x/issues/74).
The [production owner and capture checks](VERIFICATION-2026-12-15-CLIPBOARD-PRODUCTION-PROTECTION.md)
verified process controls and regional setup. The owner disables
core files before admitting data. The absence of a file from that
process cannot tell us which pages a kernel would have included.

The reference manuals describe the controls used in these builds.
Linux uses [MADV_DONTDUMP](https://man7.org/linux/man-pages/man2/madvise.2.html).
FreeBSD uses [MAP_NOCORE](https://raw.githubusercontent.com/freebsd/freebsd-src/main/lib/libsys/mmap.2)
and [MADV_NOCORE](https://raw.githubusercontent.com/freebsd/freebsd-src/main/lib/libsys/madvise.2)
together. The experiment cannot separate their contributions.
OpenBSD uses [MAP_CONCEAL](https://man.openbsd.org/mmap.2).
The guest observations apply to the tested kernels and local writers.
They cannot establish protection against every collector, account for
additional copies in registers, libraries or other processes, or show
that a deleted file is irrecoverable.

## What the experiment measures

An uninstalled [child](../../tests/content_region_probe.c) calls
the actual [region preparation function](../../libs/content_payload.c)
through a test-only entry. It creates a second mapping without the
regional flags or advice. Each has a private anonymous data page
between two guard pages. The child locks both data pages and writes
a different public pattern to each. It reads them back, closes access,
reopens both read/write and checks every byte again. Keeping both pages
readable and writable at the signal avoids crediting closed access
for an omitted page.

The child flushes its identity, page size, addresses and expected
signal before raising SIGABRT. The [direct-child supervisor](../../tests/content_memory_timeout.c)
must confirm the signal without cancellation or timeout. A shell status
of 134 alone cannot pass. There is no claim of explicit wipe after a
signal. The synthetic child never initializes a production owner,
changes an existing owner's dump policy or connects to X.

The [guest checker](../../tests/content_region_check.c) requires a
private regular file and a native 64-bit ELF core with a bounded
program header table and a nonempty note segment. It checks the
stored extent of every load segment. Exactly one must cover the
whole ordinary page at its recorded address with read/write flags
and all 4,096 bytes equal to the comparison pattern. Even one stored
byte at the protected address range fails. A virtual range with
zero file bytes is acceptable. The checker does not search for a
string that could also occur on the stack.

The checker first exercises a synthetic passing layout, then rejects
a truncated extent, one protected byte, a missing ordinary page and
one wrong byte in the ordinary page. In each guest the normal owner
preprocessed identically to PR495 after blank lines were removed.
The additional symbol was present only in the probe build. Neither
the probe nor the checker is installed or run by default.

## Reproducing the comparison

Use an isolated, disposable guest with a compiler and the stock local
core writer. Check the destination before running anything. Use
Linux with the local `core` pattern, FreeBSD with `kern.coredump=1`
and `kern.corefile=%N.core`, or the pinned OpenBSD 8.0 profile. Reject
external collection or unexpected paths. Do not adjust system policy.
Use a fresh private directory and an empty environment apart from
system PATH, C locale and private HOME and TMPDIR. Use only public
fixture bytes. Keep the core and readiness addresses inside the guest.

From a private copy of the reviewed source with the
[direct build header](VERIFICATION-2026-12-15-CLIPBOARD-PLATFORM-COSTS.md#build-and-reproduction)
at its root, compile the three test programs. Use a new absolute
output directory in `out` with enough space for a 32 MiB core.

```sh
flags="-O2 -std=c11 -D_DEFAULT_SOURCE=1 -I. -UNDEBUG -Wall -Wextra -Werror"
case $(uname -s) in Linux) flags="$flags -D_GNU_SOURCE" ;; esac
cc $flags -o "$out/timeout" tests/content_memory_timeout.c
cc $flags -o "$out/check" tests/content_region_check.c
cc $flags -DCONTENT_REGION_PROBE=1 -o "$out/region" \
    tests/content_region_probe.c libs/content_payload.c libs/content_policy.c
```

Use the guest's existing unprivileged nobody account with a 4 MiB
memory-lock allowance. The lab launcher set a 32 MiB hard core limit
and zero soft limit for the fixture. Only the supervised child set
its own soft limit to its hard limit before executing `region`.
The probe checks both limits. Run `check --self-test` first. From
the fresh, empty mode-0700 directory owned by this account, use
`timeout 10 wait.json` with the child launcher and redirect its
standard output to a new readiness file. The launcher must exec
`region --private-synthetic-region` in place. Reject diagnostics,
missing readiness or a mismatched child wait.

Run `check --private-synthetic-region` in the same directory with the
readiness file on standard input. It expects `core` on Linux or
`region.core` on BSD. If Linux appends a PID, rename only the file
matching the readiness PID to `core` first. Require exit zero and
`control=present protected=excluded`. Remove the fixture core and
scratch on success or failure. Retain only the numeric results,
source and executable identities, signal records and cleanup status.
