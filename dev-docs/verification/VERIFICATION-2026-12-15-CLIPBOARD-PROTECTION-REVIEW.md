# Clipboard protection review, December 15, 2026

**The independent reviewer found no material mismatch between the
session-only implementation and the agreed controls.** Retain the
base-system memory owner and metadata-only controls. Keep installed
capture off. Production protection and failure qualification remains open.

[STORE-01 #74](https://github.com/gonz0w/fvwm-x/issues/74) covers the
[session history contract](../decisions/CLIPBOARD-CAPTURE-2026-11-02.md)
and the [owner's copy and retention decisions](../decisions/CLIPBOARD-PRIMITIVES-2026-10-06.md).
This review applies to [PR493](https://github.com/gonz0w/fvwm-x/pull/493)
at `69343883325fa2a68819923ed8dff79936809d07`.

A separate nonauthor agent, `temper_analyst`, traced the controls below
through the implementation and existing reports in one read-only pass.
The lead checked the evidence and wrote this record. The conclusion
concerns source conformance. It carries no human approval or installed
product certification.

## Where an original can go

1. **Admission.** The native child's [capture function](../../bin/clipboard_capture.c)
   queries CLIPBOARD targets under an ordered source generation.
   [Target policy](../../bin/clipboard_policy.c) excludes the entire
   item when the source advertises `x-kde-passwordManagerHint`.
   The [three-format fixture](VERIFICATION-2026-12-14-CONTENT-REPRESENTATIONS.md)
   observed no payload requests for that marker. Its absence cannot
   establish that the item is safe to retain. PRIMARY stays separate.
2. **Preparation.** Before receiving originals, the child reserves
   a region for each supported advertised format. The [native owner](../../libs/content_payload.c)
   checks both core limits at zero and, on Linux, the process's
   nondumpable state. `prepare_region` uses private anonymous memory,
   guard pages, platform dump controls and checked locking. It closes
   data access before returning. Failed preparation refuses the item
   without falling back to an ordinary heap buffer.
   The [owner fixture](../../tests/test_content_payload.c) exercises
   mapping, access, locking and applicable advice failures, including
   cleanup of partial preparation.
3. **Transfer.** The [selection adapter](../../libs/content_selection.c)
   gives each [direct or incremental conversion](../../libs/FSelection.c)
   only the remaining item allowance. One transient format-8 Xlib
   reply carries at most 32 KiB. [FPropertyConsume8](../../libs/FProperty.c)
   lends slices of at most 4 KiB to the native writer and calls
   `property_wipe_reply` before `XFree`. The adapter publishes only
   the complete set. [Real-X checks](VERIFICATION-2026-12-14-SELECTION.md)
   and the three-format fixture cover ordering, late and malformed
   data, owner loss and refusal. The wipe call is source evidence.
   These checks cannot account for Xlib internals, swap during transit,
   the source, the server or other X11 clients.
4. **Retention.** UTF-8, PNG and URI originals share 32 KiB per item
   and 1 MiB across 32 slots at the [selected defaults](../../bin/FvwmPrompt/internal/clipboard/capabilities.go).
   Unknown lengths require a separate full-size reservation per format.
   With 4 KiB pages, text charges 1 MiB locked within 1.25 MiB mapped
   at capacity. Three formats charge 3 MiB within 3.75 MiB. Scoped
   native comparisons use two read-only leases for at most 4 KiB
   per step, then release both. The [lifetime policy](../../libs/content_policy.c)
   retains charges until outstanding work, leases and cleanup finish.
   Pinning and duplicate handling cannot extend the shared ten-minute
   maximum window.
5. **Access.** The [session handoff](../../bin/FvwmPrompt/internal/sessionowner/clipboard.go)
   and [consumer](../../doc/fvwm-clipboard.adoc) use metadata and
   exact references. Original bytes stay out of Go, Lua, the UI and
   command output. The [public protocol](../../bin/FvwmPrompt/internal/sessionservice/types.go)
   excludes the child state and quit controls.
   The [CLI exercise](VERIFICATION-2026-12-14-CONTENT-ACTIONS.md)
   refused stale references, blocked listing and removal during
   simulated lock and retained the original row and deadline.
   Unknown or locked state pauses capture. Existing entries still
   expire. Clear can retire history without reading it. The
   [session fixture](VERIFICATION-2026-12-01-CLIPBOARD-C2-RUNTIME.md)
   verified pause before locker launch and refusal on missing
   acknowledgment. The [provider experiment](VERIFICATION-2026-12-01-CLIPBOARD-LOCKER-HOOK.md)
   leaves actual lock and unlock observations with #225.
6. **Retirement.** Expiry, removal and clear retire references before
   releasing charges. A clear reply confirms the ordered source
   barrier. The capacity peer separately waited for zero charges.
   `clean_region` wipes rounded data in steps of at most 4 KiB before
   unlock and unmap. The owner fixture checks every rounded data byte
   while mapped. The child treats maintenance failure as terminal and
   attempts bounded cleanup at exit. The [Go supervisor](../../bin/FvwmPrompt/internal/clipboard/owner.go)
   records clean shutdown only for a requested, successful, reaped
   exit without forced termination or bad I/O. An uncertain exit
   supplies no wipe evidence.

## What the evidence covers

The lead checked all 12 source digests in the
[Linux owner record](VERIFICATION-2026-11-01-CONTENT-DEDUP-PINNING.json)
against PR493. All matched. The production trees under `bin/` and
`libs/` were unchanged from [PR489](https://github.com/gonz0w/fvwm-x/pull/489).
The lead also checked the five-profile CSV digest against its
[manifest](VERIFICATION-2026-12-15-CLIPBOARD-PLATFORM-COSTS.json)
and grouped both capacity files by guest and format count. No new
runtime tests or user selections were needed for this review.

| Evidence | What it establishes | Limit |
| --- | --- | --- |
| [Six-profile allocator comparison](VERIFICATION-2026-11-01-CONTENT-MEMORY-TARGETS.md) | The private base-system and libsodium probes completed 4,320 lifecycle rows and 48 access or lock controls. The [decision](../decisions/CONTENT-ALLOCATOR-COMPARISON-2026-11-01.md) retained the base-system direction and deferred sodium guarded allocation. | Different programs from the capture child. No encryption or key decision. |
| [Linux ARM64 owner tests](VERIFICATION-2026-11-01-CONTENT-DEDUP-PINNING.md) | Normal and scoped sanitizer runs covered policy and owner lifetime. Separate unsanitized controls observed genuine lock refusal and the expected native access restrictions. | The owner ran in a guest. The sanitizer runs cannot establish OS locking. |
| [Linux ARM64 child admission](VERIFICATION-2026-12-14-CLIPBOARD-MEMORY-LIMITS.md) | With 4 KiB pages, three formats required 98,304 bytes even for 15 bytes of input. Limits of 0, 32,768 and 65,536 allowed discovery alone. The last two children reused the full allowance for fewer formats. | The peer observed outcomes and charges. It did not observe the child's failing syscall. |
| [Linux ARM64 capacity](VERIFICATION-2026-12-14-CLIPBOARD-CAPACITY-COSTS.md) and [five other profiles](VERIFICATION-2026-12-15-CLIPBOARD-PLATFORM-COSTS.md) | Five text and five three-format histories per guest filled 32 slots, refused an extra payload, cleared charges and reused slot zero. Both Linux guests reported matching locked totals and zero before fill and after clear. | FreeBSD and OpenBSD on each architecture reported owner charges only for locked bytes. The unavailable counter reads as zero in the CSV. RSS cannot substitute for it. |

AMD64 used TCG emulation, with Debian on Linux. The ARM64 results
came from virtualized guests. These observations preserve the original
platform and build scopes. They cannot establish hardware qualification,
the Ubuntu AMD64 baseline or native Linux release sanitizer acceptance.

## What remains open

- **Production protection and failure evidence.** Qualify the actual
  owner and child on each advertised profile. Preserve the distinction
  between simulated failures and observed OS refusals. Checked process
  settings, mapping flags and regional advice do not by themselves
  demonstrate that a dump excluded the data. The reviewed reports
  contain no such observation. They also cannot establish erasure
  of prior stack, register or library copies.
- **Installed operation.** [#225](https://github.com/gonz0w/fvwm-x/issues/225)
  still needs qualified lock observations and authenticated unlock.
  Preserve installed consumer checks before enabling capture.
- **Additional data paths.** This profile has no clipboard encryption
  key or persistent store. Key ownership, unlock, recovery, migration
  and backend decisions precede any optional persistence work. A future
  key lifecycle needs its own review. Decoding, previews, indexes,
  restore, paste and export were outside this review.
