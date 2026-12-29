# R1 protocol evidence, December 27

Desktop #16 tracks the [40 requirements](STANDARDS-2026-10-21-PROTOCOL-REQUIREMENTS.md).
Keep its EWMH 1.5 and ICCCM 2.0 revisions, individual clauses, obligation
levels and parent IDs. This index updates evidence by owner. Each result applies
to its recorded profile. The sections below retain earlier observations
even where a later decision changed the behavior.

## December 29 component disposition

The [release contracts](../decisions/RELEASE-CONTRACTS-2026-10-26.json)
define completion. This reconciliation includes Desktop through #694
(`3cca82a5f`). It supersedes the interim keep-open recommendations.
The [platform decision](../decisions/AETHER-DESKTOP-2026-12-18.md)
selects x86_64 Aether for production. Linux X servers exercise additional
cases. Each linked report identifies its own build and fixture.

### Acceptance by issue

For **#16**, criteria 1 and 2 retain the original clause, obligation and
parent of every ID. #18 owns R and W, #22 owns S. The [related R1
contracts](#related-r1-contracts) assign RandR, startup, notifications
and embedding to their existing owners. For criteria 3 and 4 the table
below and its linked observations complete the register. Twenty root
and window rows and fifteen selection rows have scoped evidence. Four
optional window rows and one conditional selection row are excluded
with reasons. No whole-standard claim follows.

For **#18**, the five criteria resolve as follows.

1. The 24 frozen rows include partial struts and fullscreen monitor
   selection. The four excluded rows remain outside R1.
2. The [family map](#advertised-families) and row evidence retain fixes
   including initial empty publication, independent visibility bits and
   Restart order. No unresolved implementation failure emerged from
   this reconciliation.
3. Independent clients read typed properties, compare server state and
   observe request effects, invalid inputs and client loss. Counts alone
   cannot establish behavior.
4. Installed Aether diagnostics cover selected cases across all twenty
   adopted rows. Translated geometry uses X pixels. Later state changes
   establish processing order for the desktop and fullscreen cases.
   The additional Linux cases and pending release checks stay distinct.
5. The table records the disposition of each row. The
   [fvwm3 manual](../../doc/fvwm3_manpage_source.adoc) now identifies
   both adopted revisions, unadvertised hints, focus offers and WM_STATE.
   The combined man page rendered with Asciidoctor 2.0.23 and mandoc.
   Installed help remains with #43.

### Final row register

| IDs | Independent result or reason for exclusion |
| --- | --- |
| R01, R02 | [Inventory](#earlier-independent-checks) and [family observations](#advertised-families) cover the two Linux profiles. [Installed XCB](XCB-16-2026-12-27.md) sampled five atoms. Exact shipped inventory remains a release check. |
| R03, R04 | [Installed Restart](#installed-restart-ownership-and-order) checked the child, self-reference, name and destruction of the old check window. [Foreign ownership](#restart-order-and-ownership) was exercised separately. |
| R05, R06 | [Restart](#installed-restart-ownership-and-order) retained initial map order while the frame tree showed reverse stacking. [Additional clients](#earlier-independent-checks) cover removal and transients. |
| R07, R08, R12 | [Desktop requests](XCB-DESKTOPS-2026-12-28.md) grew the count, switched desktops, refused current and occupied removal and accepted empty removal. [Application requests](#listed-desktops-under-18) require a listed desktop. |
| R09, R10 | [Publication repair](VERIFICATION-2026-10-21-DESKTOP-PUBLICATION.md) and [installed geometry](XCB-GEOMETRY-2026-12-28.md) cover startup and per-desktop viewport and work rectangles. |
| R11, W06, W07 | [Installed reservations](XCB-WORKAREAS-2026-12-29.md) showed partial precedence, updates, fallback and removal. [Partial struts](EWMH-PARTIAL-2026-12-27.md) adds malformed input and output changes. |
| W01 | [Translated client and frame coordinates](XCB-GEOMETRY-2026-12-28.md) agreed with all four extents. |
| W02, W05, W09, W10 | Unselected and absent from the [tested inventory](#earlier-independent-checks). Frame estimates, user time including the alternate window, ping and sync requests receive no implementation credit. |
| W03, W08 | [Request validation](#shared-request-checkpoint-through-655) and [multiple outputs](EWMH-FULLSCREEN-2026-12-27.md) cover invalid and stale targets, spans and loss. [Installed fullscreen](XCB-FULLSCREEN-2026-12-29.md) restored geometry. Unchanged indices alone cannot distinguish refusal from normalization. |
| W04 | [Configured activation](XCB-DEFAULTS-2026-12-28.md) rejected an older application request and accepted the pager and legacy zero-time requests. |
| W11, W12 | [Installed lifecycle](XCB-LIFECYCLE-2026-12-29.md) verified the timestamp comparison and iconify/remap transitions. [Other input models and withdrawal](EWMH-FULLSCREEN-2026-12-27.md) have separate Linux evidence. |
| S01, S02, S03, S04, S05, S06 | [Manager peers](#desktop-22) observed ownership, replacement and ordered conversion replies including failed pairs. |
| S07, S08, S09, S10, S11 | [Script peers](#desktop-22) checked PRIMARY and bounded transfers. |
| S12 | [Form paste](#desktop-22) checked cut-buffer input and recovery from invalid properties. |
| S13, S14 | [Script requestors and shared transport](#desktop-22) exercised direct and incremental receipt, cancellation and peer loss. |
| S15 | Conditional clipboard persistence handoff excluded because R1 adopts no such manager role. History and protection remain with #62 and #74. |
| S16 | [File helper](#desktop-22) covered XDND endpoints 3 and 5 for the opt-in role. |

### Shared release checkpoint

At the integrated installed candidate, #52 and #79 with #5 must pin the
actual manager, X.Org, configuration and installed consumers. Compare
the complete ATOM/32 supported set against that build's selected
features. Reconcile each difference with the family map. Exercise
affected request, focus, withdrawal, destruction and selection paths
together on the shipped profile. Keep installed topology with #19 and
physical output changes with #222. Record failures against the affected
owner before release. No diagnostic result qualifies stock, timing or
physical hardware. These gates remain pending. There is no separate
R01 guest in this reconciliation.

## Desktop #18

### Installed Aether observations

The first table records the initial fixtures. The dated extensions below
add cases to those results.

The [XCB diagnostic](XCB-16-2026-12-27.md) checked both terminals
on the frozen offline package with a separate diagnostic terminal.
The existing XCB connections supplied independent server replies
before and after a click changed focus and stacking.

The [geometry extension](XCB-GEOMETRY-2026-12-28.md) repeated those
six checks and added four comparisons on each focused terminal.
The markers record pass or fail for each comparison. They do not
preserve raw property values.

| Rows | Installed evidence and remaining scope |
| --- | --- |
| R01, R02 | Five selected atoms appeared in an ATOM/32 list. The full inventory and each advertised behavior still need their own checks. |
| R03, R04 | The WINDOW/32 check identified a direct child of the root. The child pointed to itself and published the UTF8_STRING name FVWM3. Stale ownership and restart remain separate. |
| R05 | Each snapshot found exactly the two named terminals including the querying client. This establishes membership only. Mapping order needs a separate observation of initial maps. |
| R06 | In both snapshots the stacking list contained the two clients in the order of their frames in the root tree. Layers, transients and withdrawal remain separate. |
| R07, R12 | Desktop count was within the observer's 1–16 range and the current index was below it. No count change or occupied shrink (R08) was attempted. |
| R09 | Virtual dimensions were positive multiples of the X root dimensions. Exactly one viewport pair per desktop kept the whole screen inside the virtual desktop. |
| R10, R11 | Every desktop had one work rectangle at (0, 0) matching the root dimensions. Reservations and strut changes remain untested here. |
| W01 | Each client's four CARDINAL/32 frame extents matched the server geometry of the client and its enclosing frame. Translations to frame and root agreed. |
| W04 | The [first trial](XCB-ACTIVATION-2026-12-28.md) did not confirm timed activation. With [embedded defaults](XCB-DEFAULTS-2026-12-28.md), both terminals confirmed a timed application activation, refusal of an older application request, acceptance of a pager request with that same older timestamp and zero-time requests in both directions. |

#### Installed focus offer and lifecycle

The [December 29 lifecycle check](XCB-LIFECYCLE-2026-12-29.md) adds
W11 and W12 observations for the two XCB terminals. After peer activation,
the observer received a nonzero WM_TAKE_FOCUS offer no earlier than F8,
with X input focus and active-window publication in agreement. It
observed IconicState and an unmapped client, then NormalState and a
viewable client after remapping. Both original client IDs remained in
order and the observer regained focus. This covers one input model.
Other models, withdrawal, icon window identity and destruction remain
separate. The strip records only the timestamp comparison.

#### Installed fullscreen selection

The [December 29 fullscreen check](XCB-FULLSCREEN-2026-12-29.md)
covered W08 and one W03 invalid index on a single monitor. The client
selected index zero for all four edges, sent an out-of-range top index
and then entered fullscreen. The later state change established request
ordering. All four indices remained zero. This observes the published
result without distinguishing rejection from normalization. The client
filled the root with zero frame extents. Exit restored geometry, extents
and focus while retaining the valid monitor selection. Multiple outputs
and monitor loss remain separate.

#### Installed panel reservations

The [December 29 work-area check](XCB-WORKAREAS-2026-12-29.md)
covered R11, W06 and W07 on one root and one desktop. A temporarily
sticky terminal reserved 12 pixels at the top. A partial reservation
took precedence at 24 pixels and then 20. Removing it exposed the
updated 16-pixel legacy reservation. Removing that property restored
the full rectangle. Both terminals returned to their starting desktop
and the observer cleared its temporary sticky state. This measures the
published work area. Internal placement, physical output changes and
multi-monitor spans remain separate.

#### Installed desktop requests

The [December 29 two-terminal run](XCB-DESKTOPS-2026-12-28.md)
extended R07, R08 and R12. The count grew from one to two and the
current desktop changed from zero to one. The count stayed at two
after requests to remove the current desktop and, separately, a
desktop occupied by the peer. Each check used a later state change
to confirm request ordering. Once empty and inactive, desktop one
could be removed. Both clients and the current desktop ended on zero.
Array lengths returned to two viewport and four work-area elements.
This fixture leaves reserved edges and broader topologies open.

#### Installed Restart ownership and order

The table above describes the earlier snapshots. The retained `f0157806` pair
adds an F8 observation before and after Restart for R01–R06. Its
[result record](RESTART-OWNERSHIP-2026-12-28/result.json) and captures
show the [first](RESTART-OWNERSHIP-2026-12-28/before.png) and
[second](RESTART-OWNERSHIP-2026-12-28/after.png) samples. Each sample
checked the selected supported atoms and a manager check window directly
under the root, with a self-reference and UTF8_STRING name `FVWM3`.
The observer subscribed to the original check window and counted exactly
one matching DestroyNotify by the second sample. It also compared the
observed initial maps with the client list and reverse stacking against
the root frame tree before and after Restart. The
[snapshot checks](https://github.com/gonz0w/Aether/blob/b312ad3cd8ca4c1766a048ff7912ef2ce35966e7/userland/experiments/x11/terminal-ewmh.h#L101-L127)
and [two-phase observer](https://github.com/gonz0w/Aether/blob/b312ad3cd8ca4c1766a048ff7912ef2ce35966e7/userland/experiments/x11/terminal-restart.h#L114-L195)
define these checks. The frames do not encode the supporting window ID
or prove who created it. Foreign marker recovery and full advertised
behavior remain separate checks.

To read the saved 800×600 RGB frames, start at pixel (96, 384).
The 18 squares are 16 pixels wide at 20-pixel intervals. Between the
two end markers the first eight bits record the baseline. The second
eight become active after Restart. Bit 4 of each byte checks manager
identity. Bit 7 of the first byte includes successful subscription.
Bit 6 of the second byte requires exactly one matching destruction.
Bits are numbered from zero. The [XID decoder](https://github.com/gonz0w/Aether/blob/b312ad3cd8ca4c1766a048ff7912ef2ce35966e7/tests/desktop_vm/restart.py#L64-L86)
reads the two rows beginning at (96, 408) and (96, 424). The second
frame retains the first row. Both rows agree on the two client IDs,
their published order and their reversed stack.

For R05 and R06, the [earlier comparison](RESTART-RECONCILIATION-2026-12-28.md)
retains the extended deadline and failed current-limit attempts. The
[optimized offline pair](RESTART-BUDGET-2026-12-28.md) confirmed initial
mapping order, reverse stacking and both properties after F9 within
1,500 ticks, followed by normal Quit. This covers two personal Slate
terminals on one root. Other topologies and layers remain separate.

The frozen manager dispatches accepted requests through
[`EWMHActivateWindowFunc`](../../fvwm/ewmh_events.c).
[ConfigFvwmDefaults](../../fvwm/ConfigFvwmDefaults) defines it.
[Startup](../../fvwm/fvwm3.c) now checks that function before overrides.
The earlier visible package lacked the defaults. [The Slate reader](../../fvwm/read.c)
now supplies a separate stream for them. The diagnostic also changed.
The two runs cannot establish a sole cause. On the corrected pair,
acceptance required three consecutive matches of server focus and
active publication. Refusal required 32 uninterrupted samples with
the peer still active. These are bounded observations on two clients.

### Earlier independent checks

| Rows | Observation and limit |
| --- | --- |
| R01, R02 | The independent client read 63 distinct ATOM/32 names with iconv and 58 without it. See the [family evidence](#advertised-families) for behavior and limits. |
| R03, R04 | XQueryTree found the check window directly under the screen root. Its WINDOW/32 property pointed back to itself and its UTF8_STRING name was FVWM3. The [restart check](#restart-order-and-ownership) also replaced a foreign marker. |
| R05, R06 | Three clients retained mapping order 1, 2, 3 after raising the first. Root frame order and the stacking list both became 2, 3, 1. Destruction removed the client from both lists. See the [restart checkpoint](#restart-order-and-ownership) for multiple layers and a transient. |
| R07, R08, R09, R10, R12 | [Desktop publication](VERIFICATION-2026-10-21-DESKTOP-PUBLICATION.md) covers growth, refused occupied shrink and large desktop counts. The inventory checked current range, positive geometry, a viewport pair and a positive work rectangle per desktop on startup. |
| R11, W06, W07 | [Legacy work areas](VERIFICATION-2026-10-21-WORKAREA.md) and [partial struts](EWMH-PARTIAL-2026-12-27.md) cover edge reservations, precedence, invalid replacements and dummy output changes. Physical hotplug remains open. |
| W01 | The inventory measured edges 7/7/26/7 then 2/2/2/2 against translated coordinates on three restyled clients. |
| W02, W05, W09, W10 | Unselected. The inventory found no frame estimate request, user time or alternate window, ping or sync request. Absence gives no implementation credit. |
| W03, W04, W11 | [Activation and state](EWMH-FULLSCREEN-2026-12-27.md) covers selected malformed requests, X focus and timestamped offers across four input models. The [later time check](#activation-time) distinguishes application and pager requests. |
| W08, W12 | [Fullscreen and lifecycle](EWMH-FULLSCREEN-2026-12-27.md) covers monitor selection and loss on the tested layout, Normal/Iconic transitions, remapping and restart adoption. |

## Advertised families

This is the R1 disposition of the 24 root and window rows for Linux
testing. The [register](STANDARDS-2026-10-21-PROTOCOL-REQUIREMENTS.md)
owns the clauses and obligation levels. The four unselected rows in
the table above remain unadvertised. The other 20 have scoped evidence.
See the [final register](#final-row-register) for the combined disposition. The [installed observations](#installed-aether-observations)
cover a subset on x86_64 Aether under #52. Physical output checks
under #222 remain open. The earlier [Slate pair](SLATE-RESTORE-2026-12-27.md)
predates these changes.

| Family | Independent observation or retained limit |
| --- | --- |
| Root properties | [Owner and order](#restart-order-and-ownership), [desktop requests](#r02-desktop-requests-under-18), [listed desktops](#listed-desktops-under-18) and [panel reservations](EWMH-PARTIAL-2026-12-27.md). [Desktop name assembly](VERIFICATION-2026-10-19-EWMH-PUBLICATION.md) used controlled conversions. |
| Window requests | [Close delivery](#r02-and-w03-close-delivery-under-18), [geometry and stacking](#geometry-and-stacking-under-18), [interactive cancellation](#interactive-move-and-resize-under-18), [activation](#activation-time) and [fullscreen monitors](EWMH-FULLSCREEN-2026-12-27.md). |
| Window states | [Stacking aliases](#r02-stacking-aliases-under-18), [maximize axes](#r02-independent-maximize-axes-under-18), [pager and taskbar](#r02-independent-visibility-under-18), [dialogs and other states](#r02-dialogs-and-other-states-under-18). The application owns modal input blocking. |
| Actions and types | [Ten actions](#r02-allowed-actions-under-18), [seven types](#r02-window-types-under-18) and [post-map reports](#client-properties-after-mapping). PID is a hint, with no process identity guarantee. |
| Names and icons | [Profile selection](#client-title-profiles-and-shared-interaction-checkpoint), [icon name fallback](#icon-name-deletion), [icon geometry](#client-properties-after-mapping) and [icon records](VERIFICATION-2026-10-20-EWMH-ICON-RETENTION.md). |
| KDE extensions | [Tray removal and frame edges](#r02-kde-properties-under-18) cover the three legacy names independently of the modern tray service. |

## Activation time

On #663 an older request from either an application or a pager moved
focus to window 4194306. Cam selected refusal for applications only.
The corrected Linux arm64 Xvfb test used X time 927713575 after a
newer request at 927714578. Application source 1 left X input focus
and the published active window at 4194305. The same old time from
pager source 2 after 927714779 selected 4194306. A zero-time application
request restored the sentinel. The four focus models, invalid format
and source, dead target and restart checks passed.

The comparison covers timed activation requests in this manager
process, not arbitrary user input. Times ahead of the latest observed
server event do not advance the reference. The half-wrap horizon
and unavailable clock preserve compatibility. This does not implement
the unselected user-time protocol. Run `meson test -C out property-policy
ewmh-focus-linux` with live X enabled. Both passed. The manager and
focus script SHA-256 prefixes are 7e9f96292785 and b7c49d913b3a.

## Desktop #22

The [role map](SELECTION-2026-12-14-ROLES.md) and
[acceptance](VERIFICATION-2026-12-14-SELECTION.md) retain the exact
participants, bounds and peer checks.

| Rows | Adopted scope |
| --- | --- |
| S01, S02, S03 | Per-screen manager ownership, MANAGER announcement and bounded replacement on two screens. |
| S04, S05, S06 | Manager TARGETS, TIMESTAMP, VERSION and ordered MULTIPLE with failed pairs marked. |
| S07, S08, S09, S10, S11 | Script PRIMARY ownership, correlated text replies and bounded private peer transfers. |
| S12 | Form reads a bounded STRING/8 cut buffer. |
| S13, S14 | Script requestors use bounded direct and incremental receipt, including cancellation and silent peers. |
| S15 | No clipboard manager persistence handoff adopted. Keep history and protection under #62 and #74. |
| S16 | Opt-in file helper XDND versions 3–5 with endpoint tests at 3 and 5. Client toolkit roles stay separate. |

## Related R1 contracts

- [RandR 1.5, #19](MONITOR-2026-12-27.md) retains M01–M12 separately.
  Keep physical evidence under #222 and installed acceptance on Aether.
- [Startup notification, #56 and #67](VERIFICATION-2026-10-28-STARTUP-NOTIFICATION.md)
  scopes Desktop Entry launch feedback to the tested startup path.
- [Notifications, #76](VERIFICATION-2026-10-30-NOTIFICATION-ACCEPTANCE.md)
  limits the optional server to its documented subset.
- [Embedding](VERIFICATION-2026-10-30-XEMBED-TRAY.md) and
  [tray acceptance, #78](VERIFICATION-2026-10-30-TRAY-COMPLETION.md)
  cover the selected XEmbed and System Tray roles.

## R02 follow-up for names under #18

The earlier table comparison accepted a transposed property name. On
Linux arm64 Xvfb the independent check against
[EWMH 5.4](https://specifications.freedesktop.org/wm/latest/ar01s05.html)
failed on the pre-change manager. It advertised `_NET_WM_ICON_VISIBLE_NAME`.
No project consumer required that spelling. The manager now uses
`_NET_WM_VISIBLE_ICON_NAME` for both setting and deleting the property.
FVWM configuration and module messages are unchanged.

With the same Linux features as below, set `-Dlive-x-tests=true` and
run `meson test -C "$OUT" ewmh-inventory-xvfb` for each iconv selection.
The original build omitted the opt-in test registration. Reconfiguring
both directories enabled it. Both passed.

| iconv | fvwm3 SHA-256 prefix | Result |
| --- | --- | --- |
| enabled | `b86252f4851d7913` | 63 names. Setting the client icon name to first and then second produced label-first and label-second as UTF8_STRING/8 with IconTitleFormat label-%i. |
| disabled | `08006e36df61e275` | 59 names. The desktop names, icon name and two visible names are absent. The check window still publishes its own name. |

The observations cover advertisement and replacement. Deletion was
reviewed in source only. Keep other families and aliases open. The
standalone source fragment lacked a manpage header. Rendering its
parent fvwm3.adoc passed. The earlier report and counts below describe
the earlier binaries. For the current direct invocation below append
`--without-iconv` when iconv is disabled.

## R02 stacking aliases under #18

With `EWMHUseStackingOrderHints` enabled, one `_NET_WM_STATE` toggle
containing both `_NET_WM_STATE_ABOVE` and `_NET_WM_STATE_STAYS_ON_TOP`
applied the same action twice. The [independent client observations](EWMH-STACKING-ALIASES-2026-12-27.json)
show both names absent after the paired toggle on Desktop `2e8cd5e25`.
Either name alone and the identical atom twice worked.

The dispatcher now invokes a shared state handler once per message.
A following request changes SKIP_TASKBAR on a second window. Waiting
for that later publication avoids accepting a transient change from
the first action. On Linux arm64 Xvfb all 12 on/off observations
passed after incremental compilation. These cover either spelling,
a repeated atom, both alias orders and a distinct second action.
The latter toggled both the stacking state and SKIP_TASKBAR.

Run the inventory command below with `--without-iconv` for this
minimal profile. The first invocation omitted that flag and stopped at
the name count. With the flag, the initial style ignored stacking
requests. The test now explicitly selects stacking hints. The final
before and after runs used the same test and module. Only the manager
changed. These results concern state publication. Physical stacking
across monitors, other state families and installed Aether acceptance
remain separate.

## R02 independent maximize axes under #18

The [request and restart observations](EWMH-MAXIMIZE-2026-12-27.json)
compare both horizontal spellings and vertical maximization with the
actual outer frame. Use the inventory command below with
`--without-iconv` on the minimal profile. A later state change on a
second window marks the end of each request.

On 44666fbff a horizontal request gave an 800×124 frame on an 800×600
screen but published both axes. Adding vertical left the height at 124.
Removing horizontal cleared both states. The corrected handler applies
the request to the saved axes once, through the command engine.
Only the EWMH request restores removed axes from normal geometry.

All 12 client observations passed after the first correction. Additional
controls found restart reapplying a stale vertical hint to saved
horizontal geometry. A temporary diagnostic in the isolated lab
confirmed 800×124 and mask 1 at save, match and adoption before another
maximize command. A matched session now honors the explicit axes.
The optional last geometry field leaves older records readable.

The next run preserved horizontal state. Its final restore compared
a temporary border-only frame with the original title and borders.
The 200×120 client implies 204×124 and 214×153 respectively. The
fixture now loads the same style on restart. The final manager passed
all 12 requests, 12 stacking checks and 10 native command, fullscreen,
restart and restore observations. The manual rendered without warnings.
Installed Aether, different decorations across restart and physical
multi-monitor qualification remain open.

## R02 visibility requests under #18

Six of the [13 observations](EWMH-SKIP-2026-12-27.json) failed on
8496ed969. Reuse the #646 binaries. To reproduce, insert the recorded
lines before the specified line in a test copy of the inventory,
preserving a newline after each line. Run the command below with
`--without-iconv`. Each action waits for a later SKIP_TASKBAR update on
a second window. The failure concerns the target's published state.

| Request | Expected | Observed |
| --- | --- | --- |
| Add only SKIP_PAGER or SKIP_TASKBAR | Requested state only | Both |
| Toggle both from clear, either order | Both | Neither |
| Remove one after adding both | Other state only | Neither |

Both handlers read and write the same WindowListSkip flag. The second
toggle undoes the first. This also affects the default WindowList,
palette eligibility and workspace placement. FvwmPager and FvwmIconMan
consume the flag when configured to honor the skip list. These consumer
effects follow from source inspection. The test measured X properties
only. Keep explicit WindowListSkip rules and module options usable.
Separate the two protocol states and verify initial hints, live changes,
paired toggles, style changes, module delivery and restart before
claiming support. Keep this row open.

## R02 independent visibility under #18

Cam retained the default WindowList, palette and placement exclusion
when **either** application hint is set. The two live bits are separate
from WindowListSkip and the hints restored on withdrawal. An explicit
skip style applies to both lists. The existing native configuration
packet carries the two bits in window flags. Their measured size was
48 bytes before and after on Linux arm64. Perl metadata already treats
window flags as one opaque field and exposes no individual flag names.

All [13 client checks and seven module observations](EWMH-VISIBILITY-2026-12-27.json)
passed on Xvfb. Initial taskbar-only state, style masking, fullscreen,
restart and normal restore passed. The test now changes its witness
from its actual state after an earlier stale read. Fullscreen exit
previously republished initial hints and lost a live pager request.
It now publishes current state while the client remains managed.

Run `meson test -C "$OUT" ewmh-visibility-xvfb ewmh-inventory-xvfb`
with live X tests enabled. Both registered tests passed. The first
module fixture exceeded its root traversal bound, then expected the
wrong pager name. The observer uses the managed client list and sets
the desk label. The initial target was missing the identity fields
IconMan requires. The final client supplies resource, class, title
and icon name before mapping. With UseSkipList and UseWinList enabled,
the pager miniature moved out of view for a pager skip. IconMan's
target button disappeared for a taskbar skip. The reverse transitions
restored each. Both responded to paired toggles in either order.

The style flags, MFL event flags and palette guard tests passed.
All four affected manuals rendered. WindowList and placement use
the same union predicate verified for palette eligibility. Their
individual user flows and installed Aether still need qualification.

## R02 dialogs and other states under #18

[The initial transient](EWMH-DIALOGS-2026-12-27.json) on 1d11465b5
still reported MODAL after remove and toggle requests. A live add
on a window without a transient parent had no effect. The client
message branches did nothing. See [EWMH 1.5 section 5.4](https://specifications.freedesktop.org/wm/1.5/ar01s05.html)
for parent and window group scope. Cam chose application-owned input
blocking. The manager tracks the state, preserves the original hint
for withdrawal and keeps existing initial transient focus policy.

The corrected inventory passed on the minimal Linux arm64 profile.
It checked both initial forms, repeated removes and adds, a toggle,
a group add and input focus on a separate witness after each live
change. The group state survived fullscreen, restart and restore.
No application input enforcement or Motif behavior was tested.

The same client exercised 20 additional observations. A lowered
window stayed below the witness after Raise while BELOW was set.
STICKY followed the all-desktops value and reverted to desktop zero.
Shading reduced the outer height from 143 to 23 pixels and restored
it. HIDDEN followed Iconify on and off with ICCCM WM_STATE 3 and 1.
This verifies the tested publications and geometry. Other layers,
scrolling, installed Aether and physical qualification remain open.

## R02 allowed actions under #18

[Four stale lists](EWMH-ACTIONS-2026-12-27.json) on a3a30d612 still
included Close, Minimize, both maximize axes or Fullscreen after the
corresponding permissions changed. FixedSize and FixedPosition alone
already refreshed the list. The same inventory now checks all ten
advertised action names and ATOM/32 values on initial mapping and
after twelve style transitions. Each UpdateStyles precedes an MFL
echo before the property read. All 13 observations passed after
rebuilding the manager with the additional style change checks.

The existing update path also broadcasts the configuration packet
with freshly computed action flags. This was verified by source
inspection. The observation checks client publication on the minimal
Linux Xvfb profile. It does not qualify individual module controls,
all permission combinations or installed Aether.

## R02 window types under #18

On Linux arm64 Xvfb the inventory mapped eight clients in sequence.
NORMAL before DOCK and DIALOG before TOOLBAR both kept the ordinary
frame and actions. This distinguishes the fallback from the first
choice without claiming a visual distinction between NORMAL and DIALOG.
After an unknown first atom, DOCK won over NORMAL. DOCK and DESKTOP
published sticky and both skip hints and omitted minimize and both
maximize actions. TOOLBAR kept those actions. MENU skipped both lists
without becoming sticky. NOTIFICATION before NORMAL became viewable
directly under the root outside the client list. A CARDINAL carrying
DOCK behaved like an ordinary window. Each removal cleared membership.

The #650 manager and FvwmMFL from the visibility lab passed the shared
Meson checkpoint with this inventory, ewmh-visibility-xvfb, style-flags,
mfl-event-flags and action-palette-snapshots. Five passed, none skipped.
The inventory SHA-256 was
`7afd9e83c4d5327cd0f1b0eb3445ea2590f6f059d4faf29803773543d1d0885c`.
No installed Aether or physical monitor coverage is inferred.

## R02 KDE properties under #18

The [legacy tray probe](VERIFICATION-2026-10-19-EWMH-TRAY.md) exercises
the membership helpers directly. With #651 the live inventory mapped
three clients with WINDOW, CARDINAL and WINDOW markers for
`_KDE_NET_WM_SYSTEM_TRAY_WINDOW_FOR`. The root list contained only
the first and third clients, in order. Destruction removed the first
from the ordinary client list, but the five-second wait for only the
third ID in `_KDE_NET_SYSTEM_TRAY_WINDOWS` expired.

HandleUnmapNotify consumed the queued DestroyNotify and reported
only an unmap to the tray. Forwarding that destruction to the existing
tray cleanup leaves ordinary withdrawals and dispatch order intact.
After incremental Linux arm64 compilation, the same Xvfb inventory
saw membership counts 1, 1, 2, 1, 1, 0 with the expected identities
and a typed empty final snapshot. It also compared all four CARDINAL
edges in `_KDE_NET_WM_FRAME_STRUT` and `_NET_FRAME_EXTENTS` against
translated geometry on three clients before and after restyling.

Inventory SHA-256 for both runs
`1864f393e5c77cedd7c66e310c115332d1f83d5027c0e94217a744cec5fe3695`.
Manager SHA-256 before
`0f8635c2795961873eb99d234ca9a4723665afa16d35c8ae01af083a72e57b9e`
and after
`f7fd4a30881df409ad9f36f7b57f8763b5b5494d9792b5c7473aa1bc68a79b4f`.
The legacy list is separate from the #78 tray service.

## R02 and W03 Close delivery under #18

On #652 both format 8 and format 16 `_NET_CLOSE_WINDOW` requests
delivered WM_DELETE_WINDOW to a disposable client. The client stayed
alive and recorded the WM_PROTOCOLS messages. A subsequent state
change on a second window established ordering before every sample.

Only format 32 messages now reach either EWMH action table. Known
malformed requests are consumed. Unrelated messages retain their
existing route. In the same Linux arm64 Xvfb inventory, neither invalid
format delivered a message. Format 32 delivered none under !Closable
and exactly one under Closable. This exercises the window table.
Root geometry and viewport checks follow separately.

Inventory SHA-256 `0aeec0b5e1ec99ccce85e5d1a8c1b35a78a35970722734b0029c7336574acd84`.
Manager changed from `f7fd4a30881d` to `e876c45f370b`.

## R02 desktop requests under #18

All 16 ordered Xvfb requests passed on the #653 Linux arm64 manager.
A request for two horizontal pages published 1600 by 600. Advancing
the viewport by 800 moved the client frame left by exactly 800 pixels.
Format 8 and 16 requests to reset the viewport left both the published
position and the frame unchanged. Format 32 returned the frame to
its original coordinates. The client restored the original page size.

The root accepted two desktops, current desktop 1 and return to 0.
The window published desktop 1, then 0. Both the standard all-desktops
value and the legacy -2 request published 0xffffffff. Moving back to
desktop 0 cleared each. The final count returned to one. A state request
on another window established order before each sample. This checks
one screen and representable desktop IDs only.

Inventory SHA-256 `0ed4c9774fbbe7594efa3f0ba91c344ff39d6c4676f76cb0f528bfefe09f3431`.

## W03 application desktop limits under #18

With 301 desktops on one Xvfb screen, all six ordinary clients on
#654 started on 0. Moves to 1, 255, 256 and 300 then succeeded.
A move to 1024 published that ID on the window while the root still
reported only 301 desktops. The first correction prevented that move,
but initial hints were still lost. The policy test and manual render
passed. Both failed inventories remain recorded below.

The second style lookup clears the temporary style. The final monitor
assignment also moves the client to the current desk. Resolving the
cached hint at that assignment preserves placement precedence and uses
the selected monitor's published count. A live move checks publication
capacity before it can clear stickiness. The same eight-case inventory
then passed on Linux arm64 with the following observations.

| Requested ID | Initial desk | After live request |
| --- | --- | --- |
| 1, 255, 256, 300 | Each requested desk | Each requested desk |
| 1024 | 0 | 0 |
| 1 with StartsOnDesk 2 and SkipMapping | 2 | 1 |
| 1 with EWMHIgnoreStateHints | 0 | 1 |
| 301, observational only | 0 | 301 with count 302 |

Desktop 0 stayed current at adoption. The last row retains existing
implicit growth on a live move. The [later decision](#listed-desktops-under-18) supersedes this observation.
The ordinary FVWM commands, later monitor reassignment and capture
are outside this test.

| Run | Manager SHA-256 prefix | Inventory SHA-256 prefix | Outcome |
| --- | --- | --- | --- |
| bounds | e876c45f370b | 927948dc0bd1 | Initial and oversized requests failed |
| boundsfixed | a82496c4f6ed | 455ab554acb6 | Initial requests failed |
| finalmonitor | 11c4fb2bf5d9 | 455ab554acb6 | Listed IDs and capacity controls passed |

## Shared request checkpoint through #655

The [client observations and binary identities](EWMH-REQUESTS-2026-12-27.json)
preserve the malformed Close reproduction, both desktop-limit failures
and their corrections. The #655 manager and FvwmMFL match the
finalmonitor inventory byte for byte. On the same Linux arm64 profile
without iconv, four additional Xvfb groups passed.

- `ewmh_focus_live.py` checked four focus models, invalid activation,
  iconification, withdrawal, remapping, recovery after a dead request
  and four surviving clients after restart.
- `desktop_publication_live.py` passed count, current and arrays.
  Occupied and current desktop shrink requests were refused. A real
  client's desktop matched the root request. Publication recovered
  after oversized configured state.

All four groups recorded zero exit statuses for Xvfb and the manager.
The inventory covers listed placement on one screen. Later ownership
changes, group and transient placement, implicit growth, pointer-driven
move and resize, other remaining advertised properties and installed
Aether qualification remain open.

## Listed desktops under #18

Cam chose listed desktops only for ordinary window requests. This
supersedes the pending decision in the #655 observations below. The
live handler now uses the same index check as initial placement before
changing stickiness. Neither path requests growth for an ordinary ID.

On Linux arm64 Xvfb the eight placement cases passed. With IDs 0–300
listed, the initial request for 301 stayed on 0. Eight ordered changes
also passed. Moving from 1 to 301 retained 1 and the count of 301.
The same refusal retained the all-desktops value. A separate count
request published 302 desktops, after which moving to 301 succeeded.
Returning to 0 allowed the count to shrink. Both existing sticky
sentinels still passed. The fvwm3 manual rendered without diagnostics.

Manager SHA-256 `61c53db149482aa065afbec6950c23ab6d25b015d3f86048f91f380ff0104056`.
Inventory SHA-256 `d037f42c6bcaa8b14fc5f76c9b4d5447a15b246134d65a9d4cd8b6c08834c71b`.
One virtual screen only.

## Geometry and stacking under #18

The [EWMH 1.5 request fields](https://specifications.freedesktop.org/wm/1.5/ar01s04.html)
are checked against actual frame coordinates, client dimensions and
XQueryTree order after a second client confirms dispatch. On #657,
a static width-only resize moved the client from x=130 to 145. Width
65537 became 1 and x=65600 became 64. Invalid gravity and source
changed dimensions. The root stacking property missed a relative
restack. An invalid source and a self-sibling also moved the client.

Validate selected fields before narrowing to X configure values. Keep
the client origin on omitted static axes. Reject invalid sibling
requests before dispatch and update the root order after a same-layer
sibling change. All ten geometry and eight stacking observations passed
after incremental compilation on Linux arm64 Xvfb. The corrected test
adds negative size, negative overflow, invalid mode and no sibling.
Only one layer and one screen were exercised.

| Run | Manager SHA-256 prefix | Inventory SHA-256 prefix |
| --- | --- | --- |
| geom, failed | 61c53db14948 | f9f5319b3655 |
| geomfixed, passed | eb39206a9cec | e42864331070 |

## Interactive move and resize under #18

Cam selected live movement and resizing for application drags so the
server can receive [EWMH 1.5 section 4.3](https://specifications.freedesktop.org/wm/1.5/ar01s04.html)
cancellation while the pointer is grabbed. Commands and bindings retain
their settings. The shared command context copies the initiating message
before the resize warp. The interaction checks for a matching window,
atom, format, direction and source without recursively dispatching
events. Cancellation uses the existing abort cleanup. A shaded window
cannot start a live application resize.

After correcting the fixture's pointer tuple, the #658 manager moved
the frame but held the pointer past the three-second cancellation
deadline even with opaque settings. Under OpaqueMoveSize 0 and
ResizeOutline, the corrected manager moved the frame from 103,94 to
312,237 and resized it from 214 by 153 to 250 by 184 in separate
operations. A cancellation targeting the other window left each grab
active. The matching request released it, restored the original frame
and allowed the next command. The inventory exercised keyboard start
directions 10 and 9 with XTest pointer motion on Linux arm64 Xvfb.
Interaction policy tests and manual rendering passed.

| Run | Manager SHA-256 prefix | Inventory SHA-256 prefix |
| --- | --- | --- |
| grabbase, failed | eb39206a9cec | 587e2b7b5ab6 |
| grabfixed, passed | 2b75f599c77b | 43d4a878a106 |

## Client title profiles and shared interaction checkpoint

From #659 on Linux arm64 Xvfb, the minimal build advertised a client
title handler that returned immediately. With iconv, setting the title
to one and then two produced title-one and title-two, but deletion
left the visible title in place past five seconds. The corrected
manager rereads WM_NAME and updates inherited icon titles on removal.
The inventory confirms visible property removal. It does not inspect
the rendered title text. Both profiles returned FVWM3 on the check
window as UTF8_STRING/8. The man page rendered with Asciidoctor.

| Profile | Baseline manager SHA-256 prefix | Corrected manager | Advertised names |
| --- | --- | --- | --- |
| Without iconv | 2b75f599c77b | 6e8507e2f5c3 | 58 |
| With iconv | ce240e567e14 | 57d963744af5 | 63 |

Use the inventory command below with the matching iconv selection
and add `--without-iconv` for the minimal build. The corrected
inventory digest starts with 57326ffded89. On the minimal build
interaction-policy, ewmh-state-policy, ewmh-desktop-policy and
ewmh-state-xvfb passed. The first interaction-cancellation-xvfb
run timed out looking for a literal Echo line. The log showed
cancel-entered after the provenance record. With the shared Echo
reader all twelve cases passed, including title bindings, unmap,
destruction and termination during move or resize. These checks
cover #657 through this change. Installed Aether remains open.

## Client properties after mapping

On #660, the PID reader cleared the role that the style machinery
had already selected. The initial decorations and states looked
correct. Later FvwmMFL Send_WindowList snapshots reported type 0 for
normal windows, dialogs, docks, menus and toolbars. This happened
with a single PID, no PID and a malformed two-value PID. Desktop
windows bypass that reader. Removing the reset leaves the selected
type available for module reporting, workspace and session filters
and ConfigureRequest gravity detection. The packet format is unchanged.

With the same Linux arm64 Xvfb inventory and iconv enabled, later
snapshots now report 5, 2, 3, 4, 6 and 1 for those five roles and
the desktop respectively. A CARDINAL instead of ATOM type list
remained unclassified. The notification remained unmanaged.
The probe checks role retention, not PID ownership or liveness.

For a NoIcon client the iconify packet carried the initial rectangle
(19, 21, 34, 36), the replacement (67, 73, 20, 24), four zeros
after a short record, the recovered (81, 83, 29, 30) and four zeros
after deletion. Each restore returned WM_STATE to Normal. The
[donated icon checks](VERIFICATION-2026-10-20-EWMH-ICON-RETENTION.md)
remain separate. After deleting the UTF-8 title in the #660 case,
both window and inherited icon names read back as FVWM transition probe.

The inventory SHA-256 starts with 1cff0b5b07a8. The baseline and
corrected manager hashes start with a1f7886a2758 and 5034082473f6.
FvwmMFL remained 92d6dbfe1781. Use the inventory command below.

## Icon name deletion

With iconv on Linux arm64 Xvfb, deleting `_NET_WM_ICON_NAME` on #661
left the previous visible label in place past the five-second deadline.
After correction the property disappeared. Send_WindowList reported
FVWM transition probe, then new title after a WM_NAME change.
An explicit icon name equal to the inherited text published
label-new title and survived another window title change. Removing
that explicit name exposed the intervening WM_ICON_NAME value legacy.
The manager now keeps an explicit copy even when the text matches
the title. The title remains borrowed when neither icon name exists.

Use the iconv inventory command below. The manager changed from
5034082473f6 to 941ec2dd3fbb. The inventory hash starts with
061d162f8a7c and FvwmMFL remained 92d6dbfe1781.

## Restart order and ownership

R03–R06, #18. A second X connection placed a live foreign child in
the supporting-window property before Restart. The first fixture
read too early. After synchronizing the writer, the new manager
replaced that marker with its own direct root child. That child
pointed to itself and reported FVWM3 as UTF8_STRING/8. The foreign
child survived. This tests replacement, not ongoing repair of a
property written by another client.

The observer compared root children with both lists across layers
6, 2 and 4. The transient stayed above its parent. Withdrawal removed
B from both lists. Remapping B and raising A produced mapping A, B
and stacking B, A. With #662 both lists became B, A on Restart.
Cam selected stable opening order. FVWM now marks native restart
records saved in mapping order and relinks matched survivors before
releasing the capture grab. It leaves stacking and ordinary session
save order alone. On restart the observer read A, B (6291457,
8388609) and stack B, A. QueryTree confirmed the stack. Old files
without the marker retain capture order by source review.

| Linux arm64 Xvfb run | Manager SHA-256 prefix | Inventory SHA-256 prefix |
| --- | --- | --- |
| Unsynchronized fixture | 941ec2dd3fbb | f9a17766131f |
| Synchronized baseline | 941ec2dd3fbb | 4acb6f7f6e04 |
| Corrected restart | 11e821cd9808 | 2e17d2c95ff7 |
| GCC 13.3 debug ASan/UBSan | ff8932490088 | 2e17d2c95ff7 |

The iconv inventory passed on both corrected builds. The first
sanitizer setup misplaced the source argument and did not build.
With both directories before the options, `--buildtype=debug
-Db_sanitize=address,undefined` built the manager and FvwmMFL
(ac8cc6657cff). Both sanitizers halted on errors. Leak detection
was disabled. No native x86_64, physical or installed result follows.
The ordinary build passed ewmh-focus-linux, session-clients-policy,
configure-merge-xvfb and workspace-tools-core. Asciidoctor rendered
the updated Restart help.

Separate review found that the first global monitor could create a
synthetic uninitialized client in an empty session. This was a source
finding. The loader now stops at the global section. The final inventory
(e9687a168184) checked empty lists after a first restart, then the
populated sequence above. Both the ordinary manager (b6a1a5061250)
and the instrumented manager (22096edd0525) passed.

## Reproduction and evidence

The [before and after observations](R1-PROTOCOLS-2026-12-27.json) bind
the test, sources, manager and FvwmMFL by SHA-256. On Linux arm64 Xvfb
the original manager published both `_NET_VIRTUAL_ROOTS` and
`_NET_WM_HANDLED_ICON`. The old table comparison accepted both. The
independent exclusion assertion failed. Neither name had a handler
or producer. Removing only their table entries left the other names
unchanged. The same test passed after rebuilding the manager.

Use the Linux test sources shared with Desktop base `a4a37b71b`,
auto features disabled, FreeType, XRender, XFixes and Xcursor enabled.
Build fvwm3 and FvwmMFL together. Run from the source root with OUT
set to the build directory and RESULTS to a fresh directory.

```sh
python3 tests/live_x/ewmh_inventory_live.py --fvwm "$OUT/fvwm3" \
  --mfl "$OUT/modules/FvwmMFL/FvwmMFL" --ewmh-source fvwm/ewmh.c \
  --artifacts-dir "$RESULTS"
```

The fvwm3 manual rendered without diagnostics with Asciidoctor.
This run leaves installed x86_64 Aether and candidate qualification open.
