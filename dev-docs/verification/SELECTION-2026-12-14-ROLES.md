# Selection roles and evidence map

This reference maps the frozen S01–S16 rows for
[#22](https://github.com/gonz0w/fvwm-x/issues/22) to the participants
present at PR483, `0409027884e4363540d884fc9f2a8610f3da7414`.
The [requirement register](STANDARDS-2026-10-21-PROTOCOL-REQUIREMENTS.md)
defines the individual clauses. The
[frozen role record](SELECTION-2026-11-01-ROLES.json) retains the original
source hashes and evidence bindings. Earlier reports describe the sources and
profiles actually tested. The [current checkpoint](VERIFICATION-2026-12-14-SELECTION.md) records
fresh observations on PR483.

## Core manager, S01–S06

The core owns a separate WM_Sn selection for each X screen. It supplies
TARGETS, TIMESTAMP, VERSION and MULTIPLE. Its
[manager contract](../decisions/MANAGER-SELECTION-2026-11-01.md) describes
ownership, marker completion and error handling.

| Rows | Role and refusal boundary |
| --- | --- |
| S01 | Acquire and confirm the screen's manager selection. An active ownership epoch ends on the matching genuine server clear. |
| S02 | Announce the manager with its timestamp, selection and owner window. |
| S03 | Bound the old-owner wait to ten seconds and refuse a superseding owner. An entered Xlib call still needs a responsive server. |
| S04 | Return the supported target list. Refuse unsupported or inadmissible conversions. |
| S05 | Return the acquisition timestamp and manager version. |
| S06 | Process MULTIPLE in order, mark failed destinations, and confirm the corrected control list. Refuse unsupported targets and control-property overwrite. |

The manager allows one active conversion, 16 queued headers and a one-second
total admission deadline. MULTIPLE permits 128 pairs in 1,024 packed bytes.
The modal continuation scans at most 32 queued events. Expiry or ownership
loss prevents later success publication.
[Manager handoff](VERIFICATION-2026-10-21-MANAGER-HANDOFF.md),
[manager targets](VERIFICATION-2026-10-21-MANAGER-TARGETS.md) and the
[Linux ARM64 shared checkpoint](VERIFICATION-2026-11-01-CONTENT-SHARED.md)
record their distinct source and profile scopes.

## Script and Form, S07–S14

| Rows | Role, targets and refusal boundary |
| --- | --- |
| S07–S08 | Script owns an immutable PRIMARY snapshot with STRING, TARGETS, TIMESTAMP and MULTIPLE. Ownership loss retires the snapshot. STRING preserves up to 32 KiB of selected bytes without claiming UTF-8. |
| S09–S10 | Script text requestors negotiate UTF8_STRING then STRING and correlate complete replies. Malformed metadata or data is refused. Only TARGETS refusal permits legacy guessing. Text rejects embedded NUL and validates UTF-8 when selected. |
| S11 | The private Script owner offers TARGETS, TIMESTAMP, MULTIPLE and queued destination atoms. Metadata reads do not consume messages. Custom-target replies consume the oldest matching message and include its terminating NUL. Invalid or over-budget requests do not consume messages. |
| S12 | Form reads the root CUT_BUFFER0 as a complete STRING/8 property of at most 64 KiB. Invalid or oversized properties are ignored. This role does not own a selection. |
| S13 | Script requestors accept direct or INCR data and require valid lengths, types and a typed empty terminal. Partial data is not returned. |
| S14 | One Script requestor uses a one-second total deadline and bounded servicing. Cancellation and lost peers terminate or time out the request. An entered Xlib call or callback cannot be preempted. |

Requestors cap text or exact wire data at 32 KiB, TARGETS at 256 atoms and
INCR at 4,096 nonempty chunks. Owner MULTIPLE permits 128 pairs and 128 KiB
aggregate output. The private queue holds at most 40 messages, each at most
32 KiB, with a two-second total shutdown grace. The
[Script decision](../decisions/SCRIPT-SELECTION-2026-10-31.md) describes
the full bounds. The [Script manual](../../doc/FvwmScript.adoc) documents
the user-visible behavior. Historical
[Script](VERIFICATION-2026-11-01-SCRIPT-SELECTION.md) and
[shared continuation](VERIFICATION-2026-11-01-CONTENT-SHARED.md) reports
include the original sanitizer failure and its scoped correction.

## Clipboard manager and file participants, S15–S16

S15, CLIPBOARD_MANAGER and SAVE_TARGETS, remains a planned
[clipboard feature](../decisions/CLIPBOARD-PRIMITIVES-2026-10-06.md)
under [#62](https://github.com/gonz0w/fvwm-x/issues/62). The existing
participants do not adopt that manager role. Its competing-owner behavior,
protected lifetime and foreign-client handoff still need feature-specific
acceptance.

S16 covers the opt-in browser's helper and cooperative Form file
participants. The helper owns CLIPBOARD and XdndSelection for file transfers.
It offers `text/uri-list` and, for clipboard use,
`x-special/gnome-copied-files`. It supports TARGETS, TIMESTAMP, MULTIPLE,
direct transfer and INCR. XDND uses versions 3–5 and also supplies
`text/x-xdnd-username` where required. It rejects unsupported targets and
actions, malformed URIs, remote hosts and invalid or stale timestamps.

The [file transfer decision](../decisions/FILE-TRANSFER-2026-10-31.md)
sets the detailed profile. Its limits include 256 references, 256 KiB encoded
URI data, four outgoing conversions, eight MULTIPLE pairs, 16 KiB INCR chunks,
five seconds of inactivity and 30 seconds total transfer time. Accepted
operations require confirmation. [File integration](https://github.com/gonz0w/fvwm-x/issues/67)
uses [typed actions](https://github.com/gonz0w/fvwm-x/issues/65) and
[file jobs](https://github.com/gonz0w/fvwm-x/issues/68). The
[browser manual](../../doc/fvwm-file-browser.adoc) describes the interaction.
The [file transfer report](VERIFICATION-2026-10-31-FILE-TRANSFER.md) records
the source and platform differences and retained failures.

## Configured clipboard capture

The separately configured C1 capture child requests CLIPBOARD TARGETS and
an advertised UTF8_STRING representation. It keeps the original format-8
bytes, including NULs. It refuses unavailable, malformed or refused metadata
and excludes a source advertising `x-kde-passwordManagerHint`. Absence of
that hint does not prove that an item is safe to retain. The observer binds the source to
display, selection, owner, epoch and generation. Only one transfer is active.
Discovery and payload share one second, with at most 4,096 nonempty
INCR chunks per conversion. The observer scans up to 32 queued events
and refuses a token after an incomplete scan.

The configured seam admits 1–4,096 items, at most 32 KiB per item, explicit
encoded, mapped and locked budgets, and a positive lifetime. TARGETS permits
256 packed atoms, including INCR. Unknown or locked state blocks capture and
history access. Installed startup leaves capture off. The
[capture decision](../decisions/CLIPBOARD-CAPTURE-2026-11-02.md),
[clipboard manual](../../doc/fvwm-clipboard.adoc) and
[C1 evidence](VERIFICATION-2026-11-02-CLIPBOARD-CAPTURE.md) describe the
configuration, protections and historical Linux scope. The
[observer report](VERIFICATION-2026-11-02-SELECTION-OBSERVER.md) retains
the original Xvfb failures. The current checkpoint uses Xorg for the
missing-extension case.
