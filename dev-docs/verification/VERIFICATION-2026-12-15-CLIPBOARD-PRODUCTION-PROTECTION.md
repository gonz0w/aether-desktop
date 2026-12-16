# Production clipboard protection and failure checks, December 15, 2026

**Hold integration. Five of six guest profiles passed all ten checks.**
OpenBSD AMD64 passed nine, then its ordinary X peer reached the
three-second item wait twice. A producer synchronization change
did not resolve it. The failed run remains a failure.

[STORE-01 #74](https://github.com/gonz0w/fvwm-x/issues/74) follows the
[session protection review](VERIFICATION-2026-12-15-CLIPBOARD-PROTECTION-REVIEW.md).
The [observations](VERIFICATION-2026-12-15-CLIPBOARD-PRODUCTION-PROTECTION.json)
include the original failures, source and executable hashes, native
wait records, owner observations and X peer output.

## Interpreting the results

All six guests passed policy, instrumented owner lifetime, four
production owner controls, four-budget admission, persistent cleanup
failure and delayed preparation. The ordinary transfer check is the
tenth stage. The first nine stages establish their own results even
on the guest that failed the last stage.

The production owner ran without fault injection. Each guest used
4 KiB pages and a nonroot identity. The two signal columns below
cover closed and read-only access. The errno column records the
owner's zero-limit lock refusal as reported by that guest. The
process guard checked zero soft and hard core limits on all systems
and nondumpability on Linux.

| Guest | Execution | UID | Closed | Read-only | Lock errno | Regional controls in this build |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Ubuntu 24.04.5 ARM64 | LinuxKit VM | 65534 | 11 | 11 | 1 | MADV_DONTDUMP |
| Debian 13.7 AMD64 | TCG | 65534 | 11 | 11 | 1 | MADV_DONTDUMP |
| FreeBSD 15.1-p4 ARM64 | HVF | 65534 | 11 | 11 | 12 | MAP_NOCORE and MADV_NOCORE |
| FreeBSD 15.1-p4 AMD64 | TCG | 65534 | 11 | 11 | 12 | MAP_NOCORE and MADV_NOCORE |
| OpenBSD 8.0 ARM64 | HVF | 32767 | 11 | 11 | 35 | MAP_CONCEAL |
| OpenBSD 8.0 AMD64 | TCG | 32767 | 11 | 11 | 35 | MAP_CONCEAL |

Both Linux profiles reported a local core file pattern. FreeBSD
reported the stock file pattern and OpenBSD used its pinned guest
profile. All jobs disabled core files for the fixture. The regional
column describes the compiled controls. **No crash dump was
collected.** Observing regional exclusion from an actual dump
remains separate. Nothing here establishes universal protection
against other collectors or confidentiality from other X11 clients.

All AMD64 runs used CPU emulation. Linux AMD64 used Debian, leaving
the Ubuntu release baseline open. Guest tests do not qualify physical
hardware, native release sanitizers, a real lock provider or installed
capture. Keep capture off pending those applicable gates and #225.
This work uses public data with no persistence or clipboard keys.

## Why admission changed

On PR494 `e6a200313fc15fba737bcf935ef0f0e4c1fddad6`, both Linux
guests passed. Both architectures of FreeBSD and OpenBSD passed
the owner controls but failed the production child's low-limit test.
The peer expected one TARGETS request and no originals. Its combined
assertion failed. The two FreeBSD logs show that 96 KiB and zero
had completed before the 32 KiB case. OpenBSD did not flush those
lines before the assertion. The logs do not identify which count
changed or establish a kernel cause. Later X checks in those four
initial runs did not run.

The [child](../../bin/clipboard_capture.c) relied on individual
operating-system locks in addition to its configured budget. The
configured aggregate could exceed the inherited soft memory-lock
limit. The child now reads that limit at startup and refuses startup
if the query fails. It caps the existing aggregate budget at the
lower finite allowance. An unlimited OS setting leaves the configured
ceiling intact. The [policy](../../libs/content_policy.c) counts
earlier reservations, including retired items awaiting cleanup,
before admitting another. Each mapping still requires a successful
lock. The [manual](../../doc/fvwm-clipboard.adoc) distinguishes
configured budgets from what can be admitted.

## What the controls measure

The [production owner probe](../../tests/content_payload_probe.c)
links the ordinary [payload owner](../../libs/content_payload.c).
It prepares the process guard and uses three public bytes. A
positive control writes, publishes, reads and cleans up. Two further
children report ready with either closed access or one read-only
lease. The [supervisor](../../tests/content_memory_timeout.c)
records the signal from the actual child wait. The
[control checker](../../tests/content_payload_control.py) requires
that readiness and wait to agree. A shell exit number alone cannot
pass. The two signaled children supply no explicit wipe evidence.

A fourth fresh process verifies both lock limits at zero. Its real
OS lock request must fail at the lock operation, before any bytes
are produced. The reservation remains charged until explicit cleanup.
The checker requires matching identity and page size with the positive
control. Both returning cases must finish with zero items, work,
leases and storage charges.

The [policy tests](../../tests/test_content_policy.c) and a separate
[instrumented owner](../../tests/test_content_payload.c) cover
stale process guards, mapping and protection refusals, partial
preparation, access closure, cleanup errors and retries. The unmap
fixture checks every rounded data byte for zero while mapped.
Injected failures exercise control flow. They cannot establish OS
exhaustion or erasure of earlier copies.

## Capture and recovery

The [X peer](../../tests/test_clipboard_capture_x.c) uses fresh
nonroot children on a private 800×600 Xvfb with XFixes and TCP
disabled. It lowers and reads back the child's soft and hard lock
limits before exec. The three original formats share 15 bytes of
test data. Each needs its own 32 KiB region before conversion.

| Allowance | Three originals | Next admissible item in the same child |
| ---: | --- | --- |
| 96 KiB | Admitted as item 1 | Already full |
| 0 | Discovery only, zero charges | No region fits |
| 32 KiB | Discovery only, zero charges | PNG occupies one region as item 1 |
| 64 KiB | Discovery only, zero charges | PNG and URI occupy two regions as item 1 |

Refusal now precedes assignment of an item ID. The
[earlier Linux result](VERIFICATION-2026-12-14-CLIPBOARD-MEMORY-LIMITS.md)
observed item 2 after a partial reservation. The corrected child
tests aggregate policy admission. The separate zero-lock owner case
above establishes an OS refusal.

After each positive admission, a fresh URI offer must stop after
discovery. The peer waits beyond the conversion deadline without
sending a control. It requires no additional payload requests,
the same item and generation, one occupied slot and the same total
charge. The ordinary child also exercises direct and incremental
transfers, hint exclusion, whole-item refusal, pinning, expiry,
lock barriers and EOF. Two [test-only builds](../../tests/clipboard_payload_fault.c)
check that delayed preparation cannot restart the deadline and
persistent cleanup failure cannot report a clean exit.

## Test corrections and evidence reuse

The first OpenBSD AMD64 acquisition used the named asset directory
instead of the runner's digest-indexed cache. It stopped before boot.
The offline runner then verified the pinned cached inputs. No network
download was needed.

The capped OpenBSD AMD64 run passed nine checks, including all four
budgets, then timed out inside the ordinary peer's three-second
`wait_item` loop. Its LIST polling could interrupt conversion
before the item appeared. The assertion alone did not identify the
specific item. The peer now observes destruction of the text
requestor at the producer before polling for positive transfers.
The stalled-owner test retains its intentional control interruption.
The conversion deadline, item wait and supervisor bound are unchanged.

The same failure recurred with that change. The supervisor confirmed
SIGABRT from the peer after 5.020 and 5.033 seconds respectively.
In both cases the internal item assertion fired before the outer
timeout. This is distinct from the two expected owner access faults.
Do not infer a cause from the similar elapsed times. The next
investigation needs to identify the caller, expected length, producer
counts and last numeric reply at the failed wait without adding
control traffic. Preserve the existing time bounds. The one-correction
limit ends this campaign.

The production files are identical across the corrected jobs. Linux
ARM64 and OpenBSD AMD64 used the final synchronized peer. Linux AMD64,
FreeBSD on both architectures and OpenBSD ARM64 used the preceding
peer. Only the peer source changed between these bundles. The
four-budget check uses the same representation modes in both.
The JSON identifies both archives and each guest's selected input.
The lead compared guest input hashes, executable hashes before and
after the run, supervisor records and the unprivileged controls.
The guest jobs stopped and backing checks on the warm guests passed.
The manual rendered with warnings fatal on Ubuntu ARM64.

## Reproduction

Use the private header and platform include and link flags in the
[direct build recipe](VERIFICATION-2026-12-15-CLIPBOARD-PLATFORM-COSTS.md).
The runs used the same production source list with the updated child
and peer. Compile with assertions, C11, `-O2 -g`, `-D_DEFAULT_SOURCE=1`
and `-Wall -Wextra -Werror`. The capture builds additionally use
section garbage collection and the two legacy warning exceptions
in that recipe. Link the capture objects against ordinary
`libs/content_payload.c` for production. For the two separate fault
children, compile that file with `tests/clipboard_payload_fault.c` and
`-DCONTENT_PAYLOAD_TEST=1`. Add `-DCLIPBOARD_TEST_DELAY=1` only to the
delay variant. The [Meson targets](../../tests/meson.build) record
the corresponding test source sets.

Use an isolated guest with the project
[expected-fault prerequisites](../decisions/CONTENT-MEMORY-EVALUATION-2026-11-01.md).
Use public fixtures only, no sanitizer interception, disabled core
files and no external crash collection. The lab launcher set both
memory-lock limits to 4 MiB before switching to the guest's existing
nobody account. It verified the identity and allowance. No packages,
system dump settings or user displays changed. Start a private Xvfb
with TCP disabled and verify the server PID owns the display lock and
XFixes is available before selecting the private test mode.

From the private source copy, use the direct recipe's `common` flags
and a new private output directory. The manual control names below
correspond to the observed files. Each invocation of the supervisor
needs a new wait file. Preserve stdout, stderr and the actual return
code separately, including for expected signals.

```sh
cc $common -Werror -o timeout tests/content_memory_timeout.c
cc $common -Werror -o policy tests/test_content_policy.c libs/content_policy.c
cc $common -Werror -o owner tests/content_payload_probe.c \
    libs/content_payload.c libs/content_policy.c
cc $common -Werror -DCONTENT_PAYLOAD_TEST=1 -o lifetime \
    tests/test_content_payload.c libs/content_payload.c libs/content_policy.c

./timeout 20 "$out/policy.wait" ./policy
./timeout 20 "$out/lifetime.wait" ./lifetime
for mode in rw-control noaccess-write readonly-write zero-lock-limit
do
    rc=0
    ./timeout 20 "$out/$mode.wait" ./owner "$mode" \
        >"$out/$mode.out" 2>"$out/$mode.err" || rc=$?
    echo "$rc" >"$out/$mode.exit"
done
export FVWM_TEST_PRIVATE_X=1
./timeout 20 "$out/limits.wait" ./peer "$PWD/capture" --memory-limits
./timeout 20 "$out/cleanup.wait" ./peer "$PWD/failure" --cleanup-failure
./timeout 20 "$out/delay.wait" ./peer "$PWD/delay" --deadline
./timeout 20 "$out/capture.wait" ./peer "$PWD/capture"
```

Use `check_control` from the control checker for each owner case.
Supply the positive verdict to the zero-limit check. The checker
requires each owner observation to finish in under five seconds,
even with the outer 20-second supervisor. Reject skips, unexpected
diagnostics, missing waits, cancellations and timeouts. The X
assertions must remain active. The peer checks the expected cleanup
diagnostic internally.
