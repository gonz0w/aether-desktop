# R1 file-manager candidates and archive comparison

[Desktop #81](https://github.com/gonz0w/aether-desktop/issues/81) owns
these eight decisions. On December 26, Cam deferred all eight candidates
for R1. This decision adds no R1 deliverables and does not select any
candidate for a later release. Preserve the [local browser](../../doc/fvwm-file-browser.adoc),
its native controls and the [file-job contract](FILE-JOBS-2026-10-27.md).
An existing operation can meet part of a need without taking on a new
provider, persistent history or a second model.

## R1 dispositions

| Candidate | R1 decision and reason | Evidence required to change it |
| --- | --- | --- |
| Thumbnails and previews | Defer automatic content reads. List and grid use type marks. Merely browsing a directory should not start a decoder per file. | Demonstrate one explicitly requested preview with an isolated decoder, a byte and pixel ceiling, cancellation and eviction. Replace the file while decoding and verify that the old generation never paints. |
| Tabs and dual panes | Defer both. Independent windows already hold distinct locations. Neither a tab's hidden selection nor a second destination has an agreed job owner. | Exercise navigation, simultaneous refresh, focus, hidden selections and a destination change while a job is pending. Closing one view must retire only its own reads. |
| Recursive search | Defer traversal. Keep the literal filter over admitted labels. Its 128-byte query and 4,096-entry projection do not bound a directory tree. | Require a cancellable read worker with depth, time and result caps. Test cycles, permissions, non-UTF-8 names and navigation during a partial result. Keep the [existing metadata baseline](DIRECTORY-BACKEND-EVALUATION-2026-11-02.md). |
| Bulk rename | Defer multi-name plans. Repeating a single rename cannot safely handle swaps, duplicate targets or changes after preview. | Preview literal source and destination identities, check all conflicts again at execution, and show per-item outcomes on cancellation or replacement. Reject unsupported cycles before any write. |
| Archives | Defer. A general extractor would add a second path from untrusted names to filesystem writes. The offline comparison did not establish a production extraction contract. | Require matching positive manifests and refusal outcomes, measured costs and a separate review of destination handling before exposing an action. |
| Devices | Defer device discovery and mount actions. Browsing an already accessible local path grants no mount or eject authority. | Identify a qualified provider and its permission model. Simulate removal after selection and during a job. Handle denied and unavailable providers without autorun or a privileged fallback. |
| Remote locations | Defer. Preserve local path and file URI handling, including refusal of remote authorities. Local identity and rename guarantees cannot be assumed across a network disconnect. | Require a provider-specific identity and credential contract. Test offline navigation, cancellation, redaction and uncertain write completion without automatic replay. |
| Undo | Defer general undo. Keep home Trash restore within its [documented limits](../../doc/fvwm-file-browser.adoc). A partial copy, overwrite or permanent delete has no general inverse. | Require bounded history, identity checks at reversal and an explicit conflict decision. Test external replacement, expired history, interruption and restart. Never delete a replacement to simulate rollback. |

These deferrals preserve the [advanced feature boundary](FILE-MANAGER-PRIMITIVES-2026-10-06.md#deferred-advanced-candidates).
They add no R1 UI, services or other deliverables. The right-hand column
records prerequisites for reconsideration. Any later adoption needs its own
decision and bounded deliverable.

The [native archive comparison](../verification/ARCHIVE-NATIVE-2026-12-26.md)
records the bounded adapter results. The [private destination report](../verification/ARCHIVE-DESTINATION-2026-12-26.md)
records the separate single-writer fixture. Neither establishes production
extraction or shared-directory safety. The frozen workload below remains
available for interpreting those results.

## Frozen archive workload

Start with no archive action and no new dependency. Compare the following
on identical data in a private Linux lab, following the
[library comparison rubric](LIBRARY-EVALUATIONS-2026-10-25.md#required-comparison-rubric).

- Go 1.27.2 standard archive/tar and archive/zip with cgo disabled.
- libarchive13t64 3.7.2-2ubuntu0.9 through a separate native adapter.
  Require matching headers and runtime libraries before execution.
- GNU tar 1.35+dfsg-3ubuntu0.4 in a supervised process for USTAR.
  Record unsupported utility operations. Do not parse printed labels
  as authoritative file identities. No ZIP utility was present in the
  initial lab.

Use uncompressed USTAR and ZIP Store. Include regular files only.
Preserve names, sizes and bytes. Compare ordered SHA-256 manifests,
not container bytes. Do not restore ownership, modes, timestamps or
extended metadata. Use synthetic relative ASCII names for this first
comparison. This restriction applies only to the fixtures. Preserve
native filename bytes in the browser.

1. List without writing. Check ordered names and declared lengths.
   Record whether payload validation was performed separately.
2. Create from the same entries in the same order with fixed metadata.
   Read each output back with an independent reader before crediting it.
3. Extract first into bounded byte sinks and compare content. Test
   destination conflict, no overwrite, cancellation and partial cleanup
   only in a separately scoped private filesystem fixture. Never run
   a utility's unrestricted extraction against hostile input.

Use empty input sets, a small mixed set, 256 tiny files and four 1 MiB
files. Exercise each limit exactly and one over. The
[manifest fixture](../verification/ARCHIVE-MANIFEST-2026-12-26.md) defines the common
policy. Each adapter must also bound encoded input and generated output
to 8 MiB, reject unsupported compression and links before materializing
payloads, and handle truncation, malformed headers, inconsistent sizes
and output errors. Require cancellation and a supervisor deadline even
for a decoder blocked inside one read. Count entries before retaining
them. Never treat a partial result as a successful archive.

The comparison records repeated startup and end-to-end times, CPU,
peak memory, idle work, build and installed closure, licensing, failure
handling and integration effort where available. Unavailable evidence
remains separate.
[Aether](AETHER-DESKTOP-2026-12-18.md) remains the production target.
