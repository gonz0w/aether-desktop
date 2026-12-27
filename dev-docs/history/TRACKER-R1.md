# R1 product checkpoints

These records carry the dates, decisions, failures and pending checks
of the original work. Read “current” as of each entry. Follow the
[tracker](../PROJECT-TRACKER.md#execution-order) for priorities and
[current platform scope](../decisions/AETHER-DESKTOP-2026-12-18.md)
for qualification. Moving a record does not close its issue.

## FILE-ADVANCED-01 — private archive destinations

The Desktop lead owns [#81](https://github.com/gonz0w/aether-desktop/issues/81)
on `codex/81-private-destination` from `27673e6ce`. Use the
[frozen fixtures](../decisions/FILE-CANDIDATES-2026-12-26.md#frozen-archive-workload)
with the Go adapters in a fresh private Linux test directory only.
Require exact readback, no overwrite or merge, cancellation, rollback
of partial work, preserved unrelated contents, local static checks and
separate review. Exclude shared trees, concurrent writers, arbitrary
archives, browser and OS changes, production adoption and crash recovery.

The lead owns offline lab `desktop81-dest` (two CPUs, 3 GiB RAM,
4 GiB scratch through export) and `builddir/file81/destination`
(8 MiB through review, 690 GiB free). One focused checkpoint with
two diagnosed corrections. Stop on repeated unexplained failure.

[Private destination results](../verification/ARCHIVE-DESTINATION-2026-12-26.md)
passed three tests with 19 subtests across both formats. Existing
destinations survived. Cancellation and failures removed owned paths
and reported incomplete cleanup without deleting unrelated contents.
Keep #81 open for R1 candidate decisions. No production extraction,
shared-directory guarantee, installed qualification or OS dependency.

## FILE-ADVANCED-01 — bounded libarchive comparison

The Desktop lead owns [#81](https://github.com/gonz0w/aether-desktop/issues/81)
on `codex/81-native-archive` from `94310511a`. Compare the [matched
inputs](../verification/ARCHIVE-INPUTS-2026-12-26.md) on the [frozen
workload](../decisions/FILE-CANDIDATES-2026-12-26.md#frozen-archive-workload).
Require supervised native creation with independent readback, ordered
listing and extraction on identical Go archives, bounded refusals,
cancellation, repeated costs, static checks and separate review. No
production change, OS work, installation, arbitrary inputs, filesystem
extraction or adoption.

The lead owns offline lab `desktop81-native` (two CPUs, 3 GiB RAM,
4 GiB scratch until export) and `builddir/file81/native` receipts
(8 MiB through review, 690 GiB free). Preserve cached inputs. One
focused checkpoint with two diagnosed corrections. Stop on repeated
unexplained failure.

[Native results](../verification/ARCHIVE-NATIVE-2026-12-26.md) cover
21 tests, 123 subtests and 160 samples. All eight independent readbacks
and native reads passed. Three initial strict USTAR readbacks failed.
The controlled terminator check isolated the difference. Both native
writers exceed the strict Go profiles on nonempty inputs. Keep #81 open.
Prefer Go for the separately scoped private destination comparison
with conflicts, no overwrite, cancellation and cleanup. No adoption,
browser exposure or OS dependency follows from this checkpoint.

## FILE-ADVANCED-01 — qualify libarchive inputs

The Desktop lead owns [#81](https://github.com/gonz0w/aether-desktop/issues/81)
on `codex/81-libarchive-inputs` from `fd0efed88`. Check pinned arm64
Ubuntu headers and runtime against the lab package index before
compilation. Require matching versions, loaded library identity, native
USTAR and ZIP Store capability checks, static checks and separate review.
Exclude installation, product changes, OS work, arbitrary archives and
filesystem extraction. Full adapter comparisons stay separate.

The lead owns `builddir/file81/libarchive` (8 MiB including the pinned
development download, retain through comparison, 693 GiB free) and
offline lab `desktop81-lib` (two CPUs, 3 GiB RAM, 256 MiB scratch,
retire after export). Preserve the existing runtime cache. One focused
checkpoint with two diagnosed corrections. Stop on repeated unexplained failure.

[Input qualification](../verification/ARCHIVE-INPUTS-2026-12-26.md)
passed using the dated snapshot after a live mirror 404. Both format
probes passed independent readback. ZIP includes a descriptor and
extras outside the Go reader profile. Next compare the native adapter
on all four workloads with independent manifests and explicit format
limits. Keep #81 open. No OS dependency identified.

## FILE-ADVANCED-01 — supervised GNU tar

The Desktop lead owns [#81](https://github.com/gonz0w/aether-desktop/issues/81)
on `codex/81-gnu-tar` from `9c8941442`. Compare the pinned GNU tar
utility on the [frozen fixtures](../decisions/FILE-CANDIDATES-2026-12-26.md#frozen-archive-workload).
Require bounded supervised processes, exact manifests, independent
readback, refusal and deadline tests, repeated costs, local static
gates and separate review. Private synthetic creation inputs only.
Exclude filesystem extraction, user archives, product changes,
installation and OS work.

The lead owns offline Linux lab `desktop81-tar` (two CPUs, 3 GiB RAM,
4 GiB scratch, retire after export) and `builddir/file81/tar` logs
(8 MiB through review, 694 GiB free). One focused checkpoint with
two diagnosed corrections. Stop on repeated unexplained failure.

[GNU tar results](../verification/ARCHIVE-TAR-2026-12-26.md) cover
18 tests, 113 subtests and 80 process samples. All four fixtures
passed in both directions. Ordered identities and extraction boundaries
still require a separate parser. Keep #81 open. Next qualify matching
libarchive development and runtime inputs for the same fixtures.
The installed package inventory lacks the runtime in this Linux lab.

## FILE-ADVANCED-01 — compare isolated Go archive adapters

The Desktop lead owns [#81](https://github.com/gonz0w/aether-desktop/issues/81)
on `codex/81-go-archives` from `79812d1dc`. Implement the [frozen
comparison](../decisions/FILE-CANDIDATES-2026-12-26.md#frozen-archive-workload)
for Go 1.27.2 USTAR and ZIP Store. Check ordered listing, creation,
independent readback, extraction to memory, refusals, cancellation and
repeated costs. Require matching fixtures, Linux tests, static checks
and separate review. No untrusted inputs, filesystem extraction, live
browser change, OS work, new dependency or product selection.

The lead owns offline Linux lab `desktop81-go` (two CPUs, 3 GiB RAM,
4 GiB scratch) and `builddir/file81/go` receipts (8 MiB, 694 GiB free).
Keep receipts through review and retire the lab after export. Allow
one focused checkpoint and two diagnosed corrections. Stop on repeated
unexplained failure.

[Go results](../verification/ARCHIVE-GO-2026-12-26.md) cover eight
independent readbacks, 16 tests with 109 subtests and 120 timing
samples. An incomplete first copy failed vet. Completed sources matched
by hash and passed. Keep #81 open. Next compare supervised GNU tar,
then libarchive with matching development inputs. Full process costs,
private filesystem tests and candidate decisions remain open.

## FILE-ADVANCED-01 — freeze the R1 comparison

The Desktop lead owns [#81](https://github.com/gonz0w/aether-desktop/issues/81)
on `codex/81-file-candidates` from `6e196b23f`. Assess the eight
candidate groups against the current browser, identify decision gates
and define one finite archive comparison. Verify the shared input
and refusal cases in an isolated Go fixture. Require source checks,
focused Linux tests, static checks and independent review. No production
feature decision, filesystem mutation, package, UI, Aether or guest work.

The lead owns offline Linux lab `desktop81-base` (two CPUs, 3 GiB RAM,
4 GiB scratch) and `builddir/file81/baseline` logs (8 MiB, 698 GiB free).
Keep receipts through review and retire the lab after export. Allow
one focused checkpoint and two diagnosed corrections. Stop on repeated
unexplained failure.

Freeze the existing browser with no archive action as baseline.
Compare Go 1.27.2 archive/tar and archive/zip, libarchive13t64
3.7.2-2ubuntu0.9 and GNU tar 1.35+dfsg-3ubuntu0.4 where applicable.
No ZIP utility is present in the lab. Use USTAR and stored ZIP for
the common regular-file profile. Test ordered relative ASCII paths,
payload lengths and SHA-256 content against a shared manifest before
measuring list/create/extract. No metadata restoration. The limits are
256 files, 100 bytes per path, eight components, 1 MiB per file and
4 MiB total output. Refuse links, special entries, duplicate names,
file/parent conflicts, invalid paths and size mismatches. Use empty,
small mixed, count and byte boundaries, overflow, cancellation and
malformed inputs. This checkpoint covers the format-independent
manifest only. No decoder, extraction or provider is selected.

The [eight candidate assessments](../decisions/FILE-CANDIDATES-2026-12-26.md)
remain proposals. The [shared fixture](../verification/ARCHIVE-MANIFEST-2026-12-26.md)
passed seven tests with 42 subtests. Next run the isolated Go USTAR and
stored ZIP comparison against these inputs. Keep utility and libarchive
comparisons, production decisions and #81 open.

## R1 clipboard regional dump qualification — #74

[All six guest comparisons passed](../verification/VERIFICATION-2026-12-15-CLIPBOARD-REGIONS.md).
Each local core contained the complete ordinary 4 KiB page and no
stored load bytes at the protected page. The normal owner matched
PR495 after preprocessing. All jobs stopped and the warm backing files
passed identity checks. No core left a guest. AMD64 used emulation
and Linux AMD64 used Debian. Native release qualification remains
separate. Keep #74 open for optional authenticated persistence and
key decisions. Session-only history and metadata controls stand.
Installed capture stays off pending #225 and installed acceptance.

Codex CLI 0.177.4. The lead integrated the synthetic child from
`temper_implementer`, wrote the checker and verified the
[six records](../verification/VERIFICATION-2026-12-15-CLIPBOARD-REGIONS.json).
Separate signed review uses `temper_reviewer`. Both roles select
Sol high. Backend settings remain unconfirmed.

Cam selected the remaining [#74](https://github.com/gonz0w/aether-desktop/issues/74)
protection work on December 15. The lead owns
`codex/r1-clipboard-regional-qualification` from PR495. Its six-profile
controls stand for the guarded owner and child. A missing core from
that child cannot show whether the regional control works. Exercise
the same region preparation in a separate, uninstalled synthetic
fixture. Leave production process guards and admission unchanged.

Require a confirmed signal and a fresh local ELF core with a complete
public comparison page at its recorded address. Check that no stored
load segment overlaps the matched protected page. Refuse ambiguous,
missing or incomplete evidence. Check the checker with failing controls.
Use only public patterns, a clean environment and private guest scratch.
Keep raw cores inside the guest and remove them after inspection. No
other process dumps, external collectors, system policy changes, real
clipboard, installed activation, persistence, keys or #225 work.

Use the stopped Linux ARM64 drawing lab, private Linux AMD64 and
FreeBSD overlays and pinned offline OpenBSD guests from PR495.
One run per profile and at most one correction for a diagnosed
fixture failure. Stop on unexplained repeats. Check capacity before
boot. Two CPUs and up to 4 GiB per guest, 900 seconds to boot warm
guests and 360 seconds for OpenBSD, 1,200 seconds to run. The first
OpenBSD ARM64 storage check refused the 900-second log allowance
before boot. Reuse PR495's shorter OpenBSD bound within the original
storage budget. Lead owns `builddir/r1-clipboard-regional-20261215`
and matching guest scratch. Retain compact evidence through #74
qualification. Limit one core to 32 MiB, guest scratch to 128 MiB,
receipts to 256 MiB per profile and each disposable disk to 64 GiB
allocated. Use the 384 GiB aggregate preflight and 200 GiB reserve.
Verify shutdown and backing files before retiring disposable images.
Require source and result checks, separate review, repository checks
and signed integration. Preserve unavailable and emulated results.

## R1 OpenBSD AMD64 item wait investigation — #74

[All six profiles passed](../verification/VERIFICATION-2026-12-15-CLIPBOARD-PRODUCTION-PROTECTION.md#recovery-after-interrupted-discovery)
on one corrected source archive. The diagnostic reproduced the
five-byte wait after interrupted discovery. The child now schedules
a retry when its last control check interrupts an eligible offer.
The X peer recovered without a new owner event or a longer deadline.
The [receipts](../verification/VERIFICATION-2026-12-15-CLIPBOARD-ITEM-WAIT.json)
retain the failed diagnostic and all sixty corrected results.
The first campaign below remains historical evidence.

All jobs stopped. Warm backing files passed their identity checks.
Retain the compact observations and source bundles for #74. PR495 left
regional exclusion to the follow-up above. Optional persistence
decisions remain open. Lock readiness remains with #225.
AMD64 used CPU emulation and Debian supplied Linux AMD64. Native
release qualification remains separate.

Codex CLI 0.177.4. The lead verified the results and selected a
separate `temper_reviewer` (Sol high) for the signed PR495 candidate.
Backend settings remain unconfirmed.

Cam resumed [#74](https://github.com/gonz0w/aether-desktop/issues/74) on
December 15. The lead owns the new diagnostic checkpoint on PR495 from
`819bb230b84ff85b222cd7c2082c2ad83002467d`. Identify the failing
wait site, expected length, producer counters and last numeric reply
without another child query. Keep the deadline and assertions. Use
the unchanged production sources as the baseline. One diagnostic
observation and one evidence-based correction with an affected
regression run. Stop on an unexplained repeat. Preserve both prior
failures. Require all ten stages on OpenBSD AMD64, reuse unchanged
evidence at its original scope, check affected Linux coverage and
require separate review, repository checks and signed integration.
No installed enablement, user data, dump collection or persistence.

Lead owns `builddir/r1-clipboard-openbsd-item-20261215` and matching
guest scratch through review. Use the pinned offline OpenBSD AMD64
job and stopped Linux ARM64 drawing lab with private Xvfb. Keep the
previous disk, reserve, CPU, RAM, scratch and receipt limits. Allow
360 seconds to boot and 1,200 seconds for work. Preserve compact
evidence and retire disposable images after verified shutdown.

The diagnostic located an empty history after the stalled TARGETS
request. The final service check can accept a control after the child
has already decided whether to retry. Move that decision past the
check and retain the same interrupted transfers, polling and limits.
This changes production code. Run the ten checks once on each of
the same six profiles, including both warm FreeBSD guests, warm
Linux AMD64 and pinned offline OpenBSD ARM64. Use the preceding
checkpoint's warm boot bound, resource caps and shutdown checks.
The lead owns the same investigation directory through review.

## R1 production clipboard protection and failure checks — #74

Cam selected all six [#74](https://github.com/gonz0w/aether-desktop/issues/74)
profiles on December 15. The lead owns `codex/r1-clipboard-production-protection`
from PR494. Exercise the production owner with the supervised read/write,
closed and read-only access and zero-lock controls. Require readiness,
actual child waits, matching nonroot identities and explicit cleanup for
returning cases. Check process guards, preparation, wipe and cleanup
failure handling and run the production child under four lock budgets
on private Xvfb. Separate injected failures from OS observations.
No live clipboard, credentials, dump collection, host policy changes,
installed activation, persistence, #225 or release sign-off.

Use the stopped drawing lab, private warm overlays and pinned offline
BSD images. Check host capacity before dispatch. Two CPUs and up to
4 GiB per job, 900 seconds for boot and 1,200 for execution. Allow
one diagnosed correction per failure, stop on unexplained repeats.
Lead owns `builddir/r1-clipboard-production-protection-20261215`
and matching guest scratch through review. Reserve 200 GiB free,
384 GiB aggregate preflight, 64 GiB allocated per disposable disk,
256 MiB receipts and 128 MiB guest scratch per profile. Preserve failures
and compact qualification evidence. Require shutdown, source and result
checks, repository checks, separate review and signed integration.

All four initial BSD runs failed the discovery-only assertion for
an insufficient lock allowance. Per-region OS requests alone did not establish
the required aggregate admission behavior. Correct the child to cap
its existing total reservation budget at the inherited soft lock limit.
Keep every native lock check and the independent OS refusal control.
Require refusal before assigning an item and verify another original
cannot enter once an existing item uses the allowance. Repeat the
affected checks on all six guests. Keep configuration and controls
unchanged. Explain the effective ceiling to clipboard manual readers.

The capped OpenBSD AMD64 child passed the budget, cleanup and delay
checks. The ordinary X peer then timed out in `wait_item`. Its LIST
polls can cancel the transfer under observation. Give positive text
transfers the producer completion check used for other originals and
repeat this affected fixture with unchanged deadlines. Preserve the
timeout and stop on another unexplained failure.

[First campaign held](../verification/VERIFICATION-2026-12-15-CLIPBOARD-PRODUCTION-PROTECTION.md#earlier-runs).
Five guests passed all ten checks. All six passed the four production
owner controls, policy, injected owner failures, aggregate admission,
cleanup failure and delayed preparation. OpenBSD AMD64 hit the same
ordinary X peer item deadline after producer synchronization. The
lead stopped at the correction limit and held the signed branch for
the investigation above. Both assertions and the original BSD budget
failures remain in the first campaign record. All guests stopped.

Codex CLI 0.177.4. The lead integrated the manual from `temper_product`
(Terra medium) and checked the aggregate correction with
`temper_analyst` (Astra high). A separate `temper_reviewer` (Sol high)
reviews the signed checkpoint. Backend settings remain unconfirmed.

## R1 independent clipboard protection review — #74

Cam selected the independent [#74](https://github.com/gonz0w/aether-desktop/issues/74)
review on December 15. The lead owns `codex/r1-clipboard-protection-review`
from PR493. Obtain a separate read-only review of the current session
history against the recorded protection contract. Trace admission,
copies, memory ownership, limits, failure, retirement, lock and exit
to source and existing checks. Distinguish evidence for the production
child, component tests and allocator comparisons. Record what each
platform demonstrated and which claims remain open.

One independent analyst pass and lead evidence check, then separate
review of the signed record. Use existing source, decisions and local
reports only. Preserve unanswered questions for their owning gates.
Require link, repository, whitespace and signed integration checks.
No runtime, default or dependency changes, new guest runs, real clipboard
data, key or persistence choices, service enablement or release sign-off.

[Independent review complete](../verification/VERIFICATION-2026-12-15-CLIPBOARD-PROTECTION-REVIEW.md)
on PR493. The nonauthor analyst found no material mismatch with the
session-only protection controls. Keep the base-system owner and
metadata-only interface. #74 remains open for actual production
protection and failure evidence across supported profiles, including
regional dump exclusion, and optional persistence decisions. The six
capacity profiles and comparison probes have narrower evidence.
Installed capture remains off pending qualification and #225.

Codex CLI 0.177.4. The lead verified the record from `temper_analyst`
(Astra high) and selected `temper_reviewer` (Sol high) for separate
delivery review. Backend settings remain unconfirmed.

## R1 clipboard capacity on the remaining five profiles — #74

Cam selected the five remaining [#74](https://github.com/gonz0w/aether-desktop/issues/74)
profiles on December 15. The lead owns `codex/r1-clipboard-platform-costs`
from PR492. Reuse its Linux ARM64 result. Exercise Linux AMD64 and
FreeBSD 15.1 and OpenBSD 8.0 on both architectures with the same ten
fresh unprivileged children per profile, synthetic X server, 32-slot
fill, capacity refusal, clear and reuse. Adapt process observations to
the OS. Record startup, fill, clear, CPU, idle, RSS, charges and library
costs. Distinguish observed counters, unavailable fields, fixture limits
and emulation. No installed changes, user clipboard, persistence, keys,
decoder, locker or release qualification. Keep #225 and #74 open.

Use stopped warm bases with private overlays or pinned offline BSD
jobs. Check capacity before dispatch, one measurement at a time.
Allow up to 2 CPUs and 4 GiB per guest, 900 seconds for boot and
1,200 for work, one diagnosed correction per failure. Stop on
unexplained repeats. Lead owns `builddir/r1-clipboard-platform-costs-20261215`
through review, including disposable guests under the 384 GiB
aggregate preflight and 200 GiB free reserve, 64 GiB per disk,
256 MiB receipts per profile, 128 MiB guest scratch. Retain failures
and source bindings. Require shutdown, unchanged parents, verified
receipts, local checks, separate review and signed integration.

[All 50 runs on the five profiles](../verification/VERIFICATION-2026-12-15-CLIPBOARD-PLATFORM-COSTS.md)
passed after correcting FreeBSD setup and signed comparisons in the
peer. Each child filled 32 slots, refused an extra payload, cleared to
zero and reused slot zero. The 1 MiB and 3 MiB lock charges matched
Linux VmLck. BSD process snapshots lacked that counter. All guests
stopped and warm parent checks passed. Together with PR492 this
completes the six development cost profiles. AMD64 used emulation
and Linux AMD64 used Debian. Keep native and Ubuntu release gates
separate. #74 remains open for independent protection review and
optional persistence decisions. Installed capture stays off pending
protection qualification and #225.

Codex CLI 0.177.4. The lead used `temper_workflow` (Luna medium)
for read-only lab inspection, integrated the peer from
`temper_implementer` and selected `temper_reviewer` for separate
review (both Sol high). Backend settings remain unconfirmed.

## R1 clipboard capacity and process cost — #74

Cam selected [#74](https://github.com/gonz0w/aether-desktop/issues/74).
The lead owns `codex/r1-clipboard-capacity-costs` from PR491.
Measure the existing native child at the selected 32-slot, 1 MiB
limit. Compare equal encoded totals with one and three formats in
five fresh children each. Use the private X peer, public patterns
and numeric replies. Verify every slot, refusal at capacity, clear
to zero and reuse. Record startup, fill and clear elapsed time,
child CPU, RSS, idle activity and mapped and locked charges. Keep
the production executable unchanged. Exclude installed capture,
user displays, decoders, persistence, keys and changes to #225.

Reuse the stopped offline Linux ARM64 drawing lab, 2 CPUs, 3 GiB,
one private Xvfb and unprivileged peer. Allow 120 seconds per step
and one diagnosed correction per failure. Preserve failures and
stop on an unexplained repeat. Lead owns
`builddir/r1-clipboard-capacity-costs-20261214` and guest
`/tmp/r1-clipboard-capacity-costs-20261214`, 16 MiB each through
review. Require source and result checks, lab shutdown, repository
checks, separate review and signed delivery. Retain other platform
costs and independent protection review under #74.

[All ten Linux ARM64 runs](../verification/VERIFICATION-2026-12-14-CLIPBOARD-CAPACITY-COSTS.md)
filled 32 slots. One format locked 1 MiB and three locked 3 MiB.
The extra item triggered discovery alone. Every child preserved
the full history, cleared to zero and accepted a fresh item.
The lab is stopped. Keep #74 open for the other five production
profiles, protection review and optional persistence decisions.
Installed capture remains off.

Codex CLI 0.177.4. The lead integrated the peer from
`temper_implementer` and selected `temper_reviewer` for separate
review, both Sol high. Backend settings remain unconfirmed.

## R1 protected capture admission — #74

The lead owns [#74](https://github.com/gonz0w/aether-desktop/issues/74) on
`codex/r1-clipboard-memory-limits` from PR490. Verify the current
metadata-only profile under genuine process memory-lock ceilings.
Use the unchanged production child, public patterns and an independent
source. Compare full three-region admission with zero, one and two
regions available. Require no payload requests or published partial
item when preparation cannot finish, charges returning to zero and
successful reuse of available capacity. Record the actual copy
boundary. No key, encryption, persistence, credential, decoder, user
clipboard, release or installed policy change. Retain #225's blocker.

One reused Linux ARM64 lab, 2 CPUs and 3 GiB. Lower limits only for
fresh unprivileged test children. No host changes. One private Xvfb,
120 seconds per step, one diagnosed correction per failure. Stop on
unexplained repeat. Lead receipts in
`builddir/r1-clipboard-memory-limits-20261214` and guest
`/tmp/r1-clipboard-memory-limits-20261214` up to 16 MiB each through
review. Preserve existing builds, verify sources and receipts, stop
the lab, run repository checks and require independent review and
signed delivery. No full #74 closure.

The [production memory-limit check](../verification/VERIFICATION-2026-12-14-CLIPBOARD-MEMORY-LIMITS.md)
passed on Linux ARM64. With three regions available the child
captured the full set. With zero, one or two it requested no original
bytes and returned all charges. Both nonzero limited children then
used their full available capacity for smaller sets. The lab stopped.
Keep #74 open for independent review of protection, platform costs
and optional persistence decisions. Keep capture off pending #225.
Cam selected metadata-only controls, with no Restore or paste.
No installed capture, key or storage backend is selected by this check.

## R1 clipboard actions after slot reuse — #63

On PR489 the lead owns `codex/r1-content-action-handoff` for
[#63](https://github.com/gonz0w/aether-desktop/issues/63). The numeric CLI
and native transfer passed separately. Check their actual composition
through the existing private test facade. Require a fresh reference
after each slot reuse, stale action refusal without changing the new
occupant, pin/remove/clear and lock boundaries for mixed formats and
a clean child exit. Reconcile the four finite criteria with prior
lease, callback and policy evidence. No new product action, automatic
capture, live session, credentials, decoder, export or provider work.

Reuse PR489's exact native child and fixture in its stopped Linux ARM64
lab. One offline CLI link, 2 CPUs, 3 GiB RAM and one synthetic Xvfb at
a time. Allow 120 seconds per step and one diagnosed correction per
failure. Preserve failures and stop on unexplained repeats. Lead owns
`builddir/r1-content-actions-20261214` and guest
`/tmp/r1-content-actions-20261214`, 32 MiB each through review. Keep
only public test observations. The PR489 adapter takes ownership of
retiring multiple regions. Complete the scoped ASan/UBSan lifetime gate
on that same source for the owner, transfer and actual child. Allow
64 MiB in this guest directory for the instrumented programs. No new
OS or concurrency contract. Stop the lab after export. Require source
bindings, repository checks, separate review and signed delivery.

[Four criteria have linked results](../verification/VERIFICATION-2026-12-14-CONTENT-ACTIONS.md).
The actual CLI and child preserved four distinct references through
three slot reuses. Pin, unpin and remove declined stale references.
The scoped sanitizer runs passed. The lab is stopped. Accept the
bounded CONTENT-01 contract at signed integration. Retain the wider
#74 protection, #71 configuration and #62 installed consumer gates.
This supersedes the PR489 action/callback hold below. Use the shared
support and release gates for the platform matrix.

Cam [decided on December 14](../decisions/CLIPBOARD-PRIMITIVES-2026-10-06.md)
to keep metadata-only controls for now. No Restore or automatic paste.
Keep installed capture and persistence off. Review the protected memory
boundary under #74 next. The full #62 consumer remains open.

## R1 protected representation transfer — #63

Cam asked to wrap up locker work and proceed with the new primitives.
PR488 ends the current manual Lock work. Keep #225 open and stop
provider work until a candidate supplies verifiable coverage, loss
and authenticated unlock for the same attempt. The remaining physical,
authentication, security and cost gates are outstanding. No change to
idle, suspend or installed capture. Continue the independent
[clipboard work](../PROJECT-TRACKER.md#clipboard-primitives-and-consumer-handoff).

The lead owns [#63](https://github.com/gonz0w/aether-desktop/issues/63) from
PR488 on `codex/r1-content-representations`. Receive a bounded set of
original format-8 representations into one protected reservation.
Require one source generation, hint and time budget. Publish all or
retire the whole attempt, preserving charges until actual cleanup.
Test direct and INCR data, changed source, malformed later transfer,
expiry, invalid plans, scoped reads and stale references. Preserve the
existing single-target adapter. Coordinate #71 capture, #74 storage
accounting and #62 metadata readers within this same batch. Test the
actual isolated child and the existing metadata wire and page consumers.
Help readers interpret the format and length fields and identify when
capture is disabled. No decoder, export, persistence, user clipboard or
enablement.

Use the prior Linux ARM64 GCC profile with one private Xvfb, public
synthetic data only, two CPUs and 3 GiB RAM. Lead-owned receipts and
staging under `builddir/r1-content-representations-20261214` and guest
`/tmp/r1-content-representations-20261214`, at most 128 MiB per side
through review, including offline Go source staging. Reuse the guest
Go toolchain and incremental cache. Allow 120 seconds per affected
check and one diagnosed correction per failure. Stop on an unexplained repeat. Require the
actual X transport and scoped owner tests, source bindings, repository
checks, separate review and signed integration. Preserve existing
builds. Return the lab to stopped.

Cam [chose on December 14](../decisions/CLIPBOARD-PRIMITIVES-2026-10-06.md#first-release-defaults--owner-decisions-2026-11-0102)
to share 32 KiB per item and 1 MiB total between original UTF-8,
PNG and URI data. Keep the 32-item and ten-minute defaults. Preserve
separate measured physical charges. Project only the numeric format
mask and combined length in the existing descriptor fields.

The [Linux ARM64 checkpoint](../verification/VERIFICATION-2026-12-14-CONTENT-REPRESENTATIONS.md)
passed the native owner and original-byte transfer, actual child,
failure controls and metadata readers. Preserve the two fixture
corrections and the defunct peer observation. The lab is stopped.
Keep #63 open for remaining action/callback and platform acceptance.
#74 protection, #71 installed retention and #62 consumer gates stay
open. Continue with the exact-reference handoff. Decoding, previews,
export and paste need separate decisions before adoption.

## R1 manual Lock retry after provider loss — #225

The lead owns `codex/r1-locker-retry` for
[#225](https://github.com/gonz0w/aether-desktop/issues/225) on PR487. Check
whether a session user can tell when Lock has no program to retry.
Reproduce a probe finding no next provider while a child still runs.
Preserve the child's exit, identity and warning. Disable the menu
action when no plan remains. Refuse a manual request before token
consumption, clipboard pause or launch. Verify recovery by probing
again and explicitly requesting Lock. Preserve duplicate refusal,
successful replacement and the direct external-session fallback.
Check whether other public locker signals meet the existing evidence
gate. No adoption, authentication, new idle trigger, power operation
or change to suspend or capture policy.

Use focused Go regressions, installed private Linux Xvfb with fixture
children, the affected manuals, repository checks, separate review and
signed integration. Keep the lead's receipts under
`builddir/r1-locker-retry-20261214` and isolated hook lab
`/tmp/r1-locker-retry-20261214` through review. Allow 256 MiB of new
staging and evidence per side, reuse existing build caches, two CPUs,
2 GiB hook lab RAM and 120 seconds per live check. The hook lab has
no Go toolchain. Use the existing 3 GiB PR485 build lab serially for
the incremental build at the same guest path and staging limit.
One diagnosed correction per failure, stop on unexplained repeat.
Restore both stopped labs.
Keep full provider, physical, theme and release acceptance separate.

[Retry results](../verification/VERIFICATION-2026-12-14-LOCKER-RETRY.md)
reproduced an empty-plan admission that consumed a token. The owner
now refuses it before starting work. The Slate panel removed Lock,
then restored it after F8 discovered the replacement. The private X
run passed after correcting the pending-panel test and staging.
No additional reviewed signal qualifies a provider. Keep #225 open
for evidence of coverage, loss and authenticated unlock from the same
attempt, then actual provider, physical, security and cost checks.
Keep idle locking disabled, suspend refused and installed capture off.

## R1 idle lock decision and BSD providers — #225

Cam decided on 2026-12-14 to **keep automatic idle locking disabled
until protection can be verified**. This resolves the open question
after PR486. A warning alone cannot authorize an opt-in idle launch.
Manual Lock remains explicit. Display blanking, child lifetime, startup
and successful exit cannot establish protection or authenticated unlock.
Keep coordinated suspend refused and installed clipboard capture off.

The lead owns `codex/r1-locker-idle-and-bsd` for
[#225](https://github.com/gonz0w/aether-desktop/issues/225). Check the decision
in the owner's admission path and the installed help. A user deciding
whether to leave the desktop must recognize that idle does not start
Lock and that manual launch does not confirm protection. Verify the
current provider worker on FreeBSD 15.1 and OpenBSD 8.0 ARM64. The last
installed results differed on availability and predate provider names.
Separate discovery of actual programs from controlled fixture launch,
failure, retry and refusal. No new option, automatic launch, system
package, operational display, credentials or real power action.

Use the pinned offline QEMU runner serially, HVF, two CPUs and 4 GiB
per job. Lead-owned inputs, temporary overlays and receipts under
`builddir/r1-locker-bsd-20261214` through review, 384 GiB shared image
budget with the repository reserve and up to 1 GiB of other new output.
Use a 180-second boot limit and 180-second test limit per target, one
diagnosed correction per failure. Stop on an unexplained repeat. Keep
prior work, backing images and failed evidence. Require source-bound
tests, rendered help, repository checks, separate review and signed
integration. Do not qualify real authentication, physical screens,
resume behavior or release profiles from these observations.

The private admission check alone cannot exercise an actual idle
transition. Use the verified PR485 Linux installation and existing
Xvfb fixture tools to observe the screen saver switch on after an
idle timeout, refresh through the session and check that only a later
manual request starts one fixture child. Use the isolated two-CPU,
2 GiB hook lab after the BSD jobs. Keep test-only inputs and results
within 32 MiB under the same lead-owned output and guest
`/tmp/r1-locker-bsd-20261214` through review. One 90-second run and
one diagnosed correction only. Return the lab to stopped.

[Idle and BSD results](../verification/VERIFICATION-2026-12-14-IDLE-AND-BSD-LOCKERS.md)
confirm that a real Xvfb idle transition left the installed locker
unstarted. Manual Lock started one fixture child. Each BSD ARM64 guest
passed 48 records with affected reruns after a shell fixture correction.
The stock profiles found no locker on FreeBSD and xlock on OpenBSD.
Both manuals rendered. The prior PR486 idle question is resolved.
Keep #225 open. The next gate needs evidence from a provider that can
report coverage, loss and authenticated unlock for the same attempt.
The current observations cannot enable idle lock or suspend. Physical,
authentication, resume, security and full provider costs remain open.

## R1 locker helper cost — #225

Cam continued [#225](https://github.com/gonz0w/aether-desktop/issues/225) after
PR485. The lead owns `codex/r1-locker-helper-cost`. Isolate the 867
adopted exits in the prior private-X run. Compare a direct packaged
XSecureLock launch with the installed session, identify the high-turnover
children and their cause where observable, and correct the affected
fixture or owner within the current provider contract. Require a bounded
regression, actual exit and resource evidence, the existing grab,
rediscovery and refusal assertions, repository checks, separate review
and signed integration. No host display, credentials, power actions,
provider replacement, new authentication or secure readiness claim.

Reuse the isolated PR485 Ubuntu ARM64 hook lab and verified staging
read-only. Two CPUs, 2 GiB RAM and 256 tasks. The lead retains up to
32 MiB each in `builddir/r1-locker-cost-20261214` and guest
`/tmp/r1-locker-cost-20261214` through review. Use a child subreaper,
short private Xvfb samples, at most four direct comparisons and two
session observations, each under two minutes. One diagnosed correction
per failure within those limits. Stop and record any unexplained repeat,
preserve failures and restore the stopped lab.

The direct comparison and installed Xvfb case isolated the missing
sleep utility. Use the stable fixture for #225's separate multi-monitor
criterion in this batch. The same isolated lab has the packaged Xorg
dummy driver. Use the fourth direct sample for the window tree and
the second installed observation for output addition, primary change
and removal. Require actual RandR and mapped window geometry, grab and
same-attempt status samples without inferring continuous coverage or
physical hotplug. Preserve the Xvfb results. Leave wider qualification
under #225.

[Helper and output results](../verification/VERIFICATION-2026-12-14-LOCKER-HELPERS-AND-OUTPUTS.md)
isolate a missing sleep command in the fixture. The corrected Xvfb
session collected ten adopted exits, down from 867. The same installed
Linux locker retained its generation and both grabs at four Xorg dummy
samples. Mapped background and saver rectangles matched the root through
extension, primary change and removal. No task-limit hits. These results
leave continuous coverage and physical hotplug open. Next qualify idle
and display-power coordination within the shared session. Keep suspend
refused and installed capture off pending qualified provider evidence.

## R1 locker provider observations — #225

Cam selected [#225](https://github.com/gonz0w/aether-desktop/issues/225) after
PR484. The lead owns `codex/r1-locker-provider-observations`. Compare
the fixed Linux, FreeBSD and OpenBSD lockers and maintained alternatives.
Document startup, failure and authenticated-unlock limits. Bind the
reported provider to discovery and each manual attempt, even on failure,
exit, retry and concurrent rediscovery. Reuse the session observation,
public projection and existing startup signal. Check the status and
manual together from discovery through retry and exit. No provider
order, package, UI, authentication or power policy changes. No installed
capture, actual suspend, idle action or new secure readiness claim.

Accept with source references, focused Go and private-X checks, bounded
public replies, BSD cross-builds, manual rendering, repository checks,
separate review and signed integration. Reuse PR483's offline Linux
ARM64 lab, two CPUs, 3 GiB RAM and 1 GiB incremental guest storage.
Keep up to 128 MiB of local inputs and receipts in
`builddir/r1-locker-observation-20261214` through review, lead owned.
Five minutes per group and one diagnosed correction per failure.
Stop on unexplained repeat and return the owned lab to stopped.
Keep #225 open for the outstanding provider and physical gates.

[Provider comparison and results](../verification/VERIFICATION-2026-12-14-LOCKER-PROVIDERS.md)
cover all three platform policies. Linux ARM64 vet, 713 ordinary and
713 race records passed with affected reruns. Both BSD ARM64 wrappers
cross-built and two manuals rendered. Private Xvfb confirmed live
identity across rediscovery, explicit retry, exit and missing-program
failure. The first run hit the guest task limit. A test subreaper
collected 867 adopted children on the passing run. Investigate that cost
before qualifying XSecureLock. Secure readiness, authenticated unlock,
idle/display policy, coverage, suspend/resume and independent acceptance
remain open. Installed clipboard capture stays off.

## R1 selection transfer checkpoint — #22

Cam selected [#22](https://github.com/gonz0w/aether-desktop/issues/22) after
PR483. The lead owns `codex/r1-selection-transfer-checkpoint`.
Reconcile S01–S16 against current sources and qualify the accumulated
manager, Script, Form, file and configured clipboard transfer work on
Linux ARM64. Check independent negotiation, timestamps, INCR, failure
and flood limits and document each adopted role. Preserve earlier
results at their original scope. Link S15 and file actions to their
feature owners. No new manager, capture enablement, UI, persistence,
locker work, external Xvfb absence retry or release matrix.

Reuse the offline drawing lab and incremental profile, two CPUs,
3 GiB RAM, 1 GiB incremental guest output and 64 MiB local receipts
under `builddir/r1-selection-20261214`. Lead retains compact results
through review and stops the lab after export. Allow ten minutes per
build or group and one diagnosed correction per failure. Stop on an
unexplained repeat. Require applicable policy and private-X results,
source and link checks, separate review and signed integration.

One additional server check addresses the retained PR339 gap. The old
fixture establishes a selection before probing capability. The installed
child checks capability before any ownership mutation. Use an explicit
negative mode on the lab's separate Xorg dummy server with XFIXES off.
Require independent extension absence, enabled observer refusal, zero
token, no observer window, orderly close and a responsive server. Keep
the positive fixture distinct. One 30-second server run only. Retain
both Xvfb failures and stop if this server cannot supply the profile.

[Current transfer results](../verification/VERIFICATION-2026-12-14-SELECTION.md)
complete the [adopted role register](../verification/SELECTION-2026-12-14-ROLES.md)
for #22. Nine policy and linked tests, twelve private-X runs and nine
installed file groups with seven jobs passed. Xorg confirmed runtime
refusal without XFixes. No production change. Keep S15 with #62 and
installed capture off pending #225 and the clipboard contracts. Keep
release qualification with the existing support gates.

Codex CLI 0.177.4 was available. Requested product (Terra medium),
analysis (Astra high) and separate review (Sol high) roles. Backend
settings were not independently verified.

## R1 session locker startup — #225

The lead owns [#225](https://github.com/gonz0w/aether-desktop/issues/225) on
`codex/r1-session-locker-startup` from PR482. Check manual Lock from
the owned Linux session with XSecureLock as a last fixed fallback after
xlock and slock. Keep the direct desktop and BSD choices unchanged.
Observe the provider's one-shot callback separately from process
lifetime. Bound the wait and reject missing or late callbacks. Reap
only the direct child even when descendants retain output descriptors.
Verify contention, refusal, exit, retry and duplicate admission on
private Xvfb. Keep secure readiness false, suspend refused and installed
clipboard capture off. No new settings, authentication, actual power
action or idle policy. Reuse PR427–428, PR478 and PR481–482 at their
recorded scope. Keep #222 flagged, AMD64 deferred and #43/#80 parked.

Use the retained ARM64 labs serially, two CPUs, at most 3 GiB RAM,
1 GiB incremental guest output and 128 MiB local receipts under
`builddir/r1-session-locker-20261213`. Reuse installed products and the
existing provider package. Stop owned guests after export and retain
compact evidence through review. Bound each run to five minutes with
one diagnosed correction per failed check. Stop on unexplained repeat.
Require focused Go checks, real provider and regression evidence,
repository checks, separate review and signed integration. Keep #225
open for broader provider and physical acceptance.

[Linux ARM64 results](../verification/VERIFICATION-2026-12-13-SESSION-LOCKER-STARTUP.md)
confirm the real callback on retry after contention, duplicate and
suspend refusal, exit cleanup and complete public status wording.
The parent waits for its direct child independently of inherited output.
The Linux fallback follows xlock and slock. BSD ARM64 cross-builds
passed. Keep #225 in progress. Next compare per-OS readiness and
authenticated unlock contracts before enabling any dependent behavior.
Independent selection work under #22 can proceed with capture off.

## R1 BSD installed sessions — #72

The lead owns [#72](https://github.com/gonz0w/aether-desktop/issues/72) from
PR481 on `codex/r1-bsd-installed-session`. Check private installations on
FreeBSD 15.1 and OpenBSD 8.0 ARM64. Verify controlled login, once-only
autostart, real Restart, a competing owner, direct and external-session
entry, stalled startup, missing optional services and cooperative logout.
Use nested X, installed session files and the existing portable profile.
Repair reproduced blockers only. Reuse PR477–481 Linux recovery, bus,
provider, deadline, theme and installed manual checks at their recorded
scope. No real power, lock, login-manager or physical tests. Keep #222
flagged, AMD64 deferred and #43/#80 parked.

Use the lead's `builddir/r1-session-bsd-20261213` for inputs and compact
receipts (256 MiB plus disposable VM jobs). Serialize a private FreeBSD
overlay and disposable OpenBSD job with capacity checks, 80 and 96.44 GiB
allowances, 384 GiB aggregate and 200 GiB free reserve. Allow up to
15 minutes of capacity wait per guest and 1,200 seconds per guest run,
one diagnosed correction per failed gate. Stop on an unexplained repeat.
Review disposable files after shutdown and export. Retain compact results
through review. Require repository checks, separate review and signed
integration. Close only with all finite criteria evidenced.

FreeBSD passed all seven startup cases. In the installed no-bus Slate
session, Test notification (F6) mapped the notice below the replacement
panel. Both Forms used layer 6. A user must be able to read the reason
and see Dismiss without raising the notice. Put the shipped temporary
notice above the panel regardless of mapping order. Preserve NeverFocus,
placement, timeout, custom styles and the existing stacking assertion.
Reuse the stopped FreeBSD installation for the corrected service path,
run OpenBSD with the correction and reuse the Linux installation for
the new competing-owner case and the affected UI.

**Complete.** [Installed ARM64 results](../verification/VERIFICATION-2026-12-13-BSD-INSTALLED-SESSION.md)
cover all five finite #72 criteria. All three systems passed startup,
owner exclusion and cooperative logout. The corrected notice appeared
above the panel in both BSD guests and three Linux themes, including
enlarged Classic. Reuse the earlier recovery, bus, provider and deadline
results at their recorded scope. OpenBSD used verified PR481 manual
pages. Keep the full install and default-server matrix at release.
Hardware remains flagged under #222, AMD64 deferred and #43/#80 parked.

## R1 installed contracts and Linux session — #70 and #72

The lead owns [#70](https://github.com/gonz0w/aether-desktop/issues/70) and
[#72](https://github.com/gonz0w/aether-desktop/issues/72) from PR480 on
`codex/r1-installed-contracts`. Verify the installed IPC schemas and
examples against the real consumers and the feature manuals. Check
the Linux ARM64 private installation through startup, restart, exit,
recovery and optional notification ownership where available. Correct
only reproduced blockers in this checkpoint. Reuse prior domain,
sanitizer, bus, deadline and theme results at their original scope.
No actual power, authentication or login changes. Leave BSD profiles
and release acceptance separate, #222 flagged, AMD64 deferred and
#43/#80 parked.

Require a private Meson install, focused X and document checks,
repository checks, independent review and signed integration. Use the
offline two-CPU guest for up to 25 minutes under
`/tmp/r1-installed-contracts-20261213` (2 GiB, reuse Go cache), with
compact receipts in `builddir/r1-installed-contracts-20261213`
(256 MiB) through review. Review scratch at handoff. Allow one
diagnosed correction per failed gate. Stop on an unexplained repeat.

The [installed checkpoint](../verification/VERIFICATION-2026-12-13-INSTALLED-CONTRACTS.md)
completes all five #70 criteria. The installed parser contract matched
51 rendered requests and the live desktop answered seven examples.
The manuals now agree on the preference file and clipboard window.
Close #70 on signed integration after review.

For #72, Linux ARM64 passed six startup cases, four recovery groups,
Slate logout and installed FvwmNotify on borrowed and owned private
buses. The initial optional dunst run remains skipped. Keep #72 open.
Next qualify installed FreeBSD and OpenBSD sessions, checking startup,
restart, exit, optional-service absence and competing owners against
the retained Linux, bus and theme evidence. Preserve the private
488 MiB incremental profile through this handoff. The lab is stopped.

## R1 legacy settings replies and transport — #70

The lead owns [#70](https://github.com/gonz0w/aether-desktop/issues/70) from
PR479 on `codex/r1-settings-echo-transport`. Isolate the missing legacy
`query-settings` reply against the unchanged desktop, MFL and core.
Verify delivery of complete scoped and all-key replies, command order
and continued operation alongside typed settings. Repair reproduced
blockers only. Cover the affected bounded transport, partial input,
slow readers and provider continuations. No broad protocol rewrite.
Reuse PR469 and PR477–479 domain evidence. Keep installed qualification
with #72, hardware flagged under #222, AMD64 deferred and #43/#80 parked.

Require focused tests, private Linux ARM64 X observations and applicable
sanitizer receipts, repository checks, separate review and signed
integration. Use the stopped offline two-CPU guest for up to 20 minutes
under `/tmp/r1-settings-echo-20261213` (1 GiB), reusing existing builds.
Keep compact evidence in `builddir/r1-settings-echo-20261213` (256 MiB)
through review. Review scratch at handoff. Allow one diagnosed correction
per failed gate. Stop on an unexplained repeat.

The [transport check](../verification/VERIFICATION-2026-12-13-SETTINGS-ECHO.md)
isolated the disconnect at a 1013-byte desktop_density command after
27 rows. The helper now checks the full reply before sending and marks
reduced diagnostics. All 38 settings, 12 desktop keys, literal values,
ordered completion and the original Slate jobs passed in the Linux
ARM64 guest. Stream, request and settings checks also passed with the
instrumented MFL. Retain prior domain results. Next pair #70 installed
schemas, examples and manuals with #72 installed session checks.

## R1 file and clipboard operation audit — #70

The lead owns [#70](https://github.com/gonz0w/aether-desktop/issues/70) on
`codex/r1-file-clipboard-operations` from PR478. Trace file worker
admission, disconnect, recovery, cancellation and retention alongside
the session clipboard consumers' identity, stale response and no-replay
rules. Verify the existing file job boundary, preserve separate payload
owners and address reproduced gaps in this contract only. No file job
redesign, new capture path or broad transport changes. Retain PR478
session coverage for #72. Keep #222 flagged, AMD64 deferred, #43/#80
parked and installed profiles and release qualification separate.

Require focused policy checks, a private Linux ARM64 X witness for
affected integration, existing evidence where inputs match, local
repository checks, signed integration and separate review. Allow one
diagnosed correction per failed gate. Stop on an unexplained repeat.
The lead retains compact evidence in `builddir/r1-file-clipboard-20261213`
(256 MiB) through review. Use the offline two-CPU ARM64 lab for up to
20 minutes of execution with `/tmp/r1-file-clipboard-20261213` (1 GiB).
Reuse incremental builds. Review temporary output at handoff. No new
VM disks, actual session clipboard or physical hardware.

The [consumer audit](../verification/VERIFICATION-2026-12-13-FILE-CLIPBOARD-OPERATIONS.md)
reproduced a second status lookup in the clipboard CLI. Listing now
uses one session and follows its capability reply token. The real
browser client reconnected to a blocked worker and recovered, cancelled
and retired its result. The full browser driver, eight native file
operations, clipboard metadata with AT-SPI, Go vet and ordinary and
race tests passed on the Linux ARM64 guest.

Keep #70 open. Next check the remaining transport and legacy command
evidence, including the missing settings echo in the original job
fixture. The job check now observes the typed settings result. Pair
remaining sanitizer and installed schema, example and manual checks
with #72 installed profiles where applicable. Preserve the known
localization failure with #80.

## R1 session provider and logout checkpoint — #70 and #72

The lead owns [#70](https://github.com/gonz0w/aether-desktop/issues/70) and
[#72](https://github.com/gonz0w/aether-desktop/issues/72) on
`codex/r1-session-provider-checkpoint` from PR477. Combine the real
session owner, desktop, Form and MFL on private Linux ARM64 X displays.
Check explicit provider refusals versus unconfirmed outcomes, panel
feedback, requester loss, desktop and core restart, and cooperative
logout including cancellation, the existing deadline and normal exit.
Use only fixture tools and an isolated test bus. No real power command,
authentication or lock. Refresh stale fixture contracts and repair
reproduced blockers in these paths only. Keep #222 flagged, AMD64
deferred and #43/#80 parked.

Reuse the PR452 core, PR477 executables and prior passing preview,
clipboard and bus lifetime checks where inputs match. Check the current
settings registry, capture and inspect representative native views,
record source and run receipts, and require repository checks, separate
review and signed integration. Leave the cross-domain audit, installed
profiles, hardware and release coverage open. Preserve the existing
localization manifest failure with #80.

The lead retains compact evidence under `builddir/r1-session-provider-20261213`
(256 MiB) through shared review. Use the stopped offline two-CPU lab
under `/tmp/r1-session-provider-20261213` (1 GiB, no new disks).
Review temporary outputs at handoff. Allow 20 minutes of lab execution
and one diagnosed correction per failed gate. Stop on unexplained repeat.

The [shared session checks](../verification/VERIFICATION-2026-12-13-SESSION-PROVIDERS.md)
passed on the Linux ARM64 guest. A disconnected caller recovered and
cancelled logout. One simulated locker survived both restarts. Denial,
challenge and uncertain outcomes remained distinct. Fixed an XID reuse
race in the observer. Shortened clipped feedback and removed a false
implication that a Poweroff result also applied to Reboot. Inspected
Slate, Dune and enlarged Classic. The real deadline passed on PR477.
No actual power, authentication or secure-lock claim.

Keep #70 and #72 open. Next audit file and clipboard consumers against
the shared operation contract. Retain installed Linux and BSD profiles,
optional notification integration and release qualification. Reuse the
unchanged localization failure from PR477 with parked #80.

## R1 saved previews and recovery — #70 and #72

The lead owns [#70](https://github.com/gonz0w/aether-desktop/issues/70) and
[#72](https://github.com/gonz0w/aether-desktop/issues/72) from PR469 on
`codex/r1-preference-preview-recovery`. Let a targeted, generation-checked
settings action preview one existing typed appearance choice. Reuse the
core's owned image and resource lease and the native Save/Cancel dialog.
Expose bounded operation status, guarded cancellation and separate
runtime, persistence and recovery outcomes. Verify matching confirmation,
stale requests, lost replies, file conflicts and image restoration.
Never publish a path, X handle or saved-file contents in the operation.
Keep existing configuration, deadlines and single-threaded ordering.

Report unavailable discovery after failed readiness and distinguish
failed and partial autostart from a running or empty session. Preserve
borrowed services, one-shot startup, restart leases and independent apps.
No new resource owner, arbitrary image loading, automatic retries, new
locker, capture, hardware or AMD64 work. Keep #222 flagged and #43/#80
parked. Reuse #469 and existing lifecycle and theme evidence where
unchanged. Require focused Go and native checks, affected builds, manual
rendering, private Linux ARM64 X checks, repository gates, separate
review and signed integration. Keep broader domain, profile and release
qualification open.

The lead retains compact evidence in `builddir/r1-preference-preview-20261213`
(256 MiB) and uses `/tmp/r1-preference-preview-20261213` in the offline
two-CPU ARM64 lab (2 GiB). Reuse the #469 Go cache and PR452 baseline
without changing its files. No VM disks. Review temporary outputs on
handoff. Allow 20 minutes of execution and one diagnosed correction per
failed gate. Stop on an unexplained repeat.

The [focused checks](../verification/VERIFICATION-2026-12-13-PREFERENCE-RECOVERY.md)
passed. A disconnected caller recovered the operation and cancelled it
with the latest token. The original X pixmap and all pixels returned
while the wallpaper sources were unavailable. Native Save kept the
new pixmap and committed the selected key. The real session exposed
unavailable discovery after missed readiness and distinguished a failed
launch from the independent application still running.

An extra `make verify` stopped at the existing desktop configuration
comment manifest mismatch, reproduced on PR469. Leave that review
with #80. The scoped repository checks passed.

Keep #70 and #72 in progress. Next verify the shared session and provider
paths with the accumulated changes, including refusal, disconnect,
restart and logout. Reconcile the file and clipboard consumers against
the operation contract before closing #70. Keep installed Linux and BSD
profiles, theme inspection and release gates separate. Reuse the passing
checks here and in PR469 within their recorded scope.

## R1 session reply handling — #70 and #72

The lead owns [#70](https://github.com/gonz0w/aether-desktop/issues/70) and
[#72](https://github.com/gonz0w/aether-desktop/issues/72) on
`codex/r1-session-replies` from PR468. Check the existing private v2
reply against its verb, owner and snapshot before using it. Distinguish
explicit refusals from lost replies, confirm the saved session settings
against the returned policy, and carry each newly issued operation token
through clipboard metadata reads and one exact action. Exercise the real
owner's rotating identity contract in the fixture. Keep the five-second
limit, one mutation, no automatic action retry and public reply budget.
Reuse the existing transport and domain validators. No new protocol,
image preview, autostart policy, capture, secure locker or other UI work.
Keep #222 flagged, AMD64 deferred and #43/#80 parked.

Require focused negative and positive tests, affected Go builds, race
and vet checks, manuals, repository gates, separate review and signed
integration. Retain source-bound passes for unaffected bus lifetime,
settings and theme behavior. Queue actual-X session, clipboard and
provider regression, including stale and denied results, for the shared
session checkpoint after four to six related changes. Full installed
profiles and native qualification remain separate.

The lead uses `builddir/r1-session-replies-20261213` (2 GiB including
Go cache) and the offline Linux ARM64 lab if needed (2 GiB under
`/tmp/r1-session-replies-20261213`, two CPUs, no new disks). Keep
compact logs through checkpoint review. Review disposable outputs after
verification. Allow 15 minutes of execution and one diagnosed correction
per failed gate. Stop on an unexplained repeat.

The reproduced clipboard failure requires one focused Slate private-X
run now. Reuse PR452's ARM64 core, Form, worker and capture helpers.
The CLI consumes a token, so inspect intermediate metadata through the
fixture's C owner while retaining CLI discovery, stale and clear checks.
Verify keyboard actions, AT-SPI rows, refusal, lock and lost-owner
recovery. Inspect the capture. Preserve the wider shared checkpoint.

The first discovery gate needed the retained D-Bus-enabled Form from
the reduced-cost comparison. That correction passed discovery, paging,
pin, replay refusal, unpin and removal. At the later refresh gate the
driver pressed F5 on the retired pending Form. Wait for AT-SPI to
observe the empty list and active clear button after removal before
the next CLI control. Keep all action assertions and timeouts unchanged.
Stop if this correction fails to pass the refresh gate.

The [focused checks](../verification/VERIFICATION-2026-12-13-SESSION-REPLIES.md)
passed, including the corrected Slate workflow and the separate
unconfirmed provider outcome. Keep both issues open. Next reconcile
settings confirmation and owned image snapshots with the operation
contract, then session readiness and recovery. Check real provider
feedback with the accumulated session tests. Reuse the existing bus
lifetime and theme evidence at its recorded scope.

## R1 BSD SVG comparison — #46

Cam accepted the [renderer decision](../decisions/R1-SVG-RENDERER-2026-12-13.md)
on December 13, 2026. Keep librsvg/Cairo and defer LunaSVG. The lead
records this decision on `codex/r1-retain-librsvg` after PR467.
Reuse PR466–467, check the linked reports and tracker, run repository
checks and require separate review and signed integration. No renderer,
configuration or qualification change. Retain the compact exports and
inputs for the remaining cost checks with #226. Review the stopped Linux
lab's disposable build products when next opened.

Cam owns the renderer decision. The lead compares PR466's exact
15 inputs and separate-directory control on FreeBSD 15.1 and
OpenBSD 8.0 ARM64. Reuse the pinned PR454/464 dependencies and
source, building only the Meson worker and private sample. Compare
outcomes, latency, CPU, peak memory, tools and dependencies. No
new production code, defaults, Linux reruns or release acceptance.
Keep AMD64 deferred, #222 flagged and #43/#80 parked.

Use the lead's `builddir/r1-svg-bsd-20261213` with a 256 MiB
input and receipt limit plus the private FreeBSD overlay and
disposable OpenBSD job. Retain the 80 and 96.44 GiB allowances,
384 GiB aggregate cap and 200 GiB free reserve. Serialize guests
after checking capacity. Limit each to 1,200 seconds of guest
work and one diagnosed correction per gate. Stop on an unexplained
repeat. Review disposable images after export and shutdown. Keep
compact receipts through decision and review. Require matching
inputs, explicit gaps, repository checks, separate review and
signed integration.

Both [BSD comparisons](../verification/VERIFICATION-2026-12-13-SVG-BSD.md)
completed. The isolated candidate produced blank text on both
systems and repeated the Linux filter and relative image gaps.
Keep #46 in validation for remaining platform costs, including the
deferred AMD64 comparisons. Continue independent #70 and #72 work.

## R1 SVG comparison — #46

Cam owns the renderer decision. The lead compares the unchanged
PR452 Linux ARM64 desktop worker with an isolated LunaSVG 3.5.0
sample at `83c58df8103dc7dca423dfd824992af94d49bed6` and its
bundled PlutoVG. Freeze the inputs before measuring. Use a solid
shape, partial alpha, gradient, filter, text, relative image, SVGZ,
scale, explicit size, mirrored and rotated options, malformed input
and oversized geometry. Check dimensions, pixels, refusals, repeated
elapsed time, CPU, peak RSS and dependency costs. Reuse the earlier
SVG-off and platform evidence at its original scope.

Limit the lead's private inputs and exported evidence under
`builddir/r1-svg-comparison-20261213` to 128 MiB. Allow 512 MiB
in the offline two-CPU lab under `/tmp/r1-svg-comparison-20261213`.
Retain inputs and compact evidence through review and decision.
Review disposable build products after export. Allow ten minutes
of build and test work plus one diagnosed correction per failed
gate. Stop on an unexplained repeat. Require source and result
checks, separate review and signed integration. No production
changes, default switch, BSD reruns or release acceptance here.
Leave AMD64 deferred, #222 flagged and #43/#80 parked.

The [Linux ARM64 comparison](../verification/VERIFICATION-2026-12-13-SVG-COMPARISON.md)
covered 15 paired inputs. The sample used less memory on solid
and text controls but lost the offset filter and a relative PNG
when launched outside the image directory. It refused compressed
SVG. Preserve librsvg/Cairo and the SVG-off profile. The BSD
comparison above reused the same inputs.

## R1 build backend decision — #182

Cam selected Meson for R1 on December 13. The lead records the
decision and its limits on `codex/r1-retain-meson`. Reuse PR452–454
and PR464 at their original scopes. Check the pinned source and
fixture hashes, platform results, costs, links and repository
checks. Require separate review and verified signed integration.
No migration, helper removal, new lab runs or release acceptance.
Keep AMD64 deferred, hardware flagged under #222 and #43/#80 parked.

The [decision](../decisions/R1-BUILD-BACKEND-2026-12-13.md) defers
Muon and CMake. Keep #182 open for finishing validation. Continue
with the isolated SVG comparison under #46, then #70 and #72.

## R1 BSD package checks — #182 at PR464

Cam requested completion when a VM slot opens after PR454's
admission timeout. The lead serializes the guests. Counting all
host VMs against an assumed two-VM limit stalled for over 30
minutes even as guests exited. Use the workflow's resource check
after a slot frees up. Allow at most three other guests, check
load and memory twice and retain the disk and parent checks.
Use the prepared FreeBSD ARM64 archive and private overlay for
one package run.
Use only the corrected OpenBSD ARM64 CMake probe with both missing
headers and the retained config.h. Allow 1200 seconds of guest
work on FreeBSD and 480 on OpenBSD. Preserve any failure and stop
on an unexplained repeat. Keep the prior storage limits and owner
under builddir/r1-backend-bsd-20261213 through review and decision.

Require pinned inputs, focused test and stage evidence, shutdown,
unchanged backing disks, local checks, separate review and signed
integration. Reuse PR452–454. Keep Meson authoritative, hardware
flagged under #222, AMD64 deferred and #43/#80 parked.

The [two ARM64 guest checks](../verification/VERIFICATION-2026-12-13-BSD-PACKAGE-CHECKS.md)
passed. FreeBSD built, passed both tests and 27 client checks,
and reproduced 100 staged files and modes after extraction.
Both package previews returned 1 with estimates only. OpenBSD
passed the corrected CMake compile, no-op, CTest and byte-identical
client install. Both guests shut down and the FreeBSD backing
chain retained its file identities. The decision above retains
the original limits of both comparisons.

## R1 BSD bootstrap and packaging — #182 at PR454

Cam owns the decision. The lead compares FreeBSD 15.1 and OpenBSD
8.0 ARM64 tool availability and bootstrap, then checks archive
configuration, the production build, two focused tests, no-op,
DESTDIR and packaged files. Use PR452 inputs and PR453 Linux
results. Probe alternative tools where available. Keep catalog
listings, installed capabilities and measured results separate.
No migration, production change, AMD64, physical or #43/#80 work.

Use builddir/r1-backend-bsd-20261213 for the lead's job controls,
receipts, private FreeBSD overlay and disposable pinned OpenBSD
job. Serialize the guests. OpenBSD admission reserved 96.44 GiB
including pinned inputs, above the initial 90 GiB estimate. FreeBSD
uses an 80 GiB allowance. Both remain under the 384 GiB aggregate
cap with a 200 GiB free reserve. Keep compact evidence through
the decision and review disposable guest artifacts
after verified export and shutdown. Use only guest-local package
preparation and existing trusted inputs. Bound each run to 1200
seconds of guest work and one diagnosed correction per failed
gate. Stop on repeated unknown failure. Preserve gaps and proceed
with the other guest. Require verified inputs, staged manifests,
local checks, separate review and signed integration.

The [BSD packaging comparison](../verification/VERIFICATION-2026-12-13-BUILD-BSD.md)
records a passing OpenBSD Meson build, two tests, 27 staged client
checks and a 100-file package round trip. The separate CMake probe
omitted two headers. A local dependency scan found both after adding
them. Apple macros prevented a local compile of the OpenBSD header.
FreeBSD admission stopped before launch and the queue found no slot
in 600 seconds. The report uses prior FreeBSD bootstrap evidence
and a quarterly catalog calculation. It separates prepared inputs
from executed checks. The follow-up above completed both guest
jobs and reused the passing OpenBSD and Linux results.

## R1 backend prototypes — #182

Cam owns the decision. The lead compares Muon and CMake/Ninja on
the PR452 Linux ARM64 control inputs. Stage the pinned Ubuntu tools
explicitly outside the build. Run the untouched Muon configure once,
then exercise both isolated samples offline. Check generated config,
WM, Buttons, command client, two tests, staged files, dependency
changes, no-op and package costs. No production switch, new default,
#55 retirement, BSD or AMD64 run, hardware or #43/#80 work.

Use private builddir/r1-backend-prototypes-20261213 (512 MiB) and
/tmp/r1-backend-prototypes-20261213 (2 GiB in the existing offline
lab). The lead retains evidence through verified transfer and the
backend decision, then reviews cleanup. Keep the 384 GiB total cap
and 200 GiB free reserve. Bound each sample to 600 seconds plus
up to two diagnosed fixture corrections. Stop on repeated unknown
failure. Preserve gaps and continue the other sample. Require
source and receipt checks, local gates, separate review and signed
integration. Keep the platform comparison and decision with #182.

The [paired prototype report](../verification/VERIFICATION-2026-12-13-BUILD-PROTOTYPES.md)
records a direct Muon configuration failure on option discovery and
the empty Fontconfig version constraint. Both isolated builds passed
the four-target sample, two tests, selective rebuilds and staged
checks. Their templates freeze most feature choices. Keep Meson
authoritative. The BSD comparison above continues this work.
Defer AMD64 to finishing checks. No migration decision yet.

## R1 build evaluation — #182

Cam owns the decision. The lead freezes the Meson compatibility
manifest and measures one offline Linux ARM64 control on PR451.
Compare configuration, native and Go builds, a pure test, staged
install, no-op and dependency rebuilds. Inventory available alternative
tools. Preserve earlier profile evidence. No production build changes,
downloads, migration, #55 retirement or platform qualification.

Allow one 600-second build and one diagnosed correction per failure.
Keep the lead's private files under builddir/r1-backend-baseline-20261213
(512 MiB) and the matching /tmp/r1-backend-baseline-20261213 in the
offline lab (2 GiB). Retain through backend decision and verified
evidence transfer, then review for cleanup. Respect the existing
384 GiB aggregate cap and 200 GiB free reserve. Require source and
stage checks, local gates, separate review and signed integration.
Keep #182 open for the prototypes and decision.

The [Meson control and compatibility manifest](../verification/VERIFICATION-2026-12-13-BUILD-CONTROL.md)
freeze 34 options, probes, generators and the build and packaging
contract. On Linux ARM64 both sample tests passed. All 111 staged
paths match PR444. Twelve Go outputs contain different source roots.
Unchanged configuration required no rebuild. The subsequent paired
comparison staged the missing tools outside the project build.

## R1 foundation and drawing accepted for development — #209 and #210

Cam accepts the four measured variations for continued development
on December 13. The lead closes the finite handoff and native drawing
work on verified integration of the [decision and evidence map](../decisions/R1-FOUNDATION-HANDOFF-2026-12-13.md).
This supersedes the earlier instructions to keep #209/#210 open
for final qualification. Keep the measurements and original limits.
No new runtime, mandatory dependency, service default or release
approval. Require contract and receipt checks, links, local gates,
separate review, signed integration and GitHub reconciliation.

At the combined release checkpoint, #29 owns the four comparisons
and missing counters, #226 the installed profiles and complete costs,
#5 the affected native and support matrix and #79 the release decision.
Keep #222 flagged, AMD64 deferred to finishing checks and #43/#80
parked. PR451 closed both development issues. Continue #182, then
#46, followed by #70 and #72.

## R1 release cost attribution — #209 and #210

Cam owns the handoff. The lead isolates PR449's 6392 KiB Buttons
peak and 280042 ns Form median using its release executables, core,
MFL and offline Linux ARM64 Xorg lab. Cross the two callers in four
balanced blocks. Track Buttons mappings from first map through the
last redraw. Split Form's 1.25× restoration into clear/sync, reads,
observer work and process CPU. Pair with the same number of reads
without Expose. Require matching PR449 pixels, scale, identities,
bounded collection and reconciled counters. Reuse prior independent
checks. Preserve PR437 and PR449 costs, budgets and release holds.
No production or build changes. Keep #222 flagged, AMD64 deferred
and #43/#80 parked.

Allow 180 seconds for 16 launches on the two-CPU, 3 GiB lab and one
diagnosed fixture correction. Stop on repeated unexplained failure.
Reserve 64 MiB each in `builddir/r1-release-attribution-20261213`
and the matching guest /tmp directory within 384 GiB aggregate and
200 GiB free reserve. Retain owned inputs and receipts through review
and open holds. Verify export, stop the lab and require local checks,
separate review, signed integration and issue reconciliation.

The first 16 runs linked the high Buttons observation to LC_CTYPE
pages. Form's matched no-Expose medians varied from 107000 to
203250 ns across servers. To isolate server and launch variation,
compare both retained Form builds side by side on each of four
fresh Xorg servers. Swap sides and first painter, alternate order
within each run and require the same scale and label pixels. Bound
this distinct control to 90 seconds and one diagnosed setup repair
within the same storage and review limits. Do not repeat Buttons.

[Release attribution](../verification/VERIFICATION-2026-12-13-RELEASE-ATTRIBUTION.md)
found 36 KiB more LC_CTYPE pages in the highest Buttons run than
another launch of the same binaries. The second high candidate had
16 KiB more heap. No observed growth followed first map. In 44
same-server Form turns the median paired elapsed change was +2375.5 ns
and Form CPU changed by −2082.5 ns. The direction depended on order.
Keep the matched mapping and screen-read controls for the next
release comparison. Retain PR437 and PR449 exceptions pending a
measured correction or reviewed cost decision. No change to budgets
or installed code. Both exports verified and the lab is stopped.

## R1 staged background and Buttons costs — #209 and #210

Cam owns the handoff. The lead isolates PR447's private background
failure on the same PR444 portal stage. Compare worker selection on
fresh displays, verify root pixels and exercise the affected desktop
and combined service paths. Reuse prior costs at their original scope.
Check PR437's 1× redraw and high-water exceptions with the unchanged
mixed-output driver on matched caller builds. Use the desktop feature
set with Meson release optimization, and inspect startup mappings in
separate launches. Compare the retained current debugoptimized desktop
where inputs permit. Keep frozen limits, original failures and release
dispositions explicit. No production flags, budget changes, full RC,
hardware or AMD64 qualification. Keep #222 flagged and #43/#80 parked.

Lead runs only in the retained offline Linux ARM64 lab, two CPUs
and 3 GiB. Allow 600 seconds for targeted builds, 180 seconds for
each matched six-launch series and 60 seconds per session. Allow
one diagnosed correction per gate. Stop on repeated unexplained
failure. Keep owned artifacts in `builddir/r1-background-buttons-20261213`
and guest /tmp counterpart, 512 MiB host and 2 GiB guest, within
384 GiB aggregate and 200 GiB free reserve. Retain through review
and open holds, verify export and stop the lab. Require identities,
paired raster and counter checks, focused tests, local gates,
separate review, signed integration and issue sync.

[Background and Buttons results](../verification/VERIFICATION-2026-12-13-BACKGROUND-BUTTONS.md)
isolate PR447's failure to the missing compiled worker path. The
staged worker restored identical root pixels on desktop and combined
service runs. Preserve prior measurements at their original scope.
Desktop passed 21 of 21 paired comparisons. Meson release passed 19.
Both 1× Buttons redraw comparisons passed. Keep the 6392 KiB Buttons
peak against 6384 KiB and the 280042 ns Form 1.25× median against
253876 ns open for attribution or reviewed disposition. Separate
mapping runs found equal resident executable pages. Neither new
profile supersedes PR437's exceptions. Retain frozen budgets and
kernel gaps. The export verified and the lab is stopped.

## R1 whole-session service costs and kernel accounting — #209 and #210

Cam owns the handoff. The lead uses PR444's retained portal stage
for three alternating blocks of desktop, broker, Notify, direct
portal and both services. Require the same installed workload,
verified bus owners, stable idle residents, exclusive wait accounting,
bounded cleanup, before/after hashes and separate proposed limits.
Reuse PR443–445 at their measured scopes. Check ARM64 delegation and
private tracing availability. Collect additive kernel wait counters.
Keep missing coverage explicit. No privilege, global tracing, build,
production or budget changes. Retain the Buttons exceptions, physical
flag, AMD64 deferral and parked #43/#80.

Use the stopped offline two-CPU, 3 GiB lab for up to 600 seconds
of session runs, 45 seconds each and one diagnosed correction per
failing gate. Stop on repeated unexplained failure. Allow 512 MiB
each in `builddir/r1-whole-session-20261213` and its guest /tmp
counterpart within 384 GiB aggregate and 200 GiB free reserve.
Keep evidence through review and unresolved holds, retain the #29
baseline, verify export and stop the lab. Require focused tests,
local checks, independent review, signed integration and issue sync.

[Whole-session results](../verification/VERIFICATION-2026-12-13-WHOLE-SESSION.md)
cover 15 successful workloads and logouts in 262 seconds. The broker
and both services added median paired RSS of 13,620 KiB and PSS of
3,719 KiB. All 3,258 idle polls retained the expected residents.
Keep the two partial tree polls and common SVG background failure
visible. Kernel waits reconciled CPU, faults, switches and block
counts. The lab is stopped and the export verified. Reuse the 60
proposals only in matching contexts. Continue with charged peak and
true wakeups where delegated, reviewed #29/#226 limits and #210's
release-layout peak and uninstrumented redraw. No release acceptance.

## R1 active services and browser placement — #209 and #210

Cam owns the handoff. The lead reuses PR444's offline Linux ARM64
stages for #29/#226. Measure three launches each of FvwmNotify and
the direct settings portal on private buses and Xvfb. Alternate
order by block. Retain the broker separately, one-second idle samples,
32 notifications, history and recovery, and 32 typed settings changes
and reads. Require exact process and artifact identities, verified
replies, teardown, counter reconciliation and separate limits per scope.
Keep existing costs, unresolved Buttons exceptions, kernel and full
session gaps. No production, service activation default or budget changes.

Isolate the PR444 browser timeout on the retained Xorg dummy build.
Compare startup monitor choice with the pointer on each output.
If placement depends on prior input, own the fixture's starting state
for both launches. Keep the scaled first map, original scale and
interaction checks, clean restart and actual successor on DUMMY0.
Require the complete slate-dark scenario with the font fault probe.
Reuse other theme and prior support checks at their recorded scope.
Keep hardware flagged, AMD64 deferred and #43/#80 parked.

Use the existing two-CPU, 3 GiB lab. Allow 240 seconds for each
service group and each viewport pass, one controlled placement pair
and one diagnosed correction per failing gate. Stop on repeated
unexplained failure. No downloads or new VM. Reserve 512 MiB each
in `builddir/r1-active-services-20261213` and its guest /tmp counterpart
within 384 GiB aggregate and 200 GiB free reserve. Keep owned evidence
through review or resolution of failures, retain the #29 baseline,
verify export and stop the lab. Require local checks, separate review,
signed integration and issue reconciliation for the completed scope.

[Active service and placement results](../verification/VERIFICATION-2026-12-13-ACTIVE-SERVICES.md)
resolve the PR444 browser timeout. The retained Form sent the same
−1,597 px startup move as the DUMMY0 control. With explicit pointer
origins and the startup notice retired, the full slate-dark scenario
passed first readiness at 1.25× and successor readiness at 1×. No
desktop behavior changed. Six private-bus runs completed. Keep the 18
new proposals scoped to their workloads. The 32 maximal notifications
used 1.31–1.51 CPU seconds per batch. Keep this observation with #29
for release comparison. The lab is stopped.

Reuse these results for #209/#29/#226. Continue with remaining
session-wide service increments, kernel accounting where delegated
and release cost dispositions. Keep #210 open for the uninstrumented
Buttons redraw and release-layout peak. Prior hardware and platform
gaps retain their owners.

## R1 reduced build and optional feature costs — #209 and #210

Cam owns the handoff. The lead measures the #29/#226 reduced and
desktop recipes at PR443 from one Git archive on the existing offline
Linux ARM64 lab. Compare the complete staged files, ELF sections and
resolved libraries. Isolate text graphemes, session D-Bus and Lucide
icons against desktop, and the settings portal against D-Bus. Include
Form and Buttons in each accounting. Exercise the reduced core against
the desktop core on private X and retain matched build and test evidence.
Reuse PR443's paired module launches and earlier functional results.
No production or default changes, performance tuning or cross-profile
acceptance. Preserve both Buttons exceptions, hardware flags, AMD64
deferral and parked #43/#80.

Use two CPUs and 3 GiB, no downloads. Allow 15 minutes per compiler
profile and one diagnosed correction per failing gate. Bound core
measurement to three alternating pairs within 180 seconds per workload.
Stop and preserve evidence on repeated failures. Require verified source,
effective options, focused tests, clean staging and incremental checks,
counter and cost reconciliation, separate review and signed integration.
Use `builddir/r1-reduced-costs-20261213` and the matching private guest
directory under `/tmp`. Allow 512 MiB on host and 8 GiB in the guest,
with a 384 GiB aggregate cap and 200 GiB reserve. Keep receipts and
failures through review and the runnable baseline for #29. Stop the lab
after export.

Build checkpoint. Both extracted-object probes failed to link the
accessibility adapter on the unchanged reduced build. Reuse the
production dependency lists in the Buttons picture and Form scale
fixtures, including Form's optional grapheme adapter. Keep installed
link inputs unchanged. Require both links with the bus off and on,
direct owner and scale coverage, and only the two affected Meson files
changed in the measured source. Preserve the first logs and reuse
unaffected objects in the reduced tree.

[Reduced and optional costs](../verification/VERIFICATION-2026-12-13-REDUCED-COSTS.md)
cover six offline Linux ARM64 stages, 37 focused test passes, ten Buttons
ownership cases and Form font refusal and recovery. All eight probes
match their module's direct library set. The subsequent browser first
map stayed at 1× on DUMMY0 through 185 samples. Preserve the failed
viewport run for browser placement triage before claiming that scenario.
The lab is stopped. Three pairs per workload put the reduced install
2,230,087 bytes below desktop and its median paired core RSS peak
408 KiB lower. Keep 26 proposals separate from the original limits.

Continue #209/#29/#226 with active extra-service workloads, remaining
target and release costs, kernel accounting and reviewed limits.
Reuse the staged binaries and PR443 module pairs. Keep #210 blocked
on the original Buttons peak and redraw dispositions. No release
coverage or hardware status changes.

## R1 paired desktop costs — #209 with #29, #226 and #210

Cam owns the handoff. The lead checks the existing ARM64 Linux labs
for delegated cgroup and private trace access, then measures the
PR262 desktop alone and with one optional module at a time. Reuse
PR442's verified payload and observer. Keep its original measurements
separate. Preserve the Form and Buttons passes and both #210 exceptions.
No kernel, privilege, release, installed default or product changes.
Keep hardware flagged, AMD64 deferred and #43/#80 parked.

Freeze three blocks, parent / Pager / IconMan, IconMan / Pager / parent,
then parent / Pager / IconMan. Use FvwmPager 0 3 or FvwmIconMan with
the existing staged configuration, 1440×900 Xvfb, twelve seconds idle,
the fixed editor, search, files and key workload and normal logout.
Verify executable identity and stable resident membership at each poll,
measure paired sampled totals and increments, retain tree gaps and
report install and dependency costs separately. Use a fresh private
kernel resource only where already delegated. Otherwise leave those
metrics unavailable. Require input and counter reconciliation, cleanup
checks, affected tests, repository checks, separate review and signed
integration. No cross-context limit or closure by inference.

Use one guest at a time. Check the existing AppleHV FVWM lab first,
then the offline drawing lab if needed. Bound inspection to five minutes
and nine runs to 360 seconds plus one diagnosed fixture correction.
Stop on unsafe ownership, changed inputs or repeated failure. Preserve
compact evidence and failures in `builddir/r1-session-features-20261213`
and the matching private guest path under `/tmp` through review, up to
512 MiB each with the 384 GiB cap and 200 GiB free reserve. Restore
owned labs to their initial state after export.

The Podman and Docker labs expose neither a writable cgroup parent
nor private tracing. Keep true wakeups and charged peak null. Within
the same nine runs, use the Linux fixture's existing child subreaper
to account for CPU returned on core wait and orphan collection.
Require a dedicated child-free driver, live core before normal logout,
bounded child collection after Xvfb is reaped and an empty child set
before reporting. Keep this separate from cgroup and idle measures.
Allow the same half-second startup settling period on each side and
record the original bar-ready time separately. Restore pinned libpng
1.6.59 for all nine launches. Test success, failure and bound handling.

[December 13 paired results](../verification/VERIFICATION-2026-12-13-SESSION-FEATURES.md)
cover nine successful desktop sessions, 1,924 resident polls and 59
adopted children reaped with zero exit status. Median paired RSS sums
rose by 6,296 KiB with Pager and 4,260 KiB with IconMan. Neither added
a resolved library. Preserve the 24 separate empirical proposals and
the original limits. Real tree gaps, unavailable wakeups and charged
peak keep #209 open with #29/#226. Both labs are stopped. Reuse these
two extra comparisons and continue with the reduced build and remaining
feature pairs. Keep #210's release-layout and redraw costs blocking.

## R1 desktop idle accounting — #209 with #29 and #226

Cam owns the handoff. The lead isolates the partial PR262 desktop
samples, repairs the test observer and repeats only the desktop workload
with the verified PR262 installed files. Require a failing regression,
focused tests, explicit handling of missing and reused identities,
three independent runs with complete idle samples and intervals before
proposing any sampled limits, signed integration and separate review.
Keep the original profiles, #210 evidence and cost exceptions intact.
No production changes, kernel policy changes or whole-session claims.
Keep physical checks flagged, AMD64 deferred and #43/#80 parked.

Use the offline drawing lab on Linux ARM64 with two CPUs and 3 GiB.
Allow 180 seconds for three sessions and one diagnosed fixture correction.
Stop on a repeated failure, mismatched inputs or missing dependencies.
Retain commands, identities, results and failures through review under
`builddir/r1-session-idle-20261213` and the matching private guest
directory under `/tmp`, up to 256 MiB each. Stop the lab after export.
Keep the 384 GiB workspace cap and 200 GiB reserve.

Checkpoint and remaining acceptance. The original 415 partial polls
repeated two stale startup PIDs. After repair, two idle runs were
complete. Run one lost a real child during collection and gained four
tasks. Preserve all three runs and the incomplete tree. No tree limit.

For a separate resident measurement, bind each idle record to the
installed executable. Freeze the PR262 StartFunction population before
collection. Require the core, Backer, Desktop, Buttons, two Event
instances and MFL with stable PID/start and executable throughout
every sample. Require actual RSS/PSS counters and nondecreasing CPU
ticks across every interval. Retain other descendants and task churn
in the full observer result. Exclude them only from this separately
named resident calculation. The lead may run one set of three sessions
on the same lab within another 180 seconds and the existing space limits.
No retries or pooling. Missing resident data means no corresponding
limit. Verify executable links, raw sums and deltas, cleanup and limits
before review.

[December 13 results](../verification/VERIFICATION-2026-12-13-SESSION-IDLE.md)
record two complete idle runs in each series and the partial tree
observations. The seven named residents were present throughout 641
idle samples in the second series. Five proposed resident limits apply
only to that LinuxKit context. The lab was stopped. Retain the original
48 numeric and five null rows and both #210 exceptions. Next select
whole-session counters on a suitable existing executor and matched
feature costs with #29/#226. No release or supported-build acceptance.

## R1 drawing themes and ARM64 support — #209 and #210

Cam owns the release handoff. The current lead verifies the three G1
configuration and screenshot sets with Terra visual inspection, maps
later clipping and enlarged-text evidence and checks missing ARM64
font lifetime and clipping profiles. Build the two consumers alongside
the probe where supported. Bind the evidence to the measured sources
and reconcile #209's existing limits without repeating performance runs.
Retain the two PR437 blockers. No hardware, AMD64, #43/#80, runtime
defaults or release acceptance changes.

Use the retained Linux lab and private BSD guests with the existing
storage guard, 384 GiB aggregate allowance and 200 GiB free reserve.
Use at most two guests at once and two CPUs each. Allow 15 minutes
per profile plus boot, one diagnosed correction per affected gate,
then record incomplete rows. Keep inputs, receipts and failures under
`builddir/r1-drawing-support-20261213` through review. Limit Linux
output to 1 GiB and retain the BSD runner caps. Stop owned labs after
export. Require identity and screenshot checks, native test receipts,
explicit remaining gaps, repository checks, separate review and
verified signed integration.

Clang sanitizer checkpoint. The first link lacked `__muloti4`. The
reconfigure summary listed compiler-rt, but the effective Meson option
was empty and Ninja omitted it. Stop that recipe and preserve both logs.
For the remaining Clang row, admit one configuration with an explicit
compiler runtime only after checking the generated link commands for all
four targets. Keep ASan and UBSan active. Stop on any mismatch or new
failure. Reuse the other results within the original time and space caps.

[December 13 results](../verification/VERIFICATION-2026-12-13-DRAWING-SUPPORT.md)
confirm the Slate dark, Dune light and enlarged Classic drawing paths
at G1. The resized Classic control and candidate both exceed the display.
Five new ARM64 profiles passed font lifetime and Xvfb clipping checks
across Linux, FreeBSD and OpenBSD. Reuse the ordinary Linux GCC result.
The Clang sanitizer build passed with an explicit compiler runtime.
The FreeBSD run passed after correcting the SSH readiness timeout.
These focused checks leave 48 numeric limits and five missing desktop
measurements unchanged. Both Buttons exceptions remain release blockers.
Continue #209 session and feature costs with #29 and #226. Carry the
release layout, uninstrumented comparison and remaining #210 support
checks to the combined checkpoint. Keep physical docking with #222,
AMD64 deferred and #43/#80 parked.

## R1 Buttons cost attribution — #209 and #210

Cam owns the handoff. The current lead isolates PR437's two exceptions
on the retained offline Linux ARM64 drawing lab (2 CPUs, 3 GiB).
Compare the verified caller control, candidate and a diagnostic relink
of unchanged candidate objects. Test whether executable placement
accounts for startup RSS. Split 1× timing into clear/sync, image reads
and observer work. Compare Xorg, Buttons and observer CPU against a
no-Expose control. Reuse PR437's other checks and frozen limits.

Use six balanced orders, fresh Xorg servers and 11 paired samples
per launch. Bound measurement to 120 seconds and one diagnosed harness
repair. The lead retains hashes, logs and receipts through review in
`builddir/r1-buttons-attribution-20261213` and the matching guest
directory under `/tmp`, up to 32 MiB each. Stop the lab after export.
Require source and pixel checks, raw counter reconciliation, repository
checks, separate review and signed integration. No shipped build,
workaround or threshold changes. Keep unexplained costs blocking and
record what a follow-up can establish. Physical checks stay flagged,
AMD64 deferred and #43/#80 parked.

Result, December 13. The [attribution report](../verification/VERIFICATION-2026-12-13-BUTTONS-ATTRIBUTION.md)
records 18 launches and 198 matched pairs. The ARM64 linker produced
three extra resident pages in the candidate. Restoring offsets with a
private relink removed all three. Do not ship the diagnostic padding.
The 605458 ns redraw did not recur. The original elapsed sample cannot
separate observer, server and module costs. The lab is stopped.

Retain both PR437 exceptions as release blockers pending an attributed
fix or reviewed disposition. Check the actual release layout and
retain uninstrumented comparison at the combined candidate checkpoint.
Keep the original limits. Next reconcile the remaining #210 theme and
enlarged-text captures and support gaps. Continue #209's outstanding
profile accounting with #29/#226. No release or platform acceptance.

## R1 mixed-output redraw and idle costs — #209 and #210

Cam owns the handoff. The current lead compares Form labels and Buttons
titles on private mixed-density Xorg dummy outputs. Reuse PR436's verified
caller control and candidate, prior input and protocol results and the
existing profile policy. Require placement, scale and pixel witnesses,
bounded idle and repaint measurements, process counters, X error checks,
separate review and verified signed integration. No runtime or default
changes. Keep physical checks flagged, AMD64 deferred and #43/#80 parked.

Use the retained offline Linux ARM64 drawing lab (2 CPUs, 3 GiB) for
three alternating pairs within 120 seconds and at most one diagnosed
fixture correction. Retain compact results and failures in
`builddir/r1-drawing-repaint-20261213` and the matching guest directory
under `/tmp`, up to 32 MiB each through review. Stop the lab after export.
Keep wider release and visual acceptance separate.

Result, December 13. Six complete runs restored all 396 crops and
showed no spontaneous restoration in 18 idle intervals. The
[measurements](../verification/VERIFICATION-2026-12-13-DRAWING-REPAINT.md)
record the initial placement correction and 19 of 21 costs within
reference limits. **Keep release acceptance blocked** on Buttons
1× maximum redraw (605458 ns against 511168) and VmHWM (7348 KiB
against 7344). Both came from run 3. The high-water mark preceded
timed redraw. Next isolate initial process memory and observer versus
server latency under #209/#210 before accepting either cost. Retain
the control limits. Theme review, support and full profile checks
remain open. The lab is stopped.

## R1 drawing lifecycle and request budgets — #209 and #210

Cam owns the handoff. The current lead batches Form and Buttons resize,
iconify, remap and Form destruction while a Colorset replacement is pending.
Keep the PR431 case intact. Reuse its binaries, PR432 caller control,
PR433 timings and PR262 profile receipts. Compare three new runs per side
through the same private xtrace on Linux ARM64. Use the control alone to
derive count envelopes under the existing profile policy. No production
or default changes. Keep physical checks flagged, AMD64 deferred and
#43/#80 parked.

Use PR431's offline drawing lab (2 CPUs, 3 GiB), private Xvfb, no downloads
or installs. Limit the campaign to 120 seconds and one diagnosed fixture
correction. Keep compact results and failures under
`builddir/r1-drawing-lifecycle-20261213` and its guest counterpart in
`/tmp`, at most 32 MiB each through acceptance review. Stop after export.
Require pixel, window-state and X error evidence, bound comparisons,
repository checks, separate review and a verified signed tree. Missing
profile and release evidence still blocks its dependent acceptance.

Result, December 13. Both direct cases and six paired-workload runs
passed on Linux ARM64 Xvfb. Both consumers resized and unmapped. Form
retired while the tile was pending and Buttons remapped after publication.
All nine request metrics matched the caller control. The
[reference manifest](../verification/R1-BUDGETS-2026-12-13.json) also
reuses 18 complete PR262 rows. Five desktop limits remain unavailable.
The [handoff and evidence](../verification/VERIFICATION-2026-12-13-DRAWING-LIFECYCLE.md)
identify missing #29/#226 profile coverage for #209. Next for #210,
reconcile mixed-scale Form and Buttons drawing, redraw latency and idle
repaint evidence before the remaining visual and support checkpoint.

## R1 X reply waits and timing — #210

Owner Cam, lead current chat. Base merged PR432. Reuse its exact candidate
and historical-caller control binaries, verified traces and passing Colorset
workload. For direct runs, measure elapsed time in the interposable Xlib
reply API and count nested readable-poll calls for that display socket.
For separate proxy runs, timestamp each request and its first and final
reply with the retained xtrace. Reconcile response-bearing sequences
against PR432 and distinguish multi-packet replies. Neither measurement
isolates raw uninstrumented X server time or proves kernel descheduling.

Run candidate/control/control/candidate in each mode under private Xvfb
with the same retained offline Linux ARM64 container, two CPUs and 3 GiB.
Set a 120-second campaign limit and retain no more than 24 MiB in
`drawing-wait-timing` beside the isolated checkout. Compile only the
private preload observer, without system packages or production changes.
Retain failed evidence and stop the container after export. One diagnosed
fixture correction, then checkpoint. Integration requires source-bound
workload and timing receipts, repository checks, independent review and a
signed tree. Preserve the hardware flag, AMD64 deferral and #43/#80 parking.

Timing checkpoint: all eight initial workloads passed and the direct poll
observations are retained. Stock xtrace prints monotonic output in steps of one
millisecond, coarser than this workload. One diagnosed correction wraps
only the proxy timestamp formatter for higher-resolution monotonic
output. Repeat the four proxy runs only, under a 60-second limit and the
same total retained-output bound. Keep the original proxy evidence as
the resolution control and keep the workload free of the proxy preload.

Result: the four direct, four stock proxy and four higher-resolution proxy
workloads passed with matching paint and lifecycle receipts. The direct
probe observed the same reply-call count for each module in candidate and
control, with readable X-socket polls in all measured calls. The finer proxy
observations matched the prior wire counts and establish scoped latency
samples, with no systematic change established. Lab shutdown and export
completed. [Wait and timing report](../verification/VERIFICATION-2026-12-01-DRAWING-WAIT-TIMING.md).

## R1 consumer X protocol observations — #210

Owner Cam, lead current chat. Base merged PR431. Reuse the passing pending
Colorset workload, its Linux ARM64 build and the retained xtrace 1.4.0-1
package. Measure requests and replies per real module connection, including
startup and teardown, and identify each connection from its outgoing WM_NAME.
Keep initial and reopened Buttons separate. Replay the exact pre-G1 Form
and Buttons caller hunks on current source as the isolated control. Core,
libraries, other module source, harness, X server and tracing tools stay
shared. This covers one matched workload. Reply counts do not establish
blocking waits or timing. Reuse previously observed request and latency
evidence at its original scope.

Use the offline owned container, two CPUs and 3 GiB, without a system
package install. Extract the retained package in a private directory.
Verify retained inputs, save candidate modules and build only the two
baseline module targets, then restore their source. Cap build and ordered
candidate/control/control/candidate workload at a combined 180 seconds
and retained logs at 20 MiB under `drawing-wire-counts`. Stop the owned
container after export. One diagnosed fixture correction, then checkpoint.
Integration requires matching workload receipts, repository checks,
independent review and signed tree verification. No production patch,
release, physical or additional platform qualification.

Setup correction: the offline guest does not ship git. Package extraction
completed, but source and runtime remained untouched. Apply and verify the
same reverse patch on the host copies and admit only those two files in the
guest. Save and restore the original caller files, and retain the setup
failure. Keep the experiment bounds and run order.

Wire checkpoint: the first candidate workload completed under xtrace.
The summary refused repeated reply sequences, which are valid for
ListFontsWithInfo. The candidate/control binary hash check also exposed
that Git skipped the nested host patch. Replan one continuation using
strict patch application to the two named copies and require both binary
hashes to differ. Count response-bearing requests separately from reply
packets. Reuse the completed candidate trace and acquire only the three
missing runs. Preserve both prior logs. Stop on further setup, workload
or identity failure.

Result: all four traced workloads passed. Whole-connection request,
response-bearing sequence and reply-packet counts matched in all runs.
One control had a different passing Buttons pixel sample after Expose.
The build and source were restored and the lab stopped after export.
[Wire count report](../verification/VERIFICATION-2026-12-01-DRAWING-WIRE-COUNTS.md).

## R1 drawing with a pending Colorset — #210

Owner Cam, lead current chat. Base merged PR430. Extend the existing held
image-worker and Colorset fixtures with one real Xvfb case for Form and
Buttons. Verify old background and text pixels before and after Expose
while a replacement is held. Retire one module while the replacement is
pending. Release the worker, observe the new pixels on the surviving Form,
then reopen Buttons on the current resource. Keep the existing core
Colorset gate independent. Reuse prior clipping, scale and request evidence.

Use the same owned offline Linux ARM64 container and incremental build,
two CPUs and 3 GiB, with a 180-second compile/test bound and 4 MiB for logs
under `drawing-pending-colorset`. Preserve fixture failures and stop the
container after export. One diagnosed fixture correction, then checkpoint.
Integration requires focused runtime, repository checks, independent review
and signed tree verification. No runtime implementation, native platform
claim beyond this profile, wire timing, release or physical-hardware work.

First run: the independent Colorset test passed. The new case reached old
Buttons window destruction, worker release and blue Form paint, then
failed because the new Buttons client reused the numeric XID. The
proved absence of the original window is the lifecycle boundary. Remove
only the incorrect XID inequality, record reuse, and retain the blue
paint requirement on the reopened client. Retry only the new case.

Result: the focused retry passed. Form and Buttons repaint the old
Colorset while held, the old Buttons window is destroyed before release,
and Form plus reopened Buttons show the new Colorset afterward. Export
and lab shutdown completed. [Pending Colorset report](../verification/VERIFICATION-2026-12-01-DRAWING-PENDING-COLORSET.md).

## R1 drawing clip request counts — #210

Owner Cam, lead current chat. Base merged PR429. Measure requests submitted
for unclipped text, the pre-G1 Form clip sequence and the current helper with
identical warmed paint inputs on Xft, XFontSet and XFontStruct. Keep the
existing pixel, cleanup and no-op assertions. Compare against the pre-G1
source and reuse the prior matching application workloads. This scope covers
requests around the draw operation. Wire round trips, full consumer counts,
pending-resource behavior and remaining support profiles stay open.

Reuse the stopped offline Linux ARM64 PR429 container and incremental
profile, two CPUs and 3 GiB, no package changes. Admit only the fixture C
overlay after checking the retained input. Bound the build and three cases
to 90 seconds and the retained receipts to 2 MiB under
`drawing-request-counts` beside the isolated checkout. Retain the stopped
lab and evidence. One diagnosed fixture correction, then checkpoint.
Integration requires passed focused checks, repository checks, independent
review and signed tree verification. No production code change.

Result: all three Linux ARM64 Xvfb tests passed. The helper matches the
pre-G1 Form sequence in each of the four backend and Render observations.
The lab was stopped after export. [Request count report](../verification/VERIFICATION-2026-12-01-DRAWING-REQUEST-COUNTS.md).

## R1 native drawing core fallback — #210

Owner Cam, lead current chat. Base merged PR428. Reuse PR352 for Xft,
XFontSet and Render-disabled behavior, and PR276/PR367 for mixed-scale and
Form paint boundaries. Add an explicit XFontStruct test mode to the existing
real-X clip fixture by refusing XCreateFontSet in the probe only. Run the
three clip cases in one Linux ARM64 profile, keeping the existing assertions
for clipping, cleanup, allocation failure and no-op requests. Record source,
runtime and fixture failures. Use one disposable retained-image container
with two CPUs, 3 GiB, no packages and one diagnosed correction if needed.
Integration requires repository checks, separate review and a signed tree.
No runtime source change. Complete #210 only after its remaining support,
request-cost and pending-resource criteria are covered.

Setup checkpoint: the first configuration lacked Go on PATH. The corrected
attempt found Go and then refused the system libpng 1.6.43. Neither attempt
compiled or ran the probe. The same image contains the retained libpng 1.6.59
build prefix. Select one fresh configuration with both explicit retained
tool and library paths, the same offline container and a 180-second limit.
Verify the selected version and retain both configuration failures. If the
focused continuation fails, preserve and checkpoint.

Result: the final configuration built the probe and all three Linux ARM64
Xvfb cases passed. The new case confirms XFontStruct under Render-disabled
Xvfb. The retained control cases confirm Xft and XFontSet. The owned lab
was stopped after export. [Focused report](../verification/VERIFICATION-2026-12-01-DRAWING-CORE-FALLBACK.md).

## R1 clipboard metadata and session boundary — #62/#63/#71/#74

Owner Cam, lead current chat. Base PR426. First clipboard batch: execute the
authored configured-session pause acknowledgment and refusal fixture, clipboard
transport, session service and CLI tests. Reuse C1 native owner and PR421 real-X
metadata view evidence. Diagnose failures before one focused correction. Preserve
initial blocking, exact-reference operations and terminal cleanup. Record each
result with the actual toolchain and distinguish fixture locker behavior from
#225 secure readiness. No payload transport, capture default, physical hardware
or release matrix change is selected. One reused Linux ARM64 lab, 6 GiB RAM,
20 MiB retained evidence under the batch root, no new packages or cleanup.
Repository checks, separate review, signature and exact tree gate integration.

Result: all selected clipboard, session-service, CLI and configured-session
checks pass on Linux ARM64 in ordinary and race runs. The fixture confirms
pause acknowledgment and refusal and terminal cleanup. Capture remains off
pending actual locker readiness. [Runtime report](../verification/VERIFICATION-2026-12-01-CLIPBOARD-C2-RUNTIME.md).

## R1 shaping FreeBSD AMD64 checkpoint — #54

Owner Cam; lead current chat. Base merged PR425 `9e90361da`. Select the
matching FreeBSD architecture to reuse the existing pkg collector and warm lab.
Qualify the unchanged candidate in Xvfb at 16 and 32 pixels, take five ordinary
samples with the pinned ARM64 font and workload, and collect installed package
and ELF costs against the retained native Form binary. Report TCG emulation
explicitly and reuse both ARM64 passes. Preserve diagnostic results and allow
one diagnosed correction per affected check. Separate review and signed DCO
and canonical tree verification gate integration.

Use a new owned child and private EFI variable copy after verifying retained
backing-chain and firmware identities and checking for active use. One TCG VM,
2 CPUs and 4 GiB RAM. Evidence cap 96 MiB, child growth cap 2 GiB, host reserve
200 GiB. No package install, downloads or cleanup. Export and verify receipts
before stopping the child. No production adoption or broader matrix selected.
Hardware #79/#222 stay flagged and #43/#80 stay parked.

Preflight stopped before boot on stale writable EFI metadata. The later
successful AMD64 grapheme run used that variables file writable. Retain
both digests and use a verified private copy of the current inactive variables
file for one boot attempt. The code firmware, disk chain and strict pinned
SSH host identity still require exact matches.

Disposition: FreeBSD AMD64 passed the ordinary/enlarged Xvfb checks, five
TCG workload samples and specified installed package and ELF costs against
native Form. Both ARM64 passes are reused. All 31 artifacts were verified and
the private child stopped with backing inputs unchanged. The remaining
platforms are Linux AMD64 and both OpenBSD architectures. Production adoption
stays deferred. [Report](../verification/VERIFICATION-2026-12-01-SHAPING-FREEBSD-AMD64.md).

## R1 shaping platform and cost checkpoint — #54

Owner Cam; lead current text/input chat. User continuation on 2026-12-01 selects
one bounded platform/cost batch from merged PR424 `09f75110f` on
`codex/r1-shaping-platform-cost`. Prior candidate delivery merged as PR424;
#57 remains closed. Outcome: add one justified BSD target and comparable
same-candidate cost observations before any production shaping adoption.

Selected stories, one coherent checkpoint/integration:
1. Qualify the unchanged retained PangoXft candidate on FreeBSD15.1 ARM64,
   ordinary and200% text. Use a new private child of the retained warm base;
   verify full backing identities and no active writer before creation/boot.
   Reuse Linux three-scene/edit/bidi/sanitizer results and all unchanged
   production Flocale/grapheme/IME/AT-SPI checks. No full WM/support matrix.
2. Reuse measure.c's small fork/exec launcher for five identical ordinary-scene
   candidate processes per Linux ARM64 and FreeBSD ARM64, with /bin/true
   controls. Record whole-child elapsed/user/system/RSS and per-operation
   observations. The fixed workload includes actual paint/readback/PPM export;
   no new probe mode or engine change. Do not call this startup-only, idle,
   allocation, interactive latency or equivalent-backend ranking.
3. Collect current specified runtime/build package-root closures, resolved ELF
   files and full-versus-incremental installed sizes. Reuse Debian collector
   policy and retained package data where valid; add bounded FreeBSD installed
   metadata support. Explicitly reconcile baseline/native-private versus distro
   libpng provenance, base-system/unowned files and incomplete toolchain costs.
   Compare against the named Flocale/native baseline, not the scalar toy.
4. Publish one source-bound two-profile cost/platform report and remaining
   six-target ledger, review and merge ready tools/evidence. Adoption stays
   deferred; no issue closure, optional consumer migration or default change.

First FreeBSD build stops at Clang19 -Wsometimes-uninitialized in the probe's
edit position: the compiler does not infer that require(run && lookup(...))
exits before any use on failure. Initialize both operation-local position
records explicitly; retain assertions and Werror. One affected recompilation,
then the selected native checkpoint; preserve original source/archive/build log.
The retained-run API/paint/edit algorithms and all production code are unchanged.

Guest preflight confirms FreeBSD15.1-RELEASE-p4, PangoXft1.57.1, Xft2.3.8,
Fontconfig2.17.1 and Clang19.1.7 already installed. Its packaged DejaVu hash
differs from the retained Linux font; use one private Fontconfig configuration
and the pinned Linux DejaVu bytes on both new measurement profiles. No system
font/config/default changes; record this controlled-font scope and native-font
identity separately. Actual VM uses the retained2GiB recipe, below4GiB cap.

The first FreeBSD cost launch control fails with exit127 before any sample:
/bin/true is not an external executable there. Metrics/logs establish ENOENT,
not a measurement failure. Resolve the existing external true via the controlled
PATH and record its exact path/hash; one affected cost confirmation in a new
output directory. Preserve the failed control and original driver archive.
Kernel-reported zero ru_maxrss remains an observation, never zero-memory proof.

Linux five cost samples pass. Its specified runtime closures are complete,
but the inherited Debian resolver deliberately leaves build dependencies that
use installed virtual Provides unresolved. Raw metadata identifies each actual
provider; this is a collector capability gap, not missing packages. Extend only
the new collector with a subclass: retain existing direct resolution, admit a
unique installed provider only with matching name/architecture and, where
required, a proved provided version. Ambiguous/incompatible providers stay
partial. Leave historical costs.py unchanged, add focused pure tests and run
one affected Linux collection in a new directory. Reuse FreeBSD observations
at their exact original collector hash; no target or measured workload rerun.

Linux unmeasured preparation initially omitted a display and refused before
painting. Retain that diagnostic; the existing owned-Xvfb driver supplied the
one corrected preparation. Both profiles use warm file/font caches before
sampling; no cache flush, cold-OS startup or host-load isolation is claimed.

Only test/evaluation tooling and owning docs may change. No production renderer,
new mandatory dependency/toolkit, package upgrade/removal, physical acceptance,
#43 or #80 work. First query installed prerequisites; no package/download
bootstrap selected. Unavailable prerequisites stop that target while independent
cost/source work continues. Preserve every failed/unavailable receipt. Diagnose
source/logs before at most one specifically justified affected correction;
repeated unexplained failure stops/replans rather than widening the batch.

Resource/artifact authority before generation: isolated worktree retained;
new owner root `r1-ime-isolation/shaping-platform-cost`. Compact evidence<=128MiB,
source/staging/build<=512MiB per guest; new FreeBSD child allocated growth<=2GiB,
lab increment<=4GiB, host reserve200GiB. Reuse canonical media/source/font inputs;
no new downloads or cleanup. Linux owned container CPU2/RAM6GiB/pids512 and one
new FreeBSD ARM64 child CPU2/RAM4GiB, run sequentially (owned active RAM<=6GiB).
Existing unrelated QEMU remains untouched. Record actual HVF/guest/kernel/package
identities, distinguish hardware acceleration from physical/default-X/native
release qualification. Preserve backing chains, private child, binaries and
failure/final evidence through review/support; export and SHA256-verify compact
receipts before stopping only owned environments. No deletion selected.

Lead owns VM/container execution, tracker and integration. Selected analyst may
inspect retained ownership read-only; bounded implementer may own test/cost
helpers only; separate reviewer authors none of the final change. At most3
children and no nested helpers; runtime model attestation remains unavailable.
Local repository/static checks, affected tool compilation, selected platform/
cost outcomes, separate review, signed actual-author DCO and exact canonical
head/tree gate merge. Broader #54 font/consumer/platform/complete cost gaps stay
open. Hardware #79/#222 flagged; #43/#80 parked.

Checkpoint disposition: FreeBSD ARM64 ordinary/200% candidate checks pass after
the diagnosed initialization-only build repair. All five same-workload samples
pass per ARM64 environment; current specified runtime/build package sets resolve
on both, with Linux virtual-provider correction limited to the new collector.
Original failed build/control/preparation and partial collection remain retained.
[Platform/cost report](../verification/VERIFICATION-2026-12-01-SHAPING-PLATFORM-COST.md)
and machine receipt record exact profiles, same source/workload/font proof,
coarse base-package/private-PNG attribution and full-versus-incremental limits.
All269 raw files (87,889,097bytes) exported/hash-verified; owned environments
stopped sequentially, FreeBSD backing parents unchanged. No package/download/
cleanup or production change. Nine pure tests/static/repository checks pass;
separate final review and signed canonical tree remain integration gates.
Four target profiles and full production/font/input/complete-cost adoption
remain open. Reuse these passes at their exact scope in the next #54 batch.
Delivery: [PR425](https://github.com/gonz0w/aether-desktop/pull/425). The bounded
implementation/qualification batch is complete; review/signature/merge evidence
is retained with that PR, while the full #54 contract remains open.

## R1 retained shaping-run candidate — #54

Owner Cam; lead current text/input chat. User continuation on 2026-12-01 selects
one bounded shaping/adoption-evidence batch from merged PR423 `927589ad2` on
`codex/r1-text-run-adoption`. #57 is closed; do not reopen its accepted work.
Outcome: resolve the missing rendered/editable PangoXft candidate evidence
before any production shaping dependency/default decision. Existing Flocale
re-encodes/reorders substrings and Form measures independent logical prefixes;
wrapping those results as one shared shaped run would freeze that mismatch.

Selected stories (one coherent integration/checkpoint):
1. Add an eval-only retained PangoXft layout interface with explicit byte/scalar/
   backend-cluster/pixel domains. Use the same layout for actual draw, cursor/
   hit geometry, wrap/ellipsis and a bounded literal-byte edit workload.
2. Add a real-X candidate probe and driver over the frozen18-case workload plus
   named positive/negative edit and bidi cases. Preserve exact original bytes,
   prove hit/cursor ownership and redraw after edits; reject malformed/NUL and
   bound text/run/output. Candidate is not a replacement Form/XIM widget.
3. Execute one combined owned Linux candidate checkpoint at ordinary/enlarged
   sizes and representative dark/light/classic scenes. Inspect screenshots;
   record font selection/missing coverage and scale/layout replacement/teardown.
   Reuse existing Flocale, Unicode, IME and AT-SPI evidence at its exact scope.
4. Publish source-bound results and a scoped shaping disposition/gap list for
   adoption, with separate code/ownership/dependency costs. Separate final review,
   local checks and signed actual-author DCO/canonical tree gate ready merge.

Visual export diagnosis after the geometry/sanitizer passes: actual X pixmap
ink is positive but all exported PPM pixels are black. The probe uses XImage
color masks, which are empty for this Pixmap capture. Correct export to the
validated matching default TrueColor visual's masks; add independent PPM
background-RGB/nonblank checks. This invalidates capture acceptance, not the
retained logical edit/geometry passes. Preserve black exports and initial/final
source/binary identities; one affected three-scene capture confirmation. Raise
this batch's retained evidence cap from60 to80MiB before generation to retain
both outcomes without cleanup (under2GiB lab increment/reserve200GiB unchanged).
Reuse the passing scoped lifetime sanitizer; mask-source/output checks add no
allocation/lifetime ownership. Stop if corrected capture still fails unexplained.

First combined build and three candidate scenes pass, with full18-case boundary
and8-edit/protocol observations. Separate review identifies an evidence gap:
non-ASCII hits at byte0 and a logged bidi walk do not positively challenge
multi-scalar trailing conversion or visual order. Strengthen only the probe with
an e+acute right-half hit (known byte3/trailing2) and RTL interior caret ordering
plus a nonmonotonic logical-byte visual walk. Preserve initial pass receipts;
confirm those changed geometry assertions at the same three sizes/scenes. No
production path is rerun. Scoped candidate ASan/UBSan remains at this checkpoint.

Separate source review found post-edit caret offsets could become interior
positions when insertion or deletion joins neighboring clusters. Before runtime,
repair both operations to advance to the resulting cursor boundary and add exact
combining-insert/RI-delete byte+caret oracles. This is source-found candidate
correctness work, not a claimed executed red/green or production defect.

No production renderer, toolkit/dependency/default adoption, normalization of
identity, new UI/configuration, provider change, hardware, #43 or #80 work.
All six targets remain in #54; this Linux candidate does not silently narrow
support or pass full costs. No native preedit, arbitrary client scaling or full
editable-control acceptance follows. If rendered geometry exposes a defect,
retain it, diagnose source/logs first, allow one specifically diagnosed affected
correction/confirmation; stop repeated unexplained failure rather than broaden.

Artifact authority: reuse isolated source and owned stopped container
`fvwm-x-ime-isolation-20261129` (CPU2/RAM6GiB/pids512). New host/guest
`r1-ime-isolation/shaping-run` and `/tmp/shaping-run`: compact evidence<=80MiB (diagnosed export retention above),
rebuildable candidate<=256MiB, lab increment<=2GiB, host reserve200GiB. Retain
failed/final receipts and source identities through integration/support review;
no cleanup, new downloads, packages or VM launch selected. Check capacity before
build/runtime; verify exports then stop only the owned lab. No new full matrix
for an evaluation-only code checkpoint. Lead owns execution/tracker/integration;
selected analyst/implementer roles may handle bounded nonoverlapping source,
separate reviewer authors none of the required final change, at most3 children
and no nested helpers. Runtime role/model attestation unavailable; requested
settings do not prove observed routing.

Disposition: retained-layout candidate implementation and selected Linux
qualification are complete. Final ordinary/enlarged3scene captures pass after
one diagnosed export correction; all18 corpus cases/8 edits, positive combining
hit and bidi geometry, negative admission and actual paint/wrap/ellipsis pass.
Scoped pre-mask-correction candidate ASan/UBSan/leak check passes and remains
source-labeled; no lifetime code changed afterward. Lead inspected final renders;
missing fonts and full supported-platform/cost/production-consumer gaps remain
explicit. All37 raw artifacts (64,217,813bytes) exported and SHA256-verified;
owned container stopped, no cleanup. [Report](../verification/VERIFICATION-2026-12-01-SHAPED-RUN-CANDIDATE.md)
and machine receipt retain initial black exports, original inputs and final
proof. Separate final review and signed exact-tree integration gate delivery.
Production shaping adoption stays deferred; no default/dependency was adopted.
Next #54 work must resolve the named optional consumer/platform/cost boundary,
not repeat these accepted candidate or unchanged Form/IME/AT-SPI checks.

## R1 native control acceptance completion — #57/#54

Owner Cam; lead current text/input chat. Resumed on 2026-12-01 from merged
[PR421](https://github.com/gonz0w/aether-desktop/pull/421) `8d05dcf1d` on
`codex/r1-control-acceptance`; prior source and1224-artifact evidence retained.
One active batch, selected from the existing frozen #57 acceptance:
1. Diagnose the stopped full settings-menu route and candidate/unchanged Form
   IME startup using retained source/logs first. Choose at most one narrowly
   discriminating fresh diagnostic per path only after stating its hypothesis;
   do not blindly repeat acceptance or reset the old attempt count.
2. Complete actual nested appearance keyboard Choice-to-Save/Cancel and
   predictable return. Reuse prior save/cancel/color/theme results.
3. Observe real palette/overview/inspector names, roles, focus/selection and a
   supported action; map shipped bar command controls to the existing optional
   profile and preserve its explicit Panel/Tray/swallowed/unnamed exclusions.
4. Consolidate fresh focused evidence with still-valid PR410–421 checks, obtain
   separate review, integrate the ready coherent checkpoint, and close #57 only
   if all frozen criteria have sufficient linked results. Full #54 shaping and
   matching/default adoption remain open; no artificial closure subtickets.

Diagnosed story1 repair: the bounded native trace loses the final menu keys
before menu_shortcuts. Source shows the timeout helper updates the authoritative
FEvent cache while its caller classifies a stale local MotionNotify; motion
coalescing can replace a newly acquired KeyPress. Lead selects one operation-local
refresh from the existing cache before classification, preserving masks, dequeue
order and barriers. Confirm with identical retained menu keys/counts/deadlines;
no timing relaxation or direct-command substitute. Passive unchanged-Form XRecord
separately locates IME startup at XOpenIM transport-selection response absence,
before IC creation/Choice handling; provider internal cause remains unproven.
No renewed IME acceptance is selected without a provider/provenance decision.

Provider qualification decision after diagnosis: installed Fcitx5/modules/core
are Ubuntu5.1.7-1build3 (2024 no-change rebuild); official upstream5a875292
(2025-03-26) fixes a missed-XCB-event wakeup. The fresh trace establishes only
transport-selection reply absence, not that exact internal cause. Lead selects
one bounded private test-provider backport qualification under #54: pin official
5.1.7 source plus that exact patch, inspect build prerequisites and package dry
run before any install, build a private prefix without replacing system Fcitx,
then one current Form acceptance profile if build succeeds. This is optional
fixture dependency qualification, not product dependency/default adoption.
New source download <=32MiB, unpack<=256MiB, build/prefix<=2GiB and development
packages<=512MiB within the existing8GiB lab increment; no package removal or
runtime-provider upgrade. Stop on new mandatory product choices, unavailable
prerequisites or repeated unexplained failure. Retain vendor baseline hashes,
source/patch/package manifests and failures. Reuse all unrelated current passes.

Diagnosed story2 blocker: actual keyboard preview opens and Cancel returns its
editor with saved preferences unchanged, but the next preview is blocked by
unconfirmed/conflicted recovery. Retained commands show PR421's lazy private
preview focus Style emitted after resource apply; Style advances the core
appearance generation. Select the narrow repair: publish that once-per-owned-
alias focus policy before appearance query/lease acquisition in both preview
start paths. Preserve conflict/generation checks and barriers. Add ordering
coverage and one affected native Save/Cancel confirmation, reusing all unrelated
passes. The earlier unowned-root refusal was uninstalled fixture setup: build
and select the existing enabled SVG helper and witness real core-owned root;
no root/provider response is manufactured. A separate action-observer assertion
was corrected from outbound to actual inbound menu command direction.

If the pinned private provider builds and its mapped executable/modules/library
closure is verified, qualify current Form with the unchanged ten-case IME
profile, then one narrow Input→Choice→Input/reverse-Tab composition/Space
ownership profile. This fills PR421's changed Choice/XIM coverage rather than
multiplying unchanged provider-loss/withdrawal cases. Preserve vendor startup
failure and actual private provider identities; neither a version string nor a
successful provider build is an IME pass. Record map proof during each run.

No broad rewrite, new toolkit/dependency, payload/restore or locker change,
physical qualification, #43 or #80 work. Hardware #79/#222 remain flagged.
Lead owns tracker, native execution, integration and acceptance decisions.
Bounded source/fixture diagnosis may use selected implementer/analyst roles;
separate reviewer authors none of the required final change. At most3 children,
no nested helpers; requested roles/settings remain distinct from observed model
attestation (unavailable). Preserve other threads and the dirty primary checkout.

Stopping rule: preserve prior failures. A newly diagnosed concrete cause may get
one affected correction/confirmation; repeated unexplained failure stops that
path and returns a precise blocker while independent selected stories continue.
No extra full matrix or package bootstrap for this feature checkpoint. Refresh
only invalidated checks; broader support/native-release/hardware gates retain
scope. Signed actual-author DCO, exact reviewed tree/signature and local static
checks gate source integration under the existing standing owner authority.

Artifacts: reuse the same isolated worktree and stopped owned Linux lab; new
`r1-ime-isolation/control-acceptance` retained evidence <=60MiB, lab increment
<=8GiB, host reserve200GiB. One owned container CPU2/RAM6GiB initially, at most
two environments with totalRAM8GiB if a justified change is recorded first.
No download or cleanup selected. Retain failed/final diagnostics and source
inputs, verify exported receipts, then stop only the owned lab. Existing VM
chains, other environments and previous evidence remain untouched.

Completion, 2026-12-01: all selected native acceptance paths pass. Full settings
menu passes in Slate/Dune and physically paged enlarged Classic. Actual native
appearance Choice/nested chooser/Cancel/reopen/Save and caller return pass all3;
palette/overview/inspector/bar actual assistive semantics/actions pass all3
(Slate uses its passing prefix plus corrected inspector/bar subset). Controller
race passes10.864s. Source fixes are the operation-local menu cache refresh and
publishing preview focus Style before both lease starts. Current unchanged Form
passes the full10-case external IME profile plus Input/Choice/reverse ownership
with the mapped private pinned provider and clean exit0. Vendor startup failure,
fixture expectation/focus errors and prior product failures remain retained.
The reverse fixture now accounts for the provider's unconsumed Return invoking
native Form's next-Input behavior; no product change or timing relaxation.

[Completion report](../verification/VERIFICATION-2026-12-01-NATIVE-CONTROL-ACCEPTANCE.md)
and machine receipt map all five frozen #57 criteria using current and reusable
PR410–421 evidence. Independent closure audit and separate final review passed. Merged
[PR422](https://github.com/gonz0w/aether-desktop/pull/422), canonical
`607c75620afdb8b840e3ccbf06067667256f81be`, retains exact reviewed tree
`01e25c972dacf7677b3bc311ba95bbc0f3a62788`; GitHub signature valid, Cam author
and DCO verified. #57 is closed, all five criteria checked and Project Done. Full TEXT-01
#54 remains active for shaping/matching/shared-run/default adoption and complete
cost/profile qualification; hardware #79/#222 flagged, #43/#80 parked. No renewed
full release matrix or cleanup is selected.

The owned container is stopped after704 raw artifacts (8,807,771 bytes) were
exported and SHA256-verified. Source inputs/builds/failures remain retained; no
cleanup or fresh runtime campaign was performed for closure metadata.

## R1 native control continuity and clipboard metadata view — #57

Owner Cam; lead current text/input chat. Base merged PR420 `6b96eaee0`,
branch `codex/r1-native-control-continuity`. Owner continuation requests related
work bundled through actual issue/PR closure. Select one coherent remaining
native-control checkpoint, targeting #57's frozen inventory and acceptance:
1. Characterize keyboard-only settings/menu entry and caller focus return across
   settings, browser child views and appearance. Fix only proven missing owned
   focus policy using existing core command/focus mechanisms; preserve explicit
   activation targets and user configuration format.
2. Add a native clipboard **metadata management** collection over the existing
   bounded status/page/exact-reference pin/unpin/remove/clear API. Show only
   numeric/type/status metadata, never protected bytes/previews. Keep capture
   defaults and #62 payload/restore/image/persistence work unchanged.
3. Qualify actual keyboard and accepted Form/Buttons assistive profile across
   the selected consumer inventory, including unavailable/blocked/empty/stale,
   destroyed views, scale and focus return. Reuse accepted primitives and keep
   the optional export boundary truthful; no universal third-party accessibility.
4. Consolidate applicable support/install/consumer evidence at this combined
   checkpoint, review and merge. Close #57 only if every frozen criterion maps
   to sufficient linked evidence; otherwise name the exact remaining blocker.

Scope refinement before implementation/qualification: the closure audit found
large selected consumer lists (up to4096rows) exceed the256-object bridge, and
the shipped bar lacks its optional keyboard mode. These are genuine selected-
control blockers, not unrelated discoveries. Add story5: bounded4352-object Form
export (4096rows+256controls), compact per-snapshot2MiB string arenas/indexes,
ordered budgeted event continuation, explicit bounded bulk-child refusal with
complete indexed traversal, and unchanged separate256-object Buttons profile.
At most three immutable snapshot states; further distinct backlog explicitly
retires optional export rather than dropping/reordering events. Native UI stays
usable; qualify overload separately. Preserve32-turn/5ms service budgets and
64KiB message/256KiB queued-byte bounds. Do not invent blanket invalidation events.
Shipped panel keyboard entry/exit and name semantics join story1/3. Required
large-list/blocked-output/overflow/memory evidence joins the combined gate.
Bounded capacity implementer owns shared backend/Form adapter and its C policy
coverage; metadata implementer owns Controller integration; fixture implementer
owns new real-control driver. Lead owns default-config/browser producers and
integration. No broad API rename, dependency or mandatory toolkit is selected.

Story1 acceptance refinement: source tracing confirmed Form Choice controls
have no native Tab/Space path, despite their current mouse/assistive activation.
Repair this selected appearance/settings keyboard contract with explicit Choice
focus/traversal/activation and visible focus, preserving configured button keys,
Input/List ordering and pointer behavior. This is current inventory acceptance,
not a new control family or substitute mouse-driven keyboard claim. A bounded
Form-input implementer owns FvwmForm.c/h, ReadXServer.c and focused input policy
coverage; coordinate only the accessibility focus hook with capacity owner.

User task: open an owned control from the keyboard, identify the focused item,
perform its supported action or cancel, and return predictably. Clipboard task
is inspect nonsecret metadata and manage exact history references. No content
restore/export, protected-payload presentation, lock-provider/default change,
normalization/shaping adoption, unrelated desktop feature or artificial closure
subticket. #54 shared shaping remains separate; hardware #79/#222 flagged,
#43/#80 parked. An incomplete issue stays open rather than weakening acceptance.

Acceptance: actual native caller/view focus and observable action/state outcomes,
truthful names/roles/actions and no protected bytes in Form/IPC/logs; bounded
asynchronous acquisition, stale/refused actions and teardown; grouped three-theme
captures with enlarged text; affected Go policy/race/build and real-X/assistive
checks once on the assembled candidate, plus specifically required target/install
coverage. Reuse unchanged primitive and six-target evidence at its true scope.
One initial campaign per profile plus at most one diagnosed correction, then
checkpoint/replan repeated unexplained failures. Separate review, signed actual-
author DCO and canonical tree checks gate integration under standing R1 authority.

Lead owns tracker/execution/qualification/integration. Bounded implementer owns
metadata view/async integration; another implementer owns actual client/flow
fixtures; separate read-only reviewer owns final integrated examination. Existing
role settings requested; runtime model attestation unavailable. No nested agents.
Before dispatch, assign nonoverlapping paths; current analyst is read-only.

Artifacts: reuse isolated source and stopped Linux lab; new
`r1-ime-isolation/native-control-continuity` evidence <=60MiB and lab increment
<=24GiB, host reserve200GiB. At most two owned environments, combined RAM8GiB,
CPU2 per environment; preserve other threads and inherited VM chains. Inspect
current ownership/pins/locks before native use. No download or cleanup initially
selected; record any required target preparation before generation. Retain
baseline/failures/final inputs and evidence; stop only owned labs after capture.

Checkpoint disposition: related implementation merged in PR421 `8d05dcf1d`;
[the current report](../verification/VERIFICATION-2026-11-30-NATIVE-CONTROL-CONTINUITY.md)
records passing actual clipboard/browser/bar three-theme flows, Choice/pointer,
4352/4353 boundaries,4096 ordered replacement, C policy and Go race coverage,
plus scoped actual-backend ASan/UBSan with injected output pressure. Reuse the
unchanged earlier primitives at their recorded scope. Source integration follows
WORKFLOW's implementation gate; full #57 closure is not yet earned.

Bounded stop/replan: candidate and unchanged retained Form both stall before
IME startup completes, with zero key observations; current IME qualification is
pending. The corrected full-menu continuation driver still fails to open the
expected settings Form, despite direct settings keyboard focus/return passing.
No further unexplained retries are selected. Next owner acceptance must diagnose
these exact paths, complete a real nested appearance Choice-to-Save/Cancel task,
and observe palette/overview/inspector through the real assistive client. These
are existing #57 rows, not new closure subtickets. Full #54 shaping stays open;
#79/#222 remain flagged and #43/#80 parked. Retain failures and stopped lab inputs.

## R1 grapheme-safe editing and assistive caret interoperability — #54/#57
Merged in [PR420](https://github.com/gonz0w/aether-desktop/pull/420).

Owner Cam; lead current text/input chat. Base merged PR419 `2f6f24129`,
branch `codex/r1-grapheme-editing`. The owner requested related work bundled
through ready issue/PR closure. Select one coherent production boundary batch:
1. Resolve the narrow Unicode segmentation prerequisite using retained candidate
   comparisons and pinned libgrapheme3 source; establish its six-profile build,
   version, dependency and install costs before production adoption. Normalization/
   matching and shaping alternatives retain their separate decisions.
2. Add one bounded shared boundary/index adapter, preserving original bytes and
   code-point versus grapheme domains, with explicit malformed-input behavior.
3. Convert Form movement, deletion, insertion adjustment, pointer and viewport
   boundaries together. The user can move/delete a whole displayed character.
4. Preserve AT-SPI code-point offsets and define/test native editing after a
   client places the caret inside a cluster. Keep readonly/hidden authority.
5. Run one combined real-control checkpoint, reuse unchanged passing IME,
   transport and Buttons evidence, review and integrate the ready component.

The library choice is provisional until its prerequisite evidence is sufficient;
no mandatory toolkit, silent platform reduction or incomplete hand-written
combining/ZWJ engine. No full shaping renderer, normalization of identity bytes,
clipboard payload UI, hardware, #43 or #80 work. Full #54/#57 closure still needs
all their frozen criteria; do not create artificial issues solely to close them.
Separate implementation and qualification status. Lead owns the dependency
acceptance decision within the approved evaluation, execution, tracker and
integration; bounded implementer owns adapter/Form code, fixture implementer owns
live coverage, separate reviewer final. Requested existing role settings; runtime
model attestation unavailable; no nested helpers.

Acceptance: source-bound all-target narrow-library provenance/cost and policy
results, eight retained grapheme failures turned green in actual Form; movement/
delete/insert/interior-caret cases, malformed/long/readonly/C-locale behavior,
scale and three existing themes. Preserve original bytes, default configuration
syntax and existing legacy encoding path. At most one diagnosed correction per
failed target/profile, then checkpoint/replan repeated unexplained failures.
Review/static/signature/DCO/canonical-tree gates apply before ready merge.
Other support/install/native sanitizer/release gaps remain explicit.

Artifacts owned by this chat: reuse isolated source and stopped Linux lab;
new `r1-ime-isolation/grapheme-editing` compact evidence cap60MiB and aggregate
lab increment16GiB, CPU2/RAM8GiB Linux, at most two owned guests at once with
RAM8GiB combined; host reserve200GiB (preflight ~698GiB free). Inspect inherited
VM chains, locks and firmware before any child launch; preserve other owners.
Reuse pinned inputs, no new download selected. Retain failed/baseline/final
source and receipts, stop owned labs after capture; no cleanup selected.

Checkpoint: opt-in libgrapheme3/Unicode17 Form editing implemented. All six
narrow-library offline build/install/conformance profiles pass; full default/
shared adoption costs remain pending. Actual final Form16+80, three assistive
editing themes, paste/RI correction, C locale, disabled feature, enabled/no-iconv,
scale, ordinary assistive and external IME10 pass. Reproduced initial paste
ordering failure and baseline scalar failure are retained. Independent locale
query preserves legacy Flocale/IME guards. Scoped adapter ASan/UBSan and static
checks pass; separate final review/signed canonical verification gate integration.
[Report](../verification/VERIFICATION-2026-11-29-FORM-GRAPHEME.md) records precise
source/binary/profile limits and reuse. All owned labs stopped;106 artifacts and
18 changed source pins verified. Full #54/#57 remain open; #13/#216 closure audit
found genuine missing acceptance and neither was absorbed or falsely closed.

## R1 named Buttons assistive controls — #57

Merged in [PR419](https://github.com/gonz0w/aether-desktop/pull/419).

Owner Cam; lead current text/input chat. Base merged PR418 `a48427a7a`,
branch `codex/r1-buttons-assistive-controls`. Selected production batch:
1. Share the existing bounded optional transport/snapshot backend in a private
   archive for Form and Buttons; retain exported function prefixes, avoid a broad
   API rename and keep D-Bus/pthreads out of common libfvwm3 and default linkage.
2. Export owned named command-button leaves with truthful name/role/bounds,
   availability and focus, using existing native keyboard/action dispatch.
3. Integrate bounded poll/deadline, committed dynamic updates, hide/remap/teardown
   and actual-client refusal/current-state qualification in one checkpoint.

User task: discover a named native command button, identify availability/focus
and invoke the same current command as native keyboard/mouse activation.
Names use the primary configured Title, including committed runtime Title updates;
transient hover/press decorations do not rename the semantic control. Never use
an action string as a name. First profile excludes Panel, Tray, swallowed-client
subtrees and unnamed/icon-only controls; their existing input paths remain intact.
Honor KeyboardNavigation's default-off contract for focus. No new dependency,
mandatory toolkit, text-engine adoption, configuration migration, caller-focus-
return repair or unrelated desktop feature. #54's adoption gates stay unchanged;
full #54/#57 remain open. Hardware #79/#222 flagged; #43/#80 parked.

Acceptance: named/disabled controls and current actions via actual libatspi;
independent native commands/status, focus followed by keyboard activation,
committed dynamic title/availability changes and current native action resolution,
hidden/stale refusal and
geometry/identity continuity. Core-owned module exit code is unavailable to the test parent; verify actual
window/bus retirement and record core exit separately. Existing native mouse/
keyboard regression and shared
Form client/policy checks must pass. Reuse PR417/418 unchanged row/scale/theme and
PR416 text/cost evidence within scope. Build affected optional and disabled
profiles incrementally; one combined Linux campaign plus at most one diagnosed
correction per failed profile, then stop/replan repeated unexplained failures.
Separate final review/static, signed actual-author DCO and canonical tree checks
gate ready merge; full support/install/sanitizer/physical coverage stays open.

Build choice: define a dedicated archive after root optional dependency discovery
rather than moving discovery or changing libfvwm3. Preserve one backend, private
headers and existing bounded bootstrap/queue/ownership invariants. Stable Buttons
records permit nonreused traversal identities; callbacks resolve current records,
never stored action strings. Refresh snapshots without recursive bus dispatch.

Artifact owner current chat: existing isolated source and owned stopped Linux lab;
new `r1-ime-isolation/buttons-assistive` compact evidence cap30MiB, incremental
lab8GiB, CPU2/RAM8GiB/pids512, host reserve200GiB. Preflight before generation;
no new downloads/VM/cleanup. Preserve prior assets and failed/final binaries;
stop owned lab after capture. Implementer owns bounded production/build changes,
second implementer new client fixture; lead owns native execution/docs/tracker/
integration, separate reviewer final. No nested agents; requested existing role
settings, backend attestation unavailable.

Checkpoint: shared backend and named Buttons controls implemented; enabled/
disabled affected builds, six policy executions, three theme client scenes,
navigation-off/service-absent/disabled/transient modes, shared Form8 and native
Buttons10 groups pass. Pre-run poll-publication finding is corrected and native
Tab signals qualify without a query. Initial log-prefix fixture failure and
corrected no-export baseline are preserved. Final review tightened live refusals
to typed False; five exported scenes repeat once and record28 valid refusals.
Earlier weak refusal receipts are retained; unaffected no-export/regression/
build/visual passes are reused. [Report](../verification/VERIFICATION-2026-11-29-BUTTONS-ASSISTIVE.md)
records precise profile exclusions, unavailable module exit codes, reuse and
remaining acceptance. Separate final review and signed canonical checks gate the
ready component merge. Full #54/#57 stay open.

## R1 assistive row boundaries and disabled build — #57

Merged in [PR418](https://github.com/gonz0w/aether-desktop/pull/418).

Owner Cam; lead current text/input chat. Base merged PR417 `30074d89c`,
branch `codex/r1-form-assistive-boundaries`. Select three related qualification
stories: actual offscreen/grid row focus/reveal and module100/200/100 scale;
Run the row profile across Slate, Dune and enlarged Classic at this combined
checkpoint; exact256-object export versus257-object fail-closed with native keyboard still
usable; and a complete native Form build with the adapter disabled. User task
is discovering/selecting collection entries at different viewport sizes with
optional services absent or bounded. Preserve native selection/command behavior,
row identity within a generation and actual-pixel bounds. No dependency/engine
adoption, toolkit, new controls, global cleanup or #43/#80 work. Hardware stays
flagged and full #54/#57 contracts remain open.

Acceptance: actual client/independent native status for visible/offscreen state,
focus/reveal, stable IDs and scale geometry; exact-cap client discovers all rows,
over-cap exports no partial tree and native keyboard still works; disabled ELF
and policy/build/keyboard evidence with no libdbus linkage. Reuse PR417 row
selection/queued/stale/ordinary8 and PR416 text/cost evidence for unchanged inputs.
One combined native campaign, at most one diagnosed correction per failing
profile; preserve failures and stop/replan at repeated unexplained failure.
Separate review/static, signed actual-author DCO and canonical tree verification
gate ready integration. Other targets/install/themes/sanitizers/physical remain
in shared acceptance, not promoted by these focused results.

Artifact owner current chat: reuse isolated source and stopped owned Linux lab,
new `r1-ime-isolation/row-boundaries` evidence cap30MiB; disabled incremental
build cap1GiB within existing8GiB lab increment, CPU2/RAM8GiB/pids512, host
reserve200GiB. Preflight before generation, no downloads/new VM/cleanup. Preserve
source, failures/binaries and prior assets; stop owned lab after capture. Bounded
fixture ownership may be delegated; lead owns native builds/evidence/docs and
integration; separate reviewer final, no nested agents. Requested existing roles,
backend attestation unavailable.

Checkpoint: row/offscreen/native-focus/100→200→100 passes in Slate, Dune and
corrected enlarged Classic; exact256-object export and257-object no-partial-export
with keyboard pass. Complete disabled Form build/policies/no-libdbus and enabled-
launcher/no-export keyboard scene pass. First Classic capture clipping is retained;
one wider-screen fixture correction was repeated alone. Production unchanged.
[Report](../verification/VERIFICATION-2026-11-29-FORM-ASSISTIVE-BOUNDARIES.md) records
source versions, finite absence interpretation, reuse and pending broader gates.
Separate final review and signed canonical verification precede ready merge.

## R1 native assistive list rows and selection — #57

Owner Cam; lead current text/input chat. Base merged PR416 `910b99e78`,
branch `codex/r1-form-assistive-selection`. Selected bounded implementation:
expose actual native list rows, read/query selection and route assistive selection
through existing Form operations; retire old row identities on list replacement
and refuse stale/hidden requests. User is an assistive-client user choosing a
native collection item; success is matching visible selection and existing
notification/command behavior. Preserve existing keyboard/focus/scale and byte
identity. No new dependencies, grapheme/shaping adoption, unrelated controls,
physical claims or #43/#80 work. #54 remains open under its existing decisions.

Acceptance: unchanged f31 module supplies a negative-control discovery test;
pure admission/selection tests; affected incremental optional and
disabled builds where available; actual private-bus client discovers rows,
selects/deselects with observed native state, observes replacement and stale
refusal, and hidden refusal. Reuse PR416 Unicode/scale/text evidence for unchanged
paths; no full matrix per PR. Queue remaining support/theme/shared runtime
qualification at the next coherent checkpoint. One native campaign plus one
diagnosed correction; repeated unexplained failures checkpoint without expansion.
Separate final read-only review, source/static and signed actual-author DCO/tree
verification precede ready integration. Full #57 stays open until all criteria.

Merged in [PR417](https://github.com/gonz0w/aether-desktop/pull/417).
Implementation checkpoint: native rows/Selection, nonreused generation IDs,
current queued-subset publication and native notification routing are complete.
Unchanged baseline discovery is red; current actual client, two policy suites,
existing eight adapter checks and absent-service keyboard regression pass.
[Source-bound report](../verification/VERIFICATION-2026-11-29-FORM-ASSISTIVE-SELECTION.md)
retains support/theme/disabled-build and physical gaps. Separate final review
and signed source verification gate the ready component merge. Full #57 remains
open; this does not adopt a #54 engine or clear its grapheme/shaping gaps.

Resource owner is this chat: reuse clean isolated source and stopped owned Linux
lab only. New compact evidence under existing r1-ime-isolation/list-selection,
cap30MiB, incremental lab8GiB, CPU2/RAM8GiB/pids512, host reserve200GiB. Inspect
capacity before generation; no new downloads/VM or cleanup selected. Preserve old
assets/failures; stop owned lab after capture. Delegate bounded production/test
files to implementer; lead owns native execution/docs/tracker/integration and
separate reviewer. Role settings selected; backend attestation unavailable.

## R1 timeout-client and shared text/assistive qualification — #54/#57

Owner Cam; lead current text/input chat. Base PR413 `6439a2692`, branch
`codex/r1-text-assistive-qualification`. Explicit owner continuation selects
queued timeout-client qualification first, then a coherent remaining
Unicode/grapheme/shaping and AT-SPI checkpoint. Preserve physical #79/#222
flags and parked #43/#80. Full owner contracts are unchanged.

First outcome: an actual private-bus client queues actions across timeout
withdrawal, proves revocation before UnmapNotify, observes the timer command
exactly once and no action side effect. Compare the retained pre-timer-hide ELF
with merged final ELF where fixture timing permits. One baseline/current
campaign and one diagnosed fixture/product correction with focused confirmation;
stop at repeated unexplained failure and retain evidence. Reuse the ten clean
IME, Compose9/edit16/AT-SPI8 results for unchanged product inputs.

Then audit acceptance-only rows versus missing implementation and select three
to five related text/assistive stories with one combined checkpoint. Existing
18-case comparison and all valid theme/support/package evidence are reusable;
a repeated prototype or deferred adoption cannot close shared text/run contracts.
No new mandatory toolkit, inferred dependency adoption, broad rewrite, physical
claim, manual/localization pass or whole-frame repair. Lead records phase-two
scope/acceptance before edits or costly execution. Separate final review,
repository/static checks and signed actual-author DCO/tree verification precede
ready merge. Close #54/#57 only if all frozen criteria have linked results.

Timeout comparison completed: pre-hide binary c17e9b57 accepted both post-timeout
queued actions and emitted two extra commands while map_state stayed2; merged
f31efd1a refused both, timer once/no extra action command before UnmapNotify.
The fixture explicitly queues after timeout, not before the timer deadline.

Selected phase-two checkpoint (evaluation/qualification, no dependency adoption):
1. Freeze current byte/scalar/assistive index and matching rules, record target
   grapheme/run contract and exact version/expansion gaps without claiming code.
2. Add an eval-only exact Flocale width/drawing bridge using production libfvwm3,
   the frozen18-case workload and actual Form scalar-edit observations; compare
   with retained candidates without calling scalarXft production baseline.
3. Qualify actual Form assistive Unicode offsets/caret and scale/focus/remap with
   the existing helpers, reusing theme/absence results where drawing is unchanged.
4. Collect complete-vs-incremental available cost inputs and a six-profile ledger;
   preflight retained build/media ownership before selecting any native VM run.
   Missing profiles/metrics are pending, not passing or grounds for adoption.
Batch acceptance: source-bound exact-baseline observations and client outcomes,
explicit implementation-vs-qualification gaps and reusable costs; one combined
Linux checkpoint after assembly, then justified affected target checks only.
No new library/default/control implementation or production grapheme/shaping
adoption is selected by this evaluation checkpoint. Full owners stay open.
Disposition: combined Linux qualification passes, including the corrected
assistive scale profile. The initial replay-boundary fixture failure and expected
timeout baseline failure are retained. [Report and six-profile ledger](../verification/VERIFICATION-2026-11-29-TEXT-ASSISTIVE-QUALIFICATION.md)
record exact production Flocale18x2, actual Form16 scalar cases/eight grapheme
gaps, assistive Unicode/scale/remap, forty process samples and bounded package
cost inputs. Five new target profiles and full adoption costs remain pending.
No dependency or production engine adoption; full #54/#57 stay open. Separate
review and static checks gate this ready qualification checkpoint.
New test probe/link block ownership may be delegated to a second implementer;
no shared production/library edits. Compact output budget remains30MiB initially.

Artifact owner is this chat: existing isolated worktree and owned stopped Linux
lab only initially. New `builddir/codex-2026-11-29/r1-ime-isolation/qualification`
<=30 MiB evidence, incremental lab allocation<=8 GiB, CPU2/RAM8 GiB, host reserve
200 GiB (729 GiB free). No new downloads or VM launches selected before phase-two
resource/ownership audit. Retain failures, baseline/final binaries, source,
images and BSD backing chain; stop owned lab after capture; no deletion selected.
Implementer owns timeout fixture only; analyst read-only acceptance mapping;
lead owns execution/source/tracker/integration; separate reviewer final.
Selected role settings apply; backend attestation unavailable; no nested helpers.

## R1 IME focused/full protocol divergence — #54/#57

Disposition: mapped XIC ownership correction passed full direct IME (10 value
observations, clean exit), input policy, Compose9/edit16/actual AT-SPI8. Final
timeout assistive-hide consistency delta compiled; direct queued-timeout-client
coverage remains pending. [Evidence](../verification/VERIFICATION-2026-11-29-IME-PROTOCOL.md)
and machine record retain the observer-sensitive proxy result and passive failure.
Both full owner issues remain open. Separate review precedes ready integration.

Owner Cam; lead current text/input chat. Fresh explicit continuation selects
protocol tracing of focused success versus full remap hang, not another blind
ordering trial. Base PR412 `00be449b4`, branch `codex/r1-ime-protocol`.
Physical #79/#222 remain flagged, #43/#80 parked. No dependency adoption,
whole-frame repair, new desktop scope or full matrix.

Bounded plan: one paired focused/full instrumented campaign on the retained
`8c415240a` correction binary, with ClientMessage request bytes, API entry/exit
and case/monotonic markers. Establish the differing wait/response before a
source-informed correction. One correction and full clean confirmation with
relevant affected checks; stop/checkpoint if unexplained failure persists.
Separate review and verified signed-DCO/tree required before ready merge.
Full #54/#57 criteria remain open unless their frozen acceptance is satisfied.
Reuse prior checks only for matching inputs; never promote focused/instrumented
success into full external-IME acceptance.

Passive capture reproduced direct full remap failure with a complete EndOfData
receipt. GET_IC_VALUES reached the provider; its reply was sent only after Form
was killed. Provider wait channel was epoll; no synchronous provider query wait
is proved. The paired proxy trace also exposes hidden pointer FocusIn/repeated
focus cycles. Select the one correction: release XIC focus before Form's own
unmap/withdraw requests, keep viewability separate from input focus, and reject
hidden FocusIn until MapNotify. No private protocol wakeups, sleeps or dependency
patch. Validate the full direct sequence and affected ownership checks once.

Separate review identified timer withdrawal missing the existing synchronous
assistive-hide helper. Apply the same authority revocation used by command/hide
withdrawals before the timer's X request; this is part of the touched withdrawal
checkpoint. Its source consistency is checked, but direct queued timeout-client
coverage remains explicitly pending with #57. No claim that the passing quit
scene exercised timeout delivery. The successful IME sequence has no timer;
reuse it for this inactive-path delta after incremental compilation.

Artifacts: existing isolated worktree and owned retained Linux lab only; new
`builddir/codex-2026-11-29/r1-ime-isolation/protocol` <=30 MiB, CPU2/RAM8 GiB,
additional lab allocation<=8 GiB, host reserve200 GiB. No downloads/VMs selected.
Before native execution, installed libX11 disassembly showed internal
XIfEvent/XSendEvent calls are direct, bypassing LD_PRELOAD. No missing-packet
inference is valid from those hooks. Amend the observer to diagnostic xtrace
1.4.0-1 (86,604-byte Ubuntu package, 348 KiB installed, existing libc only),
retained/verified by package SHA-256. This is a lab-only prerequisite, not a
product dependency. No runtime comparison has yet been spent. Trace wire
ClientMessages on the target connection alongside application API markers.
The paired proxy campaign reached remap in both runs and all full scenarios;
its final proxy SIGTERM was incorrectly treated as product exit failure. Fix
that fixture classification, retaining target teardown as unqualified. Proxy
perturbation prevents an explanation of the direct-path hang. Before selecting
a production correction, amend capture to one passive XRecord full-sequence
observation on the direct connection, using existing libXtst/RECORD headers.
No new package or production thread. This tests a changed observer input, not
a retry for green; if it cannot localize the divergence, checkpoint the gap.
Retain all unique traces, source and failed binary; preserve all previous assets.
Lead owns execution/integration/production; implementer owns driver/shim only;
analyst source-only; separate reviewer final. Selected role settings apply;
backend attestation unavailable. No nested helpers. Stop lab after verified capture.

## R1 IME withdrawal continuation — #54/#57

[Withdrawal evidence](../verification/VERIFICATION-2026-11-29-IME-WITHDRAWAL.md)
and machine record preserve this campaign.

Disposition: production correction held again; focused withdrawal passed but
full uninstrumented remap failed. Unchanged baseline passed the narrow case;
held trace stops inside XUnsetICFocus after successful resets. Preserve failures
and stop at this attempt limit. Diagnostic fixture/evidence only is ready.

Owner Cam; lead current text/input chat; branch `codex/r1-ime-withdrawal`,
base PR411 `b37bb430b`. Fresh explicit owner continuation selects hide/remap
isolation and repair. Preserve all previous failures; #43/#80 remain parked,
physical #79/#222 flagged. No dependency adoption, whole-frame repair or matrix.

Plan: one focused same-fixture comparison of unchanged PR410/main ELF and held
`2c9802621` ELF, using a withdrawal-only scenario independent of Return commits.
Capture ordered XIM filter/reset calls before choosing a correction. One
source-informed correction and focused confirmation; if another unexplained
failure occurs, checkpoint/replan rather than retry for green. Reuse passing
Compose/edit/AT-SPI/comparison evidence only where relevant inputs match.
Acceptance: baseline result and exact cause/limits; hide/remap and input after
remap, cancellation/teardown consequences, affected incremental build/static
checks, separate review, signed DCO and verified canonical tree before merge.
Full #54/#57 acceptance remains open until their frozen criteria are satisfied.

Artifacts reuse the owned stopped Linux lab and incremental build; new output
under `builddir/codex-2026-11-29/r1-ime-isolation/withdrawal` <=30 MiB, lab additional
allocation <=8 GiB, CPU2/RAM8 GiB, host reserve200 GiB (737 GiB free). No new
packages/VMs or other owner's resources. Preserve unique failures/binaries,
prior evidence, source branches, image and BSD backing chain. Stop the owned lab
after capture; no deletion selected. Analyst source-only; implementer owns narrow
fixture; lead owns execution/source/integration; separate reviewer final. Roles
use selected policy settings; backend attestation unavailable. No nested helpers.

## R1 IME baseline isolation and input ownership repair — #54/#57

**Checkpoint disposition: diagnostics ready; production correction held.**
[Source-bound report](../verification/VERIFICATION-2026-11-29-IME-ISOLATION.md)
and [machine record](../verification/VERIFICATION-2026-11-29-IME-ISOLATION.json).
Signed unqualified source `2c9802621` is retained on `codex/r1-ime-isolation`;
ready branch `codex/r1-ime-diagnostics` contains no production changes.

Owner: Cam; lead: current text/input chat. Branch `codex/r1-ime-isolation`,
base merged PR410 `0e0e23608`. The owner explicitly resumed on 2026-11-29:
isolate the external IME failure against unchanged baseline, fix the blocker,
reuse passing checks, and merge/close qualified work. This selects a fresh
finite diagnostic plan; it does not silently renew the earlier failed trials.
Keep physical #79/#222 flagged and #43/#80 parked.

Bounded outcome: independent minimal Xlib IME observer and exact unchanged PR409
Form comparison on one private display/provider; distinguish real XTest input
from the earlier synthetic-event fixture. Observe XFilterEvent/lookup/reset
ordering without mutating events or using a command that first cancels the
composition. Identify and repair the selected input ownership/forwarding defect,
then qualify native commit/preedit/cancel and regressions as one coherent batch.
No Unicode/shaping dependency adoption, new desktop surface, general whole-frame
lifetime repair, translation/manual pass or physical-device claim.

Acceptance: establish the failure and cause with source/protocol evidence;
source-verified baseline and current/fixed binaries with fresh sync times;
actual external IME positive/cancel/teardown checks, local Compose and affected
editing controls; separate final source/evidence review, signed author DCO and
canonical reviewed-tree/signature checks before ready merge. Close #54/#57 only
if their full frozen criteria are met. Keep partial results and remaining gates
explicit. Reuse PR410 AT-SPI scenes, prototype comparison samples, early BSD and
prior keyboard/scale/theme evidence only for unchanged inputs.

Attempt: one matched unchanged-PR409/reference/current control campaign and one
diagnosed correction with focused confirmation. Capture ordered calls/stacks
at failure; do not repeat for green. Stop/replan a repeated unexplained failure.
Agent routing: read-only analyst traces XIM event semantics; bounded implementer
owns independent probe/shim files only; lead owns production, fixture, native lab,
tracker and integration. No nested helpers. Effective backend model attestation
remains unavailable; requested existing role settings are recorded.

Diagnostic setup correction: the first observer reached ASCII lookup/commit,
then sampled immediately after a forwarded Backspace, before its lookup. Its
cleanup also closed Xvfb before the driver connection and lost the summary.
Retain raw logs; fix that observation barrier and cleanup order once before
the matched campaign. This is a fixture failure, not an IME product result.

Matched results: the corrected independent Xlib client committed exact Hangul;
PR409 stalled in a startup reset; current main reached input but reset before
Return and lost the syllable. The first correction built and policy passed,
but stalled before the first focus trace, earlier than the observed reset.
Do not call that a passing fix. Replan one diagnostic-only startup-stage trace
on the source-bound candidate to locate the earlier wait, then choose repair or
checkpoint. No repeated acceptance run for green; raw failures remain retained.

The single startup-stage diagnostic completed and committed Hangul. It does not
explain the earlier startup stall. Keep that distinct inherited/qualification
risk open. Source review corrected the activity guard to cover every filtered
event (including protocol/release events), and guard provider retirement during
filtering. One final clean-source, uninstrumented acceptance run plus local
Compose/edit/AT-SPI input regressions will assess this material correction;
if it stalls or exposes another unexplained failure, preserve/hold production
and integrate only independently ready diagnostic work. No matrix repetition.
Context initialization stays in place; empty startup resets are skipped. This
replaces the considered but unrun initialization-movement approach.

Final candidate ELF `47c7f72081261796893fb488eb354d2a2a5a524e1cb349f8e08a9b42f79bee48`:
seven exact-value observations passed, including immediate Hangul after Tab and
pointer field changes and composition Backspace. Restart/focus-loss workflows
returned only z after provider toggling; they do not isolate which step cancelled
pending text (F12 observation also resets).
Hide/remap then timed out and Form required SIGKILL. Long/scrolled input and
provider-loss cases were not reached. No shim was loaded in that run; the exact
blocking call remains unproved. Local Compose 9, editing 16 and actual AT-SPI 8
checks passed on that candidate. These do not waive the failing IME checkpoint.
The bounded attempt is exhausted: HOLD all production/manual/policy changes on
the signed investigation branch; ready delivery is diagnostic fixtures and
source-bound evidence only. #54/#57 stay open. Future continuation requires a
new finite plan for cancellation/withdrawal protocol progress, with the saved
baseline/failure inputs, rather than retrying the same candidate for green.

Artifact plan: `builddir/codex-2026-11-29/r1-ime-isolation`; new source <=160 MiB,
compact evidence <=30 MiB. Reuse local retained text-atspi image in one owned
Linux ARM64 container: <=8 GiB additional allocation, two CPUs, 8 GiB RAM.
Host free 748 GiB before launch; preserve 200 GiB reserve. No new download/base
VM or other owner's change. Retain unique failure/acceptance and signed source;
retire only verified owned duplicates after canonical capture. Previous WIP,
images, source and BSD child/backing chain stay intact.

## R1 optional assistive adapter and text comparison — #54/#57

Owner: Cam; lead: current text/accessibility chat. Selected branch:
`codex/r1-atspi-text-comparison`, base merged PR409 `ac0ce66de`.
The owner requested one grapheme/shaping/IME/AT-SPI batch, reuse of accepted
passes, and reviewed ready integration. Keep #43/#80 parked, physical
input/display with #79 and physical docking with #222.

Bounded ready outcome: optional Form Accessible/Application/Component/Action
and bounded Text export over the existing optional D-Bus profile; stable native
control IDs, owner-thread action dispatch, service absence and teardown; eight
isolated text comparison backends over one 18-case workload. No mandatory
new toolkit/library, dynamic collection row adapter, unrelated surface or
production text-engine replacement. The [checkpoint decision](../decisions/TEXT-ASSISTIVE-CHECKPOINT-2026-11-29.md)
records the profile, candidate dispositions and unmet acceptance.

The selected IME experiments remain isolated on `codex/r1-text-shaping-atspi`.
Stop external IME trials after the recorded root/callback failures and deferred
paint correction. Preserve the failed sources, captures and ownership trace.
No new external IME activation joins this ready candidate; PR409's local
Compose path remains its source baseline. This is a checkpoint/replan, not a
passing or closed IME result. #54 and #57 both retain their frozen acceptance.

Integration acceptance: affected optional/native and disabled-profile compile,
pure policy, actual libatspi and absent-service scenes, local Compose and
ordinary editing regressions; one early FreeBSD ARM64 compile/policy check
for the pthread/libdbus addition; static/reader checks and separate final
source/evidence review. Reuse the five unchanged text comparison samples,
PR409 keyboard fixes and accepted scale/theme/browser/module receipts within
their scope. Do not repeat the full release matrix for this component PR.

Artifact owner/retention: reuse the batch root
`builddir/codex-2026-11-29/r1-text-shaping-atspi`. Source <=300 MiB total,
compact evidence <=100 MiB, one owned Linux container <=12 GiB additional
allocation; one FreeBSD child <=2 GiB actual growth with its entire read-only
parent chain preserved. Keep >=200 GiB host free (751 GiB before the BSD gate).
No new base VM or other owner's change. One FreeBSD attempt <=15 minutes,
no retry after unexplained failure. Preserve canonical unique evidence and
held IME source; retire only owned disposable duplicates after verified
capture. Separate peer-agent review is not independent human assurance.

Ready component results: Linux optional build, policies, local Compose and
ordinary editing pass; actual libatspi and absent-service checks pass, including
queued quit revocation and three all-font native themes. Early FreeBSD ARM64
compile/three policies pass with clean shutdown; the later request-error guard
has affected Linux coverage and an explicit source delta. Eight prototype text
backends retain five samples each; production adoption is deferred. The added
whole-frame-survival diagnostic aborts on both adapter and unchanged PR409 and
remains failed/unresolved. The [source-bound report](../verification/VERIFICATION-2026-11-29-R1-TEXT-ASSISTIVE.md)
records all failures, setup corrections, reuse limits and remaining release
criteria. Separate source/evidence review found no material blockers for the
bounded component; the signed author-DCO candidate is prepared for reviewed
integration. No issue closure or full support/IME qualification is claimed.

## R1 Form text and keyboard checkpoint — #54 and #57

Lead owns `codex/r1-text-accessibility` from PR408's merged tree
`dd2410a1`. Preserve Compose ownership and restore reverse field traversal
when XIM returns a keysym without text. Use the shared scalar decoder to
check Form edit and paste boundaries while preserving stored bytes and
the C-locale fallback. Record the selected keyboard control inventory,
with shipped behavior, prior evidence and missing acceptance separated.
Use one affected Linux build and its focused Compose, input and browser
checks. Carry forward the accepted scale and enlarged-theme scenes.
The [focused verification](../verification/VERIFICATION-2026-11-29-R1-FORM-TEXT-KEYBOARD.md)
records both regressions and the passing combined build. The
[keyboard inventory](../decisions/R1-NATIVE-KEYBOARD-INVENTORY-2026-11-29.md)
links source behavior, evidence and open rows for the selected controls.
Both issues remain open.

#54 retains Unicode and shaping comparisons, grapheme editing and
external input-method qualification. #57 retains its optional assistive
profile and actual assistive-client evidence. Physical input/display
checks stay flagged under #79. Keep #43 and #80 parked.

## R1 native module support checkpoint — #51

Lead owns `codex/r1-native-module-support` from PR407's merged tree
`600a41cb7`. Qualify current Pinboard, Tray and optional Notify alongside the
MonitorUI receiver and legacy Monitor/Pager boundaries in one affected build
per support profile. Run current standalone Tray on native X in the selected
profiles, then compose the accepted six-target Pinboard, Notify and Tray
feature results with PR405–407 Form, real mixed-output and config-read
verification. Use prepared dependencies where available. Use one focused
recovery for a diagnosed lab or fixture failure. Keep installed Perl wire
metadata and configured non-viewport module geometry in the
[consumer inventory](../decisions/MODULE-UI-SCALE-HANDOFF-2026-10-27.md).
The [support report](../verification/VERIFICATION-2026-11-29-R1-NATIVE-MODULE-SUPPORT.md)
records all six current native results and the passing Perl packet metadata
check. The Linux AMD64 kernel guest passes both checks that failed in the
userspace-emulated profile. Close #51 on merge. Physical mixed-DPI display,
hotplug and input stay with #79, and docking with #222. #43 and #80 stay parked.

## R1 native browser support checkpoint — #69 and #51

Lead owns `codex/r1-native-browser-platform` from PR406's merged tree
`6c9e8665a`. Run one actual Xvfb Form/browser keyboard and Details scene
on Linux AMD64 and both architectures of FreeBSD and OpenBSD. Build the
affected native binaries and check the module scale receiver policy in
the BSD profiles. Carry forward the broader Linux ARM64 scenes and the
six-profile browser Go cases from PR406. Use source-verified inputs and
the existing pinned local lab recipes. Bound each profile to one run
and a focused recovery for a diagnosed fixture or setup defect.
All five current native Form/browser scenes and receiver-policy checks
passed. The [source-bound support report](../verification/VERIFICATION-2026-11-29-R1-NATIVE-BROWSER-PLATFORMS.md)
links the new results and the accepted Linux ARM64, installed browser,
keyboard and theme evidence. Close #69 on merge. #51 retains affected
platform coverage for other shipped modules, with physical mixed-DPI
display and input under #51/#79. #43 and #80 stay parked.

## R1 browser platform and accessibility checkpoint — #69 and #51

Lead owns `codex/r1-scale-platform-accessibility` from `ca8c3b0ab`.
Reuse PR405's focused scale passes and accepted browser/install evidence.
Cover independent 200% text, monitor movement/removal and startup-only scale
config, plus the same focused browser cases in the six support profiles.
Use the owned Linux build and one independent BSD guest at a time.
Retain failed attempts and test only changed fixture preconditions.
The same 19 browser cases passed on Linux, FreeBSD and OpenBSD on both
architectures. Native Xorg passes at 100% and 200% text, mixed-output
movement/removal, the replacement browser and late scale-setting refusal.
The [qualification report](../verification/VERIFICATION-2026-11-29-R1-SCALE-PLATFORM-ACCESSIBILITY.md)
links prior installed, keyboard, theme and collection results. #69 remains
open for matched native Form/browser build and focused X checks on affected
profiles beyond Linux ARM64. #51 also retains affected native-module
platform coverage. Physical mixed-DPI displays, hotplug and input remain
flagged for #51/#79. AT-SPI continues under #57. #43 and #80 stay parked.

## R1 browser layout and scale checkpoint — #69 and #51

PR403 merged as `bc4aa0abe`. Lead owns `codex/r1-browser-scale-layout`.
Recheck current browser geometry and shortcut/summary feedback, then fix
remaining layout defects in one batch. The optional transfer summary is
viewport-limited and missing from the browser's F1 full-value snapshot.
Include the retained transfer summary without changing its action or
lifetime. Preserve the existing status/details, selection and draft
continuity. Exercise actual monitor scales 1x, 1.25x, 1.5x and 2x in one
focused native checkpoint with linked observations. Reuse previously
qualified independent browser and Form paths. Full #69/#51 support
acceptance and physical rows retain their owners. Keep #43 and #80 parked.
The grouped ARM64 Linux run passed all four factors in Slate Dark and
enlarged Classic, with control containment, selection, and editable draft
and cursor continuity. The browser Go package passed for the Transfer F1
disclosure and F7 refusal updates. See [focused verification](../verification/VERIFICATION-2026-11-29-R1-BROWSER-SCALE-LAYOUT.md).

## R1 local release verification — #17

Lead owns the CI-01 closeout on `codex/r1-local-verification`. Publish the
candidate freeze, verification entry points, source and installed artifact
identity, failure evidence and review workflow as one linked recipe. Use
focused controls and accepted native receipts. Reuse the recipe for #5 and
#79 when selecting the combined candidate. Keep unresolved release rows
with their owners, including physical docking under #222.
The archive and offline asset checks passed with 125 focused controls.
Close #17 with the recipe and reconcile its Project state after merge.
[Recipe and controls](../verification/VERIFICATION-2026-11-29-R1-LOCAL-RECIPE.md).

PR391 merged as `639e69455`. #17 is closed and Project Status is Done.
Lead owns the R1 catalog reconciliation on `codex/r1-catalog-inventory`
for #45 and #80. Reconcile the active marked strings across the template and
all eleven catalogs, preserve existing configuration lookups, and qualify
the combined catalog build and install. The batch covers the revised XDG
help and missing pager entries. All 116 active IDs are now represented in
every catalog, and the template retains 67 legacy IDs. The 42 drafts are
fuzzy, and all eleven default compiled catalogs match the baseline.
Keep both issues open for the remaining surface inventory, translation
review, layout and input, and release qualification.
[Catalog evidence](../verification/VERIFICATION-2026-11-29-R1-CATALOG-RECONCILIATION.md).

## R1 Slate config localization — #45 and #80

PR392 merged as `36d896874`. Lead owns the Slate configuration batch on
`codex/r1-slate-locale`. Route the shipped Slate bootstrap menu, panel and
search/run Form labels through the existing configuration gettext lookup,
preserving menu actions, bindings, module payloads and English fallback.
Represent the new keys in the template and all eleven catalogs. Verify the
affected config paths together, reusing the native NLS build. The focused
ARM64 Linux/Xvfb run passed English fallback, Georgian Cancel, and
fixture-only translated Form, panel and launcher checks. All eleven
default compiled catalogs match main.
[Slate evidence and surface inventory](../verification/VERIFICATION-2026-11-29-R1-SLATE-LOCALE.md).
Controller-generated strings, manual/comment localization, language review
and release platform/layout/input checks remain separate acceptance.

## R1 live Slate menu localization — #45 and #80

PR393 merged as `fc8b6acb6`. Lead owns `codex/r1-live-menu-locale`.
Connect the controller's stable Launcher, System, Sound, Session and
Appearance menu labels to the same locale catalog as the Slate config.
Keep rendered labels separate from menu actions, control tokens and dynamic
application, search and provider text. Retain menu publication/recovery
ordering. Reconcile the new IDs across all eleven catalogs and verify the
mixed native menu path together. All 179 active IDs appear in each catalog.
The focused Go and Linux/Xvfb checks passed fixed/data separation, fallback,
localized selection, disabled rows and popdown recovery.
[Live menu evidence](../verification/VERIFICATION-2026-11-29-R1-LIVE-MENU-LOCALE.md).
Provider-specific status sentences, general settings dialogs and documentation
translations have separate acceptance under the same issue owners.

## R1 shipped UI localization coverage — #45

PR394 merged as `e9f0be81d`. Lead owns `codex/r1-locale-surface-coverage`.
Freeze a finite manifest from the shipped install targets and their UI
consumers. Identify fixed source labels, data-only fields and catalog paths,
and select representative native locale, font and input cases using the
existing fixtures. The producer inventory and native ARM64 Linux/Xvfb
Form UTF-8 paste and editing checks are recorded in the
[shipped UI locale manifest](../verification/VERIFICATION-2026-11-29-R1-SHIPPED-UI-LOCALE-MANIFEST.md).
Reuse the menu and installed catalog evidence. Apply explicit dispositions
to the remaining #45 rows and qualify real glyph/font fallback and
mixed-direction layout with the owning #54 inputs. Keep language review of
all eleven locales, translated manuals and config comments under #80.

## R1 fixed labels and native locale acceptance — #45

PR395 merged as `4725ab03e`. Lead owns `codex/r1-locale-closeout`.
Batch installed Form/Script and native inspection labels with representative
translated layout, font fallback and actual input checks. Keep legacy
commands, bindings, client/provider values and filesystem bytes intact.
All eleven catalogs cover the 361 active IDs. Native ARM64 Linux/Xvfb
passed enlarged Form and Ident labels, the translated Script title,
CJK font fallback, Georgian glyphs, Arabic mixed-direction drawing and
local Compose commit/cancellation. The prior installed and menu checks
are reused. [Acceptance and dispositions](../verification/VERIFICATION-2026-11-29-R1-LOCALE-CLOSEOUT.md).
Use #54 for full shaping, grapheme and external IME work, and #80 for
reviewed language coverage and localized documentation.


PR396 merged as `41f44efe1`. #45 is closed and Project Status is Done.

## R1 reviewed localization workflow — #80

Lead owns `codex/r1-localization-workflow`. Use the #45 source manifest and
native evidence. Freeze the eleven-language UI/catalog and installed
manual/config-comment inventory.
[Language coverage and manifest](../verification/VERIFICATION-2026-11-29-R1-LANGUAGE-INVENTORY.md).
The offline Git-owned PO pilot rendered the same fixture paragraph in roff
and HTML and preserved twelve literal examples. The split command include needs
separate extraction. The config pilot preserves the executable bytes.
[Workflow evidence](../verification/VERIFICATION-2026-11-29-R1-LOCALIZATION-WORKFLOW.md).
Language review, localized package placement and the offline platform checks
remain open.


PR397 merged as `7d38881ed`. Lead owns `codex/r1-localization-review-batch`.
Batch first-pass Slate menu wording for all eleven locales with repeatable
manual and config-comment review inputs. Keep wording fuzzy until review.
Use the manual include manifest and the existing renderer to prepare
offline review artifacts. Export comments from known shipped source lines
and preserve executable configuration bytes. All eleven default catalogs
match main. The disconnected manual tool
generated 38 templates for 34 pages and the French draft rendered in roff
and HTML. The detached config export retained all executable bytes.
[Review inputs and checks](../verification/VERIFICATION-2026-11-29-R1-LOCALIZATION-REVIEW-BATCH.md).
Full fluent review, localized package installation and final locale/theme
acceptance remain under #80.


PR398 merged as `73a37782e`. Lead owns `codex/r1-localization-first-languages`.
Extend the eleven-language review set together for Slate UI labels, FvwmAuto
prose and the shipped configuration introductions. Reuse the offline review
tools and prior checked product builds. Preserve approved wording, executable
examples and default catalog bytes. Store all new wording as review drafts.
All eleven locales have fifteen new Slate drafts, plus draft FvwmAuto
prose and config introductions. Detached roff/HTML previews passed, and
config exports changed only the selected three comments. Default compiled
catalogs match main.
[Draft scope and checks](../verification/VERIFICATION-2026-11-29-R1-LOCALIZATION-FIRST-LANGUAGES.md).
Language review and release installs remain separate acceptance under #80.


PR399 merged as `8170c668d`. Lead owns `codex/r1-localization-desktop-actions`.
Batch the next eleven-language drafts for system/session menu actions,
the FvwmAuto invocation examples and desktop configuration comments.
Preserve existing drafts, command tokens, colorset identities and executable
bytes. Reuse the detached offline review tools and accepted runtime evidence
when default catalogs match main. Added 21 UI labels, seven manual passages
and eight config comments per locale. All eleven detached manual and config
previews passed, and default UI catalogs match main.
[Draft scope and checks](../verification/VERIFICATION-2026-11-29-R1-LOCALIZATION-DESKTOP-ACTIONS.md).
Fluent review and full release acceptance remain with #80.


PR401 merged as `0398c447d`. Lead owns `codex/r1-localization-workspace-actions`.
Draft the next workspace and window labels, the remaining FvwmAuto prose
and the remaining 17 selected config comments in every supported language.
Keep existing wording, document structure, command examples and executable
config bytes intact. All eleven detached previews passed. This batch
completes the 17 selected FvwmAuto prose drafts and 28 selected comments
per locale, and adds 19 UI labels. Default compiled catalogs match main.
[Draft scope and checks](../verification/VERIFICATION-2026-11-29-R1-LOCALIZATION-WORKSPACE-ACTIONS.md).
PR402 merged as `07a5feccf`. The draft evidence is retained under #80.
Project Status is Backlog until the R1 code and string freeze.

## R1 workspace docking profiles — #222

PR378 merged as `fc773f3340040029a45e231cb107e7051c981aee`.
The reviewed product tree matches canonical main. The intervening PR376
changes only Temper guidance. The shared #220–#223 scene passed nine cases
and qualifies the explicit session command slice.

Lead owns the next docking batch on `codex/r1-docking-profiles`.
Implement opt-in named durable profiles with private data-only publication,
explicit window matching after restart, and scoped workspace, panel and
placement restore. Resolve against committed monitor roles and current
settings generations, keep client pixels and preserve newer manual choices.
Keep automatic display management and general session snapshots outside
the batch. Physical docking and full platform qualification have separate
acceptance. Complete the related implementation before the combined
checkpoint. Capture finished behavior once and use intermediate screenshots
only when diagnosing a failure.

Restart matching uses explicit exact class and instance with a unique live
allocation. Prepare binds the current topology, workspace revision, window
placement revisions and profile data; apply consumes the prepared state.
The desktop controller owns the separate private versioned file and its
compare-and-replace revision. The Slate panel needs an explicit assignment
owner before its placement can be restored. See the
[durable contract](../decisions/WORKSPACE-LAYOUT-DOCKING-2026-11-11.md).

Local implementation checks passed for the exact-selector C policy and
desktop controller Go package. No combined runtime run is selected until
the controller and core restore paths are connected. Then use a single
incremental Linux build and shared fixture for profile publication, restart,
fallback, stale workspace/setting/placement refusal and the finished UI.
Stop on a repeated unexplained failure and retain the exact evidence.
This delivery wires the System menu profile editor, saved profile
preview/apply, per-monitor desk restore and the shipped Slate panel adapter.
It uses one bounded directed core plan, private controller state and the
panel assignment revision. Run the affected Linux ARM64 build and one
two-output scene after source integration, retaining the accepted command
slice evidence. Lead owns the run and signed PR. One diagnosed correction
is available within the owned guest budget.
The first combined run passed its build, three unit steps and seven live
cases. It stopped at the unplug oracle because cached workspace rows
retain disabled monitors. Join observations to active committed topology.
Use the exact active panel selector for struts and re-resolve the workspace
after desk callbacks, requiring its expected single revision advance.
Rebuild only the core and reuse the Go controller and passing units.
The correction passed eight cases, including unplug fallback. The
restart fixture used global mode during saved workspace loading and
switched to per-monitor after startup, giving both monitors shared
desk data. Run one distinct restart oracle correction by setting the
same per-monitor mode in the restart configuration before saved state
loads. Reuse the exact core, controller and passing units.
Final result: all nine cases passed with the exact retained binaries.
The restart case reopened a private profile and resolved the fresh live
allocation. The final Slate capture is available. Physical docking,
additional themes and support profiles remain for issue acceptance.
[Combined evidence](../verification/VERIFICATION-2026-11-11-DURABLE-DOCKING.md).

PR379 merged as `2da0ef133503b8b552a4bbed10bb3cd0212a176d`; the
canonical product tree matches the reviewed head. Lead owns remaining #222
qualification on `codex/r1-docking-qualification`. Reuse the passing Slate
scene and its exact Linux ARM64 binaries. Run Dune light and the enlarged
DejaVu configuration together in the owned Xorg lab, with a final capture
per passing scene. Cross-compile the desktop controller tests for the six
Linux and BSD OS/architecture pairs in one batch, and inventory existing
native BSD reuse separately. Cross-compilation does not qualify native BSD
execution. No full release matrix or physical dock claim. One owned theme
run and a diagnosed correction are permitted within the 12-minute lab
budget. Record any unavailable qualification explicitly.
Native platform addition: the offline release assets for FreeBSD 15.1
ARM64 and OpenBSD 8.0 ARM64 are available. Use one sequential campaign
with two disposable guests, one native C policy unit and six docking
Go tests per guest. Reuse the cross-built test binaries and keep the
earlier VM disks untouched. No product build or native X claim follows
from these unit checks. Bound each owned guest to one attempt.
FreeBSD's pinned image booted as 15.1-RELEASE-p3 and the first driver
stopped before test dispatch because it required the unpatched string.
Keep the first receipt and run a single corrected release identity
check on a fresh child with the same offline test bundle.
OpenBSD passed the C policy and three storage tests. Its remaining
controller tests require the package working directory and the shipped
palette file, which were omitted from the portable fixture. Combine
the two diagnosed fixture corrections in one offline continuation.
Keep the original passing results and run the six controller cases
with the pinned palette fixture and their package directory.
Both BSD ARM64 guests passed the native C policy and six Go units and
shut down cleanly. The Go controller cross-compiled for all six
support pairs. Dune light and the enlarged configuration each passed
all nine live cases with the retained Linux ARM64 binaries. The editor
controls fit in both final captures. Native platform product/install/X
gates and physical docking remain open.
[Qualification evidence](../verification/VERIFICATION-2026-11-11-DOCKING-QUALIFICATION.md).

PR380 merged as `c1f8b956a5195c139fa974ad5b774017d7bd9f8f` with the
reviewed tree. Lead owns remaining #222 native qualification on
`codex/r1-docking-native-gates`. Reuse the nine-case theme runs and BSD
policy/controller units. First stage the retained Linux ARM64 Meson
build in a private DESTDIR, build missing install targets only, and run
the nine-case docking scene against staged core, controller, modules and
data. The staged check uses Xorg dummy and reuses earlier screenshots.
In the BSD lane, use one isolated stopped-parent FreeBSD ARM64 child for
current core/controller compilation, a private stage and the existing
authenticated default-X installed controller scenario. Batch dependent
checks once per guest, retain diagnostics and allow one diagnosed
correction per lane. Default-X compatibility and Xorg dummy hotplug
are separate. Physical connector, dock firmware, and display/input
behavior need actual hardware and remain open.
Linux installed docking passed all nine cases with the staged files.
FreeBSD ARM64 compiled the current installable products and staged them.
Its authenticated default-X server came up at 800×600. The older desktop
settings fixture required a wallpaper probe beyond the bottom edge.
Reuse the exact passing FreeBSD build and stage in a child and run a
docking-specific scenario on its authenticated display. Use the same
scenario on the fresh supported OpenBSD ARM64 lane. Reuse the cached
OpenBSD boot, PNG and Go inputs, with signed package preparation inside
the disposable guest. Track any package or display constraint separately.
FreeBSD passed five authenticated docking cases against its exact stage.
The fresh OpenBSD run completed signed dependency preparation and Meson
configuration. Its install-target inventory stopped on the logical
/root alias versus physical /home source path. Retry the same scoped
gate with a physical guest working directory and anchored evidence paths.
OpenBSD then built and staged the installed products and brought up
authenticated Xorg. Its committed single output was a synthetic
FVWM-X-Root role with no RandR output IDs. The first preview correctly
reported primary fallback, which the fixture had expected only in the
mixed-output case. Use the committed output facts for the expectation.
The fresh-guest launcher retires its per-job key, so a final same-source
OpenBSD confirmation must use a new guest and private stage.
The final OpenBSD guest passed its native build, private install and all
five authenticated docking cases, including synthetic-root fallback.
Both BSD default-X scenes ran without screenshots. Linux ARM64 installed
docking passed all nine dummy-output cases. Native AMD64 support gates
and physical docking remain open.
[Native qualification](../verification/VERIFICATION-2026-11-11-DOCKING-NATIVE.md).

PR381 merged as `02b3548530079c6cbfba2f890bdcc0e6ad87b9b2` with
the reviewed tree. Lead owns the remaining AMD64 checkpoint on
`codex/r1-docking-amd64`. Build installable targets, privately stage
them and run the staged docking scene once per available AMD64 profile.
Reuse the ARM64, cross-build and theme receipts. Use the retained owned
guests or pinned release inputs, with separate reviewed execution
plans. Record CPU emulation and any server or platform limitation.
Keep hardware docking, screenshots and the full release suite outside
this batch. Use one attempt per profile plus one diagnosed correction
within the owned lab bounds. Retain compact results and preserve the
backing chains until all dependent children are retired.
FreeBSD 15.1 AMD64 passed the build, private install and five authenticated
default-X cases. Debian 13 AMD64 passed the build, private install and nine
Xorg dummy cases. Both used CPU emulation and retained earlier ARM64 and
theme evidence. OpenBSD 8.0 AMD64 timed out before returning a guest
receipt. The runner stopped QEMU with exit status 0. Pause that lane
pending a plan with
separate preparation/build diagnostics. Ubuntu 24.04 AMD64 and physical
dock evidence remain open. Keep compact result archives for review and
preserve the OpenBSD guest disk while its timeout is unresolved.
[AMD64 qualification](../verification/VERIFICATION-2026-11-13-DOCKING-AMD64.md).

PR382 merged as `b7cdb93baa0a716fb0c4aa8b09024154fd1ef3ba`. Lead owns the
two remaining AMD64 checks on `codex/r1-docking-amd64-continuation`.
Use one diagnostic OpenBSD stock-image run with bounded host phase logs
and one Ubuntu 24.04 AMD64 build, private install and docking scene on
Xorg dummy. Reuse FreeBSD, Debian, ARM64 and theme results. Both new
lanes use CPU emulation. Exclude the full release suite and routine
screenshots. Preserve the earlier OpenBSD timeout evidence, then retain
compact logs and stage identities from the two active runs. Physical
dock and display/input behavior remain separate.
Ubuntu passed the build, staged install and all nine docking cases.
OpenBSD passed all 36 PNG dependency checks and configured FVWM-X,
then exceeded the deadline while compiling product targets. The two
attempts are spent for the fresh-bootstrap recipe. Reuse the previously
qualified AMD64 PNG prefix with current ABI and loader checks in a
separate continuation. OpenBSD install/default-X and real dock hardware
remain open. No new screenshots.
[Ubuntu and OpenBSD evidence](../verification/VERIFICATION-2026-11-13-DOCKING-AMD64-TAIL.md).

PR383 merged as `475deadec432fbd9cf2c93aeebc34ae845763dee`. Lead owns
the OpenBSD 8.0 AMD64 continuation on `codex/r1-docking-openbsd-png-reuse`.
Use a fresh owned guest and the prior qualified PNG cache after checking
its source, compiler, installed digests, vendor ABI and runtime loader.
Build installable outputs, stage privately and run the five authenticated
docking cases with the documented disposable AMD64 default-X fixture.
Run one reviewed bounded attempt, with one diagnosed correction if needed.
Reuse Ubuntu, FreeBSD, ARM64 and theme evidence. No full matrix or
routine screenshots. Preserve timeout receipts and the compact current
evidence. Real dock and physical display/input qualification remain open.
The first run rejected three header links in the PNG cache. A reviewed
correction admitted those exact links, and the retained PNG compiler,
ABI and loader checks passed. The OpenBSD build and private install
passed. Authenticated default X came up and refused an unauthenticated
client. Docking stopped in initial application catalog setup after
desktop worker deadline failures. The bounded attempts are spent.
Preserve both guest receipts and the staged build evidence. Replan the
worker startup diagnosis before repeating the X scene.
[OpenBSD evidence](../verification/VERIFICATION-2026-11-13-DOCKING-OPENBSD-AMD64.md).

Lead owns the #222 docking fixture correction on
`codex/r1-docking-direct-worker`. Point the docking scene directly at the
installed desktop worker. The test does not use the palette fixture's
worker fault injection or worker receipts. Keep real catalog publication,
all docking assertions, staged identities and X authentication. The prior
guest's runner removed its per-job key, so a fresh owned guest is needed
if no independently reviewed staged continuation is available. Reuse the
qualified PNG and other platform results. Keep physical docking open.
PR385 passed all five installed docking cases on authenticated default
Xenocara under AMD64 emulation. Reuse the earlier platform, theme and
mixed-output evidence. Keep #222 open for physical dock acceptance.
The next shared closure batch targets #221 and #223 with one Linux
mixed-scale scene. Reuse the prior theme, virtualization and 16-case
Slate receipts. Map the remaining frozen criteria before dispatch,
including a real terminal, live allocation reuse and bounded overview
updates across topology and scale changes.

PR385 merged as `8ef2b1844ad6a9eac0525f55bfddec05e675e585`. Lead owns
the #221/#223 closure batch on `codex/r1-workspace-closure`.

| Issue | Reuse | Remaining acceptance for this batch |
| --- | --- | --- |
| #221 scratchpads | The workspace tools policy and Slate follow-up cover literal arguments, one launch across rapid toggles, focus return, refusal, missing executables and restart recovery. The mixed scene already covers summon after simulated unplug with preserved client pixels. | Require the existing terminal scenario to execute xterm. Exercise retirement and replacement of a managed allocation and verify that a stale action leaves the new allocation alone. Combine terminal and mixed-scale checks in the same Linux checkpoint. |
| #223 overview | Reuse workspace actions and stale target refusal from Slate, the existing virtualization checks, and the mixed scene's committed roles and stale move refusal. | Exercise topology and scale changes while the overview is open. Record bounded publication work and the final committed rows. Verify cleanup and reconcile the remaining support evidence before closing. |

Use the [Slate follow-up](../verification/VERIFICATION-2026-11-11-WORKSPACE-FOLLOWUP.md)
and the [mixed-scene receipts](../verification/VERIFICATION-2026-11-11-WORKSPACE-MIXED.md).
Use one focused Linux checkpoint with the retained build where compatible.
Retain passing theme captures and keep the physical #222 gate separate.
Ubuntu 24.04 ARM64 passed both scenes with 16 and nine cases. The real
xterm and managed replacement passed. Actual XID reuse remains open for
#221. The open overview followed the committed scale and monitor
transitions automatically. The publication counters are recorded, and
the update-volume and resource limits remain open for #223.
[Focused receipts](../verification/VERIFICATION-2026-11-23-WORKSPACE-CLOSURE.md).

PR387 merged as `028290537f44729860a3970b4e53aec316f8c485`. Lead owns
the fixture-only continuation on `codex/r1-workspace-lifetime-bounds`.
The retained Ubuntu ARM64 build passed 16 workspace and nine mixed
cases. Both the scratchpad claim and stale overview action were verified
with a real, reused XID. The mixed overview stayed open and settled
within its 32-start guard across all three transitions. Keep #221 open
for remaining affected support-profile acceptance and #223 open for
resource and support-profile qualification. #222 still needs physical
docking. Reuse the earlier theme captures.
[Lifetime and refresh receipts](../verification/VERIFICATION-2026-11-24-WORKSPACE-LIFETIME.md).

PR388 merged as `6e2baa520214553e1e67ee4220541e5ea0ebdb82`. Lead owns the
#221/#223 platform and resource checkpoint on
`codex/r1-workspace-platform-resources`. Reuse the matching controller test
binaries to run the 11 scratchpad and overview tests per supported profile.
Combine this with one Linux ARM64 measurement of core, Desktop and Form
through the existing mixed scene. Enforce per-process ceilings of one CPU
second and 16 MiB high-water RSS growth over the measured interval.
These are regression guards for this workload. Reuse theme captures,
installed platform evidence for the unchanged product and the existing
live user interaction suite. Retain compact receipts and keep physical
docking under #222. The retained Linux image supports focused follow-ups.
All six controller profiles passed all 11 tests, and Ubuntu ARM64
passed the mixed-output scene and each CPU and RSS guard. The evidence
map satisfies #221 and #223. Close both on integration. Physical docking
stays open under #222.
[Platform and resource evidence](../verification/VERIFICATION-2026-11-29-WORKSPACE-PLATFORMS.md).

Lead owns the #220 layout and snapping checkpoint on
`codex/r1-layout-snapping`. Reuse the guarded layout policies, mixed-scale
ownership checks and unchanged installed platform product. Test the
documented desk-specific snap function through pointer input and layout
through a key binding. Observe work-area and size-hint geometry, verify
transient/sticky exclusions and retain the existing floating restoration
checks. Record input duration, core CPU and peak RSS growth. Run the
layout-only slice in Slate dark, Dune light and enlarged Classic using
the same retained Linux ARM64 build, with finished captures. Deliver
one focused batch and one diagnosed correction if needed. Physical
docking stays under #222.
The layout policy and five live cases passed on each selected theme.
Keyboard layout, desk-specific pointer snapping, transient/sticky/fullscreen
exclusions, survivor restoration and committed-topology invalidation are
observed. The failed pointer and scale-only fixture attempts remain recorded.
The closure combines these results with the unchanged installed support
profiles and earlier mixed-scale results.
[Layout receipts and capture hashes](../verification/VERIFICATION-2026-11-29-LAYOUT-SNAPPING.md).

## R1 FileManager1 adapter selection — 2026-10-31

Owner: Cam. [Frozen eight-outcome contract](../decisions/FILEMANAGER-BUS-2026-10-31.md):
explicit browser service mode and bounded native libdbus bridge; three standard
methods; non-replacing ownership/no-bus behavior; byte-safe grouped URI planning;
existing reuse plus private new-browser admission receipts; bounded independent
child lifetime; independent bus/real-X checks, docs and theme captures.
Implementation, focused qualification and separate final source/artifact/receipt/
visual review are complete; no unresolved findings. Merged as PR315 above. [Results, failures and remaining acceptance](../verification/VERIFICATION-2026-10-31-FILEMANAGER-BUS.md)
record final Linux normal/race/vet, installed byte equality, eleven ordinary and
ASan/UBSan native bridge groups, and twelve actual-X groups in three themes,
including real MFL/core restart. An early actual FreeBSD ARM64 build/process
checkpoint predates the platform-neutral Go serialization fix; its boundary is
explicit. Reuse the accepted common bus contract rather than waiting for whole
SESSION-02 closure. No new settings store,
activation/default provider, core/MFL protocol or unrelated service scope.
One combined focused Linux checkpoint, with affected BSD checks for actual
portability changes; broader #67/#77 closure coverage remains explicit.

## R1 tray completion selection — 2026-10-30

Owner: Cam; base merged PR313 above. Implementation and affected qualification
are complete; separate source/artifact/receipt/visual review is clear after a
provenance-wording correction. The
[modern protocol/container contract](../decisions/TRAY-COMPLETION-2026-10-30.md) was frozen
before implementation.
User direction is to finish #78 and related issue work, not to waive frozen
acceptance. Reuse the completed standalone and bar/preferences checkpoints.

Selected finite contracts: opt-in StatusNotifier watcher/host, item lifecycle,
icons/state/activation/tooltips and supported application menus on #77's accepted
shared optional libdbus bus; optional Buttons containment with both owners'
release/save-set/geometry/focus contract; dynamic native icon sizing and shared
icon/theme consumer adoption; independent real-client and failure/recovery checks;
combined affected enabled/disabled six-target/install/manual qualification,
inspected theme/configuration captures and measured dependency/runtime cost.
The linked contract fixes the supported protocol, bounds, additive Tray slot,
two-owner handshake, shared icon worker and central schema8 preferences.
No mandatory toolkit/bus, new settings store, second icon resolver or broad
session/portal/locker feature is inferred. #257/#258 remain parked.

Development status: final Linux ARM64 source37 passes seventeen actual-X
protocol/menu/container/recovery groups using eight verified installed
executables, with independent build-tree peers/capture. This includes real
GTK3/Ayatana/dbusmenu, combined capacity, stale focus messages and
pointer-over-client keyboard return. Nine C policies, seven Go packages,
affected Go race/vet and scoped leak-enabled ASan/UBSan pass. Production/build
inputs remain byte-identical to source34; later changes affect fixtures/docs.
Three popup and three contained theme/font captures plus tooltip/menu/real-client
examples are inspected. Positive pixels cover attention fallback/priority,
named XPM scaling, exact overlays, and real GTK blue-to-orange repaint.

Linux AMD64 and FreeBSD AMD64 completed final-source combined enabled/disabled
builds, policy/Go, affected installs and standalone/nested/default-X checks.
FreeBSD ARM64 composes its passed source28 baseline with the passed source34
three-file icon build/install/policy/pixel delta. Both OpenBSD architectures'
source29 combined baselines pass; their same final icon deltas now pass.
FreeBSD/OpenBSD manual rendering passes all four pages; nonzero lint exits3/3/3/4 are
classified converter diagnostics, not passing lint. Final evidence and the separate review are reconciled.
#78 closed when the reviewed candidate merged as PR314.
[Completion evidence](../verification/VERIFICATION-2026-10-30-TRAY-COMPLETION.md)
keeps exact source/profile boundaries and original failed observations.

The GTK black capture was traced to the fixture's isolated XDG paths excluding
base MIME data. Direct loading failed and GtkImage was empty. A controlled
same-file loader comparison identified the missing MIME data; restoring those
paths only for toolkit producers resolves it. Five required actual blue/orange
paint assertions pass; one initial stage is observation-only. No production
mapping, drawing, resizing or dependency change was needed for this correction.

The topmost Buttons leaf proxy, atomic internal scope return, managed external
focus cache and explicit core server-time refresh are implemented and exercised.
They preserve application-child focus and refusal/NoWarp policy. The linked
decision records their bounded costs. Full Buttons font-lifetime leakage remains
the separately recorded R2 gap, without a fabricated baseline or clean-session
claim.

Related #77 bus/SNI consumer checks can share qualification; #72/#77 and generic
#214/#215 owner closure still require their own remaining acceptance. The full
Buttons font-lifetime leak gap from PR313 is retained with its finite R2 follow-up;
do not present it as a clean whole-session leak pass or invent baseline parity.

## R1 tray bar popup and paging — 2026-10-30

Owner: Cam; `codex/r1-tray-bar`; base merged PR312 above.
Status: merged in PR313 as `db6b51ad29c515e06e0d2e0918eead2fc562d240`;
signature, reviewed tree and DCO verified; source branches retired. User authorized
merge/cleanup and continued #78 feature work. Broader #78 acceptance stays open.

Batch eight related outcomes: (1) strict `ToggleAt x y width height` native
control using actual root pixels; (2) pure checked adjacent placement, edge flip
and work-area clamping, including negative origins; (3) anchor-monitor scale/font
selection via existing published monitor/work-area helpers; (4) popup visibility
and focus lifecycle, with anchored Escape hiding and restoring managed focus;
(5) a labeled launcher in the existing adaptive Slate bar, hiding the popup
before controlled bar rebuild and reopening with fresh button coordinates;
(6) bounded overflow pages with next/previous controls, retaining membership and
actual client sizes, plus no stranded focus when a page hides its client;
(7) four typed saved preferences (`tray_enabled` default false, `tray_gap` and
`tray_padding` 0..64/default4, `tray_orientation` horizontal/vertical) through the
existing settings owner and a compact tray settings editor; and (8) one combined
focused policy/Go/native-X/scoped-sanitizer gate, source-bound evidence, manuals,
examples and three inspected theme/font configurations.

Use the already implemented root-child tray as a popup, not foreign reparenting.
FvwmButtons supplies its existing `$left $top $width $height` root coordinates
at activation. This is action-time anchoring: it does not continuously follow
an independently moved bar. Controlled SlatePanel rebuilds hide the popup;
reopening supplies current geometry. The tray and embedded clients survive a
bar exit because they remain outside its X tree. Real swallowing/containment
still needs a two-owner release/save-set/geometry/focus contract; XFixes on the
tray alone does not protect clients when another process destroys its parent.
No new dependency or XFixes selection is implied by this batch.

Native controls add `ToggleAt`, `PageNext` and `PagePrev`; reject malformed or
unrepresentable coordinates atomically. Preserve existing standalone Show/Hide,
Focus/Next/Prev and configuration behavior. Explicit Show returns to standalone
placement. Docking/appearance remain passive; keyboard entry is explicit. Each
page keeps stable client order, bounds all scans by 32 and exposes a visible
page/count cue with 24-logical-unit navigation targets and keyboard controls.
An oversized client must not make later fitting clients permanently unreachable.

The desktop owns only its reserved `FvwmTray SlateTray` alias. Saved enablement
requests this optional module; it does not claim observed readiness or replace a
competing tray owner. Initial/changed enablement requests non-replacing startup and preserves an
existing owner; ordinary bar/theme refresh must not restart it. Explicit disable releases
only that alias. Startup with enablement off must not kill another tray. A
bar button can remain labeled/disabled while the preference is off; preserve
existing widget IDs/actions and custom bars. Keep startup asynchronous and
configuration/data ordering; no ModuleSynchronous/Wait or new supervisor/store.
Use one coherent config projection (shared colors/font and typed layout fields),
initially hidden. Appearance/layout reload may dismiss the popup; reopening
retains its clients. Preserve stored schema1..6 preferences by versioned migration;
unknown/future/malformed state retains existing rejection/preservation behavior.

Tests must use actual Buttons activation and independently observe popup/root
ancestry, positions, focus, mapping and retained plug identity. Cover bar
rebuild/movement/reopen and abrupt bar exit, negative/edge/secondary-monitor
anchor placement, strict invalid controls, page coverage/reverse/recovery,
preferences persistence/off and competing-owner behavior. Reuse PR312's unchanged
contracts; run affected old regressions with the combined new Linux gate, not a
fresh six-target/install matrix. Add platform-specific checks only for changed
contracts. True containment, modern-bus protocol/toolkit and combined release
qualification remain explicit later #78 work; #257/#258 stay parked.

Source review before the combined gate found two ordering defects: stop/start
could race selection release, and startup could map defaults before receiving
VisibleOff. Enablement now attempts startup without killing an existing owner;
the isolated candidate allows a bounded two-second selection-acquisition grace,
checking shutdown/EOF between short waits and never holding a server grab while
waiting. It refreshes the claim timestamp on each attempt. Initial UI mapping
waits for the first valid configuration snapshot. These are source-reviewed
corrections, not invented executed red/green evidence. Actual-X coverage includes
repeated enable, controller restart, rapid off/on and an independent initial-map
observer. A deadline cannot preempt an individual Xlib call.

The combined focused checkpoint now passes all 14 actual-X bar/popup groups,
all 16 standalone regressions on the final installed tray, updated 19-field
settings IPC, affected Go packages, pure helpers and tray/pure-helper
ASan/UBSan/leak checks. All three theme/font captures are inspected. The full
instrumented Buttons run completes functional assertions but fails LeakSanitizer
on newly observed font-lifetime allocations from its existing initialization
path. Prior-revision runtime equivalence is unconfirmed. Full Buttons leak
qualification remains open; no suppressions or clean-session claim. Finite R2
follow-up: establish matching baseline, retire font references before display
teardown, then pass repeated theme/rebuild/graceful-exit leak checks.

Integration fixes retain original failures: the strict public settings reply
bound, inspector Session metadata, valid spaced tray projection/static Disabled,
correct binary+alias bar teardown, startup reader readiness and causal cross-module
fixture fences. The optional bounded root-only Buttons StartupAction is consumed
once after runtime-reader initialization. Automatic topology/workarea refresh now
preserves runtime visibility while initial/explicit snapshots apply stored Visible;
queued explicit requests retain authority. The original post-bar-exit map
assertion passes with independent before/after observations.

[Source-bound report](../verification/VERIFICATION-2026-10-30-TRAY-BAR.md) and
[theme gallery](../../doc/development-preview.md#bar-tray-popup-and-saved-preferences)
record all failed/passed collectors, exact inputs, retained limits and due cadence.
Counter remains 2/5 after merged312; no comparison is due. #78 remains open for
modern bus/menus, true containment and combined toolkit/platform/release acceptance.
Verified guest duplicates and superseded host source archives were retired; the
owned Linux lab is stopped. Separate final source/artifact/receipt/visual review
of tree `ea28f4695603ae1b3c71c0909966a0479a0bb0b6` is clear; only completion
metadata follows that review. The signed PR identifies the final candidate.

## R1 standalone XEmbed tray — 2026-10-30

Owner: Cam; `codex/r1-xembed-tray`; base merged PR311 above.
Status: merged in PR312 as `17a1548b6ea866644311d280539794ff45ebb32d`;
canonical signature, reviewed tree and author DCO verified; source branches
retired. Focused Linux and scoped sanitizer gates passed. User authorized
merge/cleanup and continued related feature work. #78 remains open for its
complete XEmbed/container/bar and modern-bus acceptance.

Deliver one opt-in native `FvwmTray` module with eight related outcomes:
(1) timestamped, non-replacing tray selection ownership and MANAGER discovery;
(2) bounded transactional docking with duplicate/capacity/window/property
validation; (3) version-zero embedding/mapped-state tracking and configure
handling; (4) bounded actual-pixel client layout with live host colors/font,
orientation, spacing, visibility and primary-monitor/work-area updates;
(5) explicit keyboard focus, traversal, key forwarding and passive no-focus
behavior; (6) foreign destruction/reparenting, owner loss, orderly release and
abrupt-exit save-set recovery; (7) native build/install/manual and independent
policy/client/real-X probes; and (8) three inspected theme/font configurations,
source-bound evidence, separate review and finite issue reconciliation.

Use a root-child override-redirect standalone host and per-client sockets. Base
X save-set recovery then reaches the persistent root rather than a WM frame or
another module's transient container. Restrict this first visual profile to the
advertised default visual/depth and direct-root-child candidate profile;
decline already framed/embedded or otherwise unsupported candidates honestly. Keep
client dimensions in actual pixels (1..256 each), at most 32 clients, bounded
properties and event/module work; host-owned padding/font/geometry use existing
scale generations. Overflow preserves membership with a bounded visible subset.
Never close/kill foreign clients. Root/owned windows, malformed/oversized info,
duplicates and capacity are explicit outcomes; errors from disappearing foreign
windows are expected only for their scoped operations. Surviving clients return
to root before host destruction; loss of selection stops the host.

Reuse native module transport, bounded property, expected-X-error, colorset,
monitor and work-area helpers. Keep authoritative managed-window actions in the
core command engine. Unmanaged host focus uses its own proxy and explicit user
or protocol requests; docking and appearance changes do not take focus. Text and
foreign properties remain data. Do not build the host on legacy KDE membership
or FvwmButtons swallowing; neither implements XEmbed.

This first supported subset covers embedding, mapped flags, activation,
focus/current/first/last and next/previous traversal plus key forwarding. Global
accelerators, XDND, balloon messages, other visuals, arbitrary containment,
FvwmButtons/adaptive-bar integration, persistent settings UI and StatusNotifier/
application menus remain later #78 checkpoints. External host reparenting causes
graceful shutdown; do not claim crash survival after unsupported containment.
No new mandatory library, D-Bus path, toolkit or compositor is selected. The
existing no-bus/minimal build retains the standalone host.

Implement the coherent set before one combined incremental Linux gate. Pure
policy/model cases cover limits, duplicates, mapping/focus/removal and checked
layout. Independent X clients observe selection/discovery, real parents/maps,
embedded/focus/key replies, resize, lifetime/owner conflict, restart, capacity,
scale/palette/config and graceful/abrupt release. Run relevant scoped sanitizers
for new ownership code and actual tagged install/manual. Reuse current native
builds and valid shared evidence; add early BSD build/policy coverage if changed
APIs require it. Six-target/full default-X acceptance belongs at the combined
#78 checkpoint, not each first slice. Capture new UI across Slate, Dune and
enlarged Classic; keep original failures, retire verified duplicate data, stop
owned labs and preserve only useful current build/cache/reference inputs.

Delivered all eight selected outcomes. The installed module/manual provenance,
pure model and 16 independent actual-X groups pass on native-CPU Linux ARM64;
the instrumented tray/model ASan/UBSan/LSan run passes the same live suite.
Source-bound [evidence and original failures](../verification/VERIFICATION-2026-10-30-XEMBED-TRAY.md)
and [three theme previews](../../doc/development-preview.md#standalone-xembed-tray)
retain the limited standalone/default-visual claim. A real Escape regression
also fixed the core's explicit cached-focus mismatch and stale timestamp;
application-child focus is independently preserved. Duplicate guest evidence
and consumed inputs retired (112,922,942 bytes); lab stopped. Broader #78
integration and six-target/default-server acceptance remain open. Next select
its finite integration checkpoint; do not repeat the standalone slice or
silently treat it as full tray completion. Counter advanced to 2/5 at PR312 merge.

## R1 notification installed acceptance — 2026-10-30

Owner: Cam; `codex/r1-notification-acceptance`; base merged PR310 above.
Status: merged in PR311 as `2dcf567312420f9aa524f72d42bfc3c1d67779b9`;
canonical signature, reviewed tree and author DCO verified; source branches
retired and #76 closed. Affected six-target acceptance passes by explicit
source-bound composition. User authorized merge,
cleanup and continued related milestone work. #76 owns notification delivery;
#72/#77/#225 retain their broader session/provider/release qualification.

Batch the remaining owning acceptance: (1) portable source/profile-bound installed
notification fixture and truthful OS/CPU execution labels; (2) actual current
native module, policy and enabled/disabled installed/manual qualification on the
six supported OS/architecture profiles; (3) relevant real-X/default-server
notification/keyboard behavior, composed with unchanged monitor/lifecycle/theme
and sanitizer evidence; (4) complete scoped notification dependency/process cost
and limits, distinguishing module/owned broker from the whole desktop;
(5) the due PR305-to-current paired core observation using retained binaries;
and (6) finite issue acceptance reconciliation with source-bound reports.
Source review identified a concrete acceptance defect before edits: fixed-font
13-pixel text plus six pixels of padding gives only 19-pixel action hit rows at
1×, below the existing 24-logical-unit project floor. Correct that bounded row
layout and add four-action keyboard/Shift-Tab/dismiss/Escape/focus-return coverage
with a focused-state capture in the same existing fixture.

Correct reproduced or source-reviewed affected failures only. No new protocol
extension, settings store, automatic adoption, tray, dependency replacement or
Daybreak pickup.

Reuse existing owned incremental builds and prepared SDK/dependency caches.
Actual provider/physical and native-CPU release evidence cannot be inferred from
synthetic keyboard, framebuffer or emulated checks. Reconcile their explicit
owning contract before closing #76; do not silently weaken or expand acceptance.
Scope reconciliation from the frozen release contract: #76's accessibility
criterion is usable keyboard actions; the optional AT-SPI bridge belongs to
#57/A11Y-01, physical-display/input/toolkit release evidence to #79, and locker
provider guarantees to #225. Historical reports retain their stated limits;
none of those checks becomes passed by this clarification. Six-target affected
notification/default-X/install/manual qualification remains required for #76.
Cost covers this feature's module and independently observed broker contribution,
not an invented whole-desktop budget (#226/#29).

Implement fixture changes before one combined per-target gate; reuse identical
passed inputs if a correction affects only a different profile. Keep at most two
owned VMs active globally, preserve other owners' resources, and retire verified
consumed copies while retaining current useful builds, prefix and comparison
references. Full unrelated compiler/feature/desktop matrices are not implied.

The [completed acceptance record](../verification/VERIFICATION-2026-10-30-NOTIFICATION-ACCEPTANCE.md)
composes current module/policy/enabled-disabled install/manual receipts across
Linux, FreeBSD and OpenBSD on both architectures, actual nested/default-X and
Linux topology checks, four-action/target/focus assertions, and scoped module,
private-broker and core cost. Original runtime, fixture and guest-package setup
failures remain preserved. AMD64 CPUs are emulated; AT-SPI, physical/toolkit,
locker and complete desktop budgets retain their owners. Four inspected installed
OpenBSD captures cover three configurations and the selected fourth action.

The final fixture adds actual module readiness observation across restart. A
separate review strengthened dismissal's no-action assertion to include retained
signals; the stronger predicate passes over the complete actual wire replies in
all ten accepted profiles. The revised whole fixture was not rerun. Scope and
per-profile source identities are explicit in the machine-readable report.

Select TRAY-01 #78's finite XEmbed ownership/docking/lifetime checkpoint next,
then its separate modern-bus protocol owner. Avoid another notification extension
or requalification of unrelated profiles solely for a PR. #257/#258 stay parked.

The combined portable check reproduced stale generated Perl metadata. Refresh
only its two rows from unchanged canonical command definitions (`Send_Session`
and the scoped `Send_Preview` description); native product inputs stay unchanged.
Retain the failing deterministic-equality receipt and the final passing check.

## R1 notification lifecycle and topology — 2026-10-30

Owner: Cam; `codex/r1-notification-lifecycle`; base merged PR309 above.
Status: merged in PR310 as `bcf6d52d6c5e7e550d0c7a53477c6492b569fba3`;
canonical signature, reviewed tree and author DCO verified; source branches retired.
User authorized merge,
cleanup and continued related milestone work. NOTIFY-01 #76 owns delivery;
#72/#77 retain their broader session/service qualification.

Batch six related outcomes: (1) a five-second startup termination timer for this
isolated optional process's X/bus connection/registration/name acquisition,
(2) real stalled private-bus startup and termination with a responsive core,
(3) nonreading producer and producer churn/action callback teardown/restart,
(4) actual RandR primary/scale/work-area/topology continuity with live notices
and keyboard center, (5) instrumented UI execution through those current native
contracts, and (6) scoped affected signal/process support evidence and an honest
remaining-acceptance reconciliation. Fix only reproduced or source-reviewed
contract defects found in those outcomes; no generic supervisor, new bus bridge,
auto activation/adoption, dependency replacement, tray or new feature intake.

Use a small process-local POSIX startup timer with default termination; no Xlib
or D-Bus calls in a signal handler. Arm before optional X/bus startup and disarm
before the resident loop. Explicitly distinguish a requested termination deadline
from actual kernel-blocked exit; do not claim preemption of an uninterruptible
call. The simpler existing source leaves the module indefinitely blocked in
startup; a separate supervisor would add another actor/ownership protocol for a
single fixed leaf operation. Keep the existing core startup acknowledgment before
optional work, name non-replacement, private-address policy, DND and client defaults.

Before one combined gate, implement the bounded timer/native fixtures and any
necessary focused correction. Run the affected incremental Linux build/policies,
one normal lifecycle scenario, one actual Xorg-dummy topology scenario and scoped
ASan/UBSan UI. Check the changed signal contract early with one small actual BSD
unit when available. Reuse unaffected Go/protocol/install/theme evidence unless
changed inputs invalidate it; capture the affected topology UI, including the
representative theme/font set at the shared checkpoint. Do not boot six guests
solely because a PR is created. The complete #76 installed/support, slow-consumer
and accessibility/physical criteria remain open until their actual evidence
passes; retain failed/unavailable results. #257/#258 stay parked.

The [focused results](../verification/VERIFICATION-2026-10-30-NOTIFICATION-LIFECYCLE.md)
record six Linux lifecycle and six actual Xorg-dummy topology groups, eleven
instrumented protocol/UI groups, normal/scoped sanitizer model/startup policies,
a real fallback-font shutdown regression and the unchanged early FreeBSD signal
unit. Work-area refresh, managed-center size hints, cross-turn keyboard intent,
idempotent history configuration and process-final font ownership are corrected.
The original baseline/combined-gate failures and Fontconfig leak reports are
retained; the directed final sanitizer run passes with leak detection enabled
and no new reports. Three inspected scaled theme/font captures are linked.
The current Linux installed notification module/manual are refreshed for handoff;
its actual lifecycle run is recorded separately. Current build/cache/reference
inputs remain useful; only verified checkpoint duplicates are retired.

Full #76/#72/#77/#225 remain open for the combined installed/default-X/support,
physical/accessibility and complete runtime/dependency-cost acceptance. Select
that finite #76 closure checkpoint next, then TRAY-01's XEmbed host. Do not add
another notification protocol extension or revive #257/#258. On this batch's
merge the performance counter reaches 5/5; run the due paired comparison at that
next checkpoint using the preserved PR305 references.

## R1 native notification server — 2026-10-30

Owner: Cam; `codex/r1-native-notifications`; base merged PR308 above.
Status: merged in PR309 as `dacd80327f2071ba9d5dc452df554de352e8f2ed`;
canonical signature, reviewed tree and author DCO verified; source branches retired. User authorized
merge/cleanup and the next related milestone batch. NOTIFY-01 #76 owns delivery;
#72/#77 retain broader session/service acceptance.

Deliver one optional native module using the existing selected libdbus feature
and native rendering/module primitives. Eight related outcomes: exclusive
non-replacing notification-name ownership; bounded standard method admission
and monotonic IDs/atomic replacement; urgency/expiration/close signals;
application-directed opaque action replies; passive wrapping popup stack with
monitor/work-area/scale placement; explicit keyboard focus and dismissal;
live colorset/font/topology changes; shared DND projection plus dismiss-all and
bounded optional in-memory history. Start explicitly with `Module FvwmNotify`;
existing off/external client preferences keep their meaning. No automatic service
activation or new preference store, mandatory package/toolkit, image/markup/sound
renderer, persistence, generic bus bridge, arbitrary command execution or tray.
Advertise only implemented capabilities and document ignored optional hints.
Validate complete bounded wire types/UTF-8/length/count/timeout data before
publishing state; cap incoming/outgoing queues and dispatch work. Respect existing
servers, refuse unknown replacement/close IDs, and exit on bus/module loss
without adoption/replay. Labels, action keys and message bodies remain data.
Integration inspection clarified the initial ownership proposal before the gate:
notification IDs follow the standard server-global scope, so the existing
transient client can close its earlier notification from a new bus connection.
They are not an authentication boundary. A replacement binds subsequent actions
to the new submitting connection; only that current creator receives signals.

Use a pure bounded model, one libdbus adapter and native module renderer with
existing Flocale/colorset/module scale/work-area helpers. Compare this with a
Form per popup: that introduces per-notification processes and escaping/lifetime
coupling, so keep one isolated native owner. Reuse accepted optional dependency
and bus lifecycle rather than creating a second daemon or transport.

Implement the coherent set before one incremental Linux optional build, pure
policy/protocol tests, scoped sanitizers, real-X lifecycle/focus/action/expiry/
flood/recovery and three inspected theme configurations including enlarged text.
Check enabled installation and disabled absence/manual behavior. Review affected
BSD API/build coverage; reserve full six-target and physical qualification for
the combined acceptance checkpoint. Record all gaps honestly; #76 closes only
when its complete frozen release criteria have linked results. No performance
comparison is due, but record scoped runtime/dependency cost. #257/#258 stay parked.

The [focused report](../verification/VERIFICATION-2026-10-30-NATIVE-NOTIFICATIONS.md)
records 282 ordinary/race passes each, two normal/scoped sanitizer policies,
installed enabled module/manual and disabled absence, real private-bus/X
protocol/lifecycle/keyboard/flood/shared-DND checks and three inspected themes.
The corrected xft fonts have observed heights 17/20/29. Original startup FD-limit
failure, queued-navigation source finding, fixed-font capture and cost-observer
accessor failure are retained with directed corrections; unchanged checks are
reused. Scoped module idle RSS/PSS 5488/2215 KiB, full-capacity 5744/2435 KiB, are
short snapshots, not whole-session/peak or comparative performance claims.
Full #76/#72/#77 stay open. The next finite #76 checkpoint is remaining
installed/support and mixed-DPI/lifecycle/consumer-fault coverage, followed by
TRAY-01's XEmbed host; no new feature intake or Daybreak work is implied.

## R1 owned session-bus lifetime — 2026-10-30

Owner: Cam; `codex/r1-owned-bus-lifetime`; base merged PR307 above.
Status: merged in PR308 as `6fd12b7e1dd21dc5e0530b912e90d1005c13a51e`;
canonical signature, reviewed tree and author DCO verified; source branches retired. The finite six-outcome contract was frozen before implementation.
User authorized merge/cleanup and the next related open-milestone issue batch.

Close the identified #72/#77 parent-crash bus disposition gap for coherent
parent/core installations through six related outcomes: (1) one fixed native
guardian owns/waits for the actual optional daemon, (2) parent/core lifetime
holders retain it across parent loss and native Restart, (3) bounded address plus
actual authenticated startup and complete failure unwind, (4) distinct daemon
Wait receipt and guardian process facts, (5) bounded cleanup/reporting with a
passive owner for kernel-delayed reap, and (6) terminal loss fences late probes
without changing borrowed/off/external paths or independent power/locker owners.
Reuse accepted service settings, bus/client protocol and UI. No notification
server/tray, new mandatory dependency, arbitrary supervisor/command registry,
automatic bus replacement/adoption, PID-file lookup, authentication or new
preference store. NOTIFY-01 #76's actual server remains the next separate consumer.

Use a fixed private bus-guardian branch in the existing optional native helper,
with separate C source and the existing fd helpers. Accept only a bounded absolute
resolved executable whose basename is dbus-daemon and fixed foreground/session
arguments. Guardian code makes no D-Bus calls; it still loads the enabled helper's
existing libdbus closure. The disabled stub refuses before any launch and retains
no libdbus linkage. No new actor or lifetime FD in off/reuse/external modes.

Only parent and core hold lifetime pipe writers. Guardian receives its read end
on private FD3; core retains writer FD5 through a promptly removed
FVWM_SESSION_BUS_LIFETIME_FD=5 marker. Validate FIFO/write access, including BSD
O_RDWR, set CLOEXEC during ordinary work and preserve only around native Restart.
FD4's existing flock lease remains independent. Exact startup RLB acknowledges
both retained leases; RL/R remain for absent leases. Parent requires precisely
what it passed before one-shot autostart. Old/refusing/missing acknowledgment
keeps login usable but suppresses autostart and reports handoff unconfirmed;
parent-crash bus protection is not promised for a core that did not retain FD5.
Independent applications/modules, the daemon and explicit custom replacement
must not inherit a writer. Independent apps alone do not retain the bus after
parent and core exit, and are never signalled.

Guardian owns one actual non-forking child. Install a bounded nonblocking SIGCHLD
wake pipe before fork; only its event loop performs exact waitpid and invalidates
the handle before another signal. Observe address, lifetime EOF and child exit
with monotonic deadlines and blocking idle poll, not a periodic wake loop.
Address acquisition has five seconds. EOF/startup failure requests TERM only of
the still-unreaped direct child, waits two seconds, then requests KILL and observes
actual waitpid for one second. No process-group signals or PID adoption.

Output has at most two bounded records: one validated address line (<=4096 bytes)
and W <normalized-child-exit> only after actual waitpid, or U at the unconfirmed
reporting deadline. Terminal-before-address is allowed for failed startup.
Reject malformed/extra/trailing records; cap total bytes. Writes are nonblocking,
partial-write aware and SIGPIPE-safe. After U, retain the guardian as a passive
SIGCHLD reaper until the actual child exits, with no later W or retry. Bound active
work/reporting rather than claiming to preempt one kernel-blocked call.

The parent uses an explicit os.Pipe for stdout, keeps the reader after address
and separates receipt from actual guardian Wait. Never turn guardian death into
a daemon-reaped claim. Never signal/kill the guardian on cleanup timeout: close
the parent lifetime writer once after acquisition/adapter cancellation, observe
bounded facts, and leave an outstanding actual owner intact. A validated live
core keeps its writer even if WM Wait is unconfirmed. Terminal daemon loss or
unknown guardian loss invalidates stale completions and notification ownership;
no late probe may revive an exited owned bus or start a replacement. Borrowed
buses and independent power/locker records retain their existing ownership.

Implement the complete set before one affected incremental Linux Go/C/core,
normal/scoped sanitizer, installed-path/manual and actual-X checkpoint. Exercise
both writer-close orders, parent loss plus native Restart then core exit, EOF
before startup, early exit, stalled address, TERM refusal, malformed/absent/W/U
receipts, guardian failure, old acknowledgment, nonleak, borrowed/off/default
paths, terminal probe races and independent clients/lockers. Use only owned fake
commands/private session buses; no real OS power or authentication. Check the
changed pipe/signal/exec contract early in a scoped actual BSD gate. Measure one
scoped resident RSS/PSS/idle-wakeup observation; this is not the periodic whole-WM
benchmark or full OS matrix. Preserve failures and reuse unaffected PR304–307
qualification, including unchanged three-theme UI captures. Whole #72/#77/#225
acceptance remains open unless its full frozen criteria actually pass. Guardian
SIGKILL/failure and kernel-delayed exit remain explicit uncertainty, not universal
orphan prevention. #257/#258 stay parked.

The [focused report](../verification/VERIFICATION-2026-10-30-OWNED-BUS-LIFETIME.md)
records final two-package normal/race passes (162 each), vet, normal/scoped
ASan/UBSan lease/guardian units, installed-helper enabled/disabled consumers and
nine enabled native groups. Parent loss, native Restart, final writer exit,
nonleak, borrowed/off, missing ACK and independent client/locker lifetimes pass.
Terminal loss cannot revive owned readiness or replay acquisition. Separate
source review closes fatal poll spin and closed-writer handoff; native evidence
also led to removing a daemon-inherited stderr copier from guardian Wait.
Corrected provider-worker and process/cache observers preserve assertions;
only affected checks repeat, with original failures retained. Early actual BSD
units predate the source-reviewed fatal-poll correction; broader support remains
open. UI is unchanged and prior three-theme captures remain applicable.
Three scoped snapshots show guardian RSS 2,000/PSS 570 KiB, not a peak or desktop
total. All 563 raw files verify in a 701,462-byte archive; labs stopped and
verified duplicate scratch/disks/inputs retired. Current source/builds/prefix/
SDK/caches/references remain. Full owners stay open; NOTIFY-01 #76's server is
next, reusing accepted client/settings and this lifecycle. Final artifact review
is recorded in the PR handoff.

## R1 portable session recovery — 2026-10-30

Owner: Cam; `codex/r1-session-recovery`; base merged PR306 above.
Status: merged in PR307 as `7649a50b6f24286989e34da16dd8e288e1cd4e07`;
canonical signature, reviewed tree and author DCO verified; source branches retired. The finite six-story contract was frozen before implementation.
User authorized merge/cleanup and the next larger related milestone batch.

Deliver six related outcomes under existing #72 recovery/ownership acceptance:
(1) stable local implicit-screen-zero identity (:D equals :D.0), (2) shared
flock descriptor ownership retained by the direct core if its parent dies,
(3) native same-PID Restart retains that lease without leaking it to ordinary
applications/modules or an explicit replacement program, (4) positive startup
acknowledgment of the lease before one-shot autostart, (5) bounded shutdown of
only the direct owned WM after an explicit stop signal and (6) coalesced stop
signals and truthful, ownership-aware exit/cleanup outcomes. Reuse accepted
startup, optional services, cooperative application logout and power consumers.
Do not extend this into a generic supervisor, automatic WM restart/adoption,
arbitrary command registry, new mandatory dependency or new UI/settings store.

Keep the persistent record inode and existing safe-directory rules. Share the
same open-file description through private FD4; ready FD3 stays nonblocking.
The core validates ownership/type/access/flags before retaining a lease, keeps
it close-on-exec during ordinary work and preserves it only immediately around
its native Restart exec. Never explicitly unlock a description still held by
the other owner. Native startup reports RL when it retained the lease, legacy R
without a lease; a parent expecting RL must not launch autostart on an old R.
Private environment is removed promptly and does not leak to applications.
Local :D and :D.0 normalization preserves actual screen differences and literal
launch arguments. Arbitrary host/transport aliases are not claimed equivalent;
actual competing X ownership must still prevent an unacknowledged second scan.

On a first explicit stop signal, cancel further acquisition/helper work, forward
only to the direct owned WM and begin one fixed five-second cooperative grace.
Repeated signals do not restart deadlines or broadcast to a process group.
At grace expiry, request termination only of that same direct process, then
observe actual Wait for at most one second. Return its actual observed status,
or a nonzero termination-unconfirmed result if no Wait arrives. This is not a
forced application/logout operation: independent applications, admitted lockers
and borrowed buses receive no signal. Stop/reap the owned optional bus after a
confirmed WM exit; preserve it if WM termination remains unconfirmed rather than
breaking the possibly live session. Parent-crash bus guardians, full alias
canonicalization, physical secure locking and broader #77/#225 adapters remain
with their owners; no automatic adoption or orphan-free parent-crash bus claim.

Implement the whole set before one affected incremental Linux Go/C/core and
native-X checkpoint; use actual held descriptors, exact owned child handles,
restart, parent loss, competing local forms, nonleak, orderly/stalled/repeated
stop and surviving independent clients/locker fixtures. No real OS power or
authentication. Add the relevant BSD descriptor/exec gate for changed platform
contracts where available; no automatic full OS matrix or new screenshot set
for unchanged UI. Preserve failed/raw observations, reuse unaffected PR304–306
checks and document narrower coverage honestly. Whole #72/#77/#225 and release
acceptance stay open unless their frozen complete criteria are actually met.
Source review found the new WM-return path could outrun acquisition cancellation.
An all-return two-second drain and one-second actual worker Wait observation
restore the bounded barrier; a real active-scan/WM-exit regression covers it.
Kernel-delayed operations remain explicitly unconfirmed.
#257/#258 stay parked.

The [focused report](../verification/VERIFICATION-2026-10-30-SESSION-RECOVERY.md)
records two-package ordinary/race passes (122 each), vet, incremental core/wrapper
and manual, normal/scoped ASan/UBSan descriptor/lease units, actual FreeBSD 15.1
ARM64 descriptor/flock/exec and four composed native lifecycle groups. Corrected
parent-loss/fresh-owner and stalled-stop observers pass; stopped-core shutdown is
5.020 seconds with observed status 137 and independent client/locker survival.
The affected acquisition correction repeats only owner/command/wrapper/manual
and two native groups; unchanged C/BSD/other native evidence is reused.
No UI primitive changed, so prior three-theme captures remain applicable.
All 136 raw Linux files verify in a 394,348-byte archive; owned labs stopped,
Linux scratch plus both BSD disks/duplicate inputs retired while current
source/builds/prefix/cache/performance references remain. Full acceptance and
parent-crash optional-bus cleanup stay open; final artifact review is in the PR.

## R1 session providers and power coordination — 2026-10-29

Owner: Cam; `codex/r1-session-providers`; base merged PR305 above.
Status: merged in PR306 as `c0884267f2fda6d54831115731c92cd663f87bbc`;
canonical signature, reviewed tree and author DCO verified; source branches retired. The finite eight-story contract was frozen before implementation.
User authorized merge/cleanup and the next larger related milestone batch.

Deliver one coherent #72/#77 checkpoint: (1) fixed native/login1-compatible power
and xlock/slock discovery, (2) truthful per-action permissions/capability states,
(3) generation-bound poweroff/reboot, (4) parent-retained manual-lock observation
across Desktop/core restart, (5) explicit coordinated-suspend refusal without a
qualified secure-readiness witness, (6) one shared session_power preference,
(7) native Session/menu/public operation projection and (8) independent bounded
absence/stall/loss/reprobe behavior. Reuse existing defaults/direct paths and
literal native command policy. No arbitrary provider/argv registry, mandatory
package, authentication implementation, system-bus creation, automatic daemon
activation, inhibitor FD/event loop or invented secure-lock readiness.

Add session_power=portable|login1, default portable, live after an owner
configuration handshake in the existing atomic settings store (schema 6,
fifteen preferences plus retained wallpaper). Old saved schemas read automatically;
appearance edit-all remains eleven fields and compact session editing grows to
four. Keep the fixed five service inventory items and add explicit typed bounded
Power/Locker observations. Update private producer/consumer version together;
provider-specific failures must not clear notification IDs or mark the session
bus failed. Session-bus death must not disable portable/system-provider controls.
Keep public MFL 8 KiB and private 16 KiB ceilings, finite target whitelists and
stale-provider/observation checks; no new native packet types.

Native power reuses one shared literal policy: Linux systemctl when installed,
otherwise shutdown; BSD shutdown retains existing poweroff/reboot flags. Resolve
fixed executables through conservative absolute PATH roots. Executable discovery
reports installed/request-capable with authorization unknown; never probe by
issuing a power action. An action result acknowledges a request or reports
unavailable/denied/stale/failed/outcome-unconfirmed, never a completed shutdown.
No fallback/replay after denial, timeout, disconnect or ambiguous submission.
Existing direct/external-session paths retain their documented native fallback.

The optional existing system-bus client uses only the fixed org.freedesktop.login1
Manager, GetId/GetNameOwner, CanPowerOff/CanReboot/CanSuspend and guarded
PowerOff/Reboot calls. Never start a system bus or autolaunch the service. Pin the
observed bus/unique owner; recheck permission before mutation, invoke only an
explicit yes with interactive=false, and report challenge, denied, unavailable,
inhibited and unknown states independently. Unknown capability strings refuse.
The current primary specification also defines inhibited, inhibitor-blocked and
challenge-inhibitor-blocked; none authorizes bypassing an inhibitor. No Suspend
method is sent because no qualified secure-lock witness exists in this slice.
The default-disabled worker retains no libdbus linkage; notifications remain a
separate fixed worker branch. Preserve bounded message/output and actual-reap
admission leases with finite deadlines; one kernel-blocked call is not preemptible.

Default manual Lock uses one parent-observed xlock/slock child and exact Wait
ownership. Reject duplicate admission while pending/running. Once admitted, do
not terminate an active locker on requester disconnect, controller restart,
request deadline or WM exit. Process start/running/exit never attests protection;
report secure readiness unconfirmed and coordinated sleep unavailable. Preserve
independent applications and existing direct-session fallback; no new auth or
physical-lock claim. Generation-bound power confirmations cannot silently change
provider/policy between presentation and submission. Managed-window commands
continue through the existing core engine.

Implement the full group before one combined incremental Linux build/policy/
race/vet/native-X checkpoint. Native tests use owned fake native tools and a
private fixture bus/provider; never power off/reboot/suspend the lab/host or use
real authentication. Exercise denied/auth/inhibited/unknown/stale, no replay,
loss/reconnect, independent notifications, surviving manual-lock child/duplicate
refusal, secure-suspend refusal, real menus/confirmations and three themes,
including enlarged Classic with explicit legacy colors. Reuse established builds,
SDK/caches, install and source-bound unaffected evidence. Check actual changed
platform APIs/argv contracts early when needed; no automatic all-OS matrix.
Due performance observation retains its exact workload/binary scope rather than
claiming whole-desktop effects. Full #72/#77/#225 service/platform/security and
release acceptance remains open until actually qualified; #257/#258 stay parked.

The [focused report](../verification/VERIFICATION-2026-10-29-SESSION-PROVIDERS.md)
records seven-package composed ordinary/race checks (472 each), vet, C policy,
six optional-helper ASan/UBSan cases, default refusal/linkage, tagged install,
manuals, compile-only BSD builds and nineteen composed native cases. Passing
portable source01 evidence is reused; only the controller, changed provider
fixture and three UI groups repeat after corrections. Three inspected captures
and configuration examples are in the [development preview](../../doc/development-preview.md#session-power-providers-and-manual-lock).
Separate source review closes the probe-token race, public-size regression and
two fixture gaps; final artifact review is recorded in the PR handoff.
Owned lab stopped normally; 513 raw files verify in a 2,097,981-byte host archive,
and 72,458,115 duplicate guest bytes retired. Current builds/source/prefix/caches
and useful performance references remain. Full owner acceptance stays open.

## R1 session control and optional services — 2026-10-29

Owner: Cam; `codex/r1-session-services`; #72 / #77 / #76.
Base merged PR304 `94cf28be170bb66258de7c931feb420250e02128`.
Status: merged in PR305 as `8402e098c0fe3fcab8b14f2ff9c52346f7ff7d9b`;
canonical signature, reviewed tree and author DCO verified; source branches retired. The finite
batch contract was frozen before implementation. User
explicitly requested larger related session/services batches and one combined
focused gate after implementation, repeating only affected failures.

Deliver one coherent batch: fixed session/service status and control; explicit
owned/borrowed optional session bus; truthful readiness/failure/retry; cooperative
application logout with Cancel/deadline; native Session panel and shared typed
settings; real outbound standard notifications with local fallback. Preserve
no-bus login, direct/custom/XSMP paths, ordinary WM Restart and independent apps.
No arbitrary service registry, automatic package install or forced application
closure. Managed-window actions and final logout checks stay in the core command
engine; the portable parent retains only its actual child/service ownership.

Select only three additional named settings in the existing data-only registry:
session_bus=off|reuse|start (off), session_notifications=off|external (off), and
notification_dnd boolean (false). Preserve automatic reads of existing saved
schemas and atomic commits; no second preference store. Bus policy applies at
next login so existing application environments are not falsely updated. Native
session editing is a compact scoped form rather than growing the already-large
appearance form; existing settings command/configuration syntax remains usable.

The parent exposes only an internal private, authenticated, generation-bound
control channel because it precedes/survives module startup. Public actions use
existing FvwmDesktop/MFL typed operations. Internal messages are finite lifecycle
verbs, never shell/FVWM commands, argv, executable paths or window IDs. Cap eight
connections/queued requests, one active mutation, 16 KiB frames/status and five-
second client deadlines. Disconnect cancels a request, not the desktop. Session
and operation identities prevent stale controls after WM/module restart.

Fixed inventory: core (owned), acquisition adapter (owned transient), session
bus (borrowed or explicitly owned), existing notification server (borrowed), and
independent autostart applications (launch/exit observation only). Distinguish
installed/enabled/starting/ready/unavailable/failed/stopping/stopped and owner
identity; process creation is not service readiness. Explicit retries probe the
same environment/address with bounded attempts; never silently create a new bus
after loss and pretend already-running apps inherited its address.

Bus off starts nothing and preserves environment. Reuse requires an actual
handshake on an explicitly inherited usable session address. Start first reuses
an inherited usable bus, or creates an owned installed dbus-daemon session bus
in foreground with a bounded address pipe and confirmed handshake before WM/apps.
No system-bus startup or borrowed-daemon termination. Failed optional bootstrap
reports portable fallback. Stop/reap only owned service children after WM exit;
existing direct/external session paths stay available.

Before protocol adoption, compare the maintained godbus client candidate,
current no-bus path and optional native libdbus alternative on one finite actual
consumer; record source pins, complete cost and bounded-work limitations. Select
only a justified optional adapter with bounded admission/decoding/calls. Default
godbus resident-server method/signal dispatch is not accepted without proven
pre-dispatch bounds. No custom D-Bus stack or unreviewed vendor patch. A native
isolated worker may set explicit message/receive caps and serve fixed bounded
bus/capability/Notify/Close calls. Default disabled builds keep no bus linkage.
Full cross-target dependency/protocol adoption and #77 closure remain separate
unless actually qualified; do not present compile-only results as execution.

Cooperative logout captures eligible managed applications with allocation
identities, requests ordinary Delete only through guarded core actions, and
waits without killing clients. Cancel/deadline leaves WM/services running and
sends no further requests; already-closed applications cannot be restored. New
applications or stale targets prevent an unconditional final Quit. The final
core commit rechecks that no eligible application remains. Use existing bounded
query/action policy where possible, not a new core supervisor. External XSMP
remains delegated with honest cancellation capability. Preserve direct Quit.

The notification consumer queries an existing server, sends plain bounded text,
tracks at most 32 own notification IDs per server owner and closes only those
IDs. Honor DND; no remote labels/actions become commands. Native notices provide
an honest optional-unavailable fallback. This does not advertise or close a new
freedesktop notification server; passive popup/history/actions under #76 remain
open until their dispatch/rendering contracts are implemented and qualified.
#78 XEmbed/StatusNotifier and #225 secure locker/idle/suspend providers stay
separately owned; no secure-lock or inhibitor claim follows from this batch.

Verification: implement the complete coherent set before one focused Linux
normal/race/policy/install/nested-X gate. Add an early bounded dependency/adapter
comparison only because it selects the protocol dependency. Real owned/borrowed
bus and provider, absent/failed/disabled modes, WM restart/reconnect, service loss,
cooperative/refusing/new X clients, cancel/deadline/final commit and three native
Session theme captures belong to that combined run. Check affected optional
build/install paths and exact manuals; no six-OS matrix per helper. Add only
concrete affected portability checks. Source-only Temper agents have explicit
nonoverlapping ownership; lead owns dependency decisions, Git/GitHub, native/VM,
tracker and integration. Separate integrated review remains required; backend
model/effort metadata is unverified. Preserve failures compactly and retire
superseded task-owned inputs/disks/evidence, retaining reusable builds/caches.

Focused handoff: six Go packages compose 391 ordinary/race passes each; vet,
normal/scoped sanitizer policies and the actual optional client sanitizer calls
pass. Initial C/core/UI/manual build takes 4.10 seconds; directed repeats cover
only affected owner/controller or unfinished native cases. Actual-X Slate/Dune
and final enlarged Classic with legacy colors/borders pass, including real
refusing/cooperative/new clients, Cancel, one 30.064-second deadline and guarded
normal wrapper exit. Optional owned/borrowed buses, existing server send/close/DND,
provider absence/replacement, public-consumer reconnect, borrowed-bus loss and
owned teardown pass. Default-disabled no-linkage, tagged install and prior actual
startup/Restart/direct/external cases are composed; BSD cross-builds are not BSD
runtime evidence. No full six-target service qualification is claimed.

The [adapter decision](../decisions/SESSION-SERVICES-ADAPTER-2026-10-29.md) selects the
isolated default-disabled native client after the finite actual-consumer comparison.
The [source-bound report](../verification/VERIFICATION-2026-10-29-SESSION-SERVICES.md)
retains failures, review corrections, measured cost/size limits and three inspected
screenshots. Runtime source is reviewed separately; final artifact review and
signed candidate identity belong to the PR handoff. All 264 exported evidence
files verified; retired 75,997,463 guest duplicate/scratch bytes and 2,552,255 host
duplicate bytes. Useful prefix/builds/source/caches and performance reference
remain; owned fixture processes are absent and the Linux lab stopped normally.

#72/#77 remain In progress; #76 receives this finite outbound client without
claiming its server/history/actions. Finish the remaining named provider/OS and
release acceptance under existing owners; no issue closes merely for this slice.
#225/#78 keep locker/power/tray scope; #257/#258 remain parked. Performance stays
4/5 until this runtime checkpoint merges, when the comparison becomes due.

## R1 portable session startup — 2026-10-29

Owner: Cam; `codex/r1-session-startup`; SESSION-01 #72.
Base merged PR303 `886e0d17cd69725e484c8e6a7cee0a28c612a01e`.
Status: merged in PR304 as `94cf28be170bb66258de7c931feb420250e02128`;
canonical signature, reviewed tree `3a85cfd5e21da801a7d0c91aadb9b250f61ea701`
and author DCO verified. Owned feature branch references retired.
The finite contract below was frozen before implementation.
Early FreeBSD ARM64 production-helper compilation passed, then the first actual
pipe case exposed the platform's duplex O_RDWR descriptors. The directed helper
fix admits writable FIFO modes without dropping nonblocking/CLOEXEC/type checks.
A second real FreeBSD 15.1 ARM64 gate passes, with a separate flag probe recording
read=2/write=2; both disposable guests stop normally. This is helper-only
portability evidence, not a full BSD login/install pass.

Deliver one coherent startup slice: installed `fvwm-session`, packaged default
login wiring, environment before WM/application startup, an explicit core-startup
acknowledgment, bounded controlled XDG autostart and restart-safe ownership.
Preserve direct fvwm3/custom configuration and external XSMP session paths.
No second preference store, mandatory desktop package, bus or core state owner.

The wrapper accepts `--no-autostart` and literal FVWM arguments after `--`.
Resolve the fixed installed sibling/build-configured fvwm3; do not shell-evaluate
arguments. Fill only missing XDG_CURRENT_DESKTOP=FVWM3:FVWM and
XDG_SESSION_TYPE=x11. Preserve existing display/authentication, runtime directory,
bus and session-manager environment. With external SESSION_MANAGER, exec the
original core directly and do not claim lifecycle/autostart ownership.

Use the existing nonblocking private record-lock contract, anchored to a validated
owned runtime directory or private cache leaf, keyed by the literal display.
Create only the private cache leaf when needed; never chmod an existing parent,
unlink a lock or invent XDG_RUNTIME_DIR. Busy/unavailable ownership reports a
direct-core/no-autostart fallback. Display aliases are not a promised global
session identity. Private startup path/exec system calls can still block in the
kernel; the five-second deadline applies to the isolated acquisition worker.

Otherwise own only the directly launched WM and bounded scan worker. Use a
private inherited nonblocking/CLOEXEC pipe with one fixed readiness byte. Capture
and remove its environment before the core closes inherited descriptors; emit
and close only after initial StartupStuff completes. This attests core startup,
not asynchronous modules, apps or service readiness. Timeout/EOF/malformed ack
within fifteen seconds reports autostart unavailable and leaves the WM usable.
No polling/sleep substitute, blocking core write or new X11 dependency. Normal
WM Restart exec preserves the wrapper; run the autostart scan at most once.

Acquire autostart files in an isolated self-worker with a finite deadline and
bounded JSON output. Reuse XDG base paths, Desktop Entry parser and literal Exec
expansion. Filename precedence precedes filtering: a user Hidden/malformed or
unavailable winner suppresses lower copies. Honor Hidden, TryExec and desktop
filters; NoDisplay is menu-only and does not suppress autostart. Ignore unrelated
non-desktop files; report unsupported Terminal/service activation rather than
invent a terminal or bus. DBusActivatable entries use a valid literal Exec
fallback; a missing Exec is unavailable. Define caps before allocation/read: sixteen config
roots, 1024 observed entries per directory, 256 winning entries, 256 KiB per file,
8 MiB total input and 512 KiB worker output. Overflow is an explicit refused scan,
not a partial silent start. Stable filename order; no implicit retries.

Autostart launch is not readiness. Record started/exited/failed/skipped outcomes
with bounded diagnostics; do not adopt, retry or terminate externally owned
services or independent application children. Only the directly owned WM receives
cooperative forwarded shutdown signals. No name/PID-file signaling, forced app
closure or broad process cleanup. Full service/provider readiness, crash recovery
and cooperative application logout remain #72 acceptance, not claimed here.

Verification: affected Go policy/acquisition/runner tests with race/vet; real
pipe/child exits, missing optional programs, override/filter/NoDisplay/malformed/
bounds and once-per-restart cases. Compile the affected core and wrapper on the
reusable Linux profile; exercise real nested-X startup, literal custom config,
actual WM exec Restart and no duplicate autostart, readiness loss/timeout and
external-session bypass. Because login/install wiring changes, verify a private
installed prefix and rendered manual early. No UI changes are planned, so no new
screenshot set is required unless implementation adds UI. Add affected platform
checks for concrete portability changes; full Linux/BSD/default-display/service/
release acceptance stays open. No performance comparison due.

Non-goals: D-Bus #77, lock-provider #225, notify/tray, service framework, arbitrary
new settings registry, session restoration or clipboard/file dependencies.
#60/#70/#72 remain open for their wider frozen criteria; parked #257/#258 untouched.
Source-only Temper implementation has explicit file ownership; lead owns build,
install, VM/native, tracker/GitHub and integration; separate final review remains
required. Requested role/model settings are not observed backend metadata.

Focused startup handoff: ordinary/race Go policy and real-child tests, vet,
core readiness helper and scoped ASan/UBSan pass. Actual FreeBSD ARM64 helper
flags/behavior pass after the directed duplex fix; BSD Go cross-compilation is
compile-only evidence. A private Meson-tagged wrapper/login-entry/manual stage
and six actual-X scenarios pass: literal custom config/application argv, corrected
display selection, same-PID WM exec Restart without duplicate autostart,
no-autostart, external/direct paths, source-default startup and stalled-startup
readiness refusal with the core still responding. Native app display is observed;
lock display propagation is Go-tested. Final manual prose/FILES corrections are
freshly generated and host-formatted separately from the source03 install check.
No UI primitives changed, so theme/screenshots are not repeated solely for login
wiring. See the [source-bound results and retained failures](../verification/VERIFICATION-2026-10-29-SESSION-STARTUP.md).

Both disposable BSD disks retired (6,455,230,464 allocated bytes); guest duplicate
inputs/stage/evidence retired (98,326,925 bytes). Superseded host full inputs are
verified payload-reconstruction deltas. Current builds, useful full prefix,
SDK/dependency caches and next performance reference remain; the owned Linux
container/VM stopped normally. Source04 runtime/test bytes remain frozen; final
report/manual annotations change no executed runtime input. #72 stays open for
service/provider, stalled-WM/cooperative-logout and broader support/release
acceptance. A cooperative shutdown request can wait indefinitely for an
unresponsive WM in this slice; no forced application closure is introduced.
Performance stays 3/5 from merged PR299, advancing to 4/5 only on this runtime
checkpoint's merge. The new wrapper's unstripped file size is recorded; its
resident RSS and whole-session speed/memory effects are not measured here.

Separate read-only `temper_reviewer` accepts integrated tree
`ba26f88490e54e365a9b7f313700f1b317ce3aac` with no remaining findings. Runtime/test
byte guards and repository/whitespace checks pass. Final annotations record the
review only; backend model/effort metadata remains unverified. Superseded merged303
full source/evidence archives retired after review, retaining versioned reports,
canonical source and public screenshots. This is agent review, not merge approval.

## R1 palette and appearance preview — 2026-10-29

Owner: Cam; `codex/r1-palette-appearance-preview`; #60 / #70.
Base merged PR302 `2f6b48df6c57843320bf5d228b3d5d79bf9c6631`.
Status: merged in PR303 as `886e0d17cd69725e484c8e6a7cee0a28c612a01e`;
canonical signature, reviewed tree `b5a51d6b2599002229cd2d928cd70a74a0568620`
and Cam author-DCO verified. Matching branch references retired.
The finite contract below was frozen before implementation.

Outcome: use one shared resource-candidate controller to preview an existing
palette choice or explicit light/dark appearance, then Save only that setting
or Cancel/recover. Preserve both normal/high contrast presentation, requested
transparency/opacity, actual menu scalars and all unrelated editor drafts. The
R1 registry remains the current eleven keys. High contrast retains its accepted
normal-to-high behavior; no copied state machine per setting.

Scope: extend the fixed fourteen-role plan with version2 `opaque-colors` while
version1 high contrast retains force-100 menu behavior. Version2 preserves both
captured actual `*` and `SlateLauncherStyle` opacity values. Keep one slot, actual
resource owners,64 KiB metadata, five-second preparation, existing active leases,
outer-only complete publication/recovery and exact typed plan/framing bounds.
Native encoding uses `2:` with the same fourteen ordered role colors. Public
MFL accepts exactly plan_version2 with those roles; advertise a separate
`opaque_colors_preview` capability (version1, plan_version2, scope opaque-colors)
without changing the existing high-contrast capability object. Update C/Go
producers/consumers, refusal policy, directed results and manuals together.

Admit only a validated existing palette enum or appearance `light`/`dark`, a
changed candidate, an unoverridden selected key, opaque effective presentation
and an unchanged resolved wallpaper pair. Existing keep_wallpaper or independent
wallpaper selectors can satisfy the latter; default follow selectors may refuse.
Do not consume draft contrast/transparency/wallpaper fields, silently change
keep_wallpaper or persist a setting whose next tick would perform a deferred
wallpaper change. Explicitly explain the prerequisite/refusal. Recheck generation,
file revision, baseline/candidate projection and current schedule phase before
apply/confirm. Appearance auto remains available through ordinary settings but
is outside this finite native-preview extension.

After core confirmed/kept, save only the selected key against the captured file
revision. Retain confirmed but unsaved runtime values in a bounded overlay for
at most contrast/palette/appearance. Preserve other overlay entries across later
previews, timer ticks and unrelated changes; clear only an explicitly replaced/
saved key or explicit reload/configuration reset. Keep saved/effective/source and
failure metadata truthful. Update the submitted theme key, caches, labels and
settings UI without calling the full theme replay or starting image/wallpaper
jobs. A restarted controller inherits neither a lease nor unsaved overlay state.

The native editor uses one compact Preview row with Contrast F5, Palette F6 and
Appearance F7 for keys in its scope. Capture the complete existing draft, but
preview/confirm/save only the named field and return the rest unchanged. Provide
menu/typed native entry points and Save/Cancel controls with existing bounded
instance/view identities; preserve old command/configuration consumers.

Acceptance: affected C plan/menu/MFL policies and Go controller/settings/transport
regressions; actual-X version1 force-100 versus version2 unequal original-scalar
preservation; normal/high contrast and palette/both appearance directions;
transparent/follow-wallpaper/auto/override/no-change refusals; stale drafts,
phase/file races, resource failures, cancel/expiry/owner loss and consecutive
failed saves plus later timer/unrelated edits. Reuse the current normal and scoped
Linux builds and existing resource fixture; batch related implementation before
one combined focused gate. Run three theme workflows and inspect new screenshots,
including actual frame/client/control containment at enlarged Classic size.
No full OS/install/default-X/release matrix or performance repeat solely for
this PR. Preserve failed evidence, current builds and the compact retention rule.

Non-goals: transparent/background/image-job preview, wallpaper preview or new
font/icon/layout keys; generic preference/plugin registration; automatic session
startup or a new resident/dependency; opacity tuning or parked #257/#258. The
remaining #60/#70 owner/domain/release criteria stay open; #72's once-per-session
lifecycle needs its own selected design. Lead owns Git/GitHub/tracker/native/lab
execution, source-only Temper implementers have nonoverlapping files, and a
separate reviewer examines the integrated candidate. Actual backend model/effort
metadata remains unverified. Refuse/escalate an ownership or scope gap rather
than weaken these acceptance conditions.

Focused implementation now passes the affected C policy/MFL units, two Go
packages with race/vet, actual-X normal and scoped core/MFL sanitizer resource
checks, and Slate/Dune/enlarged Classic workflows. The existing native F5 editor
Save/Cancel path also passes after controller generalization. All 87 theme
captures were inspected as contact sheets, with three unmodified gallery images
inspected at original resolution. Later input revisions only strengthen the
observer and Classic fixture visibility checks; failed attempts remain recorded.
See the [checkpoint report](../verification/VERIFICATION-2026-10-29-PALETTE-APPEARANCE-PREVIEW.md)
and [gallery](../../doc/development-preview.md#preview-palette-or-lightdark-appearance).
Verified guest evidence/input duplicates retired (119,686,656 bytes), superseded
host full inputs became compact reconstructable deltas, and the owned lab stopped
normally. Current builds, useful stage, caches and performance reference remain.
The requested execution-profile labels do not establish native-CPU qualification;
resource receipts explicitly leave that claim unmade. No wider platform/install
matrix or due performance comparison is claimed. #60/#70 remain open.

Separate read-only `temper_reviewer` examination accepts integrated tree
`0c22710dcec27f146cbc393eecbc47facdee8312` with no remaining actionable findings.
Runtime/test/manual byte guards, repository and whitespace checks pass. The final
reporting annotation changes no executed input; backend model/effort metadata
remains unverified. This is agent review, not human approval or merge authority.

A separate host mandoc check now formats the three unchanged PR302 manual inputs
successfully with no diagnostics. Their exact Linux-generated roff and AsciiDoc
hashes are retained; this closes only the previously unavailable formatter step,
not the whole manual corpus, installed support or release qualification.

## R1 high contrast resource preview — 2026-10-29

Owner: Cam; `codex/r1-high-contrast-preview`; CFG-01 #60 / IPC-02 #70.
Base merged PR301 `31b191f359b9ccfe74d2ba31cc7848eaf74a280d`.
Status: merged in PR302 as `2f6b48df6c57843320bf5d228b3d5d79bf9c6631`;
reviewed tree `7aeebbcbfc64eefc947c2afe164633c43644152d`, canonical signature
and Cam author-DCO verified. GitHub retired the remote branch; the matching
local branch and tracking reference are retired. The finite contract below
was frozen before implementation.

Outcome: preview `contrast=high` from the current normal presentation through
the existing settings Form/menu, then save after core confirmation or recover.
Use the current 11-key registry and existing high-contrast theme projection;
retain requested transparency/launcher opacity and all unrelated editor drafts.
This complete consumer checkpoint batches actual resource snapshots/private
preparation, atomic outer publication/recovery, directed generation-checked
protocol and settings/UI persistence. Do not replay Controller.theme for preview
or confirmation: it also changes wallpaper, animation and whole menu styles.

Scope: one shared preview/preparation slot; exactly the 14 existing role colorsets
0–8 and 10–14 plus opacity scalars for `*` and `SlateLauncherStyle`; at most
64 KiB copied metadata including strings. Retain actual picture/source/rendered/
shape backing and all color owners; copy the argument strings. Refuse pending,
refused, unavailable or unowned resources, including raw root pixmaps,
ParentRelative backgrounds and ownerless masks. Do not guess ownership or copy
pixels. Prepare opaque candidate colorsets privately, with checked allocation;
ordinary asynchronous colorset preparations must not publish individual pieces.
At the outer boundary, use the existing capture helper to normalize proven
settled private background ownership before strict checks; this covers the
shipped buffered-root path without adopting raw root resources. Refuse nonzero
foreground/background tint or foreground alpha other than 100 for this scope;
preserve an explicitly supplied foreground shadow and unrelated icon/shape
policies rather than silently changing custom appearance semantics.

Generation and both named menu styles must validate before any publication.
Publish the complete bundle/scalars before broadcasting at the safe outer
HandleEvents boundary after image_async_outer_boundary and before window flush.
No simultaneous repaint guarantee across modules. Nested menu/interaction waits
may only mark expiry/cancel/conflict pending: no resource freeing, publication
or broadcasts there. Owner loss detaches module pointers immediately and queues
outer recovery. A preparation expires after five seconds; active duration uses
the existing default15/max30-second policy, beginning at publication. Wake outer
work without spinning nested waits. On generation conflict, preserve external
changes, refuse restoration and release only retained operation owners safely.

Use bounded versioned typed roles/color values and opaque identities through
the existing directed transport; no arbitrary command payload, exported Pixmap
identity, new packet type or second state authority. Preserve accepted scalar
opacity behavior. The typed 14-role JSON needs a separate 4096-byte complete
client-request-line bound (4088 bytes after `request `); native/raw commands
remain limited to 1000 bytes. Preserve queue/request counts, partial framing,
slow-reader and ordered continuation behavior; update C and Go client consumers
and boundary tests together. This does not raise packet/reply/native bounds.
Preserve single-lease exclusion. Expose prepared/applying/active/
recovery-pending/terminal results honestly. UI offers Save/Cancel for this scope;
core confirmation precedes saving only `contrast` through the existing atomic
revision-checked writer. Recheck settings generation, override/effective policy
and saved-file revision before apply/confirmation. Save failure or a concurrent
external edit after confirmation reports runtime-kept/preference-unsaved and
must not falsely claim persistence or immediately replay the old theme.
A replacement controller starts from fresh state, never inherits an old lease.

Acceptance: independent pure resource/lease/failure policy and controller tests;
actual-X old image/shape pixel/resource restoration on cancel/expiry, menu and
interaction deferral, owner loss/restart, external Colorset/MenuStyle conflicts
and preparation refusal; scoped ownership ASan/UBSan; existing opacity regressions;
one combined affected incremental Linux checkpoint and three existing theme
configurations including enlarged text, with inspected preview/recovery captures.
Render affected installed manuals and check source/protocol consumers together.
Select additional platform checks for actual portability risk, not PR creation.
The lead owns native/VM/Git/GitHub/tracker execution; bounded implementers own
nonoverlapping source/tests, followed by separate exact-candidate review.
Roles are available; actual backend model/effort remains unverified.

Non-goals: reverse/general transparency or image-job preview, new wallpaper/root
jobs, typography/icon/layout keys, arbitrary registry expansion, a configuration
migration, theme rewrite, bus/FileManager1/session/clipboard features or tuning.
#214 retains its compositional ownership; #60 and #70 remain open for their other
frozen criteria and consumers. #72 follows these contracts; #67/#77 is later.
No broad six-target/compiler/default-server/release sweep is selected. Reuse
current owner-controlled builds/caches and retire verified superseded artifacts;
preserve other owners and parked #257/#258. API mechanics may be refined within
this behavior contract; any ownership or acceptance gap returns to the lead.

Native acceptance discovery: a real menu opening crashed after DefaultFont
replacement. The existing Linux ASan build reproduced the ordinary font-lifetime
fault: a cached popup font was released by DefaultFont, then released again when
popup metrics rebound it. The faulting menu/font paths are unchanged from the
merged base; a minimal non-preview control is selected before correction.
Repair only popup font ownership: each nonnull MenuRootStatic popup slot owns
one existing Flocale reference, including alias slots. Acquire current default
fonts using the style's default flags, acquire replacement before release even
on cache hits, retain independent static clones, share existing dynamic copies,
and release both slots only when the last static record dies. Do not change
DefaultFont ordering or add a font registry. Extend this checkpoint's focused
regression with before-first-popup/replacement/recreation/scale and teardown
checks, then rerun the affected normal/sanitized resource/menu paths. Preserve
the first normal crash and its diagnostic; this is required acceptance repair,
not new typography preferences or a broader font modernization.

Screenshot acceptance discovery: enlarged Classic's all-fields editor places
Apply beyond the right screen edge because the two existing opacity hints and
button share one wide row. Shorten the two preview explanations, separate the
opacity admission hint by one row, and preserve all callbacks/eleven-field draft
semantics. Add actual managed-frame/client/control containment to the same UI
fixture; rebuild only affected Desktop UI and rerun its focused Go/theme checks.
No generic Form layout rewrite, font reduction or larger test screen is selected.

[Focused results and limits](../verification/VERIFICATION-2026-10-29-CONTRAST-PREVIEW.md)
now include actual backing restoration after source replacement/deletion, nested
menu/Wait deferral, actor loss/restart, conflict/refusal and genuine allocation
failures; normal and scoped core ASan/UBSan pass. The precise ordinary-menu crash
has a red pre-correction control and passing font ownership regression. Actual
monitor scales 1×/2× pass. Final Desktop UI packages and all three theme workflows
pass with frame/client/control containment; all 33 captures are inspected and
three unmodified examples are in the development gallery. Initial test/setup
failures and the enlarged editor visual defect are retained with their repairs.
Three manuals generate; roff formatting remains unavailable. Separate component
source reviews accept the executed source13; exact final candidate review and
repository checks are recorded in its PR. This is focused component acceptance,
not closure of #60/#70 or broad platform/release qualification. Verified guest
duplicates retire, current useful builds/install/caches/performance references
remain, and the owned lab stops normally. Performance stays 1/5, advancing to 2/5
only on this runtime merge; #257/#258 remain parked.

## R1 XDG installed acceptance — 2026-10-29

Owner: Cam; `codex/r1-xdg-installed-acceptance`; XDG-01 #56. Base merged PR300
`dbcbe2f1cb1d57ee0a6c90f130b34502dffe66fd`. Status: all six focused profiles
passed; merged in PR301 as `31b191f359b9ccfe74d2ba31cc7848eaf74a280d`.
Canonical reviewed tree `bf9c7d1f79ada2c77e51e14c8d1391f679bac270`,
GitHub signature and Cam author-DCO verified; #56 closed and branch retired.
The installed-outcome matrix was frozen before fixture changes.

Outcome: finish the four frozen #56 acceptance rows, reusing accepted Desktop
Entry/Exec and inherited icon evidence. Run one focused staged interoperability
checkpoint per Linux/FreeBSD/OpenBSD AMD64/ARM64 target. Use current owned
incremental builds and verified caches where supported; distinguish fresh image
preparation from this feature qualification. The existing Linux ARM64 UI/theme
and semantic results retain their exact source/profile scope.

Acceptance: actual installed command/private-helper and desktop metadata identities;
independent desktop/provider discovery and literal launch/cwd/URI outcomes; MIME
precedence, absent/competing provider handling and byte-preserved synthetic personal
defaults; current core/MFL plus native announcement/exec success, failure and display
absence. Qualify installed paths rather than a build-tree fallback. Record every
selected target, tested source/profile and pass/failure/remaining limit. Portable
fixtures must not claim Linux subreaper or /proc evidence on BSD. Use directly
owned children and observable results with explicit ownership and wait limits.

No broad full-compiler/optional-feature/default-server/release matrix is selected;
those remain with #5 and their existing owners. No new UI/theme suite, dependency,
FileManager1/bus feature, configuration migration or performance tuning. #67 and
parked #257/#258 retain their separate scope. Any reproduced product regression
gets a narrow correction and affected rerun; do not relax an oracle for closure.

The lead owns native/VM/Git/GitHub execution and tracker/issue reconciliation.
Use bounded source-only Temper implementation and separate final review; actual
backend model/effort metadata remains unverified. Close #56 only after all frozen
rows have linked results and review; missing/deferred checks do not count as
success. Keep the current reusable build per profile and compact current evidence,
retiring superseded duplicates and disposable disks after verification.

[Results and limits](../verification/VERIFICATION-2026-10-29-XDG-INSTALLED.md):
Linux, FreeBSD15.1 and OpenBSD8.0 AMD64/ARM64 each pass five installed-XDG
groups, 30 total, with 60 genuine browser-worker results and 12 main/action
application handoffs. Real private helper discovery, literal argv/cwd/URI,
MIME/default precedence, missing/competing providers, expected exec127,
display absence and late unmanaged group resolution pass. Each consumer call
preserves synthetic preference bytes/mode/mtime; fixture setup intentionally
changes its own defaults between probes. No forced child cleanup occurs.
FreeBSD ARM64 composes runtime and unchanged-artifact provenance-only receipts;
no runtime result is counted twice. Canonical target-Meson ELF normalization
explains ordinary helper RUNPATH removal, with raw failures preserved.

This completed #56: all four frozen criteria have linked results,
using prior accepted grammar/icon/theme/lifetime evidence at its exact scope.
No product behavior or UI changes; no new screenshots. Separate staged review
accepted the exact signed actual-author DCO candidate. #67/#77 retain
FileManager1 and broader browser lifecycle
acceptance. #72 autostart, full release/default-X/compiler/hardware checks and
parked #257/#258 remain separate. No performance comparison is due or runtime
counter advanced. All owned labs are stopped; verified duplicate guest evidence
and completed disposable OpenBSD disks retire, retaining current reusable builds,
private installs, compact receipts and useful caches.

## R1 startup group event ownership — 2026-10-29

Owner: Cam; `codex/r1-startup-group-events`; XDG-01 #56. Base merged PR299
`9cde299b2efb8a002ce88999ad8db13a009bfa0c`. Status: merged in PR300 as
`dbcbe2f1cb1d57ee0a6c90f130b34502dffe66fd`; reviewed tree
`ce90e204b74c53497cd4452ce9905eb711f1781c`, canonical signature and actual-author
DCO verified. Branch retired and PR Project Done. The bounded event/mask
ownership contract was implemented after its pre-implementation freeze.

Outcome: observe late startup-ID changes on otherwise-unmanaged ICCCM group
leaders without losing another core selector's event interests or retaining
freed window records. Batch leader/dependent identities, cooperative mask
ownership, raw property/destroy routing and pending-epoch retirement together.
The frozen design uses 256 dependent client XIDs plus palette identities and 256
leader/mask records; no FvwmWindow pointer survives a turn. One latest permanent
base mask is separate from supplemental claims and nestable temporary suppression.
Every relevant selector uses explicit base retrieval/set and scoped suppression;
never promote an effective server mask into the remembered base. Exclude known
core internal XIDs via existing contexts. Preserve each iconified target's own
mask and existing StructureNotify suppression.

Referenced unmanaged leaders retain only a lifecycle StructureNotify claim while
managed dependents exist. PropertyChange is claimed while startup work is pending;
managed leaders rely on existing core lifecycle and gain no supplemental Structure
bit. Last-reference release, actual destroy and managed/unmanaged transitions
have explicit retirement; stale serials, duplicate destroy and reused XIDs cannot
complete old work. Capacity refusal increments saturating diagnostics and never
evicts active records or prevents launch. Additional fixed storage must be <=64 KiB,
with the complete startup observer still below 512 KiB by compile-time checks.

First mask acquisition uses the existing nested server-grab helpers across only
attribute import and subscription. Their existing synchronization is intentional.
Inherited property X errors invalidate all dependents without mask restoration;
lifetime guarantees start at acquisition, since stale raw hints before acquisition
have no historical X identity. No additional barriers or periodic probes.

Final review identified queued destroy versus inherited-read ordering. The
accepted correction scans a queued-only prefix of at most 64 events after the
property reply, preserves FIFO/input caches, rejects an actual serial-valid
destroy and defers an incomplete scan to ordinary dispatch. Stop that outer batch
on deferral. Include the scratch array in the 64 KiB bound; no per-read grab,
new round trip or recursive event handling. The reply defines observation time.

At the safe outer HandleEvents boundary after module_config_flush_one, reconcile
and observe at most eight X-dependent group/client steps per turn. Resolve current
client identity, cached group and direct-ID precedence before each observation.
Coalesce fixed dirty flags with round-robin continuation; new pending launches
rescan existing bindings. Keep startup_notification_service/next_ms pure in nested
waits. Request an immediate outer continuation through existing force_poll only
at the outer event wait, with no periodic timer or recursive dispatch.

This replaces the old late-group deferral with bounded reference-owned lifetime
subscriptions. No saved-mask OR/restore shortcut, periodic polling, second X
connection, new dependency, focus/placement policy, new UI or broad mask rewrite
is selected.

Acceptance: reproduce the current late-group miss with an independent real-X
producer; pure ownership-policy tests and actual-X late/change/shared-leader/
destroy/teardown/selector-transition checks; one combined affected incremental
Linux build/sanitizer/integration checkpoint with relevant target checks for
actual API/platform risk. Reuse valid unchanged launch/provider/theme evidence.
The lead owns all execution; implementer/fixture ownership is nonoverlapping,
with separate final source/evidence review and signed author-DCO PR. #56 closes
only when all frozen criteria, including installed-target evidence, are met.

[Due comparison completed](../verification/PERFORMANCE-2026-10-29-PROVIDERS.md):
merged PR299 reaches 5/5 since PR293; PR298 is documentation-only. One paired
observation used cached binaries before the new core changes. Browser/Script
timing ranges overlap; browser peak RSS is unchanged and byte-identical Script
RSS/PSS is +4 KiB. Report unstripped file and BSS growth separately from resident
memory. Current `m5-performance-providers-20261029` hashes and raw samples verify;
cadence resets to 0/5 at merged PR299. The next runtime merge advances to 1/5.
Retired only the eight verified superseded reference files (30,917,729 bytes),
after checking no live process used either owned old directory.
Current source/build/cache/stage retention follows PR298; discard superseded raw
artifacts when no current review, failure or next comparison needs them.

[Results and limits](../verification/VERIFICATION-2026-10-29-STARTUP-GROUPS.md):
normal native GCC and pure-policy ASan/UBSan pass; the final bounded-queue unit,
existing expose/resize/hint units, 14 fast actual-X group cases and 13 protocol
groups pass. Scoped core/queue ASan/UBSan with leak checking passes. One retained
15-case group run includes an independent busy expiry mask witness at 60.037s
before any core query. Each fresh FreeBSD15.1/OpenBSD8.0 ARM64 policy run passes;
these do not claim BSD core/installed-X acceptance. Capture reparent handling,
old protocol-case interference, source/setup and wrapper compile failures retain
their original evidence and focused corrections. Added registry/scope/queue
scratch is 61,468 bytes under the 64 KiB bound; total observer is 277,572 bytes
under 512 KiB on the tested target, not an RSS measurement.

Separate source review resolved acquisition and queued-lifetime boundaries;
final integrated source/evidence review precedes signed author-DCO handoff.
No new UI or screenshots. The verified 462,794-byte host bundle preserves 242
regular payload files plus its manifest; 240 duplicate guest files retire with current source/result,
builds, stage, SDK/tool caches, producer and next performance reference retained.
Both completed disposable BSD disks retire (6,307,889,152 allocated bytes), both
QEMU exits are zero and the owned Linux lab stops normally. #56 stays open for
remaining installed-target qualification; #67 retains FileManager1 under #77 and
broader lifecycle/target acceptance. Next pickup finishes that finite #56
installed-platform evidence before another interoperability feature. #257/#258
remain parked.

## R1 application-provider resilience — 2026-10-29

Owner: Cam; `codex/r1-xdg-interoperability-closeout`; XDG-01 #56, related #67
portable consumers. Base merged PR298 `86d9ffd02c44e57746d603d74287afa772d73382`.
Status: merged in PR299 as `9cde299b2efb8a002ce88999ad8db13a009bfa0c`;
reviewed tree `3e7b6cf66209b66b527f7b6782feedfdb66c3d85`, canonical signature
and actual-author DCO verified; branch retired and PR Project Done. Separate
source/evidence review accepted. Concrete provider behavior was frozen before
implementation.

Three related provider outcomes: reject malformed effective desktop entries
individually so a valid different handler/default remains usable; skip only
permission-denied optional XDG settings/MIME inputs with bounded diagnostics;
and expose those diagnostics through the existing browser-worker stderr path.
Keep first-root desktop-ID masking, valid MIME specificity/default ordering,
literal launches and read-only preferences. An absent optional input is ordinary;
source/work budgets, cancellation, special files, partial walk/read corruption and
malformed MIME settings/graph syntax remain fatal. Diagnostic callbacks are
operation-local, typed and bounded (16 details plus one suppression summary),
with quoted bounded text and no new UI or wire schema.

The independent expectation comes from
[MIME Applications section4](https://specifications.freedesktop.org/mime-apps/latest/default.html)
and [Base Directory section4](https://specifications.freedesktop.org/basedir/latest/).
Reproduce the old malformed-preferred fallback failure before changing its old
abort expectation. The separate late unmanaged-group observation gap remains
explicit and is not closed by these provider fixes.

Outcome: make read-only directory/file application roles resilient to broken
independent providers. Reuse accepted Desktop Entry/actions/icon resolution and
PR297 startup handling. Preserve fresh selection/handler checks, literal argv and
personal-default files. This provider slice does not claim whole #56 completion.

Acceptance: one combined affected native Linux source/browser normal/race,
minimum-SDK and vet checkpoint; incremental browser build, scoped existing-stage
install and independent real worker/fallback/launch/default-preservation checks.
The four permission cases run as an actual unprivileged child, not a root skip.
Retain unchanged source-bound startup/theme/BSD results with their original scope;
no full compiler/OS/theme matrix for portable error handling with unchanged UI.
Separate exact-candidate source/evidence review precedes signed author-DCO PR.
Keep #56/#67 open for their remaining criteria.

Non-goals: new UI, mandatory dependency, association writes, a second icon resolver,
FileManager1/shared bus, clipboard retention/storage decisions, broad core event
ownership changes or parked #257/#258. No screenshots are needed without UI changes.
Apply current retention before the next owned build: keep the latest reusable
profiles, next performance baseline and current evidence; retire superseded owned
artifacts with exact ownership/use/reference checks, not another full archive.
PR297 advances `m5-performance-xdg-20261028` to 4/5; PR298 is documentation-only.
Merged PR299 reaches 5/5; the next selected checkpoint runs the due comparison
before changing its measured binaries.

[Results and limits](../verification/VERIFICATION-2026-10-29-XDG-PROVIDERS.md):
263 normal/race/minimum-SDK records across two affected packages each, vet,
incremental browser/scoped install and 17 real worker requests/nine groups pass.
Four actual UID65534 permission cases and two literal/raw-byte application
recordings with Wait0 pass. The child-temp setup failure and retained browser
normal pass are explicit; no production expectation was relaxed. The affected
manual generates/renders; UI/native binaries remain unchanged. No new theme or
full OS matrix was run. Separate exact candidate/evidence review precedes handoff.

Retired nine superseded style captures (946,151,424 guest bytes) and two obsolete
host archives (136,251,453 file bytes) under merged PR298. Current builds/stage,
SDK/tool caches and next performance reference remain. The compact 33-file
161,929-byte host evidence bundle is verified; 32 duplicate guest logs retire,
leaving a source guard and continuation receipt. All owned labs stop normally.
#56/#67 remain open. The next finite #56 core checkpoint covers late unmanaged
leader/client tracking, raw property/destroy routing and cooperative event-mask
ownership/teardown, then remaining installed-target qualification; no broad
mask rewrite, extra X connection or polling is hidden in this provider batch.

## R1 reference profiles and budget receipts — 2026-10-26

Owner: Cam; `codex/r1-foundation-profiles`; #209/#29/#226. Status: reference
subset merged in PR262 as `43b6343c81c282234d11890600cf0ea19253e44c`;
reviewed tree `e844f6dabbcb7a2e879e2d2ec1ec747228c647f4`, canonical
signature and author DCO verified; branch retired and Project Done. Broader owners
remain In progress. [Profiles and handoff](../decisions/R1-REFERENCE-PROFILES-2026-10-26.md),
[source-bound evidence](../verification/VERIFICATION-2026-10-26-R1-REFERENCE-PROFILES.md).
Three related outcomes: freeze the minimal instrumented WM, shipped desktop,
individual optional-extra and development reference profiles; bind repeated
resource observations to exact inputs and publish their available cost rows;
provide a small read-only receipt checker that rejects mismatched comparisons
and never promotes missing/partial data into passing numeric budgets.

Reuse accepted Linux build caches and existing observation runners. Keep build
features, installed files and started processes distinct. Record requested and
effective feature states separately. A measurement prefix assembled from cached
outputs has exact artifact identities; it is not a fresh install qualification.
Historic session/performance receipts retain their actual source/platform scope.
Proposed empirical envelopes are evidence for review, not statistical confidence
or automatic acceptance. New default residents/mandatory dependencies still need
applicable accepted budgets; #29/#226 retain complete RC and profile qualification.

Acceptance: three independent plain repetitions of each selected available
workload, immutable input/output receipts, explicit unavailable metric owners,
focused helper validation and separate source/evidence review. One combined Linux
observation checkpoint; no BSD/feature/install/theme matrix for developer tooling.
No new runtime service, sampler, build backend, UI or optional dependency is
adopted. Backer/pathname work and R2/R3 audits remain outside this batch.
PR253's periodic performance reference is 3/5 after PR256; PR261 is planning-only
and does not advance that counter. This foundation observation has a separate
purpose and does not claim a periodic before/after improvement.

All six reference runs pass (about 68 seconds total), as do ten focused helper
tests, repository/link/whitespace checks and separate code/evidence review.
Empirical startup/synthetic-response/core CPU/HWM envelopes are published for
review. Whole-session coverage is partial in two idle runs, so those rows have
no envelope; true wakeups/charged peak were not collected. The finite remaining
process/geometry/redraw/profile/physical rows retain #29/#226/#5 ownership.
No #209/#29/#226 closure or full budget acceptance is claimed. Host archive
verification covers 157 files; about 99 MB of this batch's guest duplicates is
retired, caches preserved and the owned lab restored stopped.

## R1 named icon requests and menu consumers — 2026-10-26

Owner: Cam; `codex/r1-named-icons`; ICON-01 #215. Status: merged in PR263
as `794014e01e13f498539d64df9ec70426cc76a128`; reviewed tree
`95fe8c5eb30bde13c454944fc28e76fa42a1a911`, canonical signature and
author DCO verified; branch retired and Project Done. Broader #215 remains open.
[Contract and boundaries](../decisions/NAMED-MENU-ICONS-2026-10-26.md),
[verification and costs](../verification/VERIFICATION-2026-10-26-NAMED-MENU-ICONS.md).
Four related stories: typed theme/name/nominal-size/quarter-scale/state/scoped
override requests over the accepted Go resolver; shared bounded native-menu
presentation with format gates/content identities; application-menu adoption;
opt-in directory-menu adoption with finite isolated icon acquisition. Preserve
legacy filename/default menu behavior and labels/actions when icons are absent.
Use explicit request-scoped state overrides with normal-image fallback, not an
invented XDG state-suffix convention. Replace Source/finder/cache together for a
fresh acquisition generation; no core-thread filesystem scan or eager theme load.

Dependencies: accepted #56 resolver, #183 image subset and merged PR262 reference
definitions supply this checkpoint. #54 shaping/IME and a new Form picture
protocol are not needed for existing menu text/picture rendering. No new default
resident, library, artwork/theme package, decoder or global image-cache engine.
No browser picture protocol, thumbnailing, personal config migration or R2/R3
audit is selected. Lucide/Papirus evaluations remain unselected; #215 stays open
for its remaining finite asset/profile acceptance.

Acceptance: focused Go policy/consumer tests including quarter scales, competing
scaled directories, state/override isolation, unavailable formats, cycle/hicolor
fallback, generation refresh and bounds; one reused Linux build and actual-X
application/directory consumer checks; three representative theme/config captures
including enlarged text, with pixel inspection. Record matched binary-size and
dependency costs; no automatic full support matrix or periodic WM comparison.
Separate final source/evidence review. Existing whole-session metric gaps remain
with #29/#226/#5; all parked Backer/pathname work remains excluded.

Five affected Go packages pass native Linux race tests and native macOS tests.
Actual-X application/directory regressions and pixel-checked scale, refresh and
fallback pass. Slate/Dune palette configs and an enlarged 18pt classic config
have inspected captures. Fixture-only modal-commit/inventory failures are
preserved and corrected without rerunning unaffected passes. Manuals render
with Asciidoctor and mandoc. Directory binary cost is +2,235,073 bytes; application
menu +5,026 bytes, no new external dependency/resident. Go-only RSS is not
established by the small launch-child observation. #215 remains open for asset
evaluation/choice, wider profiles and old disk-generation retirement. PR253's
periodic WM counter remains 3/5, becoming 4/5 on this implementation's merge.
All 159 archived file identities verify; about 31 MB of this batch's guest
duplicates and the failed fixture runtime are retired. The owned lab is restored
stopped. Other owners' evidence, source/build caches and stages are preserved.

## R1 theme composition and independent wallpaper — 2026-10-26

Owner: Cam; `codex/r1-theme-composition`; THEME-02 #214. Status: merged in
PR264 as `c40b27c2c40cfda3eb5f3b6fd6817f8ccf90c9ec`; reviewed tree
`b0c5c180182a865ba5341b80804eaf6fd7ed2116`, canonical signature and
author DCO verified. Branch retired; broader #214 remains open.
[Contract](../decisions/THEME-COMPOSITION-2026-10-26.md),
[focused results and limits](../verification/VERIFICATION-2026-10-26-THEME-COMPOSITION.md).
Three related stories: versioned pure semantic color-role projection preserving
the existing palette/colorset mapping; independent wallpaper palette/appearance
preferences with follow defaults and existing keep-wallpaper precedence; adoption
in the existing editor, saved/effective/source metadata and native submission.
Keep one store/registry/transport and explicit v1/v2-to-v3 preference migration.
Loading old data does not rewrite it; retained wallpaper and module overrides
remain authoritative. Wallpaper-only changes must trigger relevant invalidation.

The query metadata describes generation-stable selection policy (including auto
schedule), not a claimed current painted phase. Actual clock-dependent light/dark
resolution belongs to the existing runtime tick. This adds no new resource/watch
protocol or revision authority. Preserve positional opacity-preview ownership.
Typography/density/geometry/high-contrast/icon-role ownership remain separate
finite #214 work; no font/config migration or all-reload promise is selected.

Acceptance: schema/validation/precedence/map-isolation and exact colorset policy
tests; controller/IPC reload/reset/override/conflict/preview regressions; one
reused Linux build and native composition/editor checks with three representative
theme configs, enlarged text and screenshots. Validate roles before command
publication; retain solid-background behavior without PNG. Separate final review,
manuals and source-bound evidence; no automatic all-OS/install matrix. No new
dependency/resident, personal config rewrite, image engine or asset package.
PR253's periodic WM comparison is 4/5 after PR263 and becomes due after this
runtime implementation merges; no new full comparison is required to start it.
All Backer/pathname work and #215 disk/browser/asset remainders stay excluded.

Focused Linux Go race, IPC, settings/opacity-preview and all three composition
profiles pass. Final editor/retention screenshots are inspected in Slate, Dune
and enlarged classic configuration. New rows fit; existing enlarged fixed-width
bar captions clip, retaining #212/#214/#75 layout/theme ownership. Exact historical
schema migration, preflight/invalidation and source precedence are covered.
Manuals render; final test registration reconfigures. FvwmDesktop file cost is
+3,366 bytes, no new package/resident; no RSS or speed claim. Full support/profile
qualification and the broader theme model remain open. All 97 archive identities
verify; about 28 MB of guest duplicates are retired and the owned lab is stopped.
Final separate source/evidence review has no unresolved findings; one stale IPC
summary count was corrected without changing the passing runtime assertions.

## R1 high-contrast presentation — 2026-10-26

Owner: Cam; `codex/r1-theme-contrast`; THEME-02 #214. Status: merged in
PR265 as `c540a99c810c02be1df62b7d4b22cf9dec929519`; reviewed tree
`f2313fe52031371aa07a2849c2857417f6bdbd2e`, canonical signature and
author DCO verified. Branch retired; broader theme owner remains open.
[Contract](../decisions/HIGH-CONTRAST-PRESENTATION-2026-10-26.md),
[focused evidence](../verification/VERIFICATION-2026-10-26-HIGH-CONTRAST.md).
Four related outcomes: deterministic high-contrast semantic colors, opaque
presentation precedence with preserved requests, safe opacity-preview admission
and recovery, and complete registry/editor/menu/IPC adoption. One `contrast`
preference (`normal`/`high`, default `normal`) uses the existing appearance group,
store and transport. Composition version 2 preserves exact normal-mode roles;
private schema 4 loads exact historical schemas 1–3 without rewriting on read.

High dark/light use black/white surfaces and opposite text/borders. Retain the
selected accent only at 4.5:1 against the projected surface; otherwise use its
opposite. Choose black/white selected text by greatest contrast. Publish numeric
role evidence; this does not close #75 or qualify every control/native state.
High contrast forces panel/menus opaque while retaining requested transparency
and launcher opacity. Wallpaper and motion remain independent. Module overrides
resolve first; presentation constraints then apply. No new assets/dependency,
resident, toolkit, C protocol or config migration is selected.

Native opacity previews refuse current or drafted high contrast, recheck delayed
admission/replies and retire existing work before a successfully committed opaque
theme. Failed preparation/persistence preserves current preview state. Existing
core lease generations/recovery remain authoritative; scalar opacity confirmation
must not replay a whole theme. Fonts/density/reflow remain #212/#214 work.

Acceptance: one affected Go/race and native Linux checkpoint for exact normal
mapping, contrast pairs, schema/refusal/ownership, command ordering/preview races,
opaque pixels and Form recoloring, settings/reset/reload and independent wallpaper.
Inspect screenshots in three configurations including enlarged text. Reuse the
normal incremental cache; no automatic all-OS/install matrix. Run the due preserved
PR253→PR264 periodic observation separately from feature claims (counter 5/5).
No parked Backer/pathname work or unrelated R2/R3 audit is included.

Affected native Go/race, IPC, preview and normal-wallpaper gates pass. All three
contrast configurations pass opaque bar/menu/Form pixels, stable Form identity,
preview retirement/refusal/lease release and restoration/reload/reset. Eighteen
captures are retained; new editor/menu content fits at 18pt, with the existing
fixed-width bar caption clipping still scoped to layout/theme owners. Manuals
render and all 113 archive identities verify. FvwmDesktop file cost is +7,165 B,
no new dependency/resident. About 20.7 MB of guest duplicates are retired and
caches/references preserved; owned lab stopped. The due
[PR253→PR264 observation](../verification/PERFORMANCE-2026-10-26-PR264.md) establishes
no speed gain; memory aggregates remain distinct. Periodic counter resets to 0/5
at PR264 and becomes 1/5 on this feature's merge. Broader theme/profile/R1 owners
remain open; no automatic matrix was repeated.
Separate final source/evidence review verifies the archive, contrast/performance
numbers and captures; corrected reference labels leave no unresolved findings.

## R1 native inspector inventory — 2026-10-26

Owner: Cam; `codex/r1-native-inspector`; INSPECT-01 #218 with CFG-02 #61 and
IPC-02 #70. Status: merged in PR266 as
`84fe2a3cb2c7d56652d671f37cb8296c4e9c79b4`; reviewed tree
`8dec46b8c359adedc6a7bc29993d859aeb591dcd`, canonical signature and author DCO
verified; branch retired and Project Done. Broader owners remain In progress.
Six related feature outcomes: registry-driven
settings/constraints, theme roles/observed definitions, shortcut/command discovery,
literal source/include observations, monitor/workspace actual-pixel bounds, and
one opt-in native viewer with bounded page/filter/refresh and stale/loss handling.

Reuse the accepted settings/query/source/worker/Form owners. A new inspector
projection validates complete bounded results before publication; one view and
one coalesced refresh retain callback/result identities. Separate domain snapshots
are not an atomic desktop state. Last working data is visibly stale on failure;
late jobs cannot reopen a closed/replaced view. Core binding and theme definitions
carry no exact runtime file provenance; checked literal source locations remain
candidates, including line spans/include chains and their limited traversal order.
Free-form action arguments, window match text and home prefixes are redacted.
No configuration is executed, inspected actions are never buttons, and missing
MFL/providers or per-widget/per-window source details have explicit reasons.

Shared generated core command metadata and registered setting choices supply
native discovery and Prompt completion; there is no second grammar. Existing
Check/result schema 1 remains unchanged; source observations share its walker.
The existing worker/transport handles bounded read-only queries, with read-only
admission on the same connection. No default MFL start or new resident/dependency.

Native Form gains optional literal CloseCommand for accepted WM_DELETE only;
other exit paths preserve existing behavior. Close is bound to the stable view
identity, while page/filter operations bind the rendered frame. Review also
requires InputHex/TextHex initializers so admitted filter/data bytes survive
native rendering without FVWM expansion or quoted-string reinterpretation.
These additive configuration directives retain legacy Input/Text behavior and
use bounded native input helpers, not a new packet format or GUI toolkit.

Acceptance: one combined affected Go/race and Form policy/native-X checkpoint;
all sections/source overrides/redaction/large data, filtered discovery, stale/
unavailable providers, late close/refresh ordering, literal field round trips,
keyboard/focus return and unchanged effective settings. Inspect three actual
configurations/screenshots including enlarged text. Reuse one Linux incremental
cache, repeat affected failures only; no automatic six-OS/install campaign.
PR264 performance reference is 1/5 after PR265, 2/5 on this implementation's merge;
no comparison is due. #218/#61/#70 retain broader provenance/domain/profile gates;
#217 transactional reload and parked Backer/pathname work are excluded.

Passing combined native Linux policy/race, scoped sanitizer and all six sections
across three configs; nine captures inspected. The initial fixture decoding and
real focus replacement failure are corrected and retained. Exact source maps,
static size growth and remaining scope are in the [report](../verification/VERIFICATION-2026-10-26-NATIVE-INSPECTOR.md)
and [decision](../decisions/NATIVE-INSPECTOR-2026-10-26.md).

## R1 responsive native panel and collection layout — 2026-10-26

Owner: Cam; `codex/r1-native-layout`; LAYOUT-01 #212, FILE-VIEW-01 #69 and
THEME-01 #75 native adoption. Status: merged in PR267 as
`5bfcc3e5a394d8ed22e7a8bc8e5e21c7f81fc3dc`; reviewed tree
`923005dfcf0bf4b1e9260480d74dcbc3684d97e1`, canonical signature and author DCO
verified; branch retired and Project Done. Broader owners remain In progress. Reuse existing
font measurement, Buttons state/command ownership and Form collection identities.
Five related outcomes: checked axis/grid policy; opt-in measured flat Buttons
row; reflow after accepted single/grouped dynamic updates; one expanding native
collection viewport with file-browser adoption; three actual theme/enlarged-text
configurations with keyboard, resize and plain resource observations.

`Layout content` applies to a flat single row. Measured minimum widths share
remaining space by existing button weights; insufficient width clips content
proportionally while retaining positive action rectangles. The configured row
height remains authoritative, matching the shipped strut; larger fonts still
need an appropriate configured height. Existing grid geometry remains default.
`ListViewport minimum_cell_units max_columns` opts one dedicated-line Form list
into bounded resize geometry (up to 8 columns/32 rows). Preserve selected IDs,
focus, scroll anchor and snapshot generation; draw/hit/key use the prepared state.
Existing list/grid behavior remains available. No general recursive layout engine,
new toolkit/dependency/resident, personal theme migration or text-engine change.

Acceptance: one combined affected Linux incremental checkpoint, pure layout/list
policy, scoped native sanitizers, browser race and existing Buttons atomic/keyboard
and Form/browser native regressions. Capture and inspect three configurations,
including enlarged text. Record scoped latency/CPU/RSS/idle observations and static
costs without a speed-gain or whole-session claim. Clay comparison, multilingual/
IME/shaping, broad theme/accessibility and combined support/install acceptance
remain finite open work; no whole #212/#69/#75 closure is inferred. Parked work
remains excluded. PR264 periodic counter is 2/5 after PR266, 3/5 on this merge;
no periodic comparison is due.

Affected native builds, geometry/list policy, browser/collection race, scoped
ASan/UBSan, legacy Buttons atomic/keyboard and Form/browser regressions pass.
The final three-profile run verifies 4096 entries, resize bursts, stable native
identities/state, fixed Choice controls, compressed actions and refresh. Twelve
captures inspected; initial enlarged bar captions fit, with fixed-label clipping
and the retained-position enlarged resize capture limit explicit. Exact failed
fixture assumptions and corrected passes, costs and scoped observations are in
the [report](../verification/VERIFICATION-2026-10-26-NATIVE-LAYOUT.md) and
[decision](../decisions/NATIVE-LAYOUT-2026-10-26.md). No broader owner closure.

## R1 configuration diagnostics closeout — 2026-10-26

Owner: Cam; `codex/r1-config-diagnostics`; CFG-02 #61 with the existing #218
native report consumer. Status: merged in PR268 as
`f336d638285d722eecda9faa8927ad0a9e44882b`, closing #61. Reviewed tree
`5bca40e260f9293cc45b429aeb9a3589e3e84e71`, canonical signature and
author DCO verified; branch retired and PR/issue/Project Done. User selection:
finish existing issue acceptance and include genuine closure in the next PR.
Target full #61 closure; no #218/#60/#70 closure is inferred from diagnostics.

Source-aware runtime diagnostics provide exact physical/continued logical spans,
nested include context, explicit generated/invocation/unavailable origins,
command-context ownership through recursion/event servicing/deferred work, and
selected FvwmDesktop module-setting errors retained through configuration replay.
Bounded source metadata uses the existing native module transport, preserving
legacy configuration syntax and ordinary command order. Native producer,
selected consumer and installed Perl packet metadata are updated together. Runtime origins
are distinct from non-executing literal candidate observations.

Keep the existing registered-settings/literal-Read checker grammar and clearly
unchecked dynamic forms. Retain offline text/JSON and native paged source reports,
negative no-execution tests, byte/depth/diagnostic bounds and accepted PR153/Go
port evidence. Source text is data; use literal native rendering for diagnostics.
No full-language interpreter, arbitrary configuration replay, source-based action
execution or effective binding/theme provenance claim. Parked work stays excluded.

Acceptance: one coherent owner closeout, with affected native Linux policy/race/
scoped sanitizers and real source/error/replay/recursion/loss checks, three actual
report configurations/screenshots, and missing affected six-target/profile
qualification once at this combined owner checkpoint. Reuse applicable accepted
receipts and do not repeat unaffected suites/install campaigns. Link every #61
criterion to exact outcomes before adding closure keywords. Broader release and
unrelated owner gates stay separate. PR264 periodic counter is 3/5 after PR267,
4/5 on this runtime merge; no periodic comparison is due.

All five frozen #61 criteria now have linked results in the
[closeout report](../verification/VERIFICATION-2026-10-26-CONFIGURATION-DIAGNOSTICS.md)
and [acceptance receipt](../verification/VERIFICATION-2026-10-26-CONFIGURATION-DIAGNOSTICS.json).
Eight affected profiles on six targets pass 64 selected policy executions,
eighteen actual-OS Go package executions, scoped Linux sanitizer and native-X
checks. Three actual UI configurations pass; all fifteen captures inspected,
with three [published examples](../../doc/development-preview.md#source-aware-configuration-diagnostics).
Generated/function locations name the nearest known enclosing invocation,
possibly an outer call, without inventing inner dynamic steps or definitions.
Live Desktop delivery validates errors without changing effective state.

Initial fixture failures, the source-bit/live subscription repairs, row-based
pagination and callback retirement are retained. Exact implementation hashes
match the frozen candidate. Two manuals render at 60/80 columns; mandoc lint
retains the same diagnostic families as the merged base, not a clean-lint claim.
No broader #218/#60/#70, full R1 or physical/assistive/release closure is claimed.

## R1 committed native view bindings — 2026-10-26

Owner: Cam; BIND-01 #213. Status: merged in PR269 as
`842758f682ad529651e2aea230c4c64fe55ebc6e`; reviewed/merged tree
`a9090393416c5c8f2b9737fd82d519c5d7fe9834`, canonical signature and author DCO
verified. #213 is closed, completed branch retired, Project Done. This checkpoint
batches shared committed-revision/lifetime policy, bounded refresh coalescing,
desktop menu actions, browser collection/progress/readiness and combined evidence.
Two independent existing consumers adopt the same pure bounded policy. Existing
settings/model/worker/MFL/native-ACK authorities remain; no store, transport,
dependency, additional resident or per-control polling shell is introduced.

[Contract and authority inventory](../decisions/NATIVE-VIEW-BINDINGS-2026-10-26.md),
[verification and exact acceptance map](../verification/VERIFICATION-2026-10-26-NATIVE-BINDINGS.md)
and [six public captures](../../doc/development-preview.md#committed-native-bindings-and-recovery).
The pure owner has fixed source-to-view edges, <=8 sources/2,560 identity bytes,
one active ticket and one pending refresh. Three menu domains and two browser
owners retain existing bounded jobs/data/native lifetimes. Generated application
callbacks refuse changed controller/full-data identities; mapped menu updates
converge after popdown without treating desired caches as native acknowledgements.
Loss retains last-good views with unavailable effects; explicit retry restores
readiness. Unknown progress totals never imply a fabricated percentage.

Linux incremental build/full affected Go policy/race/vet, seven independent
worker-peer cases, complete existing browser integration (including watching,
handoff, drafts/selection and 4,096 entries) and three native configurations pass.
All 21 final screenshots are inspected, including enlarged 18pt monospace. The
six actual-OS default Go gates pass, retaining exact unchanged C/native PR268
qualification without another all-module/full-install matrix. Two shortened UI
literals after visual review are explicit reviewed platform deltas and pass final
Linux build/policy/native checks. Initial failures are preserved, with effects
refused after failed/cancelled work and explicit refresh added to old fixture
preconditions. No frozen criterion is weakened or split for closure.

Three-second quiet observations show stable binding counters and no off-watcher
ticker. Bindings add no periodic source; shared Desktop polling/status sampling
continues. Kernel/whole-process wakeups, leak freedom, physical/assistive and full
release acceptance are not inferred. Older enlarged fixed-width hints can clip;
new binding labels fit. #60/#70/#218 and file/clipboard owners remain open;
parked Backer/pathname work stays excluded. Separate source/evidence/capture
review has no remaining blocker; requested model routing is not independently
attested. All owned guests stop after verified retrieval; only verified guest
evidence duplicates are retired, retaining caches/disks/performance references.

The due [PR264 comparison](../verification/PERFORMANCE-2026-10-26-NATIVE-BINDINGS.md)
is complete with preserved binaries and alternating pairs. It establishes no
speed gain and keeps memory aggregates separate. Counter resets to 0/5 at merged PR269. Preserve the actual
`m5-performance-bindings-20261026` reference artifacts for the next comparison.

## R1 application startup activity — 2026-10-28

Owner: Cam; `codex/r1-startup-notification`; XDG-01 #56, related #67 launcher
adoption. Base merged PR296 `56152c3fe78b1e704c654ca158d04d3a1a9264b4`.
Status: merged in PR297 as `b270b0fbbe217a455da4f39ead2670515b38edc2`;
reviewed tree `9062f68ad86483fb14087ec22df28623e8d60f47`, canonical signature
and actual-author DCO verified; branches retired and PR Project Done.
Focused checks and separate source/evidence review accepted. Selected before
implementation. The [startup contract](../decisions/STARTUP-NOTIFICATION-2026-10-28.md)
freezes four related outcomes: shared launch metadata and tri-state opt-in;
a bounded native announcement/exec helper adopted by existing launchers; bounded
core protocol/window/deadline observation exposed through the existing query
transport; and a read-only native Launch activity view with explicit states.

Acceptance: preserve literal argv/raw path bytes/cwd/Terminal and independent
application lifetime. Helper/display absence and announcement timeout fall back
to ordinary launch without a stale startup environment. Do not retry a submitted
launch automatically. Verify protocol fragmentation, grammar, competing producers,
limits, absolute monotonic expiry during idle and busy X, direct/group IDs and
ambiguous class fallback. A public protocol remove means protocol ended, not proof
of application success. Real exec failures retain diagnostics/nonzero status.
The bounded snapshot has Refresh/Close and no background sampler. Existing private
menu catalog references remain valid. Add no mandatory dependency or resident.

Non-goals: focus/placement changes, startup feedback animations, late property
changes on otherwise-unmanaged group leaders, FileManager1/shared bus, default
association writes, new services, broad event-mask ownership rewrite, full #56/#67
or release closure. Direct ID changes, group ID at managed observation and cached
WM_HINTS changes are selected; the remaining late-group interoperability gap is
explicit. #257/#258 remain parked.

Verification: establish pure-policy and independent integration expectations first;
lead executes one combined affected Linux incremental build/unit/race/native-X
checkpoint and three-theme UI captures, plus early affected BSD native helper/
policy checks. Reuse existing owner-controlled builds; no full matrix solely for
this PR. Full six-target installed/service acceptance remains separate. Preserve
failed controls and exact source/evidence identity. Separate final review is
required. Lead alone owns operations, tracker/GitHub writes and integration;
routed implementers have nonoverlapping source/test ownership, no execution or
nested delegation. Role/model selection is requested by named route; backend
model/effort metadata remains unverified where the client does not report it.

[Results and limits](../verification/VERIFICATION-2026-10-28-STARTUP-NOTIFICATION.md):
Linux native C build/unit/ASan/UBSan, Go normal/race 908 test records across seven
packages, minimum SDK 514/3, vet and 18 CLI cases pass. Thirteen short independent
protocol groups plus complete cleanup pass; a retained real interval observes
absolute expiry during idle/busy X, with query-side expiry and source-review
limits explicit. Ten helper/Desktop groups pass. Three installed theme profiles
pass four UI groups each; six captures are inspected and three appear in the
[gallery](../../doc/development-preview.md#application-startup-activity). Classic's
larger type retains explicit Colorset2 precedence over legacy colors. Four
manuals generate and render. Two fresh BSD ARM64 helper/policy profiles pass an
independent C argv/cwd/environment oracle; the final portable UTF-8-key parser
correction has its own focused Linux unit/sanitizer/native-producer evidence.
No broad Go/theme/platform rerun follows that isolated delta.

Review corrections preserve old catalog hashes, closed-owner callbacks, literal
handoff and actual stderr; failed setup/capacity/oracle/teardown controls remain
in the canonical evidence. Final source/C/Go identity, screenshot hashes and
qualification scopes are recorded. The compact 338-file host archive and final
31-file supplement are verified; guest duplicates are retired and all owned labs
are stopped. Separate final immutable-tree review is required before handoff.

Finite storage exception approved by Cam on 2026-10-28: retire only
`style-wildcard-combined1` and `style-wildcard-refined2` guest checkpoint copies,
including their old copied install stages, after all 809 files passed canonical
host archive checks. Exact hash/path/no-live-user guards recovered about 292 MiB.
No disk expansion, global retention-policy change, active build/cache/source,
current performance reference, VM disk or other-project retirement is implied.
This exception is complete; the existing retention rule remains authoritative.

Dependencies: merged Desktop Entry/role consumers and native query/Form contracts;
existing Xlib, no cgo or session bus. Performance reference
`m5-performance-xdg-20261028` is 4/5 after merged PR297; the next runtime merge
reaches 5/5. No comparison is due before that merge. Close only fully completed acceptance criteria.

## R1 selected-file application handoff — 2026-10-28

Owner: Cam; `codex/r1-application-launch-protocol`; #56 with portable #67
consumer adoption. Base merged PR295
`142fe12803082c647d59278a13df24da29a917ba`. Status: merged in PR296 as `56152c3fe78b1e704c654ca158d04d3a1a9264b4`; canonical reviewed tree/signature and actual-author DCO verified. Branch retired and Project Done. Focused verification and separate final integrated review passed. Selected before
implementation; [provider, MIME and ownership contract](../decisions/SELECTED-FILE-APPLICATIONS-2026-10-28.md) frozen for implementation.

Finite outcomes: (1) general read-only known-MIME association/default resolution
through the existing directory policy/acquisition, with explicit alias/subclass
specificity; (2) bounded optional existing file(1) identification for one captured
regular file in isolated work; (3) native selected-file Open with chooser using
fresh identity/type/handler validation, literal file/URI arguments and parent
folder cwd; (4) matching typed-client discovery/launch/close and visible failures;
(5) explicit classifier child ownership/cancellation with independent application
handoff lifetime. Preserve the current-folder F12 workflow and existing ordinary
Open/navigation/custom actions. No new dependency or resident is selected.

Acceptance: one selected current regular file, no symlink/special-file or mixed
set launches. Missing classifier, malformed/oversized/timed-out results, changed
file/type/metadata and stale choices refuse visibly; refresh can recover. A
changed default cannot substitute an explicit handler. MIME lookup uses existing
XDG roots and bounded read-only installed metadata; limits and most-specific to
least-specific fallback are explicit. No association/default writes. Capture raw
path bytes through the existing snapshot/base64 contracts and expand in the
worker. New non-role work, selection/target changes and view retirement invalidate
selected-file capture. Preserve matching folder choice behavior.

Classifier child work must have an explicit owned termination/reap boundary;
parent worker cancellation alone is not proof of descendant retirement.
Successful launched applications must retain their own lifetime. Use existing
process helpers/patterns and record concrete cancellation/timeout/normal-exit
results. Keep authoritative X state single-threaded and filesystem/classifier
work off that loop.

[Focused results](../verification/VERIFICATION-2026-10-28-SELECTED-FILE-APPLICATIONS.md):
composed final Go normal/race 747 cases in five packages each; floor 680/3; vet,
affected nine-step build, native request unit and 18 CLI cases pass. Three themes
pass 20 feature groups each with nine inspected captures. Slate native Close and
actual MFL transport-loss checks prove held-classifier ownership before browser
exit. Two targeted fresh BSD ARM64 profiles pass their actual provider probes and
20 worker/classifier/group records each. Storage/setup/oracle failures stay explicit;
source/fixture review fixes are resolved and only affected work repeats.
The 810-member host archive is verified, private fixture cleanup complete and
owned labs stopped; wider release coverage remains open.

One coherent focused Linux incremental unit/race/worker/provider/native checkpoint
covers this combined feature. Add early affected BSD provider/process checks,
not every compiler/install/OS matrix. Capture Slate/Dune/enlarged Classic for new
UI. Independent expected cases precede implementation; keep all failed controls
and exact source-bound evidence. Broader MIME/database/startup-notification,
FileManager1/shared-bus, icon/installed-platform and release acceptance stay open;
#257/#258 remain parked. Only actually completed whole criteria may close issues.
Performance reference `m5-performance-xdg-20261028` is 3/5 after PR296, 4/5 on
this next runtime merge; no comparison is due.

Accepted-row reconciliation: #56's inherited icon resolver handoff is complete
through merged PR263 plus PR293/294 consumer parity; #215's separate asset/profile
work remains open. #67's portable installed folder/reveal/properties operations
and directory-role metadata row is complete through PR167/171/292/295. These are
operations of the documented installed browser, not three new executables.
[Icon evidence](../verification/VERIFICATION-2026-10-26-NAMED-MENU-ICONS.md),
[portable target evidence](../verification/VERIFICATION-2026-10-23-FILE-BROWSER-HANDOFF.md),
[installed desktop consumer](../verification/VERIFICATION-2026-10-28-FILES-BROWSER-HANDOFF.md)
and [directory role evidence](../verification/VERIFICATION-2026-10-28-APPLICATION-ROLES.md)
retain their source/profile limits. This reconciles completed functional rows;
whole #56/#67 and their wider installed/service/support rows remain open.

## R1 portable application roles — 2026-10-28

Owner: Cam; `codex/r1-application-roles`; XDG-01 #56, related portable
FILE-INTEGRATION-01 #67. Base merged PR294
`32e0727aab28615a73910d67ab6e8d39e7651b99`. Status: merged in PR295 as `142fe12803082c647d59278a13df24da29a917ba`; canonical reviewed tree/signature and actual-author DCO verified. Branch retired and Project Done. Four related outcomes implemented; focused verification and separate final integrated review passed. Selected before implementation: read-only directory
application/default discovery; an explicit current-folder native chooser; validated
literal handoff; and the same captured admission/results for typed browser clients.
The first #56 Desktop Entry row is complete through verified PR293/294. No whole
issue closes: MIME/startup notification, wider icon/installed-platform and #67's
adapter/support acceptance remain open.

Adopt MIME Applications 1.0.1 sections 2–4 for exactly inode/directory, using the
existing Desktop Entry/Exec, XDG paths, bounded acquisition, worker and process
primitives. [Finite policy/launch contract](../decisions/DIRECTORY-APPLICATION-ROLES-2026-10-28.md)
freezes location ordering, directory-scoped Added/Removed associations, defaults,
eligibility, wire limits and freshness. Installed metadata participates ordinarily;
no automatic association write or personal-default takeover.

Acceptance: discovery preserves config/data and desktop-specific priority, effective
first desktop-ID ownership/Hidden tombstones and directory-rank removal scope.
Default IDs require installed associated eligible entries; missing IDs fall through
in order, then deterministic first association. NoDisplay/OnlyShowIn/NotShowIn do
not disqualify a role. Exec/TryExec/Path/Terminal and absent executable/terminal
behavior are explicit. Missing sources are empty; malformed/unreadable/over-budget
sources produce visible failure instead of a fabricated default. Acquire bounded
metadata in the existing isolated worker: 64 roots / 16 desktop components,
1,152 settings sources, 64 KiB/read, 16 MiB total, 8,192 items/depth 16, 2,048 desktop
candidates, 128 handlers and 1 MiB conservative metadata/wire accounting. Keep raw folder bytes as existing identities/base64 on the wire.

The browser's explicit Open folder with… chooser targets only the displayed
folder, initially selects the effective default, and offers associated alternatives
with Launch/Refresh/Close. Enter/navigation/custom actions and saved defaults
retain behavior. Capture folder identity, chooser/view generation, desktop ID and
selected metadata fingerprint; worker rereads/revalidates folder and association/
entry before expanding/launching. A changed default cannot change the explicit
selected application. Refuse changed/removed targets/applications until refresh.
Expand one raw path for %f/%F and its existing encoded local URI for %u/%U;
no shell or implicit target appending. Parent Path wins, otherwise cwd is the
captured folder. Terminal uses the browser's existing literal terminal executable
plus -e; absent terminal cannot fall back to a nonterminal launch. Process Start
means started, not application/window completion. Preserve existing bounded busy,
cancel, result and cleanup lifetimes. Typed provider clients share this admission through directory_roles paging and
compact generation/choice tokens. The existing MFL C operation/scope whitelist
and request unit cases change with Go producers/consumers; packet framing/ABI
remain unchanged. F12/Enter/F5/Escape make the new controls keyboard accessible.

Non-goals: arbitrary-file MIME detection/sniffing/database generation, association
writes, D-Bus/FileManager1/startup-notification implementation, new dependencies or
services, full #56/#67/release closure. Lead owns scope/tracker/operations/integration;
policy/acquisition and browser integration receive disjoint implementer ownership,
independent fixtures and separate final review. One combined focused Linux unit/
worker/provider/incremental/native checkpoint includes Slate/Dune/enlarged Classic
chooser/handoff captures and installed browser reuse. New-policy unit tests express
expected outcomes before implementation; old worker/consumer missing functionality
is captured without treating absent new APIs as a compiler regression. Broader
six-target/default-X/native CPU/hardware/assistive/release acceptance stays open.
#257/#258 remain parked.

[Focused report](../verification/VERIFICATION-2026-10-28-APPLICATION-ROLES.md):
706 Go cases/5 packages, matching race pass, floor 639/3, vet, affected incremental
build, native C request plus scoped guest sanitizer and 18 CLI cases pass.
Installed Slate/Dune/enlarged Classic pass 14 case groups each; nine captures
inspected, three public examples. Four fixture-only synchronization failures are
preserved; all runtime sources retain their passing freeze. Verified 721-member
host archive precedes guest duplicate retirement and normal owned-lab shutdown.
Man-page renders and repository checks retain explicit lint/host-tool limits.
No whole issue closes. Continue with the remaining #56 MIME/startup and #67
adapter/support criteria after this reviewed checkpoint; do not extend this batch.

The current performance reference is `m5-performance-xdg-20261028`, 2/5 after
PR295; the next runtime merge reaches 3/5. No comparison is due. Use one combined
affected Linux checkpoint and targeted platform checks only for changed contracts;
new UI gets Slate/Dune/enlarged Classic screenshots. Wider release gates remain.

## R1 XDG menu parity — 2026-10-28

Owner: Cam; `codex/r1-xdg-menu-parity`; XDG-01 #56. Base merged PR293
`d6e49462baa00100ea90a0285429fd6724d304f5`. Status: merged in PR294 as `32e0727aab28615a73910d67ab6e8d39e7651b99`;
canonical signature/actual-author DCO and identical reviewed tree verified. Branch
retired; Project Done. Focused Linux/installed three-theme checks, all nine capture
inspections and separate final integrated review pass. Four related
outcomes selected before
implementation:
(1) declared Desktop Action rows in the standalone menu, grouped with their
parent desktop ID at Filename/Merge placement; (2) localized application/action
icons through the existing resolver; (3) localized .directory icons through that
same resolver; (4) environment-derived XDG_CURRENT_DESKTOP colon-list visibility,
with empty fallback FVWM, shared by the provider and Desktop worker. Keep the
existing --desktop option as a menu filename/prefix selector, not a visibility
override. Reuse a small pure action/icon policy across these two existing consumers
where this removes duplication; it owns no I/O, processes or X state.

Acceptance: primary/action argv/cwd/Terminal and base %c/%k context remain literal;
action Icon overrides/falls back to the localized parent. Only the first eight
declared IDs are considered in either consumer; malformed, duplicate, missing or
unlisted actions do not remove a valid primary. Parent validation and executable
availability remain caller-owned: worker skips bad/unavailable parents and checks
cwd; standalone provider keeps its current primary-error/publication policy.
Standalone actions follow parent allocation, Filename reservation, Merge sorting,
inline aliases/header/limit and duplicate-placement rules, without synthetic IDs.
Charge all action rows/arguments/metadata to current presentation/render/catalog
budgets; preserve whole-publication refusal on overflow. Worker retains its
512-record/4096-argument/64KiB bounds; provider retains its larger global limits.
Independent fixtures cover distinct/stable catalog launches, regeneration and
exported old records, locale/icon fallback, malformed actions, desktop visibility
and the existing --desktop selector behavior. Existing configuration names and
arguments remain usable; no new CLI switch, menu framework or dependency.

One combined affected Linux unit/race/vet/incremental build and installed CLI/
actual-X checkpoint, with Slate/Dune/enlarged Classic screenshots, establishes
this consumer slice. Regression expectations precede production edits. Repeat
only changed checks after a demonstrated failure. No new OS/ABI/syscall/server
contract is selected; wider six-target/install/release gates remain outstanding.
Lead owns execution/tracker/Git/GitHub and evidence. Temper implementers own
bounded source/test edits; a separate reviewer examines the final candidate.

This existing consumer completes #56's first acceptance row after merge.
No MIME resolver, role-query UI, session bus or startup-notification implementation
is implicitly selected. Broader #56/#67 remain open; #257/#258 stay parked.

[Source-bound qualification and retained failures](../verification/VERIFICATION-2026-10-28-XDG-MENU-PARITY.md)
and [new gallery](../../doc/development-preview.md#localized-xdg-menu-actions)
record eight frozen Go files, independent CLI/native effects and all nine captures.
All 190 canonical archive members/modes/hashes/gzip CRC pass before guest duplicates
retire. The owned lab stops normally; source/build/stage/cache/disks and measured
reference images remain. #56's first row is complete after parity merge; whole
#56/#67 stay open. No complete issue closes from this subset.

The due 5/5 [periodic observation](../verification/PERFORMANCE-2026-10-28-XDG-MENUS.md)
is complete after PR293, reusing retained PR288 artifacts and the current built
images. Worker timing ranges overlap; core/Script images are identical, with
Script private-dirty variation explicit. No speedup or leak cause is inferred.
Preserve `m5-performance-xdg-20261028` as the next measured reference. Counter
resets 0/5 after PR293; PR294 advances it to 1/5. This is not whole-WM
latency, native CPU, physical hardware or release-budget qualification. No benchmark
rebuild, all-OS matrix or second comparison is due for this candidate.

## R1 XDG Applications adoption — 2026-10-28

Owner: Cam; `codex/r1-xdg-applications`; XDG-01 #56, related portable
FILE-INTEGRATION-01 #67. Status: merged in PR293 as `d6e49462baa00100ea90a0285429fd6724d304f5`;
canonical signature/actual-author DCO and identical reviewed tree verified. Branch
retired; Project Done. Focused Linux/installed three-theme checks, all 15 capture
inspections and separate final integrated review pass. Selected before implementation
based on merged PR292 `c9b5aa7b3f60ee6b383daf9212f0215636f008d0`. Deliver one coherent
Applications-menu checkpoint with four outcomes: exact Desktop Entry Exec
expansion through the existing shared parser; absolute XDG data-root precedence;
localized and typed entry metadata; and bounded declared Desktop Actions.
The simpler alternative is to extend the separate parser; adopting qualified
policy removes disagreement without introducing a new resolver or dependency.

Acceptance: literal argv with no shell expansion; malformed field codes/quoting
refused; relative environment roots excluded; explicit roots retained; high
priority Hidden/invalid IDs continue to shadow lower roots; locale precedence,
decoded paths/icons, typed visibility/terminal and missing executables covered.
Declared actions use localized `Application — Action` labels, parent cwd/terminal
and base-application field-code context, at most eight actions per application,
within existing 512-record/result-byte limits. Invalid actions do not erase a
valid primary launcher; unlisted groups never launch. Reuse current menu
pagination and generation-bound callbacks; stale actions must be refused.

Dependencies: existing xdgmenu pure policy, Desktop worker/controller, qualified
native menus and committed callbacks. Preserve acquisition/queue budgets,
no directory-symlink traversal and configuration compatibility. Non-goals: MIME
association/startup notification, FileManager1/bus adoption, new role-query UI,
new dependencies, broad filesystem rewrites and full #56/#67 closure.
Verification: independent regression cases before production edits where practical,
affected incremental Linux Go build/unit/race/vet checks and one combined installed
consumer/native-X checkpoint with Slate, Dune and Classic captures. No automatic
six-target rebuild for these portable existing-helper consumers; wider support
and R1 release acceptance remain outstanding. Lead owns execution/integration;
Temper implementers own bounded code/fixture edits; separate reviewer examines
the exact final candidate. Model selection remains unverified by backend metadata.
Performance reference is 5/5 after PR293; comparison is due. #257/#258
remain parked. No additional issue currently meets its complete closure contract.

[Verification, failures and remaining acceptance](../verification/VERIFICATION-2026-10-28-XDG-APPLICATIONS.md)
and [three public captures](../../doc/development-preview.md#localized-applications-actions)
record the exact runtime/fixture. All 211 canonical archive members/modes/hashes
and gzip CRC pass before guest duplicates retire. The owned Linux lab stops
normally. Wider #56/#67 acceptance remains open; no issue closes by this subset.

## R1 Files-menu browser handoff — 2026-10-28

Owner: Cam; `codex/r1-file-integration`; FILE-INTEGRATION-01 #67,
base merged PR291 `14e4b2cdf435bd6ba86d4af409aa14ba5b18d553`.
Status: merged in PR292 as `c9b5aa7b3f60ee6b383daf9212f0215636f008d0`;
canonical signature/author DCO and identical reviewed tree verified; branch retired
and Project Done. Focused checks, all three native
themes, scoped installed command discovery and separate screenshot inspection
pass. Separate integrated review accepts the checkpoint. #67 reuse/present acceptance is complete; remaining criteria stay open.
#64/#65/#68 are closed; stale summary
rows are reconciled without reopening qualified components. Performance is
4/5 after PR292; no comparison is due. #257/#258 remain parked.
[Results and retained failures](../verification/VERIFICATION-2026-10-28-FILES-BROWSER-HANDOFF.md)
bind runtime04 and installed observer05 to exact source/captures. All465 archive
members, modes/hashes and gzip CRC pass before guest duplicates retire. The
owned Linux lab stops normally. Existing source/build/stage/cache/disks remain.
Broader #67 stays In progress; this is portable Files-menu consumer adoption.


Deliver three related outcomes: an explicit Files-menu action opens its committed
folder through the existing native browser CLI; matching idle browsers reuse and
present through the qualified typed contract; missing peer/start and asynchronous
nonzero-exit failures become visible without changing folder-menu defaults.
The callback carries an opaque current-menu token, never a path or filename.
Resolve the real desktop image with the existing runtimepath pattern, prefer
an adjacent build-tree browser, then discover the installed browser on PATH.
Meson installs the desktop in its module directory and the browser in bindir;
they are not installed beside each other. Preserve explicit helper overrides
and a usable desktop when the optional command is absent.
Invoke literal argv `fvwm-file-browser --reuse -- PATH`; no shell/FVWM expansion,
association writes, automatic retry or duplicate launch after uncertain admission.

Reuse the existing bounded detached-application lifecycle and actual child Wait.
A launched independent browser can remain alive: no blanket ten-second kill or
ownership takeover. Bound outstanding browser launches/completions; only the
resident event loop updates state and emits notices. Stale menu callbacks refuse
before launch; a newer directory must never receive an older callback's request.

Acceptance: regression/pure policy and actual child tests for stale IDs, literal
argv, missing/execution/refusal errors, bounded admission/completion and teardown;
actual nested-X Linux opening, same-folder reuse/presentation and refusal with no
duplicate; scoped installed module/bindir command discovery; fresh Slate/Dune/enlarged
Classic menu/browser captures. One incremental Linux combined checkpoint, race
checks for the new completion path, and relevant existing Go/controller/browser
checks. Portable process/socket APIs retain their earlier BSD qualification;
no full-OS rebuild/install matrix merely for this consumer adoption. Broader #67
MIME/default-provider discovery, FileManager1/#77, transfer and full support/release
acceptance remain open. No new dependency, default resident or general MIME engine.
Lead owns execution/tracker/integration; use bounded implementer and separate
reviewer assignments with nonoverlapping ownership.

Focused source/build/Go normal/race/minimum-SDK/vet and manual generation pass.
The first test attempt used a noexec temporary filesystem and is retained as a
setup failure; the actual normal test then exposed a diagnostic-word wrapping
oracle/readability issue, corrected by three short unchanged-meaning lines.
The first UI checkpoint passes Slate and Dune. Enlarged Classic fails the
bounded menu-pixel sample because a mapped menu exceeds its screen dimensions;
affected geometry/capture diagnosis is pending before a display-only fix.
Keep these two passing themes; do not repeat unit/race/build/platform work solely
for a fixture metadata change.

The affected diagnostic retains the actual Classic menu at2162x280 on1440x1200,
with a raw screenshot before the unchanged pixel guard fails. Accepted fourth
outcome: cap only Files-menu title/entry display at48 sanitized printable runes,
including directory prefix and ellipsis. Preserve original path/name/index/token
and complete literal browser argv. Reuse existing sanitization; no generic menu
engine, style/config migration or claim that48 runes fits every font/screen.
Add boundary/multibyte/control/short-label and full-path identity tests. Repeat
only affected controller normal/race/build and changed three-theme menu/UI
checks, then the still-unrun scoped installed handoff. Keep previous passes and
failed evidence under their exact inputs; broader #51/#67 acceptance stays open.

All three corrected native theme workflows now pass. The scoped install succeeds
and produces actual installed-browser Form windows, but the installed observer
fails to find the browser using only the desktop's main-thread children file.
Accepted observer-only correction: bind the enrolled desktop's kernel identity,
scan its bounded per-thread children lists and revalidate that parent plus exact
child PID/start/argv identities. Retain the startup deadline, one-browser/reuse
and actual Wait requirements; record thread lists so any diagnosis is based on
observed placement. Repeat only the installed owner check against the existing
verified stage/view; keep the passing Go/theme/build/install receipts.

## R1 pinboard support closeout — 2026-10-28

Status: merged in [PR291](https://github.com/gonz0w/aether-desktop/pull/291) as
`14e4b2cdf435bd6ba86d4af409aa14ba5b18d553`. Exact reviewed tree, canonical
signature and actual-author DCO verified; completed branch retired. #64 is
closed and Project Done. Finite support coverage and separate integrated review
pass; broader release acceptance remains separately owned.
Three related runtime corrections cover native retirement acknowledgements,
instance-scoped configuration replay and terminal missing-reply recovery.
Composed Linux/FreeBSD/OpenBSD AMD64/ARM64 evidence, fresh Slate/Dune/enlarged
Classic captures and explicit failures/limits are in the
[acceptance supplement](../verification/VERIFICATION-2026-10-28-PINBOARD-ACCEPTANCE.md).
The final affected OpenBSD AMD64 installed owner and authenticated default-X
native checks pass with fixture18, retaining the original deadlines. Earlier
valid results stay source-bound; this is not a fresh final-binary six-target
matrix. #64 closes only after the reviewed candidate merges. Broad R1 release,
physical, assistive and native-CPU acceptance remain with their existing owners.

The dated progress below preserves discoveries and earlier pending states;
this status is current.

Owner: Cam; `codex/r1-pinboard-acceptance`; base merged PR290
`b71f1b0726801ae64a49699d03540ad36d16dff0`. The user explicitly requests
completion of #64's remaining coverage and another coherent related feature PR.
PR290's exact reviewed tree, canonical signature and actual-author DCO are
verified; branch retired. #68 closes on that merge. Performance is 2/5 after
PR290; no comparison is due. Keep #257/#258 parked.

Accepted outcome: finish the missing finite pinboard support profiles using
owned cached Linux/FreeBSD/OpenBSD AMD64/ARM64 guests and approved toolchains.
Reuse exact valid Linux ARM64 normal/race/floor/sanitizer/three-theme and FreeBSD
ARM64 native checks; do not repeat the full matrix per correction. Add affected
policy/build and native owner/installed entry checks on missing targets, with
one source-frozen combined checkpoint. Run all BSD checks against their actual
OS/X11 stack, retaining unavailable/failed results. No new dependency, profile,
physical/native-CPU or whole-release claim follows from a focused pass.

Resolve the Dune/Classic bounded-stop observation by source/log analysis and a
bounded reproduction before any fix. Preserve real Wait/lease/persistence
semantics; no longer retry or weakened teardown oracle merely to hide a failure.
Qualify actual graceful and forced owner loss separately. Preserve root input,
wallpaper/stacking/selection, scale/monitor recovery and data-only unpin. Capture
new UI only from affected real-X runs, retaining exact source/config identities.
Lead owns operational execution, integration and tracker writes; bounded source/
fixture work can use Temper implementers, with separate final reviewer acceptance.
Both previous guests are stopped; verify disk/port ownership before reusing them.
Broader physical/assistive/native-CPU release acceptance retains its own owners.

Progress: source-reviewed native retirement and alias-scoped configuration
refresh fixes have red/green regressions. Linux AMD64 passes the original large
mixed-scale owner/recovery profile and a fresh scoped installed-entry profile;
FreeBSD AMD64 passes its combined build/policy/Go/installed/default-X checkpoint.
Earlier Linux ARM64 and FreeBSD ARM64 passes remain reusable for unchanged paths.
Controlled SHAPE-query refusal supplements the unavailable actual-absence server.

OpenBSD ARM64 passes the affected build/policy/Go/refusal/configuration gates and,
after current desktop-peer rebuild plus explicit fixture-worker qualification,
the installed owner profile. Preserve its earlier empty-output-directory and
peer-notice setup failures. The private default-X driver omitted the existing
Xenocara `_x11` authority-file setup; its unauthenticated-client preflight failed,
so repeat only that profile with the already approved helper contract.

The final Linux ARM64 profile exposed a finite stacked native-loss delay during
an outstanding Cells page: a five-second query consumes the heartbeat tick,
then waits for the next heartbeat and its Status timeout. Keep the existing
12-second acceptance bound. Accepted bounded correction: a native acknowledgement
timeout marks native loss unless the owner context is cancelled, consistent with
Status; received generation/parse errors stay distinct. Require old-code unit
failure, corrected unit/race coverage and actual in-flight Cells child-loss proof;
preserve unacknowledged image retention. Do not widen query/teardown deadlines.
Remaining profiles and integrated review are pending; #64 is not yet closed.

Accepted affected test-infrastructure correction: OpenBSD AMD64's wrapper
imports the complete UI fixture before spawning its native child. Measured
warm import is3.55s (3.96s including interpreter startup); the failed initial
probe has no enrollment receipt within its five-second window. Missing
instrumentation progress alone does not prove whether C launched. Extract the
existing bounded relay into a standalone stdlib-only test helper, preserve its
byte/queue/EOF/signal/Wait behavior and re-export existing fixture imports.
Route only this pinboard checkpoint's Form/Pinboard/MFL/NoShape wrappers through
the lightweight entry. No production change, new dependency, timeout extension,
other-fixture rerouting or broad tooling migration. Require source-equivalence,
legacy import compatibility and actual affected native/UI/default-X execution.

Accepted fixture startup correction after the actual lightweight-relay run:
the theme query precedes the desktop controller's positive provider-ready
notice. The controller sets ready after initial configuration before publishing
`MFL_PROVIDER_1`; MFL socket readiness alone does not establish that condition.
Observe the exact real MFL relay's bounded incoming provider notice before the
first theme query, sharing the existing twelve-second theme deadline and keeping
individual exchanges at most five seconds. Do not retry a lost query, synthesize
readiness, change runtime startup, or widen acceptance bounds.

## R1 file-job acceptance and desktop pinboard — 2026-10-27

Owner: Cam; `codex/r1-desktop-pinboard`; base merged PR289
`8d996ce9ac2f5578702e1299d6762be0b4d5c27e`. The owner explicitly requested
#68's remaining coverage and another substantial related feature batch. PR289's
reviewed tree, canonical signature and actual-author DCO are verified; its
local/remote branch is retired and Project Done. Performance is 1/5 since PR288.

Status: merged in [PR290](https://github.com/gonz0w/aether-desktop/pull/290) at
`b71f1b0726801ae64a49699d03540ad36d16dff0`; exact reviewed tree, signature
and author DCO verified. Branch retired. #68's two remaining frozen rows pass, with
separate source/archive/result/capture review: Linux ARM64 actual filesystems and
unprivileged permission, plus real running/cancelled copy captures in Slate,
Dune and enlarged Classic. No file-job runtime changes were needed; the earlier
five target results remain valid. Close #68 on this reviewed PR's merge.
[Completion supplement](../verification/VERIFICATION-2026-10-27-FILE-JOBS-COMPLETION.md)
records the explicit worker pause after real progress, source provenance, setup
failures and release limits.

The related #64 batch implements ten outcomes under the
[frozen pinboard contract](../decisions/PINBOARD-2026-10-27.md): bounded persisted
references; create/relabel/move/unpin/reload; keyboard, pointer and context actions;
named icons; saved grid placement; monitor/work-area/scale/workspace handling;
restart, missing-target and corrupt/concurrent-state recovery; and respectful
root-input, focus, stacking and desktop ownership. Unpin preserves targets.
The optional Go owner/worker, native shaped canvas and ordinary Form dialogs
reuse existing transport, command, picture/font/colorset and collection helpers.
No default resident, Desktop-directory takeover, target deletion, new toolkit,
database, core threading or packet ABI change is introduced.

The combined checkpoint passes affected C policies, Go normal/race and minimum
SDK checks, Linux native lifetime/ownership tests, three complete UI themes,
scoped ASan/UBSan UI, installed Dune UI and scoped FreeBSD ARM64 default-X
ownership/SHAPE/context tests. A bounded shared work-area extraction preserves
Form's callers. Final fixes cover desktop-type invalidation, stale reply tags,
quoted fonts, root drawable admission, oversized icon cropping and pointer-grab
handoff for context menus. Original failures and exact source/binary/capture
identities are retained in the
[pinboard verification report](../verification/VERIFICATION-2026-10-27-PINBOARD.md).
The [gallery](../../doc/development-preview.md#optional-desktop-pinboard) contains
unmodified captures in all three themes, including full manager/recovery views.

#64 remains open: Linux AMD64, FreeBSD AMD64 and both OpenBSD new-feature gates,
full BSD owner/install profiles and remaining release/physical/assistive coverage
are not completed here. Cell labels can clip; full references remain available
in the manager. SHAPE-absent server refusal was not runnable with this Xvfb.
Scoped emulated sanitizer passes do not establish native-CPU qualification,
leak freedom or a performance gain. #51/#69/#70 and R1 release acceptance stay
separate; #257/#258 stay parked. This is one combined checkpoint, without a
repeated six-target matrix per story. Performance becomes 2/5 only after its
merge; preserve PR288's reference. Verified evidence is retained on the host;
owned guest duplicates are retired and guests stop after retrieval.

## R1 bounded file-operation jobs — FILE-JOBS-01 #68

Owner: Cam; `codex/r1-file-jobs`; base merged PR288. Status: merged in
[PR289](https://github.com/gonz0w/aether-desktop/pull/289) at
`8d996ce9ac2f5578702e1299d6762be0b4d5c27e`; exact reviewed tree, canonical
signature and author DCO verified. Branch retired and Project Done; #68 retains
the two coverage rows selected in the current checkpoint above.
Complete one substantial owner slice with create-folder, rename, recursive copy,
move, links, trash/restore and explicit permanent delete, sharing typed targets,
bounded helper ownership, progress/conflicts/cancellation and a native browser
consumer. This replaces repeated small Form-polish pickups; #51/#69 retain their
remaining consumer/support acceptance without blocking independent jobs.

Dependencies: accepted #65/#66 byte-preserving snapshots/identity/actions and #70
operation/result ownership. Keep browsing database-independent; no SQLite, D-Bus,
clipboard-storage, archive/undo engine, default resident or new mandatory toolkit.
No #257/#258/Daybreak work. Keep WM X state single-threaded; all filesystem work
belongs to an owned isolated helper, independent of navigation worker supersession.

Freeze one internal request/event/control contract before worker/UI coding. Use
opened handles and anchored directory operations, checking source/destination
identities and generations before mutation. No unconditional atomic race-free
claim against concurrent same-user writers. Conflict choices are skip, choose a
new name or cancel; do not overwrite existing objects. Exclusive directory copy
plus removal is an explicitly non-atomic fallback where no portable safe rename
exists. Never remove a source after failed copy, silently follow a source symlink,
claim rollback or convert unavailable trash into deletion. Adopt the finite FDO
Trash 1.0 storage subset with explicit filesystem/private-area capability refusal.
Document metadata, cross-filesystem and partial-cleanup guarantees precisely.

Acceptance: bounded policy/identity/worker/consumer regressions; native filesystem
fixtures for tree/link/conflict/stale/replaced/full/read-only/cross-filesystem/
interruption cases; job lifetime through close/helper loss and WM restart;
real-X progress/decision/cancel with unrelated input responsive, exact outcome
bytes and three-theme screenshots. Combine affected builds/race/native/support
checks once after this coherent implementation; check new platform-sensitive
filesystem APIs early on affected targets. Reuse existing caches and required
valid evidence; no per-operation all-OS or full install repetition. Close #68 only
when its frozen criteria have linked results; unavailable required coverage stays
open rather than becoming a claimed pass. Lead owns tracker/resources/integration;
backend and browser implementers have separate file ownership, followed by separate
final review. PR288's measured reference is 0/5; comparison is not due this batch.

[Results and remaining coverage](../verification/VERIFICATION-2026-10-27-FILE-JOBS.md)
and [three-theme captures](../../doc/development-preview.md#bounded-file-operation-jobs)
record all eight operations, Linux policy/race/minimum-SDK checks, 51 real native
jobs and 12 inspected captures. Linux AMD64, both FreeBSD targets and both
OpenBSD targets have actual cross-filesystem/replacement/full/read-only and
unprivileged-permission results. OpenBSD ARM64 uses composed original policy
coverage plus a reviewed six-subcase test-only supplement; the failed original
package receipt stays visible. Test fixture/cache/setup failures are retained.
Product Go/C/build/manual bytes remain frozen; later changes are two test-only
files and docs/gallery, with exact before/after receipts.

#68 remains In progress: the Linux ARM64 container refused native filesystem
fixture setup before those assertions ran, and fast real-X copies completed
between progress samples. Pure progress policy and actual conflict/input/cancel
checks pass; no captured copy-progress view or missing filesystem case is
called a pass. Finish those bounded acceptance rows before #68 closure; the
tracker's following feature owner is DESKTOP-ICONS-01 #64. Broader #51/#69/#70
release and consumer obligations remain separate. All finished owned labs are
stopped; verified guest duplicates and about 47.2 GB of this batch's obsolete
disposable disk/image duplicates are retired. Source/build/reference/canonical
cache inputs and other owners' resources remain. PR288's periodic counter
advances from 0/5 to 1/5 on this implementation's merge.

## R1 Form pointer and paste continuity — 2026-10-27

Owner: Cam; `codex/r1-form-pointer-paste`; #51/#69. Status: merged in [PR288](https://github.com/gonz0w/aether-desktop/pull/288)
at `ce1583a1b4e6c459efd404929c645c4b81567bc0`; exact reviewed tree,
canonical signature and author DCO verified; branch retired and Project Done. Complete three related existing Input outcomes:
map pointer x to the nearest measured character boundary within the painted
viewport; advance exactly once for each cut-buffer field separator (single-field
Tab inserts one space without firing a Tab button); repaint each changed source
and the final paste destination before returning to the event loop. Keep complete
UTF-8 values, read-only refusal, existing Return/button priority and supported
configuration syntax. No new selection protocol, clipboard service/storage, IME,
grapheme/shaping contract, Choice/Button redesign or work-area extension.

Source findings in ReadXServer: exact glyph-edge pointer clicks can select the
preceding character, nominal width limits ignore actual rendered positions, Tab
paste falls through to another traversal, and the final repaint targets the
original clicked item. Establish actual-X baseline failures against retained PR287
before claiming fixes. Reuse existing bounded cut-buffer/property ownership and
shared painter; no mandatory dependency, resident, packet or core-state change.

Acceptance: deterministic pointer-at-known-boundary insertion and edge clamping,
long/scrolled and multibyte values; one/multiple/read-only-field pasted separator
routing with exact callback bytes, once-only action ordering and immediate stable
paint matching subsequent Expose. One combined affected incremental Linux policy,
actual-X/legacy and scoped sanitizer checkpoint, three browser themes/screenshots
from that run. Repeat only changed phases after concrete failures. Lead owns
resources/tracker/integration; implementer owns runtime/unit/manual and a separate
fixture owner owns actual-X drivers; independent final read-only review required.
Broad #51/#69 consumer/six-target/physical/assistive/release acceptance stays open;
#257/#258 stay parked. Review accumulated portable Form coverage without an
automatic all-OS/install run. Performance reference PR281 is 4/5 after PR287; run
the due small paired comparison with this fifth candidate and preserve its exact
next reference, without rebuilding unchanged workloads.

[Completed checkpoint and limits](../verification/VERIFICATION-2026-10-27-FORM-POINTER-PASTE.md)
and [three-theme captures](../../doc/development-preview.md#pointer-and-paste-continuity)
record four reproduced product failures, all thirteen successful focused phases,
three saved fixture setup/precondition failures and final exact-source checks.
No product changes after freeze. All owned guests stopped after verified retrieval;
exact duplicate evidence retired, builds/disks/reference preserved.
[Due performance comparison](../verification/PERFORMANCE-2026-10-27-FORM-POINTER.md)
is complete without a speed-gain claim; reset to 0/5 on this candidate's merge.
Broader #51/#69 acceptance remains open; no all-OS/install repeat inferred.

## R1 editable Form input continuity — 2026-10-27

Owner: Cam; `codex/r1-form-input`; #51/#69. Status: merged in [PR287](https://github.com/gonz0w/aether-desktop/pull/287)
at `35f37736806bfb9c8766231328bc363d4b0aa618`; exact reviewed tree,
canonical signature and author DCO verified; branch retired and Project Done. Three related outcomes: keep long editable drafts'
Home/End/arrow cursor and viewport consistent; reconcile cursor/scroll state on
field transitions before editing a shorter value; use one bounded clipped Input
painter for keyboard and expose/reflow paths, including editable and read-only
fields. Remove the duplicated editable key redraw once the shared path qualifies.

Source findings: editable redraw currently forces a long value's tail after Home;
last-to-first legacy traversal retains the preceding cursor, permitting Backspace
to decrement character count without removing bytes. Establish these defects
against retained PR286 binaries before claiming runtime repair. Preserve supported
bindings, Unicode character boundaries, complete byte drafts, field/action
ordering, native window/list generations and scale/cache ownership. Keep existing
button priority and browser list focus-ring semantics. Explicitly exclude paste
Tab fallthrough, new clipboard transfer/storage, IME/typeahead/assistive services,
new dependencies, work-area generation/race extensions and broad UI rewrites.

Acceptance: pure cursor/viewport and boundary regressions; actual-X long-value
navigation/editing, forward/backward and wrap transitions, UTF-8, deterministic
keyboard/expose paint restoration and read-only bytes/navigation with documented destination-Home traversal. One affected
incremental Linux checkpoint with scoped sanitizers for changed editing paths;
three-theme screenshots from the same native run. Retain successful unchanged
checks, repeat only affected phases after concrete corrections. No Go/race or
all-OS/install repeat for this portable native control slice. Consumer/six-target,
physical/assistive/multilingual/release acceptance stays explicit; #51/#69 remain
open and #257/#258 parked.

PR281 performance reference is 3/5 after PR286, 4/5 on this merge; no comparison
due. Lead owns resources/tracker/integration and separate final review. Named
Temper workflow/analyst/implementer/reviewer requests use their selected mappings;
backend identity remains unattested.

[Completed checkpoint and limits](../verification/VERIFICATION-2026-10-27-FORM-INPUT-CONTINUITY.md)
and [three-theme screenshots](../../doc/development-preview.md#editable-input-continuity)
record both PR286 defects, twelve successful named phases, three corrected fixture
expectations and final source/binary rechecks. Successful checks were retained;
no product source changed after freeze. All owned guests are stopped after verified
retrieval; exact evidence duplicates retired. Broad #51/#69 acceptance remains open.

## R1 Form reserved-area startup — 2026-10-27

Owner: Cam; `codex/r1-form-workarea`; #51/#69. Status: merged in
[PR286](https://github.com/gonz0w/aether-desktop/pull/286) at
`8554ff704cb4c186f4eaf06a8106598e8b2f2760`; canonical signature, author DCO
and exact reviewed tree verified; branch retired and Project Done. Combined
focused Linux and three-theme/nonzero-monitor checkpoint passed. Complete one bounded startup slice: size preferred
viewport geometry within the selected monitor's available area; place the managed
outer frame inside that same area once; validate/reconcile existing reservation
metadata and retain a safe physical fallback when usable reservations are missing
or invalid. No new protocol/epoch, core placement engine, resident or polling.

Consume existing core-produced Monitor14 insets alongside MonitorUI topology/scale
facts. Match monitor names; keep storage/work bounded and validate geometry before
publication. Legacy reservations have no epoch: qualify stable initial config,
not atomic freshness through hotplug or strut changes before readiness. Invalidate
unmatched/stale-by-topology input and define fallback/recovery conservatively.
Readable minima win over containment; oversized frames anchor at the usable
area's top/left. Preserve explicit Position/Geometry and post-ready user position,
input bytes/cursors, selection/anchors, native windows and generations.

Acceptance: pure admission/geometry cases plus one combined incremental Linux
actual-X checkpoint with real reserved-area facts, fractional/enlarged themes,
nonzero-origin/mixed-monitor selection and meaningful minimum/oversized fallback
where feasible. Capture three themes from the same run, including enlarged
Classic's previously overlapped title. Establish the prior panel-overlap failure
against retained PR285 binaries. Reuse unchanged policy/control evidence; scope
sanitizers to changed ownership and repeat only affected checks after correction.
Full consumer/six-target, physical/assistive/multilingual/release qualification
remains explicit; do not close broad #51/#69 or touch #257/#258.

PR281 performance reference is 2/5 after PR285, 3/5 on this merge; no comparison
is due. Lead owns tracker/resources/integration and separate final review. Native
Temper role selection is now exposed and requested by role; backend identity
remains unattested. All five configured routes retain their selected models.

Completed [focused report](../verification/VERIFICATION-2026-10-27-FORM-WORKAREA.md),
[receipts](../verification/VERIFICATION-2026-10-27-FORM-WORKAREA.json) and
[three-theme/mixed-monitor screenshots](../../doc/development-preview.md#reserved-area-startup)
record the reproduced PR285 panel overlap and sampled available-area correction.
One normal policy/sanitizer/legacy geometry/manual checkpoint passes; no product
inputs change afterward. Three primary themes and one nonzero mixed-scale scene
pass 37 captures, 113 module Wait0 and 16 direct zero exits. Only affected fixture
scenes repeat after provenance/move-expectation corrections. Separate runtime/
evidence/visual review has no remaining finding; final document/candidate review
retains the ordinary maintainer merge gate. Coverage-debt review keeps six-target/consumer and broader release
acceptance explicit, without an automatic OS matrix. No broad owner closes.
Owned lab stopped and controller released; verified guest evidence duplicates
retired while canonical host archives and reusable source/build/caches/disks/
performance references remain.

## R1 Form startup and viewport continuity — 2026-10-27

Owner: Cam; `codex/r1-form-startup`; #51/#69. Status: merged in
[PR285](https://github.com/gonz0w/aether-desktop/pull/285) at
`12b492c91fa1a13e9d6aa22fd94829b470a1c184`; canonical signature, author DCO
and exact reviewed tree verified; branch retired and Project Done. Combined
focused Linux and three-theme checkpoint passed. Three related outcomes: preserve already
visible list focus across viewport/layout reflow without undoing intentional
wheel scrolling; retain configured preferred rows and width at the first ready
scaled startup view while keeping one-row resize minima; keep ordinary automatic
startup contained after initial scaled sizing when its managed frame fits.

Use existing Form/scale/monitor/core geometry owners, actual-pixel geometry and
asynchronous resize admission. Initial preferred size is distinct from legal
minimum size and later user-owned resizing. Preserve focus/range anchor/selection,
Input bytes/cursors, native identities and list generations. Explicit Position
and Geometry remain authoritative; no ongoing recentering after user movement.
Containment acceptance is against selected physical monitor bounds; reserved
work-area/nonzero-origin claims require corresponding actual evidence. Oversized
frames retain readable minima with bounded anchored fallback. No core placement
rewrite, new protocol metadata, toolkit, polling or feature-owner closure.

Establish behavior with policy regressions and the existing actual-X startup/
scale/browser fixtures. One affected incremental Linux build and combined policy/
native checkpoint; three theme screenshots from that run. Scope sanitizers to
changed lifetime/resource code; unchanged Go needs no repeated race suite. Keep
full consumer/six-target/physical/assistive/release gates separate, #257/#258
parked. PR281 performance reference is 1/5 after PR284, 2/5 on this merge; no
comparison due. Lead owns tracker/resources/integration and separate final
review. Configured workflow/analyst/implementer/reviewer mappings are requested;
native role loading and backend identity remain unattested.

Completed [focused report](../verification/VERIFICATION-2026-10-27-FORM-STARTUP.md),
[receipts](../verification/VERIFICATION-2026-10-27-FORM-STARTUP.json) and
[three-theme screenshots](../../doc/development-preview.md#scaled-form-startup)
record reproduced PR284 one-row/overhang failures and the final corrections.
Four policies, two scoped sanitizer policies, legacy geometry/fields/read-only,
manual and final startup/Details checks pass. The narrow source ordering fix
repeats only affected compilation/manual; custom fixture shortcut correction
repeats only native Slate. Final three themes provide 24 captures, 84 module Wait0
and 12 direct zero exits. Physical containment is observed without fixture Move;
Classic panel overlap/work-area and broader support/physical/assistive/release
limits remain explicit. No broad owner closes. Separate source/evidence/pixel
review finds no remaining actionable finding; final candidate retains ordinary
maintainer review. Owned lab stopped and controller released; only verified guest
evidence duplicates retired, preserving canonical host archives and reusable
source/build/stages/caches/disks/performance references.

## R1 browser full-text disclosure — 2026-10-27

Owner: Cam; `codex/r1-browser-disclosure`; #51/#69. Status: implemented; focused
Linux and three-theme checkpoint passed; [PR284](https://github.com/gonz0w/aether-desktop/pull/284)
merged at `48eff197b9390901cf80ea7a49e789a4c3642e82`; canonical
signature, author DCO and exact reviewed tree verified; branch retired. Signed implementation
`e4ff4b2a6f4cd50ac75fa0bf5607496f45d5e382`, tree
`50d06b2a10a521c4998135b10a07c957073d3282`, canonical signature/author DCO
verified. Replayed onto merged PR283 policy/docs with all1544 qualified input
bytes/sizes/modes unchanged; no native rebuild for that integration. Complete clipped-value inspection with four related
outcomes: an additive opt-in native read-only Input using existing horizontal
navigation; an F1 Details snapshot of complete browser values through literal
fields; bounded section/chunk navigation without rewriting browser picks/drafts;
parent-owned teardown/replacement and stale disclosure callback refusal.

Use existing FvwmForm/InputHex, current configuration and single-threaded
controller/command owners. Retain exact native input limits and safely expose
complete presentation values without 120-byte truncation. Explicitly label the
snapshot and escaped display representation; this is not raw file content,
a clipboard channel, a live metadata freshness guarantee or new action authority.
Read-only prevents typing, deletion, history replacement and paste while keeping
focus and navigation. Defaults, existing editable Inputs and programmatic setup
remain compatible. No new toolkit, process service, filesystem read or polling
source; orphan cleanup reuses the existing native Form timeout mechanism.

Keep opening/page navigation observational: preserve the main browser's native
windows, collection/model/render/binding generations, input drafts and current
selection. One owned disclosure window at a time; parent change/exit retires it.
Test exact literals, complete long-value reconstruction, bounds, stale lifetime/
page requests and cleanup. One combined affected Linux build/policy/browser
race/vet and native read-only/disclosure checkpoint in Slate/Dune/enlarged Classic
with actual interaction and screenshots. Reuse successful unchanged C/scale/
legacy/support evidence; repeat only affected checks after a correction.
Full multilingual/assistive/physical, consumer/six-target and release acceptance
stay explicit. No broad owner closes merely for this slice. Park #257/#258.

PR281 resets periodic performance to 0/5 with preserved final feedback binaries;
this implementation becomes 1/5 on merge. No comparison is due. Lead owns tracker,
resources, integration and separate final review. Configured Temper mappings
are requested; native named-role loading unavailable, backend identity unattested.

Completed [focused evidence](../verification/VERIFICATION-2026-10-27-BROWSER-DISCLOSURE.md),
[receipt](../verification/VERIFICATION-2026-10-27-BROWSER-DISCLOSURE.json) and
[three-theme screenshots](../../doc/development-preview.md#complete-value-details)
close this finite full-value inspection gap, not the broad issue owners. One
reused Linux build/package/race/vet/policy/manual checkpoint passes; native
readonly, editable-control and scoped sanitizer checks pass. A strict Xft raster
check finds and fixes readonly right-edge residue; only affected C/native checks
repeat. Final Slate1.25/Dune1/Classic2 have9 captures,66 actual module Wait0 and
12 direct children0, with no unexpected X/cleanup failure. Exact pixel restoration,
full bytes, retained parent state, fresh aliases and teardown are observed.
Fixture failures and the pre-fix product/binaries remain preserved; final captures
verify actual containment and document Classic's fixture-owned move. No full
OS/install matrix repeats. Separate source/evidence/pixel/final-document review
has no remaining actionable finding. Owned lab stopped and controller released; only
verified guest duplicates retired, preserving canonical evidence and reusable
source/build/stages/disks/references.

## R1 continuous native collection feedback — 2026-10-27

Owner: Cam; `codex/r1-form-feedback`; #51/#69. Status: finite batch implemented,
merged in [PR281](https://github.com/gonz0w/aether-desktop/pull/281) as
`798acfb8ed0ffc9c0f44976a68b4a7f173dced6f`; exact reviewed final tree
`d046451568697de73f56588abede8c2291426287`, canonical signature/author DCO
verified; branch retired and Project Done. Implementation `282081b4746d01ee689eac711f12fe8a7997c9a2`,
tree `9437f41f7729fe4945b257b53c69844bcbc9dbb1`, canonical signature/author DCO
verified. Separate source/evidence/pixel/final-document review has no remaining
actionable finding. Owned lab stopped and verified guest duplicates retired;
canonical evidence, builds/disks and performance references retained. Four related outcomes: opt-in native interactive change
notification with one outstanding latch; exact atomic acknowledge-and-snapshot;
browser label-only feedback via a distinct bounded/coalescing ingress; continuity
and stale/lost producer recovery. Preserve startup-only ListNotify and ordinary
ListStatus semantics. ListWatch token follows a versioned List; runtime
ListWatchStatus name watch_token request_token verifies the exact subscription,
reports current versioned selection and clears its latch in one native handler.
Only actual user focus-index/selection/scroll changes emit FVWM_FORM_CHANGED;
programmatic updates, redraw/status and unchanged/clamped input stay silent.

Watch token binds browser instance/Form lifetime; correlated snapshot requests
use fresh bounded tokens/deadlines. Keep unsolicited signals out of the existing
single-slot correlated reply channel. Reconcile only the current acknowledged
mapping, preserve hidden IDs and refuse combined-selection overflow without
rebuilding or overwriting native selection. Retain last admitted model, show
unavailable/refusal feedback and recover on later valid input. Label feedback
must not invoke actions/workers/render/publication or advance generations. Genuine
interaction may renew the existing idle lease; automatic scale/publication may
not. No polling, new resident, toolkit or protocol packet type is selected.

Acceptance: focused C latch/validation and Go routing/admission/continuity tests,
one reused Linux affected build/policy/vet/scoped sanitizer and package race
gate (new bounded channel); extend actual-X interaction coverage once across
Slate/Dune/enlarged Classic. Check burst coalescing until exact ACK, latest-state
snapshot/post-ACK wakeup, ordinary-status non-rearming, legacy silence, malformed/
retired tokens, hidden+visible limit refusal/recovery, state retention, no action/
generation churn and teardown. Capture/inspect new immediate-selection UI.
Full-text disclosure, glyph/assistive/physical and broader support acceptance
remain explicit later #69/#51 work; park #257/#258 unchanged.

Run the due PR269 comparison using preserved
m5-performance-bindings-20261026/{core,script,browser}, not the historical PR131
reference. Verify all baseline/current identities; use the existing 4096-file
worker scan and standalone Script workload, warmup plus five alternating pairs
in the quiet owned Linux profile. This is an observation, not a timing gate or
measurement of native Form interaction, whole-session wakeups or hardware.
Record all results/variance/size costs; no unmeasured speed or agent savings claim.
Lead owns resources/tracker/integration and separate final review. Explicit
configured Temper routes are requested; backend identity remains unattested.

Completed evidence: [focused results](../verification/VERIFICATION-2026-10-27-FORM-FEEDBACK.md),
[receipt](../verification/VERIFICATION-2026-10-27-FORM-FEEDBACK.json),
[screenshots](../../doc/development-preview.md#live-native-selection-feedback) and
[PR269 comparison](../verification/PERFORMANCE-2026-10-27-FORM-FEEDBACK.md).
One reused Linux profile passes compilation, four C policies, browser package/
race/vet, scoped list/scale sanitizers, four legacy actual-X checks and manuals.
Separate review finds and resolves late timed-out watch reply admission; only
changed Go checks repeat. The final three-theme run passes 63 captures and 51
actual module Wait0 receipts. A stale-generation fixture setup failure remains
preserved with the explicit clear/render acknowledgement correction. Original
Classic static-glyph damage remains archived; a bounded Classic-only follow-up
passes equal pre/post/quiet header rasters and all six images inspect clean.
The anomaly is not reproduced in quiet captures; universal paint completion is
not inferred. Its separate fixture/archive identities appear in the receipt.
Broader #51/#69 acceptance remains open; no broad owner closes in this batch.

The due PR269 comparison is complete on the final runtime candidate. Worker and
Script timings overlap the reference; no speed gain is established. Memory,
debug-file growth and unexplained Script private-dirty variance stay separate.
Reset to 0/5 on this batch's merge and retain the exact next reference
`m5-performance-feedback-final-20261027/{core,script,browser,form}`. Form is a
qualified retained artifact, not part of the paired benchmark workload.

## R1 scaled Form/browser readability and focus — 2026-10-27

Owner: Cam; `codex/r1-scale-followup`; #51/#69. Status: merged in PR280 as
`c5c9dfff12fb79aa4d0f0cf03b2bee9646ab7f2f`; composed tree
`ccdc4bf1cf22944dfbfa84b662c587e185537488` matches the reviewed feature plus
concurrent Temper/tracker documentation. Canonical signature and author DCO
verified; branch retired and Project Done. Four related outcomes: additive
`LabelViewport name` for a dedicated-line fixed Label to use available actual
parent width; actual-font measured complete-character prefix plus `...` on
remaining overflow, retaining original value; compact browser state with
selected/hidden counts, refusal/retry and action availability before variable
detail; scale-derived collection focus and input caret strokes.

Ordinary Labels/Forms retain existing defaults. Keep each configured label
minimum independent of its expanded current width, so enlarge/shrink cycles
cannot ratchet minimum hints. No wrapping, extra rows/windows, timers, parent
text-driven resizing, generation changes or new dependency. Preserve the
existing staged scale publication/refusal, native XIDs, drafts/cursor and
collection selection/range/top identities. Use existing locale boundaries and
actual returned fonts; a bitmap alias is not proof of larger glyphs.

Acceptance: bounded pure geometry/text/focus policies and affected browser
format tests, one reused incremental Linux compile/test/vet/scoped sanitizer
checkpoint, then extend the existing actual RandR fixture for narrow/wide/shrink,
long labels, SetLabel, 1/1.25/1.5/2x, bitmap fallback, atomic refusal/deferral and
keyboard focus. Capture/inspect Slate, Dune and enlarged Classic from this
combined run. Do not repeat successful unrelated phases or full OS/install/race
matrices merely for publication. #51/#69 retain broader six-target, full-text,
physical/assistive/release acceptance. Parked #257/#258 stay excluded.
PR269's performance reference is now 5/5 after PR280; the periodic comparison
is due in the following batch. Source/readability feature
work does not claim a speed improvement. Lead owns resources/integration/tracker;
selected Temper implementer/product routes own bounded edits and separate Sol
review remains independent. Native named-role loading/backend identity remain
unattested; explicit configured model/effort settings are requested.

One affected Linux checkpoint passes compilation, four policies, browser tests/
vet, scoped ASan/UBSan, four legacy actual-X regressions and manual rendering.
The actual RandR checkpoint passes all three profiles, with 51 saved captures,
45 actual module child Wait0 receipts, all direct children0 and no final observer/
cleanup failures. Four unmodified examples are in the
[gallery](../../doc/development-preview.md#scaled-labels-and-keyboard-focus);
[source-bound results and limits](../verification/VERIFICATION-2026-10-27-FORM-READABILITY.md).
The ordinary-label raster control exposes a pre-existing core/fontset clipping
bug; a balanced Form-local GC region now enforces its documented rectangle,
with the original failure retained. A late one-file admission delta is explicitly
reconciled; only affected Form targets rebuild. Other passed phases keep their
actual source scope. Seven verified host archives preserve failures/results;
32.95 MB of guest duplicates are retired, caches/disks preserved and lab stopped.
Continuous native-selection feedback versus last-callback summary labels,
full-text disclosure and configured glyph/physical/assistive/support acceptance
remain explicit #69/#51 work; this checkpoint closes neither broad owner.

## R1 viewport Form/browser scale adoption — 2026-10-27

Owner: Cam; `codex/r1-viewport-scaling`; #51/#69. Status: merged in PR276 as
`abc38b68341f1bfdbd4fdaeabc525fa43517fa19`; reviewed tree
`fc9048c1888110c80d9c7b8aaa1ce628c50d4cb2`, canonical signature and author
DCO verified. Branch retired and Project Done. [Accepted outcome](../decisions/VIEWPORT-SCALE-2026-10-27.md),
[results and limits](../verification/VERIFICATION-2026-10-27-VIEWPORT-SCALE.md).
Batch native opt-in viewport scaling, stable logical metrics/font ownership,
atomic real-geometry publication, minimum-size deferral/recovery, browser
adoption and scale/collection/input continuity. Preserve ordinary Form defaults,
core-owned actual-pixel geometry, exact ListLayout generations and the existing
idle-close timer. No parent dimension double scaling or new polling source.
Use one combined affected Linux gate and actual RandR/theme/capture checkpoint;
only affected checks repeat after corrections. #51's broader consumers and six-
target qualification remain open; no #69 closure without all frozen rows.
PR269's performance reference is now 4/5 after PR276.
Terra is at capacity; the recorded Sol implementer fallback handles bounded
browser/docs work explicitly. Core/native fixture implementation and separate
review retain their configured routes; backend identities are not attested.
One affected incremental build/policy/Go/vet/scoped sanitizer gate and four
legacy actual-X Form regressions pass. Final actual RandR checks pass across
Slate, Dune and enlarged Classic, including staged font refusal/recovery,
minimum deferral, exact grid refusal/enlarge/retry, drafts/cursor/selection,
mixed-monitor movement, removal and fresh provider lifetimes. All 39 real module
child Wait receipts and direct children exit zero; no final observer/cleanup
failure. Separate final source/native/pixel review finds no remaining scoped
blocker. Four unmodified captures are published in the
[development preview](../../doc/development-preview.md#native-monitor-scaling).
Original product/fixture failures are retained; passed unrelated phases are
not repeated. Byte-verified guest evidence duplicates are retired; caches/disks
and the performance reference stay intact. The owned lab is stopped. Both
parent issues remain open for their broader frozen consumer/accessibility and
release qualification; no release closure is inferred from this checkpoint.

## R1 native module scale handoff — 2026-10-27

Owner: Cam; `codex/r1-form-scaling`; MODULE-SCALE-01 #51, dependent
FILE-VIEW-01 #69. Status: merged in PR275 as
`db0175ce848b2b22c8965cbd5365ebc255e024d4`; exact reviewed tree
`fec579ced88ff110ce6ba1a84f19b14d60169cc3`, canonical signature and
author DCO verified. Branch retired and Project Done; neither owner is closed. [Accepted handoff](../decisions/MODULE-UI-SCALE-HANDOFF-2026-10-27.md).
The legacy Monitor record has no effective scale or committed topology epoch;
a module-local RandR query cannot recover core scale overrides. Publish bounded
versioned core-owned snapshots over existing configuration packets, prepare the
whole bundle before module callbacks, and provide a strict atomic native
receiver plus shared actual-pixel monitor ownership selection. Retain last-good
state on malformed, interrupted, stale or conflicting input; identical complete
replay is unchanged. No new packet type, resident, dependency or live scale
configuration command. Existing Monitor geometry fields remain actual pixels.

Freeze the shipped consumer/field inventory and explicitly mark remaining
adoption and qualification. Prove startup, effective quarter factors, mixed
monitor selection from real window geometry, topology change/removal, replay
and fresh consumer lifetimes with one affected incremental Linux build, policy
and scoped sanitizer checks plus a real RandR native checkpoint. No Go or
existing UI rendering changes: no race/theme/install matrix is required for this
foundation. #51's affected six-target consumer acceptance remains open. Actual
Form/browser scaling needs staged fonts/retained logical metrics and atomic
in-place reflow in its dependent batch; enlarged text is not substituted for it.
Physical display and broader release gates retain their owners. PR269's periodic
performance counter is now 3/5 after PR275,
so no performance comparison is due. Parked #257/#258 work stays excluded.
One reused Linux build, six policies, scoped ASan/UBSan, changed-manual rendering
and actual Xorg-dummy fractional/DPI/movement/removal/replay/restart/sync checks
pass. All 11 actual module children exit zero; no final observer/cleanup failure.
An original interactive-placement fixture failure remains preserved; only its
Python driver changes and reruns, with compiled/policy bytes exact. Separate final source/evidence review finds no remaining scoped blocker. Host
archives verify 151 files; 6.93 MB of guest duplicates are retired and the lab is
stopped.
[Results and limits](../verification/VERIFICATION-2026-10-27-MODULE-UI-SCALE.md).
Lead owns resource control, tracker, integration and evidence; selected Temper
roles use explicit model/instructions routing because native named-role loading
is unavailable. Backend model identity is not independently attested.

## R1 browser view continuity — 2026-10-27

Owner: Cam; `codex/r1-browser-continuity`; FILE-VIEW-01 #69, related #65.
Status: merged in PR271 as `69dda71d290c8a02842ab27b7d326a64136615b3`;
reviewed combined tree `aaa0f3cfa87869999c3a105d775badfb7f88003c`, canonical
signature and author DCO verified. #65 closed; completed branch retired and
Project Done. #69 continuity/keyboard slice is qualified; automatic module-scale
acceptance remains.
Fix the explicit remaining list/grid switch gap: native Form currently rebuilds
and discards unsubmitted Path/filter drafts and viewport position. Add a bounded
generation-checked live collection layout command, preserve Form/child identity,
native focus/selection/range/scroll and drafts, then adopt it in the browser with
real native ACKs and truthful mode/readiness. Add explicit Alt-letter/digit native
shortcuts and complete browser keyboard-action discovery without changing legacy
editing or button traversal. Exercise missing/non-executable action programs on
valid targets, correlated failures, no duplicate handoffs and refresh recovery. Preserve stale callback refusal,
layout sizing bounds and fixed personal Form behavior. Folder navigation may
still rebuild its view; no alternate browser/provider or new core packet ABI.

Reuse accepted #212 layout, #213 binding, #65 action and #66 data/watch contracts.
Audit all frozen #69/#65 criteria against actual accepted receipts; close only
owners with complete linked outcomes. #65 is the conditional closure target.
#69 remains open for its actual automatic module-scale acceptance under #51;
enlarged text is not substituted for 1.25/1.5/2 scale-path evidence. No criterion narrowing, hidden deferral or
full-audit prerequisite. Related gaps found during this finite closeout stay with
their real owner. One combined Linux Form/browser policy/native checkpoint,
three theme configurations including enlarged text, screenshots and affected
sanitizers/race as warranted. No automatic support/install matrix; native packet
ABI and OS APIs remain unchanged. PR269 comparison stays 1/5 after PR270,
now 2/5 after this runtime merge; no periodic comparison due. Parked work stays
excluded. Lead owns resources, tracker, evidence and signed delivery; bounded
implementation and separate review follow selected project routing, whose actual
model execution is not independently attested.

Combined affected checkpoint passes four C policies, five Go package outcomes,
browser race/vet, three scoped leak-enabled sanitizer tests, four legacy Form X
clients and both manuals. Actual Slate/Dune/enlarged profiles pass with 14 layout
switches and 27 unchanged children at 4096 entries each; all 21 captures reviewed,
six published. Minimum-size refusal/retry, real byte drafts, keyboard actions,
correlated missing-program failure and loss/restart cleanup pass. One pre-gate
review geometry repair and original fixture/configure failures remain recorded;
no product change follows qualification. Prior support/install receipts keep
original scope; no fresh all-OS/default-X/full install claim. All owned resources
are stopped; exact byte-verified capture duplicates retired, caches/disks kept.
[Results/criterion map](../verification/VERIFICATION-2026-10-27-BROWSER-CONTINUITY.md),
[contract](../decisions/BROWSER-CONTINUITY-2026-10-27.md),
[gallery](../../doc/development-preview.md#browser-view-continuity-and-keyboard-actions).

## R1 shared action palette — 2026-10-27

Owner: Cam; ACTIONS-01 #219. Status: merged in [PR #270](https://github.com/gonz0w/aether-desktop/pull/270)
as `fe6318d1d032a1b726eef060aa1b78f8f22cc3c6`; reviewed tree
`c2e040b6a0ddd4aa1555bd0400beb610f9ef8d31`, canonical signature
and author DCO verified. #219 closed; branch retired and Project Done. Batch eight
related stories: bounded typed provider rows; guarded managed-window inventory;
existing application catalog; advertised desktops; finite registered actions;
cancellable/coalesced queries; keyboard native collection/focus; stale/loss and
teardown recovery. Actual accepted #212 Form layout and #213 revision/lifetime
contracts are sufficient; optional file/notes and broad theme/graphics owners
are not blanket prerequisites. No frozen criterion is reduced for closure.

Reuse the existing FvwmDesktop resident, native Form collection/layout, app
catalog and native chunk reply transport. A bounded core snapshot/action bridge
supplies window allocation identity and current desktop/topology validation;
all managed effects use the shared command engine. No new daemon/database,
toolkit, executable metadata or packet types. Lazy snapshot copies have a
1 MiB/four-owner global bound and explicit matching-lifetime close/teardown.
Application actions revalidate committed full-data identity; registered actions
come from a finite typed catalog, never arbitrary completed command text.

One combined incremental Linux policy/native checkpoint and actual Slate dark,
Dune light and enlarged-text screenshots. Add scoped C lifetime/policy sanitizer
checks and relevant affected-target checks for the new core boundary; avoid
repeating unaffected full installs/OS suites. Preserve all original failures and
state missing release evidence explicitly. #269 is performance reference 1/5 after PR270;
no periodic comparison is due. Lead owns
integration/resources/tracker/GitHub. Requested bounded Sol/high implementation,
Astra/high scope analysis and separate Sol/high review use the selected project
routing; actual model execution is not independently attested. Parked Backer and
pathname work remain excluded.

Combined results: four Linux C tests, five Go package outcomes, two race packages,
scoped vet/catalog, three leak-enabled sanitizer tests and three native themes
pass. All 21 captures were independently inspected; six are published. Five
additional scoped Linux/FreeBSD/OpenBSD AMD64/ARM64 gates pass against identical
runtime bytes. Original environment/fixture/cache failures remain retained; no
fresh full install/default-X/release or physical accessibility claim. All owned
VMs stopped; byte-verified guest capture duplicates retired. Separate source and
evidence review has no blocker. [Report](../verification/VERIFICATION-2026-10-27-ACTION-PALETTE.md),
[contract](../decisions/ACTION-PALETTE-2026-10-27.md),
[gallery](../../doc/development-preview.md#shared-action-palette).
