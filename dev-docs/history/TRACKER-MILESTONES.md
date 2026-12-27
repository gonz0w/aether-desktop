# M2 through M5 checkpoints

These records carry the dates, decisions, failures and pending checks
of the original work. Read “current” as of each entry. Follow the
[tracker](../PROJECT-TRACKER.md#execution-order) for priorities and
[current platform scope](../decisions/AETHER-DESKTOP-2026-12-18.md)
for qualification. Moving a record does not close its issue.

## M5 Pager, Animate and Event lifecycle owners — 2026-10-26

Owner: Cam; `codex/m5-module-lifecycle-cleanup`; CLEAN-01 #34.
Status: merged in PR256 as `b263edf8fdf744fe545fa9af6d9685cf2b705375`;
reviewed tree `4f2f1bcfedbd449e7e2173a25b35b8c741027325`, canonical
signature and author DCO verified. Composed focused gate and separate review pass.
Pager styles must
own acquired inherited background/highlight picture references, then retire
per-style/global drawing GCs and the scratch container at terminal paths.
Animate owns one GC/tile pair across replacement and shutdown. Event retires
its three action tables, command prefix and module name after shutdown dispatch.
Preserve configuration, borrowed strings/font/color lifetimes, drawing/layout,
per-slot cache references and unlock/Stop/shutdown ordering. No generic cleanup
framework or broad module/error-loop rewrite is selected.

Acceptance: preserve accepted old source/objects before candidate upload;
production-linked before/after owner assertions, partial/repeated cleanup and
actual X replacement/termination where relevant. One combined incremental Linux
profile, scoped ownership ASan/UBSan and affected existing module regressions;
separate source/evidence review. Retain unaffected passes after corrections.
No automatic all-OS/compiler/feature/install/theme matrix. No new UI is selected.
Backer/pathname and deferred Form font cleanup remain parked and excluded.
Broad #6/#9/#25/#34 remain open; PR253 performance reference is 2/5 after PR255,
so no regular comparison is due.
Old-object controls establish all four gaps. Seven actual-X owner cases and four
Event owner cycles pass per profile; five existing normal regression groups pass.
[Evidence and limits](../verification/VERIFICATION-2026-10-26-M5-MODULE-LIFECYCLE.md).

## M5 related module resource owners — 2026-10-26

Owner: Cam; `codex/m5-related-owner-cleanup`; CLEAN-01 #34.
Status: merged in PR255 as `46d45b52a1415f2e277c66cced1f5bda613c7a37`;
canonical signature/DCO and reviewed tree
`ac47a7b4325edc6b9542bc7945235226a1e7eaa9` verified; branch retired,
GitHub/Project Done. Composed focused gate and separate review pass.
Complete Ident's repeated
font/foreground/background configuration and monitor replacement, per-popup
font/GC/named-color retirement and terminal scratch/list/string ownership;
complete Buttons normal/active/pressed/background/root-container picture-slot
retirement per acquired cache reference; release IconMan's three omitted owned
visible-name/visible-icon-name/monitor strings after its existing detach sequence.
Preserve configuration bytes, widget presentation/layout, dispatch/matching,
borrowed resources, cached-picture alias counts and swallow/session ordering.
No global teardown framework, library/toolchain change or new feature is selected.

Acceptance: preserve actual old source/objects and establish selected owner gaps
with production-linked observers before candidate upload. One combined Linux
incremental profile, relevant existing X regressions and scoped ownership
ASan/UBSan; exact selected ownership counts distinguish full-module/cache limits.
Separate source/evidence review. No automatic all-OS/compiler/feature/install/theme
matrix, and no broad #34/#6/#9/#25 closure from these finite owner families.
All Backer/pathname work and deferred Form font cleanup remain outside this batch.
The PR253 performance reference is 2/5 after PR255; no regular comparison is due.
Old-object controls establish all three owner gaps. Both profiles pass the record
unit and eleven actual-X owner cases; seven existing normal X regression groups
pass. [Evidence and limits](../verification/VERIFICATION-2026-10-26-M5-MODULE-OWNERS.md).

## M5 Script base-window/runtime ownership — 2026-10-26

Owner: Cam; `codex/m5-script-base-ownership`; SCRIPT-01 #4 / CLEAN-01 #34.
Status: merged in PR254 as `546a7acf506b4082ea45891ec2458b20e52010b0`;
canonical signature/DCO and reviewed tree
`0caf8644e8c523df7e225cc8c8e0e32ebc1434c0` verified; branch retired,
GitHub/Project Done. Composed focused checks and separate review passed.
PR253 performance reference is 1/5 after this merge.
Complete the base-resource family explicitly excluded from prior widget teardown:
cursor caller reference/config alias, initialized named colors versus borrowed
colorsets, shared base GC, transferred defaults/parser strings, script identities
and scratch records. Preserve widget-before-base destruction, callback retention,
selection/message grace order, borrowed module arguments and dead-pipe X policy.
Guard partial child startup before selection registration. Parser-wide errors,
font caches, budgets, event-loop redesign and all Daybreak-blocked families are
outside this checkpoint and are not inspected or advanced.

Acceptance: actual-old-object controls before candidate upload; meaningful
production-linked owner checks for exact-once release, partial/repeated cleanup,
color transitions, father/child IDs and active callback retention; one incremental
Linux profile, scoped ownership ASan/UBSan and affected actual-X lifecycle tests.
One combined focused gate, no automatic OS/compiler/feature/install/theme matrix.
No new UI or configuration behavior; screenshots apply only if presentation changes.
Broader #4/#34 remain open; completed #31/#35/#36 remain closed.

The exact old-object cursor control reproduces one create/attachment with zero
caller-reference releases. Child refusal controls establish no crash. Explicit
base ownership, parser transfers, registered selection cleanup and active/dead-pipe
lifetimes pass composed normal/scoped units and 13 lifecycle cases per profile.
Real X verifies four colorset RGB clones; source review resolved the RGB query
contract, and six affected exits per profile check late error-label fallback.
Successful unaffected checks are retained; original observer errors remain
explicit. All 580 final identities and 393 canonical payloads are verified.
Separate final review passes; verified guest duplicates are retired.
[Base-owner evidence](../verification/VERIFICATION-2026-10-26-M5-SCRIPT-BASE.md).

Due [PR248–253 performance observation](../verification/PERFORMANCE-2026-10-26-PR253.md)
is complete before candidate upload with no rebuild: Script ready medians overlap,
RSS +64 KiB, anonymous RSS unchanged and smaps private dirty +512 KiB. Aggregate
memory fields do not identify allocation growth/leaks. Core section sum -13296 B;
Script +7806 B. Browser bytes remain identical; no whole-WM speed claim.
PR253 becomes the next preserved reference at 0/5. Scope/risk review retains focused
coverage for portable private deletions/ownership; full milestone/release and
native-CPU/hardware/toolkit/compositor gates stay pending. No counter-driven matrix.

## M5 core private focus/geometry interfaces — 2026-10-25

Owner: Cam; `codex/m5-core-private-interfaces`; CLEAN-01 #34.
Status: merged in PR253 as `965787c6b4e0da2f3115d3df724a0778609ed691`;
canonical signature/DCO and reviewed tree
`660c3a6414b8a49eb700aae320f2e5d7713dc53b` verified; branch retired,
GitHub/Project Done. Focused checks and separate final review passed.
Finite outcome after merged PR252: remove uncalled
_ForceDeleteFocus, focus_grab_buttons_on_pointer_window,
get_shaded_client_window_pos and update_relative_geometry bodies/prototypes;
remove unused SetFocusWindowClientEntered / ForceDeleteFocus macros and orphan
focus_get_transientfor_fwin / get_title_gravity prototypes. Four bodies, six
prototypes and two macros across four private core files. Preserve active focus
set/return/delete/client-enter/grab/restore and geometry conversions, including
_SetFocusWindow's current signature and client_entered parameter.

Acceptance: full source/config/address inventory and actual core/library object
symbols prove no consumers. Exact deletion spans preserve retained source; only
four text symbols disappear, all other definitions survive. One normal Linux
incremental core profile, existing geometry unit plus geometry-transition Xorg
dummy and stack-layer X fixtures; no new tests or automatic sanitizer/platform
matrix. Separate final source/evidence review. Broad #34 stays open; PR248 is
4/5, next regular performance observation becomes due after this candidate merges.
All Daybreak-blocked work stays parked and is neither inspected nor advanced.

Exact source/object proof removes four bodies, six prototypes and two macros
(97 lines) with no consumers. All remaining object/library/executable symbol
names/types survive. The geometry unit, 102-case geometry integration and two
layer/focus observations pass in one 51.130-second focused checkpoint. All 575
input identities and 71 canonical payloads are verified; duplicate guest captures
are retired. Separate final source/raw-evidence/report review passes with no
remaining findings. [Core-interface evidence](../verification/VERIFICATION-2026-10-25-M5-CORE-INTERFACES.md).

## M5 module private drawing/keyboard interfaces — 2026-10-25

Owner: Cam; `codex/m5-module-private-interfaces`; CLEAN-01 #34.
Status: merged in PR252 as `987cdcf34a287bffa30c432f043241a7f6dd34a6`;
canonical signature/DCO and reviewed tree
`47801c6b63af23143e39e84ca47689f33de1e8c6` verified; branch retired,
GitHub/Project Done. Focused checks and separate review passed. PR248 reference
is 4/5 after this merge. Finite outcome after merged PR251: remove unused Script
DrawArrowE/W bodies/prototypes, the unused Buttons buttons_keyboard_enabled getter
and prototype, and orphan Buttons expand_action / Ident change_defaults
prototypes. These are three bodies and five declarations across six private
source/header files. Preserve active DrawArrowN/S, widget registration, Buttons
navigation/setter/event/focus/pressed/action expansion and Ident configuration.
No configuration, installed API, layout/rendering policy or dependency changes.

Acceptance: caller/config inventory and actual object/archive symbols prove the
absence of consumers; exact deletion spans reconstruct retained source. Removed
symbols disappear while all other definitions remain. One normal Linux
incremental profile and existing Script widgets/text-list, Buttons keyboard and
Ident config X checks; no new tests or automatic sanitizer/platform matrix.
Separate final source/evidence review. Broader #34 stays open; PR248 reference
3/5, 4/5 on this candidate merge. Parked Backer/pathname and deferred Form font
work remain excluded and are not retried. Completed #31/#35/#36 stay closed.

The source/object inventories prove three unused definitions and two orphan names;
exact spans preserve retained source while removing 96 lines. Object/archive and
executable defined-symbol comparisons remove exactly three text symbols, retaining
all other names/types. All four existing X fixtures pass in one 31.508-second
combined checkpoint. All 572 input identities and 107 canonical payloads are
verified; duplicate guest captures are retired. [Module-interface evidence](../verification/VERIFICATION-2026-10-25-M5-MODULE-INTERFACES.md).
A host-only result filename assumption is corrected without rerunning runtime
gates. Separate final source/raw-evidence review passes with no remaining findings.

Closure audit: existing #6 DATA, #9 INPUT, #25 DRAW and #34 CLEAN records still
state broader remaining acceptance; no new broad issue closure is justified by
these completed private-interface slices. Preserve their accepted components.

## M5 IconMan private-interface retirement — 2026-10-25

Owner: Cam; `codex/m5-iconman-private-interfaces`; CLEAN-01 #34.
Status: merged in PR251 as `5093a0fa8aa6ff294545de2342519eace81d4530`;
canonical signature/DCO and reviewed tree
`6777adaa17929837f0cb3eb4554fe0cc8ea06009` verified; branch retired,
GitHub/Project Done. Focused checks and separate review passed. PR248 periodic
reference is 3/5 after this merge. Independent finite outcome after merged PR250: remove unused
`unmap_manager` and `set_win_state` bodies/declarations plus five orphan private
prototypes: `which_box`, `draw_added_icon`, `draw_deleted_icon`,
`expand_weighted_sorts`, `update_window_stuff`. Keep all active mapping/state/
button/drawing paths, configuration and installed contracts unchanged.
Acceptance: source/config/caller inventory and existing object symbols prove
absence of consumers; delete exactly the named spans; all other compiled
function definitions survive. One incremental Linux IconMan build and existing
service/transport X fixtures, no new tests or automatic sanitizer/platform matrix.
Separate final source/evidence review. Broad #34 stays open; PR248 reference is
2/5 and this candidate merge makes 3/5; no benchmark due.

The actual-object inventory has no consumers of the retired names. After deletion,
exact span reconstruction preserves retained source, all remaining 114 global
symbol names/types survive, and the two retired text definitions disappear.
UI packet, service X and six-case transport X pass in one 1.587-second focused
checkpoint. All 568 source identities and 54 canonical payloads are verified;
verified guest duplicates are retired. [IconMan evidence](../verification/VERIFICATION-2026-10-25-M5-ICONMAN-INTERFACES.md).

The separate Backer admission candidate is **parked, incomplete and unpublished**
on local branch `codex/m5-backer-command-admission`, WIP
`a4c0933c0`. Its combined/valid unit terminal assertion failed; individual
rejection cases passed. A delegated diagnosis request was blocked by the
security/Daybreak filter; it was not retried through another executor. No Backer
X/sanitizer/manual completion or acceptance is claimed. Existing raw evidence is
preserved in the private October 25 `m5-backer-admission/parked-native-evidence.tgz`
(60 payloads, 2,367,386 bytes, SHA256
`d590d39371a67e0115737dc5f90ce375c0462df2f921a8a2136e37e07bb8ad17`).
This independent IconMan work contains no parked Backer source or test changes.

## M5 temporary WM metadata ownership — 2026-10-25

Owner: Cam; `codex/m5-wm-metadata-ownership`; CLEAN-01 #34 with SCRIPT-01 #4.
Status: merged in PR250 as `ba52057e7364ee26987477572d18ce8b08282d5f`;
canonical signature/DCO and reviewed tree
`2bec13b66367b6c9f99a3f971ed2150b1966f04e` verified; branch retired,
GitHub/Project Done. Focused checks and separate final review passed.
PR248 periodic reference is 2/5 after this merge.
Finite outcome: bound synchronous temporary
X WM metadata to its publishing/query call. Script uses zero-initialized local
size/WM hints and releases converted title storage after XSetWMProperties; a
failed title conversion supplies no uninitialized property. Ident uses local
size hints for both successful and missing/failing WM_ZOOM_HINTS queries.
IconMan releases its first text property if the second conversion refuses.
Preserve configured title/icon/class/geometry/aspect values and ordering.
No shared X helper rewrite, new UI/config syntax, base-X/font/parser teardown,
blocked pathname retry or deferred Form font work.

Acceptance: actual old-module controls reproduce selected retained temporaries;
candidate success/refusal paths release each allocated text property once and
avoid heap hint allocations. Check real published properties and Ident aspect
rows with absent/present hints. Use one affected Linux incremental profile,
scoped sanitizer ownership/failure controls and relevant nested-X fixtures, then
separate final source/evidence review. No automatic OS/install/theme matrix.
Broader #4/#34 remain open unless their independent complete criteria pass.
PR248 performance reference is 1/5 after PR249; no new comparison due.

Actual old-module controls reproduce three Script retained temporaries, one Ident
missing-property hint and one IconMan second-conversion name. Eight baseline cases
and nine candidate cases establish the owner boundaries and actual published X
properties/aspect rows. Candidate normal and scoped ASan/UBSan pass; one scoped
link first failed for disk capacity, with unchanged inputs and only the scoped
continuation repeated. LSan is disabled for unrelated whole-module owners;
selected XFree assertions remain. All 561 source identities and 181 canonical
payloads are verified. [Metadata evidence](../verification/VERIFICATION-2026-10-25-M5-WM-METADATA.md).
Two archived historical captures (about 312 MiB) and this batch's duplicate guest
evidence are retired after exact checks; source/build caches/references remain.
Broader owner/release gates stay pending; no new issue closure is inferred from
this slice alone. This candidate merge makes the PR248 performance counter 2/5.

## M5 Script property replacement ownership — 2026-10-25

Owner: Cam; `codex/m5-script-property-ownership`; SCRIPT-01 #4 / CLEAN-01 #34.
Status: merged in PR249 as `9e3351103be2cfef13abea14de461360bee61e2d`;
canonical signature/DCO and reviewed tree
`177ea1a66c682d970abe6e7e3c82764f787cb431` verified; branch retired,
GitHub/Project Done. Focused checks and separate final review passed. The due
performance observation ran on preserved PR243/PR248 before this candidate.
PR248 is now the periodic reference at 1/5 after this merge.

Finite outcome: release overwritten owned header/widget property strings while
preserving last-definition-wins and colorset precedence. Normalize localized
header titles to exact owned copies before releasing scanner input; release
localized widget-title input too. Retire old heap base font/color defaults when BuildGUI
adopts parsed overrides, and free successful widget Type tokens after selection.
Final widget strings still transfer to XObj; final base title remains live.
No partial-parser/base-X/font teardown, locale-path internals, new property policy,
configuration migration or blocked pathname retry.

Acceptance: actual old parser control reproduces retained predecessor/input
owners for all selected properties. Cover ordinary/localized title alternation,
translated and untranslated results, repeated/empty strings and final survival.
Production-object/X controls prove base-default and Type retirement, inheritance,
explicit strings, colorset precedence, callbacks and startup refusal. One combined
normal/scoped unit and relevant native-X checkpoint; pinned parser regeneration
with identical scanner/header. No automatic OS/install/theme matrix or new UI.
Separate final source/evidence review and signed author-DCO PR. Broader #4/#34
remain open; #31/#35/#36 stay completed. Performance observations remain bounded
to their workload/environment; no general speed/memory claim is assumed.

The actual old parser retains 69 selected property/input owners; the candidate
releases predecessors and preserves sixteen final values. All seven old/new
module controls establish five default and successful Type retirements, inherited/
explicit strings, colorset precedence and callbacks. Six normal units, the new
property X cases, existing widget lifecycle X fixture and scoped ASan/UBSan pass
in one 5.572-second combined checkpoint. Pinned regeneration preserves scanner/
header bytes. Two fixture errors and two separate-review corrections are recorded
with retained failed controls. [Property evidence](../verification/VERIFICATION-2026-10-25-M5-SCRIPT-PROPERTIES.md).

Due [performance comparison](../verification/PERFORMANCE-2026-10-25-PR248.md):
controlled Script resident/private-dirty medians are 260 KiB lower versus PR243;
ready-time ranges overlap, so no speed gain established. Browser bytes are
identical. This measures accumulated PR243–248 on one workload, not general WM
performance. PR248 reference resets to 0/5; this candidate merge makes 1/5.
No OS/install/theme matrix was required by these portable ownership changes;
remaining full owner/release gates stay pending. All canonical payloads are
verified and duplicate guest captures retired; caches/reference binaries remain.

## M5 Script argument-value ownership — 2026-10-25

Owner: Cam; `codex/m5-script-value-ownership`; SCRIPT-01 #4 / CLEAN-01 #34.
Status: merged in PR248 as `b808a97dc75d94b5d49b44027dfe6d9db54616ce`;
canonical signature/DCO and exact reviewed tree
`f430a8bce30d9a4808e59e73b259aa5dd81bc6f9` verified; branch retired,
GitHub/Project Done. Focused checks and separate review passed after PR247.

Finite outcome: release scanner-owned VAR/STR/GSTR constructor tokens after the
three successful argument grammar actions return. Keep borrowed-input AddVar/
AddConstStr behavior and existing stored copies/IDs/accounting. Own complete
named-variable/literal name/value tables after successful parsing; retirement
observes current replaced values and occurs only at idle shutdown after callbacks.
Active Init/event/Periodic exits retain tables and accounting. Reset accounting
only upon complete table retirement. Header/widget tokens, partial parser/error
stacks, base X/fonts, selection and blocked pathname work remain separate.
No syntax/limit/ordering/budget/representation change or general parser rewrite.

Acceptance: actual old parser control observes retained new/repeated-variable,
plain/brace/empty-literal tokens; repaired grammar consumes each exactly once.
Pure table ownership covers distinct empty fields, live value replacement, frozen
count, repeated clear and active refusal. Existing parser/storage/execution limits
remain; actual-module Init/event/Periodic/Quit and Loop/self-replacement keep values
usable through callbacks. Idle exit/dead pipe/startup refusal retire current tables;
active exits retain them. Regenerate parser through the pinned generator and prove
scanner/header outputs unchanged. One combined affected Linux normal/scoped unit
and actual-X checkpoint, with no automatic OS/install/theme matrix. Separate final
source/evidence review and signed author-DCO PR. Broader #4/#34 remain open.
Evidence: actual old parser retains eight argument tokens; candidate releases
all eight while IDs/copies/accounting remain. Pinned generation changes only
three parser actions, with identical scanner/header. Six normal units, scoped
ASan/UBSan value owner, six actual-module value lifecycles and existing execution
X checks pass on the first combined invocation. Current table replacement,
self-Set/Loop, idle retirement/account reset and active retention are observed.
Separate final source/test/evidence review is clear.
[Report](../verification/VERIFICATION-2026-10-25-M5-SCRIPT-VALUES.md).

PR243 reference is 4/5 after PR247. This candidate makes 5/5 on merge; the next
regular performance observation is then due. No new UI or screenshot/theme work.
Verified guest duplicates are retired; canonical evidence and caches remain.

## M5 Script binding and message-string ownership — 2026-10-25

Owner: Cam; `codex/m5-script-binding-ownership`; SCRIPT-01 #4 / CLEAN-01 #34.
Status: merged in PR247 as `af11b649aac8ee8463f33162da6940be8a958820`;
canonical signature/DCO and exact reviewed tree
`4146383926cc5ac8effffd1c2ff6a2ee1df772df` verified; branch retired,
GitHub/Project Done. Focused checks and separate review passed after PR246.

Finite outcome: release Key's constructor action after shared AddBinding copies
it, including zero-match results; correct the shared ownership comment without
changing its implementation. Retire BindingsList and latest owned LastString
once after QuitFunc/message/widget callbacks, using existing zero-execution-depth
protection and FreeBindingList. Active Init/event/Periodic exits retain borrowed
binding/message storage for process reclamation. Preserve key precedence,
modifiers, duplicate definitions, copied actions and message text. No table/parser,
base X/font/selection cleanup, new replacement policy or blocked pathname retry.

Acceptance: old production Key control shows constructor retention for successful
and zero-match outcomes. Observe exact original/copy lifetimes; cover invalid key/
modifier and multiple copies. One combined affected normal/scoped sanitizer unit
checkpoint and actual-module binding/message lifecycle X controls, reusing the
existing text/list Key fixture. Preserve callback-readable LastString through
QuitFunc and active exits. Reuse successful evidence; no automatic OS/install/
theme matrix or new UI screenshots. Separate final source/evidence review and
signed author-DCO delivery. Broader #4/#34 stay open; #31/#35/#36 stay closed.
Evidence: actual old Key objects retain three constructor owners for controlled
0/1/3-copy outcomes; repaired producer frees all. Three normal units, scoped
ASan/UBSan owner checks, six real-module binding/message lifecycle controls and
existing text/list X integration pass on the first combined invocation. Idle
exit/dead pipe release 12 binding and three message allocations; active exits
retain all bindings and at most one latest message. Review tightens exact active
counts before execution; final source/evidence review is clear. [Report](../verification/VERIFICATION-2026-10-25-M5-SCRIPT-BINDINGS.md).

Performance reference PR243 is 3/5 after PR246; no comparison is due. Full release,
platform/native-CPU and separately scoped owner acceptance remains pending.
Verified duplicate guest evidence is retired; canonical archive and caches remain.

## M5 Script instruction-tree ownership — 2026-10-25

Owner: Cam; `codex/m5-script-block-ownership`; SCRIPT-01 #4 / CLEAN-01 #34.
Status: merged in PR246 as `15feef97d6438c412a6e5381726b28aef195298d`;
canonical signature/DCO and exact reviewed tree
`5f6e510e181931dfefe35db1211c19ba64a54058` verified; branch retired,
GitHub/Project Done. Focused checks and separate review passed after PR245.

Finite outcome: release complete Init argument/nested-block trees after normal
execution returns and own all complete parsed instruction roots through shutdown.
Use one typed record for Init/Periodic/Quit and embedded widget-case block arrays.
Publish ownership only after successful parsing; preserve late callback activation,
QuitFunc/widget/message order, empty inclusive-last-index conventions and slots
not initialized by an empty Main. Retire only with zero active execution depth;
Quit from Init/event/periodic retains active trees for process reclamation. Parser
error-stack, variables/string tables, base X/fonts, bindings, storage budgets and
representation redesign remain separate. No retry of the blocked pathname work.

Acceptance: real parsed Init shows old shallow-release retention before repair;
cover ordinary/empty/If/Else/Loop/While/mixed trees, embedded multiple/empty cases,
repeat clearing, live-execution refusal, normal Init, Quit-from-Init, complete-parse
startup refusal and dead pipe. One grouped affected Linux normal/scoped sanitizer
unit checkpoint and actual-module execution/ownership X cases. Reuse existing
builds; no automatic OS/install/theme matrix. No new UI, so screenshots/themes
are not needed. Separate final source/evidence review and signed DCO delivery.
Broader #4/#34 remain open; completed #31/#35/#36 remain closed.
Evidence: old parsed Init control frees two of 21 owned allocations; nineteen
remain. Normal four-unit checkpoint and scoped owner ASan/UBSan pass. Six actual
module X cases free all 34 watched allocations on idle exit/refusal/dead pipe;
active Init Quit retains 34, active event/Periodic Quit retains twelve after
freeing 22 Init allocations. Existing execution/recovery X fixture passes.
Preserve original observer/include/fixture failures and successful unaffected
build/three-unit/probe results; no full repeat. Separate final source/test/evidence review is
clear. [Report](../verification/VERIFICATION-2026-10-25-M5-SCRIPT-BLOCKS.md).

Performance reference PR243 is 2/5 after PR245; no comparison due. Full platform,
native-CPU and release acceptance remains separately owned. Verified duplicate
guest evidence is retired, preserving the canonical archive and reusable inputs.

## M5 unused private helper retirement — 2026-10-25

Owner: Cam; implementation lead, `codex/m5-private-helpers`; CLEAN-01 #34.
Status: merged in PR245 as `9b8780be18f926bacd61734ba2fb977761b1d978`;
canonical signature/DCO and reviewed tree
`8d83a6cba86ce861fc75b91220dd77d5090b6011` verified; branch retired,
GitHub/Project Done. Focused checks and separate review passed after PR244.

Finite scope: retire the unused four-function timeout subsystem and its private
header/build entry, unused queue-tail operate wrapper, and unused getostype
helper/declaration plus its exclusive uname probe/include. No tracked production
or test consumers use these six private interfaces. Preserve all active queue
operations, callback/deferred-retirement helpers, descriptor limits, file stamps,
and every pathname implementation byte. The separately blocked environment/path
proposal remains pending and is not retried. No active API redesign, runtime
policy, configuration migration, new dependency or unrelated portability cleanup.

Acceptance: exact tracked consumer and private/static packaging inventory;
independently reconstruct only the named source/build removals. Capture baseline
normal objects/configuration before edits. Use one incremental Linux core/module
build and existing fqueue, fd-width, event-loop-policy and module-runtime tests.
Verify the six retired definitions disappear, no retained definitions vanish,
and establish retained active compiled input with exact preprocessing tokens.
No new test is needed for the unused interfaces. The combined build exposes an
existing module-runtime fixture link omission; its typed callback observer adds
notification/lifetime assertions and preserves all sixteen old cases. Retain
the completed core/twelve-module builds, continue only four test targets, and
record both original link/config-comparator failures. All four units pass;
79,171 System and 28,124 fqueue retained tokens match without normalization.
The six retired definitions are absent; remaining object definitions are kept.
No whole-object byte-equality, sanitizer campaign, runtime X fixture or OS/install
matrix claim. [Report](../verification/VERIFICATION-2026-10-25-M5-PRIVATE-HELPERS.md).
Separate final source/evidence review is clear; signed author-DCO delivery
follows. Broader #34 stays open; #35/#36 stay closed.

Performance reference PR243 is 1/5 after PR244; no comparison is due. Review
accumulated platform debt at its owning milestone/release boundary. No new UI,
so theme/screenshot checks are not applicable. Canonical evidence survives the
verified retirement of this batch's guest capture/archive duplicates.

## M5 unused event-interface retirement — 2026-10-25

Owner: Cam; implementation lead, `codex/m5-library-retirement`.
Status: merged in PR244 as `55333b31a57b582e3ad269a01a9210421396348a`;
canonical signature/DCO and exact reviewed tree
`f071d4fe392eee4e280af79a03918f1cda1177c7` verified; completed branch retired,
GitHub/Project Done. The focused retained-token/symbol, normal build and actual-X
checks passed after merged PR243. CLEAN-01 #34 owns this finite ordinary
maintenance slice; completed #35/#36 stay closed.

Retire the seven unused FEvent interfaces: six definitions/declarations
(FWeedAndHandleIfEvents, FGetMotionEvents, FAllowEvents, FCheckWindowEvent,
FIfEvent, FPeekIfEvent), plus orphan FSelectInput declaration. The private static
library has no installed header/export/plugin contract and tracked consumers
have no calls. Preserve four raw-X compile guards, shared weed records/helpers,
all active wrapper bodies, event caches/timestamps, queue order and config syntax.
No event-dispatch redesign, new runtime API, source style sweep, timeout/helper
padding, or implementation of the separately blocked environment/path proposal.

Acceptance: exact tracked consumer/packaging inventory; capture actual-flag
preprocessing before edits and compare retained tokens after removing only the
named declarations/bodies (identified diagnostic line metadata separately).
Use one incremental Linux normal build for affected core/modules and existing
resize-merge-queue, expose-queue and fevent-hints checks plus relevant actual-X
queue servicing. Verify retired symbols disappear and active interfaces remain.
No new test implementation, fault harness, sanitizer or full OS/install matrix
for an unused-interface deletion. All 82,633 retained tokens match after the
thirteen retired items and only known assertion line metadata are removed.
Core/twelve modules/four test fixtures build together; three units and the
71-collection actual-X expose fixture pass. A comparator count correction
retains the original failure and successful preprocessing without a rebuild
repeat. [Report](../verification/VERIFICATION-2026-10-25-M5-EVENT-INTERFACES.md). Prior ownership evidence stays source-bound,
not a fresh pass. Separate final review and signed author-DCO PR required.

Due performance comparison after the fifth implementation checkpoint is complete
before source edits: PR238-identical browser bytes yield overlapping scan timings
and equal RSS. Recorded Script text/read-only size falls 13,571 bytes with data
112 bytes smaller, without an old-Script timing or WM speedup claim.
[Comparison](../verification/PERFORMANCE-2026-10-25-PR243.md). Preserved PR243 binaries
become the next reference at 0/5; this merge is 1/5. Accumulated platform risk is
reviewed here; no automatic matrix follows the counter. Broader #34 remains open.

## M5 Script common widget-resource ownership — 2026-10-25

Owner: Cam; implementation lead, `codex/m5-widget-ownership`.
Status: merged in PR243 as `403c341a5c71249861f1ebcc75752d14a389fe2d`;
canonical signature/DCO/tree verified and completed branch retired. Selected
after merging all prior open PRs: PR242 widget icons, PR228
modernization order and PR237 hardening/library scopes. Canonical heads are
`5094080af751f99772d720ea5581018a7ecccd3c`,
`389a02203f1c6a6fc3764f77d22d566a42ba5066` and
`d5187be3b8abe67c2dd62e7d818c6f45884b66fc` respectively; signatures/DCO
and exact reviewed trees verified, completed branches retired. PR228/237
integration keeps current maintenance evidence, removes obsolete pickup text
and completes six JSON issue/five parent mirrors. Their changes are documentation
only; local checks and separate final review pass without a native test repeat.

Finite SCRIPT-01 #4 / CLEAN-01 #34 family: common teardown for all fifteen
widget types, retained fonts including five non-font startup types, fourteen
ordinary window/GC destructors, eight owned strings/record, named-color versus
borrowed colorset references, prior icon owner and six temporary cursor refs.
Keep Swallow's special client/placeholder behavior and borrowed base GC. Use the
existing completed-initializer boundary for partial startup; finish callbacks
before freeing records. Before repair, reproduce actual old destructor/font
and cursor-reference counts. Document parser-to-widget string transfer.
No whole interpreter/AST/base-resource teardown, font/Form cache audit, new
resource budget, renderer, dependency or event-loop change.

Acceptance: actual-object controls cover all fifteen types, exact release
counts, empty/repeated cleanup, partial allocated/prepared state, borrowed GC/
colorsets, shared/replaced/rejected fonts and Swallow variants. Exercise the
actual six cursor initializers. One reused Linux normal/scoped sanitizer group
plus focused real-X all-widget/font/colorset/startup-refusal and retained icon/
geometry/modal checks; capture representative existing UI. Keep full OS/install/
theme/release qualification separate; no automatic matrix. Broader #4/#34 stay
open. Independent source/evidence review precedes signed author-DCO delivery.
Evidence: old-object control reproduces five missed font unloads and six attached
cursor references without caller release. The all-fifteen owner control, four
units per normal/scoped profile, new all-widget X fixture and retained icon/
geometry/modal fixtures pass on the first combined run (24.47 command-seconds).
One native screenshot is captured and inspected; no extra OS/install matrix.
[Report](../verification/VERIFICATION-2026-10-25-M5-WIDGET-OWNERSHIP.md).
Periodic reference PR238 is 4/5 after PR242; this merge reaches 5/5 and the next
regular comparison follows. No performance improvement is assumed.

## M5 Script widget-icon ownership checkpoint — 2026-10-25

Owner: Cam; implementation lead, `codex/m5-script-resources`.
Status: merged in PR242 as `5094080af751f99772d720ea5581018a7ecccd3c`;
canonical signature/DCO/tree verified and branch retired. Selected after PR241 as
`109facd8546439e6c8ba1cd85cc5c330996f48d0`; signature/DCO and exact
reviewed tree `f869fa49a33e87c48f22fe02f8e7a10691e8e8da` verified.
Completed branch retired and Project/labels Done. #35/#36 remain completed.

Finite SCRIPT-01 #4 / CLEAN-01 #34 family: own the widget icon's three pixmaps,
allocated-color references and heap pixel vector through replacement, missing/
failed load, retry, normal shutdown and partial startup refusal. Share one reset
operation, clear dimensions with resources and use loaded state for layout.
Before repair, reproduce the actual LoadIcon allocation loss and stale dimensions.
Preserve image lookup, bitmap conversion, config syntax, native loader policy,
QuitFunc/message-drain order, swallow ownership and dead-pipe early exit.
No whole-interpreter teardown, font/Form exit audit, new resource budgets,
asynchronous loading, image cache or broad event-loop cleanup.

Acceptance: actual production-object owner controls cover empty/populated/repeated
release, replacement, color vector with zero cells, missing lookup, decoder
refusal and successful retry; count exact releases and retain old-source failure.
Run one reused Linux normal/scoped sanitizer checkpoint plus focused real-X icon
replacement/redraw/refusal and affected layout/modal tests. Platform/install/
architecture qualification remains accumulated for its owning boundary; no new
OS API, feature/dependency, module ABI or GUI contract requires a fresh matrix.
Record focused results and separate final review before signed author-DCO PR.
Evidence: actual old-object vector/dimension failure, 100-cycle owner controls,
three units per normal/scoped profile, nine real-X icon observations, partial
startup refusal, geometry/widget/modal fixtures and three screenshots pass.
Test include/grammar/bitmap/refusal-trigger errors remain recorded; successful
compilation/units/replacement checks are retained without repeating them.
[Report](../verification/VERIFICATION-2026-10-25-M5-SCRIPT-ICONS.md).
Broader #4/#34 remain open. Periodic reference PR238 is 3/5 after PR241,
4/5 on this merge; no performance comparison due for this resource fix.

## M5 POSIX handler installation checkpoint — 2026-10-25

Owner: Cam; current implementation lead, `codex/m5-signal-install`.
Status: merged in PR241 as `109facd8546439e6c8ba1cd85cc5c330996f48d0`;
canonical signature/DCO/tree verified and branch retired. Selected after PR240 as
`8602b3c42631ec16c313893b8dffc7962efdb8c5`; canonical signature/DCO and
reviewed tree `89518690e32c2d0cc73370448d51f7f8d6d8b499` verified. Its
completed branch is retired and Project/labels are Done. Broader #34/#7 stay open.

Finite M5 family: retain the ten active POSIX installation bodies while retiring
HAVE_SIGACTION fallback branches and their nested siginterrupt paths; replace
optional selectors with one required declared/linkable sigaction/sigemptyset
configure check. Include FvwmEvent explicitly. Preserve every handler/mask/flag,
lexical block, install order, core deinstallation signal() calls and Buttons'
separate SIGPIPE-ignore call. No signal error-policy rewrite, flag retirement,
new shared installer or unrelated callback/geometry work.

Acceptance: capture actual production-flag preprocessing before editing, then
compare all ten consumers with only identified source-position diagnostics
allowed. Required-API controls pass on declared/linkable APIs and reject missing
header/declaration or renamed link symbols using the exact Meson block. Compile
the group once with affected Linux units and Event/Script transport checks.
Retain the accepted PR240 sanitizer evidence for unchanged ownership code and
prior BSD evidence for token-identical inactive fallback removal. Run no new
sanitizer or BSD matrix solely for this source/build-contract cleanup.
No full OS/install/theme matrix or performance comparison is due.

Evidence: all ten installers preserve active compiler tokens, with only one
assertion diagnostic line shift. Five required-API configure controls pass;
all ten consumers compile together, shared signal and Event transport units
and one Script process X fixture pass. A config blank-line harness correction
retains the successful build/controls and continues only pending checks.
[Report](../verification/VERIFICATION-2026-10-25-M5-SIGNAL-INSTALL.md).

Do not reopen completed #35/#36 or unsupported #93. Independent source/evidence
review and signed author-DCO PR required. Requested project model settings remain
unverified. Periodic reference is PR238 at 2/5 after PR240, 3/5 on this merge.

## M5 POSIX signal consumer checkpoint — 2026-10-25

Owner: Cam; current implementation lead, `codex/m5-posix-signals`.
Status: merged in PR240 as `8602b3c42631ec16c313893b8dffc7962efdb8c5`;
canonical signature/DCO/tree verified and branch retired. Selected after PR239; canonical signature/DCO and
reviewed tree `c95a1123c05a339f6ac4b563cd0fd856e2ed7c9d` verified. #36 is
Closed/Completed; its branch is retired and Project/labels are Done.

Finite #34/#7/#4 owner slice: retire the unreachable pre-POSIX mask shim/API,
remove its nine guarded core/module registrations, and adopt the fixed shared
wait helper in GetOutput instead of its temporary 100ms foreground poll bridge.
Keep FreeBSD/OpenBSD support, active sigaction bodies/masks/flags, HAVE_SIGACTION
and the FvwmEvent fallback, reaper errno, watched-child ownership and saved-mask
ordering. Keep the raw TERM cleanup grace and 10ms closed-pipe completion check.
No broad signal-installation rewrite or unrelated feature-probe retirement.

Acceptance before editing: tracked caller/config inventory, actual-flag Linux
preprocessing baseline for the nine consumers and shared helper, plus a focused
foreground-routing/deadline regression. Guarded consumers must retain active
preprocessed tokens; track source-position diagnostic metadata separately. The
helper may lose only four empty macro statements.
New GetOutput controls verify shared routing, no post-cancellation foreground
syscall, remaining deadline, caller masks and existing cache/child cleanup.
Run one reused Linux normal/scoped unit checkpoint, compile the affected group
together, and one actual Script process X fixture. Reuse PR239's unchanged shared
primitive/BSD evidence; do not boot BSD solely for inactive branch removal.

Evidence: ten-unit preprocessing comparison preserves active tokens with only
four empty helper statements and one IconMan assertion line-number adjustment.
Normal/scoped profiles each pass four units; all nine consumers compile together,
and one actual Script X fixture passes termination/cache cases. All checks pass
in one combined checkpoint; no repeated OS/install matrix. [Report](../verification/VERIFICATION-2026-10-25-M5-POSIX-CONSUMERS.md).

Broader #34/#7/#4 remain open; do not reopen completed #35/#36 or unsupported
7.9 investigation #93. Independent source/evidence review and signed author-DCO
PR required. Requested project routing metadata remains unverified. Periodic
reference is PR238 at 1/5 after PR239, 2/5 on this merge; no comparison due.

## M5 shared wait ownership checkpoint — 2026-10-25

Owner: Cam; current implementation lead, `codex/m5-readiness-lifetimes`.
Status: merged in PR239 as `0aa3bd2bc4f7f917c31ec9dc3ac31200e0d644fc`;
canonical signature/DCO/tree verified, branch retired and #36 completed.
Selected after PR238 as
`0c9a7d53f30db0170b38ba58944fe8d0ab988ee3`; canonical signature/DCO and
reviewed tree `115b614aa9d3d89dbbfd20c8c05bdba7ab6633ce` verified; branch
retired and Project Done. Broad prior owners remain open.

Finite M5 slice: LOOP-01 #36 / CLEAN-01 #34, with FD-01 #7 signal-state
ownership. Require POSIX saved-mask jumps in the shared read/write/poll waits;
retire only the unused select adapter and its exclusive feature definitions;
add actual-signal mask/lifetime regression coverage. Reconcile #36's original
ordinary/interaction/synchronous consolidation against merged PR96/97 evidence.
No core event-loop rewrite, generic fd-width removal, fio change or global API
rename. Preserve volatile syscall results and arm/check/syscall/disarm ordering,
partial I/O, high-fd poll, native barriers and existing termination semantics.

Acceptance: actual signal cancellation restores the exact caller mask, including
an unrelated blocked signal; explicit test-only reset permits repeated use with
no stale armed jump. Preterminated calls skip I/O; success/partial/EOF/error,
unrelated EINTR and timeout behavior stay intact. Whole tracked caller search
must establish unused adapter/feature ownership before retirement. One reused
Linux incremental checkpoint covers affected wrapper/transport/readiness paths;
small actual wrapper checks on one FreeBSD and one OpenBSD target establish the
changed saved-mask selection. No automatic architecture/renderer/install matrix.

Evidence: five selected Linux units pass in each normal/scoped sanitizer profile;
three normal actual-core X fixtures pass. Small standalone wrapper checks pass on
FreeBSD 15.1/OpenBSD 8.0 ARM64 using preserved configurations. BSD setup/header
packaging failures are retained and corrected without source or Linux reruns.
Original #36 consolidation was already accepted in PR96/97; this PR closes it
with finite reconciliation and the new shared-mask repair. [Report](../verification/VERIFICATION-2026-10-25-M5-WAIT-OWNERSHIP.md).

The prior mask failure was a recovery-test observation; production never resets
termination. Do not claim a demonstrated live-X recovery failure. Retain prior
accepted core qualification, source-bound evidence and separately owned descriptor,
external-session, native-CPU/hardware/release criteria. Independent final review
and signed author-DCO PR required. Requested routing follows project policy;
runtime model metadata remains unavailable/unverified. Periodic reference is
merged PR238 at 0/5; this checkpoint advances to 1/5 on merge, no comparison due.

## M5 Script subprocess ownership checkpoint — 2026-10-25

Owner: Cam; current implementation lead, `codex/m5-script-process`.
Status: merged in PR238 as `0c9a7d53f30db0170b38ba58944fe8d0ab988ee3`;
canonical signature/DCO/tree verified and branch retired. Selected after PR230 as
`0318fbbf51ed0548833b111d396133afd8fe1ddd`. Canonical signature/DCO and
reviewed tree `9da43a8393dd2f86abc414990df96106d4d32e72` verified; branch
retired. #31 is Closed/Completed and Project Done; 82 issues remain open.

Finite M5 slice: SCRIPT-01 #4, DATA-01 #6, FD-01 #7, PROC-01 #15 and
CLEAN-01 #34. Batch GetOutput module-termination cancellation, explicit child
setup/exec error reporting, constructor unwind/descriptor alias checks, and
failure/cache retry ownership. Preserve trusted configured shell commands,
32,000-byte stdout prefix, nonzero shell-exit output, fixed command deadline,
caller-owned results, existing cache semantics and pinned child/group identity.

Acceptance: cancellation before spawn and during open/closed stdout terminates
and reaps the owned child/group promptly, clears partial outputs and publishes
no failed cache replacement. Setup/exec failure returns explicit failure while
a legitimately executed shell's exit 127/nonzero output remains accepted.
Actual constructor fault controls verify owned-fd closure, restored signal
state and successful retry; descriptor aliases/high descriptors stay usable.
Real module termination/cache controls run under nested X. Reuse the normal
Linux and scoped sanitizer incremental profiles in one combined focused gate;
add affected-target coverage only for an actual OS/API/ABI/build contract.

Verification: three affected units and three actual-module X cases pass in each
reused profile, retaining valid earlier output/termination passes. The old module
fails prompt cancellation; injected old-helper setup/mask controls fail and their
repairs pass. Initial poll/wrapper and fixture wire/framing failures are preserved;
only affected checks repeat. Six native inputs match host/guest hashes/modes.
[Source-bound evidence](../verification/VERIFICATION-2026-10-25-M5-SCRIPT-PROCESS.md).

Non-goals: asynchronous command execution, whole-Script resource ceilings,
new global policy/caps, shell/configuration migration, M2 replay, Perl retirement
or blanket #4/#6/#7/#15/#34 closure. Existing accepted components are retained.
Independent final review and signed author-DCO PR required. PR204 periodic
comparison was 4/5 after PR230; this fifth checkpoint completes the due
[comparison](../verification/PERFORMANCE-2026-10-25-M5-PROCESS.md) using unchanged
browser bytes, without a build/matrix or speed claim. Reset to 0/5 on merge. Requested routing follows project
policy; runtime model metadata remains unavailable/unverified.

## M5 Script message ownership checkpoint — 2026-10-25

Owner: Cam; implementation/integration lead in `codex/m5-stream-ownership`.
Status: merged in PR230 as `0318fbbf51ed0548833b111d396133afd8fe1ddd`;
canonical signature/DCO/tree verified, branch retired and #31 completed.
The authorized PR229 merge completed #183.
Owning maintenance slice: M5 / SCRIPT-01 #4 and CLEAN-01 #34. Reconcile
STACK-01 #31 against its later accepted group/publication/retirement evidence.

Outcome: bound Script outgoing-message teardown and make queue ownership explicit.
Acceptance: preserve the 40-message cap, per-destination FIFO order and selection
reply semantics; enforce one monotonic shutdown grace period despite silent peers,
interruptions and unrelated requests; release pending messages exactly once on exit.
A normal empty/drained queue must not incur the old unconditional two-second sleep.
Keep existing configuration syntax, X ownership/order and termination behavior.
The deadline bounds client-side service/waits; it cannot preempt one blocking X call.

Non-goals: whole-Script memory/font budgets, TEXT-01, core event-loop changes,
new features, release qualification or reopening accepted M2/M4 evidence. Broader
#4/#34 remain open. Verification: attempt a silent-peer hang control with a real
module under nested X; check delivery/refusal/order, queue cleanup and deadline
policy; one reused Linux incremental profile with affected tests and scoped
sanitizers where supported. No automatic multi-OS/install matrix for this portable
owner slice. Independent final review and signed author-DCO PR remain required.

Acceptance evidence: three units and two real-X fixtures pass in each reused
normal/scoped sanitizer profile; all five message cases pass. The old module
fails delivery/empty-exit controls, while a silent hang is not reproduced.
Independent review tightens only the refusal fixture; its two affected reruns
pass without rebuilding. Broader OS/install/theme gates are deferred by scope,
not reported as passes. [Report](../verification/VERIFICATION-2026-10-25-M5-SCRIPT-OWNERSHIP.md).
Performance PR204 is 3/5 after PR229, 4/5 on this merge; no comparison is due.

Requested routing: Astra/high closure analysis, Sol/high implementation and a
separate Sol/high final reviewer. Runtime model metadata is unavailable, so routing
is requested, not independently observed. The lead owns evidence and tracker writes.

## M2.3 configuration-checker runtime port

Owner: current M2 implementation chat; merged in PR194.
Broader RUNTIME-GO-01 #23 remains open.
Outcome: remove the Python literal-source walker and use the existing bounded
Go worker for read-only configuration reports. This independent named M2 owner
is selected ahead of the larger resident state/lifetime port to keep that port
atomic; no settings file commits or preview ownership cross a worker boundary.
Acceptance: preserve literal Read search order, source hashes/include locations,
strict shared settings validation, explicit unchecked coverage, regular-file-only
reads and all work/diagnostic limits. No execution of configuration, new syntax,
UI redesign, dependency removal claim or broad #23 closure. Dependencies: merged
M2.1 transport and M2.2 settings registry. Verify Go source/budget regressions,
worker request boundaries and retained controller/report integration on one
incremental Linux profile; compile affected targets for all supported systems.
Existing report UI stays resident; capture its affected native-X view. Broader
resident/session/capture and full platform acceptance remain pending.

One combined Linux gate passes 31 Go top cases/26 subcases in normal and race,
75 controller and 12 worker boundary cases, adjacent installed CLI, native-X
report paging, three theme profiles and manual rendering in 42.022 command
seconds. Six workers cross-build; no BSD execution claim. Source/limits and
symlink-parent traversal preserve the declared literal subset.
[Report](../verification/VERIFICATION-2026-10-24-M2-CONFIGURATION-CHECKER.md).

## M2.4 resident desktop controller

Owner: current M2 implementation chat. Status: merged in PR195 under Cam’s explicit 2026-10-24 merge instruction.
Outcome: port the resident desktop module to Go as one state/dispatch/lifetime
owner, importing existing settings policy directly. Group private persistence,
settings generations/overrides, editor/draft and core-preview lifetimes, typed
provider replies, bounded jobs/operations and existing native UI/services.
Acceptance: preserve FVWM3 configuration and installed entry names, atomic
revision-checked private commits, no false refusal after rename, stale-owner/
editor/preview rejection, ordered bounded native packets and commands, bounded
job admission/cancellation and explicit service failures. Retire the Python
resident implementation after installed parity. Keep the existing Xlib/PNG
capture code in a separately supervised helper for its later native port.
Non-goals: new UI/features, native capture replacement, M3 work, broad #23 or
release closure. Dependencies: merged M2.1–M2.3 packages. Use focused Go policy/
race/process tests, independent packet peers and existing actual-X settings/
operations/default-desktop fixtures with three theme profiles/screenshots.
Check private-file/descriptor portability early on an affected BSD target;
compile supported pairs offline. Full owner/platform/session qualification
remains explicit. Run the now-due preserved-binary performance comparison without
new benchmark builds. The simpler alternative, another one-shot state service,
would split commit/lease authority; resident ownership avoids that ambiguity.

Delivery: the Go resident now owns private persistence, generations, editor/core
preview recovery, typed replies, ordered packets, bounded jobs and existing UI.
The Python resident retires; only isolated capture remains Python. Existing
vendored Unix wrappers and a pinned Unicode fold table add no vendor payload.
Linux passes 55 normal/53 race top cases (36 subcases each); FreeBSD ARM64 passes
53 normal top cases/36 subcases. Six independent installed peers pass on both;
native-X settings/operations, Linux desktop services, three themes/28 captures,
manual rendering and twelve offline resident/worker cross-builds pass. Review
corrections repeat affected gates only; original failures stay preserved.
[Source-bound report](../verification/VERIFICATION-2026-10-24-M2-RESIDENT-CONTROLLER.md).
Next: native capture, complete Python-free installed/session measurements and
remaining owner/platform qualification before M3. #23/#7/#15 remain open.

## M2.5 native desktop capture

Owner: current M2 implementation chat. Status: merged in PR198 under Cam’s explicit 2026-10-24 merge instruction.
Outcome: replace the last installed desktop Python helper with a separately
supervised C Xlib/libpng capture executable, preserving Print/module commands,
private unique PNG files, true-color channel scaling, 16-megapixel admission,
explicit failure and the resident's deadline/process-group ownership. Update
build-tree/installed helper discovery and every shipped test/generator consumer;
remove the predecessor after parity. Reuse existing image-size policy and target
PNG/X11 dependencies. A C helper avoids adding a Go X11 binding or cgo toolchain
while keeping X work outside the resident/core loops.
Acceptance: check dimensions/masks/stride before use, preserve 16/24-bit RGB,
clean partial output on write failure, keep missing-display/unavailable-PNG
failures explicit and install no Python desktop entry/helper. Verify pure pixel
policy boundaries natively, actual-X capture/installed and build-tree dispatch,
three theme captures, and an affected BSD build/run for Xlib/PNG/file APIs.
Non-goals: new screenshot UI, clipboard/file features, build/test Python
retirement (M7), full M2/session or broad #23/#7/#15 closure. Dependencies: merged
M2.4. Run one combined focused Linux gate and selected affected BSD checks;
retain unrelated controller/worker coverage, with broad owner/platform/session
qualification still pending. Performance reference PR194 is 1/5 after PR195;
no new periodic comparison is due.

Delivery: native C capture replaces the Python helper. Linux/FreeBSD ARM64
pure policy, two Go entry cases, six installed peers, build-tree and installed
module dispatch, exact 16/24/30-bit RGB/PNG and failure/private-file checks pass.
Linux also passes the existing desktop flow, three themes/28 captures, scoped
ASan/UBSan, warning-free compilation and man rendering. Combined commands take
47.299 seconds, including directed C/install-evidence corrections. Retain exact
unchanged UI/module/Go results; no full matrix repeat. Retire 245 verified guest
duplicates (49,253,154 bytes), preserving canonical host evidence and reusable
builds/stages/disks. [Report](../verification/VERIFICATION-2026-10-24-M2-NATIVE-CAPTURE.md).
Next: remaining runtime inventory, complete Python-free installed/session
measurements and justified owner/platform acceptance before M3.

Merge record: PR195 is squash-merged as
`ce9916de2eed0a2556e653497673f8a73352b256`, preserving the author DCO.
Cam explicitly authorized this merge and cleanup in chat. Canonical signature,
tree and remote state are verified; completed local/remote
branches retire, while canonical evidence, reusable builds and VM disks remain.

## M2.6 runtime/session action completion

Owner: current M2 implementation chat. Status: merged in PR199 under Cam’s explicit 2026-10-24 merge instruction.
Outcome: reconcile the actual installed runtime inventory, remove the unconsumed
settings RPC adapter after direct imports, and finish ownership of existing
locker/power actions. Power admission uses its own job identity instead of the
audio slot and reports busy refusal. One pending locker invocation reports
construction/exit failures and refuses duplicates without claiming readiness;
external lockers/applications retain detached restart behavior. Preserve native
configuration commands, literal application argv and intentional Run shell use.
Acceptance: retire only unused RPC conversion/helpers, retaining direct typed
settings/UI/persistence policy and malformed-input coverage at current consumers;
prove audio/power isolation, busy/invalid action refusal, one locker invocation,
late exit/exec failure reporting and no inferred lock-before-sleep guarantee.
Demonstrate an installed desktop/command/menu environment without Python in its
runtime namespace, record startup/process/RSS/idle/input observations and compare
with preserved PR194's Python resident when available. Keep renderer/theme
coverage source-bound; capture any new notices in the three established themes.
Non-goals: new SESSION-01/02 autostart/bus/service manager features, M3 linkage,
M6 Perl/M7 tooling retirement, broad #7/#15 closure or release acceptance.
Dependencies: merged M2.1–M2.5. Implement together, then one incremental Linux
policy/race/installed/native-X gate; add a scoped BSD check only if changed
contracts justify it. Full affected six-target/default/reduced/session acceptance
remains explicit before M2 owner closure; do not claim it from focused checks.
The simpler alternative is to leave action aliases and dormant request decoding;
separate existing action lifetimes and direct policy imports avoid ambiguous
admission and needless protocol maintenance without another daemon.

Discovery during installed proof: the minimal Python-free root has no procfs.
The resident silently ignored os.Executable failure and lost sibling helpers.
Extend only this failed-lookup path: use FVWM's absolute invocation path when
procfs lookup is unavailable, retaining normal lookup and explicit overrides.
Verify the pure path choice and actual installed root; no relative-PATH guess or
new helper setting is introduced. The same installed-root failure occurs in the
full menu's self-worker path; browser inspection and directory-menu reuse have
the same source dependency. Consolidate these four consumers in one stdlib-only
runtimepath helper, including symlink resolution and explicit relative failure,
then run their affected tests together. Retire an unused resident helper-path
function rather than leave another competing lookup. This is a reproduced
installed-runtime dependency family, not a new feature or utility reimplementation.
The container also forbids mknod, so this
availability fixture uses an explicit ordinary /dev/null test sink. It does not
qualify device semantics, a complete OS image or a hostile-code sandbox.

Inventory: a bounded read-only workflow agent finds current resident/worker/
capture and utility install targets in Meson, and no production launcher.py or
session.py entry. These old planning names are historical. Remaining Python is
build/test/artwork tooling; the Perl framework remains M6. Source inspection is
not installed interpreter-free or full-session evidence.
Routing follows the newly merged PR197 policy. Native role loading is unavailable
in this orchestration surface; use explicit fresh-context spawn settings from
the selected table. Workflow inventory requests `gpt-6-luna`/medium; separate final
review will request `gpt-6.1-sol`/high. The API reports agent identity, without
observed model/client-version metadata; runtime selection remains unverified.
No routing cost/speed saving is claimed. Lead owns implementation/integration.

Delivery: power/audio admission, locker lifecycle, direct-policy retirement and
shared self-worker paths pass their focused checks. A source overlay reproduces
the lost power request. Initial 57/36 and shared-family 65/37 Go top/subcases pass
in normal/race, then only the changed callers' 10/5 normal cases/vet repeat after
review. Installed peers and actual-X desktop/worker/capture/command/full-menu/
directory reuse/browser inspection pass without a Python interpreter in the
runtime root. Same locker PID/starttime survives both controller restart and
core logout, then is reaped. All three final notice themes are captured/inspected;
reviewed source/evidence has no unresolved actionable findings. The reduced root
uses a regular null sink and has no procfs; it is not a complete OS/device image.
All 100 installed files remain exact and temporary roots are removed. Retire
260 verified guest duplicates (58,733,469 bytes), retaining canonical host
evidence and reusable source/build/cache/stages/disks.
[Report](../verification/VERIFICATION-2026-10-24-M2-SESSION-RUNTIME.md).

Three alternating ordinary installed-session pairs compare the preserved PR194
Python resident/qualified Linux worker with the Go owner on identical current
native foundations: median startup 192.411/114.954 ms and summed RSS
45472/27588 KiB; key response 0.303/0.311 ms overlaps. CPU ticks are coarse,
thread-leader switches are not wakeups, and sampled idle RSS is not startup peak.
No hardware/GC/general speed guarantee follows. This distinct session observation
does not reset the independent PR194 periodic reference, now 2/5 after PR198,
3/5 on this merge. [Observation](../verification/PERFORMANCE-2026-10-24-M2-SESSION.md).
Next: one combined M2 platform/default/reduced/install/session acceptance handoff
and remaining true wakeup/peak/native-CPU limits before M3. Broader #23/#7/#15
and release gates remain open; new features and tuning remain paused.

## M2.7 combined platform/install handoff

Owner: current M2 implementation chat. Status: merged PR200 under the owner's
explicit request; broad runtime/session acceptance remains open.
Outcome: qualify the accumulated M2 resident/worker/native-capture/runtime-path
family once across Linux, FreeBSD 15.1 and OpenBSD 8.0, AMD64/ARM64. Reuse owned
incremental default/reduced builds, pinned SDKs and accepted native core/image/
module evidence; run missing changed-family coverage rather than the full WM
suite per port. Add the bounded installed-controller fixture to the existing
BSD default-server driver, consuming staged data instead of source-only assets.
An observed OpenBSD AMD64 configuration-report deadline also selects failure
diagnostics: retain mapped window names and a screenshot before teardown so a
service refusal can be distinguished from a missing native Form. Preserve the
failure and its original deadline; do not turn retries into an inferred pass.
Source tracing identifies an OpenBSD-specific successful `os.Executable()` path
that still contains the invocation symlink. Select shared runtime-path
normalization and an isolated installed-alias regression: adjacent workers must
resolve beside the real executable on successful OS lookup as on procfs fallback.
Reproduce before repair; repeat only affected lookup/build/install/UI coverage.
Profile reconciliation also selects the actual resident PNG-disabled command:
its feature flag must report unavailable without admitting a capture job, not
hide the stub's diagnostic behind a generic worker failure. Add a direct
regression before changing this small branch; the standalone stub remains.
Acceptance: affected Go policy and helper builds, native capture/pixel policy,
fresh default/reduced stages and independent installed/module/CLI checks on six
targets; native-X desktop settings/provider/preview integration and relevant BSD
authenticated default-server execution. PNG-disabled capture reports refusal.
Bind every retained result to exact source/build/profile identities; collect and
verify archives before retiring guest duplicates and shutting down owned guests.
Retain PR199 Linux race, Python-free root, three themes and paired session
observations when inputs are exact. Verify canonical PR199 signature/DCO/runtime
identity and retire its completed branch.
Non-goals: new product features, full core rewrite/sanitizer/utility matrix,
physical hardware, M3/M6/M7 implementation, release publishing or automatic broad
#7/#15 closure. No unavailable native-CPU, scheduler-wakeup, transient/startup-peak
or GC qualification is inferred from emulated/limited observations. Record their
remaining owner acceptance explicitly; do not close broad #23 by changing labels.
Dependencies: merged M2.1–M2.6, qualified M1 compiler/install profiles and retained
native C contracts. Default-X/installed helper changes justify this combined
checkpoint; it is not an automatic PR counter trigger. Stop expanding the gate
once its selected contracts pass. Lead owns scope, VM/build/evidence/integration;
a bounded implementer owns the default-X fixture adapter and contract tests, with
separate final review. Requested routed models remain subject to observed-metadata
limits recorded in M2.6.

Outcome: six-target affected-family default/reduced helper builds, installed
module/CLI peers, native capture and settings/default-X checks pass by composed
source-bound evidence. OpenBSD's missing report reproduces the successful-lookup
symlink defect; both architectures now map it without extending deadlines.
Two path policies and seven final installed peers cover direct/alias behavior.
Core/config/MFL/Form/Buttons identities remain exact. Captures are checked before
retiring only verified guest duplicates. Preserve original setup/noexec failures
and the scoped continuations; this is not a fresh full WM/release matrix.
[Report](../verification/VERIFICATION-2026-10-24-M2-PLATFORM-HANDOFF.md),
[machine receipts](../verification/VERIFICATION-2026-10-24-M2-PLATFORM-HANDOFF.json).
Remaining: true wakeups, transient/startup peak, GC and native-CPU/full-session
owner acceptance before M3. #23/#7/#15 remain open; no feature/tuning pickup.

## M2.8 session observation integrity and installed acceptance

Owner: current M2 implementation chat. Status: merged in PR201 as
`28324d119e4f3d261984ec9a8cc8cf9341d8c297`; canonical signature/DCO/tree verified,
and its completed branch retired.
Outcome: replace the limited private session samples with a bounded reusable
observer and fresh current-prefix installed-session evidence. No remaining
installed Python controller or unimplemented session action is selected by
inventory; improve acceptance evidence rather than manufacture production work.
Measure from core launch through readiness, twelve-second idle (covering normal
five-second status work), one bounded existing settings workload and logout.
Use process/task start identities, all readable threads, per-process RSS/PSS and
phase/counter coverage; vanished records and unknown fields are never zeroes.
Report sampled startup/phase peaks and gaps honestly, never as an unsampled
whole-session peak or physical memory. Context switches are not wakeups.
Optional isolated cgroup-v2 charged-memory/CPU accounting may use an already
writable delegated hierarchy, without enabling controllers, changing privileges
or host policy. The owned Linux guest already exposes mounted scheduler tracefs;
a fresh private trace instance may attribute fork/exit/wakeup events to the
launched session, with explicit loss/overflow/identity refusal. Never change
global tracing, mount tracefs or infer wakeups from context switches. A separate
opt-in resident Go GC trace may record actual observed cycles; no production instrumentation/IPC, forced tuning or new dependency.
Acceptance: meaningful pure proc/timeline/lifetime/error fixtures; one focused
Linux native-X integration with existing binaries, current installed interpreter-
free smoke and three alternating preserved-reference/current session pairs on
identical native/config foundations. Bind reference/current bytes and environment,
retain original failures and raw observations, review separately and update docs.
An observed destroyed-Form read selects a session-local X error trap for exact
borrowed-window BadWindow reads, with unexpected errors reported after cleanup.
Persist exact kernel/process ownership before launch for crash recovery; do not
automatically kill processes or remove resources by name.
Reuse M2.7 platform/default/reduced/capture/race evidence; no rebuild or OS matrix
for observer changes. Lead owns native execution, source freeze, integration and
tracker; one implementer owns only the pure observer/helper tests if delegated.
Dependencies: merged M2.1–M2.7 and preserved reference/installed assets. Non-goals:
new features, performance tuning, M3/M6/M7 migration, release publishing or broad
#23/#7/#15 closure by inference. Native-CPU, unavailable true wakeups, unsampled
transient peaks and any uncollected GC/hardware coverage stay explicit. Remaining
acceptance still precedes M3; this checkpoint cannot waive or reorder it.

Outcome: 63 pure observer/kernel/GC/X/lifetime fixtures and one focused Linux
installed checkpoint pass. Fresh current interpreter-free desktop/utility/capture,
locker/restart/logout and requested notice/font/palette captures pass. Three
alternating pairs have complete private kernel accounting/trace-loss checks;
Go retained memory/startup are lower here, wakeup events higher and idle CPU
ranges overlap. The separate resident GC trace has no observed cycles, so pauses
remain unknown. No runtime build or matrix is repeated; 1,185 runtime/build inputs
and installed/native identities remain exact. Four phase archives retain setup
and X-observer failures; only affected suffixes continue. Atomic ownership and
narrow X error handling prevent the diagnosed protocol-error teardown bypass.
Both owned VM boots power off normally; 157 verified guest duplicates retire
(94,186,188 bytes), preserving canonical evidence/builds/stages/disks/other owners.
[Report](../verification/VERIFICATION-2026-10-24-M2-SESSION-ACCEPTANCE.md),
[machine receipts](../verification/VERIFICATION-2026-10-24-M2-SESSION-ACCEPTANCE.json).
Remaining: native-CPU/full-session owner acceptance, unobserved GC pause behavior
and separate release/hardware/toolkit/compositor/assistive coverage. Higher Go
wakeup observations remain visible for later tuning; no performance fix is
selected. M2 and #7/#15 stay open before M3. GitHub #23 was manually closed on
2026-10-24; preserve that state without inferring that remaining tracker acceptance
is complete. This supersedes earlier issue-state references to #23 remaining open.

## M2.9 bounded session workload and acceptance handoff

Owner: current M2 implementation chat. Status: merged in PR202 as
`cead217dbba5bb5f0d9862439b3f837e88553b8d`; canonical signature/DCO/tree verified
and completed branch retired.
Outcome: finish one finite natural-allocation session observation and map the
remaining M2 acceptance to exact existing evidence. Inventory found no remaining
runtime controller/action port; do not manufacture a production refactor.
The simpler handoff-only alternative would leave the one-app/settings-only GC
workload unrepresentative of existing discovery/search/directory activity.
Add one reusable opt-in workload with 512 additional fixture applications,
96 private directory entries and eight fixed discovery/search/files rounds,
with 513 fixture DesktopEntry files exercising the existing 512-record cap,
alongside existing settings activity. Observe operation completion, actual menu
grabs/dismissal and synthetic input responsiveness during this fixed activity.
Run it once without tracing and once separately with resident gctrace enabled;
do not force GC, alter GOGC, increase load after seeing results or tune production.
Keep zero observed cycles/unknown pauses valid and worker stderr outside scope.
Acceptance: pure fixtures for fixed bounds and asynchronous completion/failure;
one focused installed Linux X checkpoint with unchanged PR200 binaries and owned
kernel/process cleanup. Reuse PR200 platform/install and PR201 paired baseline;
no new build, paired comparison, OS matrix or new theme/rendering claim. Preserve
failures and missing metrics. Bind source/binaries/environment and review the
integrated fixture/report separately. Add an evidence-to-requirement handoff that
names native-CPU/full-session owner and physical/release gaps without waiving
their ordering before M3. No automatic native-CPU claim follows QEMU availability.
Dependencies: merged M2.1–M2.8, existing owned lab resources and installed stage.
Non-goals: new UI/features, worker diagnostic APIs, production tuning, M3/M6/M7,
release publication or repeated load escalation to obtain a GC trace. Lead owns
integration/native execution/evidence/tracker; delegated helper edits stay within
named workload/test files. Stop at this bounded result and the reviewable handoff.

Outcome: eleven new pure cases (74 session pure cases total), `make verify` and
one plain/one separate resident-gctrace installed Linux X workload pass. Each
run completes eight correlated discoveries with 512 records and sixteen actual
menu grabs/dismissals. The traced run observes eight natural resident GC cycles;
the largest first+final clock-phase sum is 2.7 ms in the emulated AMD64 guest,
not a worst-case/native-CPU pause bound. All pre-input snapshots are running,
without proving overlap at input arrival. Four existing-menu captures are kept;
three have readable controls, while the plain files capture is unsettled.
No additional load, screenshot retry, production build or matrix follows.
All 1,185 runtime/build inputs and installed/native identities remain exact.
Thirty-four fully verified guest duplicates retire (30,442,009 bytes); source,
builds/stages/disks and canonical host archives stay preserved. Owned kernel
paths are absent and the VM powers off normally.
[Acceptance map and handoff](../verification/VERIFICATION-2026-10-24-M2-SESSION-WORKLOAD.md),
[machine receipts](../verification/VERIFICATION-2026-10-24-M2-SESSION-WORKLOAD.json).
Remaining: native-CPU/full-session owner acceptance before M3 and separately
owned release/hardware/toolkit/compositor/assistive gates. Worker GC/worst-case
pauses remain outside the resident observation. No further observer expansion
or tuning is selected by this completed bounded handoff.

## M2.10 native ARM64 execution acceptance

Owner: current M2 implementation chat. Status: merged in PR203 as
`9b395cb49f14b460c5db80ebe9ae9576d69a3e5f`; canonical signature/DCO/tree verified.
Cam explicitly accepts the accumulated M2 session evidence and documented limits
on 2026-10-25 and authorizes M3. M2 owner acceptance is complete; separately
owned native/hardware/release gaps retain their recorded scope.
Outcome: qualify the existing installed ARM64 controller family on the already
running Linux lab under verified Apple hardware virtualization. This is an
evidence checkpoint, not an observer expansion or new controller port.
Bind macOS ARM64/provider/machine/container metadata, guest kernel/userspace,
receipt-matched AArch64 ELF/interpreter identities and representative live
process executable/maps/ancestry. Metadata or an available accelerator alone
does not qualify execution. Preserve historical TCG qualification flags.
Run existing fixed plain/GC workloads and the existing full safe session-action
smoke once each, reusing the exact PR200 installed stage and PR202 test source.
No rebuild, paired comparison, OS matrix, dependency install, privilege/mount/
tracing-policy change or new VNC service. Unavailable kernel metrics remain
unknown. This lab has a nearly full disk: retire only completed uploaded archives
after full canonical-host CRC/payload hash/mode and exact guest SHA/size checks.
Preserve source/build/cache/install stages/disks/other owners. Use a small frozen
test-only upload rather than another complete source tree. Run the full action
smoke in the existing installed environment with the real null device; retain
PR201's separate Python-free namespace proof instead of copying a new root onto
the nearly full filesystem. No fresh Python-free-root claim follows this smoke.
Acceptance: three bounded installed X runs, native executable/process evidence,
unchanged installed/native identities, source-bound archive/cleanup, separate
review and reconciled handoff. Claim only exercised native AArch64 instruction
execution in hardware-virtualized Linux; not bare metal, native AMD64, Ubuntu
baseline, native sanitizers, native paired performance, physical UI or release.
Safe backend peers do not qualify authentication or actual power/login behavior.
Full-session owner review/explicit acceptance remains before M3. Do not infer it
from agent review, merge authorization or successful automated tests.
Dependencies: merged M2.1–M2.9 and the designated preserved ARM64 lab/stage.
Non-goals: features/tuning, further observer changes, new machine/configuration,
M3/M6/M7, broad release/hardware closure. Lead owns execution/evidence/tracker;
delegated analysis/review is read-only. Stop after this finite native subset.

Outcome: the three existing installed X checks pass once each on the preserved
PR200 ARM64 stage: fixed plain workload, separate resident-GC workload and full
safe session-action smoke. Bound AppleHV/macOS ARM64 metadata and matching guest
boot identity, 25 staged AArch64 ELFs and 11/12/37 sampled live process/executable
records support native AArch64 execution for exercised paths. All 100 staged
files, native build identities, 1,185 runtime inputs and 124 test sources stay
exact. Nine natural resident GC cycles are observed; no tuning, rebuild, matrix
or test-logic change. Proc metrics remain partial and kernel counters unavailable.
Eight existing-menu/notice captures are inspected; two published examples retain
actual light and enlarged-font rendering. This is not full theme qualification.
Seven fully verified old upload duplicates retire (53,412,419 bytes), followed
by 59 completed new capture/archive duplicates (5,204,333 bytes). Exact owned
process identities retire; the shared container/machine remains running.
[Native subset and remaining acceptance](../verification/VERIFICATION-2026-10-25-M2-NATIVE-ACCEPTANCE.md),
[machine receipts](../verification/VERIFICATION-2026-10-25-M2-NATIVE-ACCEPTANCE.json).
Owner acceptance: Cam explicitly accepts the accumulated M2 session evidence and
limits on 2026-10-25 and authorizes M3. This completes M2's owner gate. Broader
native AMD64/Ubuntu/sanitizer and physical/release gates remain separately owned;
no further controller port or observer expansion is selected.

## M3.1 image worker dependency ownership

Owner: current M3 implementation chat; LINK-TARGETS-01 #184 / LINK-01 #49.
Status: merged in PR204 as `b53609df8f67c37c358f2effe5a4a3d0f620290c`; canonical signature/DCO/tree verified.
Selected after merged PR203 and explicit M2 owner acceptance, 2026-10-25.
Outcome: replace the broad dependency bag for the private image worker and its
independent direct SVG decoder test with their actual header/link owners. These
sources do not link libfvwm3; core/modules retain that archive's unresolved
transitive dependency closure for a later M3 group. Narrow Fsvg.h's unnecessary
X/Picture umbrella imports, and give image_svg.c its explicit CARD32 header.
Declare X11/XRandR header-only requirements for scale/decoder types, enabled
librsvg plus the existing selected Cairo backend's full package dependencies,
and X11 linkage only for the worker's real X image/effect calls. Preserve global
math/system policy, SVG-disabled software effects, backend selection/floors and
all configuration/image limits. Capture stays an explicit unchanged comparator.
The simpler direct replacement with just X11/librsvg would leave accidental
FreeType/Xft header dependencies; removing those header imports makes ownership
clear instead of copying the entire desktop dependency set as headers-only.
Acceptance: capture before/after compiler/link commands/maps, object undefined
symbols, actual direct/recursive runtime dependencies, target sizes and package/
license ownership. Preserve static/transitive dependencies and report neutral
size/runtime results honestly. Batch header, worker and direct-test changes
before one focused Linux default/reduced build and existing image protocol,
SVG/client/render/effect/native-X checks; compile affected Fsvg consumers.
Check an affected BSD linker/profile early. Full six-target default/reduced/
optional install and broader native/release acceptance stays required at the
combined M3/#184 closure, not after each support edit or this first partial PR.
Record focused passes separately from deferred combined qualification; #184/#49
stay open. No new pure test duplicating Meson source text; existing behavior and
real dependency records are the meaningful oracle for this build-only change.
Dependencies: accepted M2, preserved owner-controlled incremental builds and
fixed native dependency inputs. Non-goals: all-module/core static-library rewrite,
M4 renderer/backend removal, versions/packages/toolkits, performance tuning,
features, M6/M7 or release publishing. Lead owns native execution/integration/
tracker; one implementer may own only the named Meson/header files and a separate
reviewer examines the final change/evidence. Preserve other owners and source/
builds/stages/disks; use small source overlays on the nearly full ARM64 lab.

Outcome: the worker and direct SVG test now use named renderer dependencies;
X11/XRandR headers stay compile-only, the worker owns actual X11 calls, and full
librsvg/backend package closure remains. Linux AMD64 and FreeBSD 15.1 ARM64 pass
one combined default/reduced checkpoint: eighteen pure entries, six real-X
invocations and exact staged worker-copy identities. One additional Linux ARM64
picture-cache unit covers the remaining shared-header test consumer using an
isolated new header and unchanged native archive. Generated config bytes stay
exact. Link-library operands fall from 23/24 to 8/9 for default workers and
14/15 to 2 with SVG disabled; direct decoder tests fall from 23/24 to 7/8.
Loaded library sets/paths and package versions remain unchanged; sizes are
neutral apart from 32-byte default FreeBSD reductions. No package-removal or
speed claim follows. Both full CRC/payload-verified archives are retained on the
host; 130 guest capture/upload duplicates retire (1,947,169 bytes). Cached
sources/builds/canonical stages/disks are preserved and both owned VMs power off
normally. [Report](../verification/VERIFICATION-2026-10-25-M3-WORKER-LINKAGE.md),
[machine inventory](../verification/VERIFICATION-2026-10-25-M3-WORKER-LINKAGE.json).
Next: map static libfvwm3 extraction/consumers before core/module dependency
groups; keep #184/#49 open. Full six-target default/reduced/optional and offline
install acceptance remains at combined M3 closure. This partial target-copy
checkpoint does not claim a full Meson install, static SVG binary, native
sanitizers or release qualification. Production cadence becomes 5/5 on merge;
the next periodic comparison is due then, with no reference reset here.

## M3.2 core and archive dependency ownership

Owner: current M3 implementation chat; LINK-TARGETS-01 #184 / LINK-01 #49.
Status: merged in PR205 as `7476fccc71799f26664f0226c91798fa6d054622`;
canonical signature/DCO/tree verified; branch retired.
Selected after merged PR204, 2026-10-25.
Outcome: make the existing libfvwm3 archive's shared requirements compile-only,
and declare explicit runtime dependencies for the core, FvwmAuto, FvwmEvent,
FvwmMFL and FvwmRearrange. Keep full package dependencies for actual runtime
owners, including enabled SM/ICE and supported librsvg initialization in core.
Keep broad compile visibility where legacy umbrella headers require it. Other
consumers retain their explicit dependency bag in this checkpoint. The simpler
module-only edit leaves hidden archive link propagation and cannot establish
consumer ownership; retain one archive and ordinary link_with rather than split
objects or introduce a dependency framework.
Acceptance: capture every archive consumer's before/after compile/link commands,
archive/object identity and selected link maps/undefined symbols, loaded closure,
package/static metadata and size. Rebuild all genuinely changed consumers and
run the three archive-only pure tests. Retain unchanged consumers only when
commands and object/archive inputs are exact. One combined focused Linux AMD64
and early FreeBSD ARM64 default/reduced checkpoint exercises affected module/
core native-X paths. No new test that merely mirrors Meson text. Generated config
and configuration compatibility stay unchanged. Full six-target default/reduced/
optional/offline install acceptance stays pending at combined M3 closure;
#184/#49 remain open. Run the due PR194/current preserved-browser five-pair
performance comparison without benchmark builds or tuning.
Dependencies: accepted M2, merged M3.1 and existing owner-controlled caches and
lab resources. Non-goals: M4 backend retirement, unrelated header/API rewrites,
new dependencies/toolchains, features, performance tuning, M6/M7 and release.
Lead owns native execution, source/evidence integration, tracker and GitHub
reconciliation; bounded source-only implementation and separate read-only review
follow PROJECT.md routing. Preserve other owners, caches, stages and disks;
retire only fully verified completed evidence duplicates. Stop at one reviewable
PR with documented focused results and remaining combined gates.

Outcome: compile-only archive requirements and explicit core/four-module runtime
owners pass one focused four-profile checkpoint. All compiler commands, ninety
archive objects per profile, archive hash and config stay exact. Exactly eight
link commands change among Linux 138/128 and FreeBSD 136/126 archive consumers;
remaining commands stay exact. The unchanged Rearrange probe still runs selected
X checks; other unchanged consumers retain prior coverage. Selected
archive extraction, direct needed sets and recursive paths stay identical.
Thirty-six registered entries pass (twenty policy/transport, sixteen X), with
no C/test source changes. Rearrange X uses its existing broad-dependency probe;
production minimal linkage has link/map/loader evidence, not probe execution.
Linux file sizes are neutral; FreeBSD reductions are small. No package-removal
or speed claim. Separate source/evidence review finds no actionable defect.
Both full-CRC archives verify 204 manifest entries plus two manifest payloads.
Retire 210 completed guest duplicates (16,978,140 bytes); owned VMs power off
normally, preserving sources/builds/stages/disks and host evidence.
[Source-bound report](../verification/VERIFICATION-2026-10-25-M3-ARCHIVE-LINKAGE.md),
[machine inventory](../verification/VERIFICATION-2026-10-25-M3-ARCHIVE-LINKAGE.json).
Due PR194/current browser comparison completes without builds: overlapping
15.887/16.062 ms median wall samples and equal 29,472 KiB median peak RSS;
browser file grows 3,279 bytes. Preserve merged PR204 as reference 0/5,
1/5 on this implementation's merge. [Comparison](../verification/PERFORMANCE-2026-10-25-PR204.md).
Next: remaining module ownership groups, then combined M3 six-target/default/
reduced/optional/offline install/static acceptance. #184/#49 remain open;
M4 renderer retirement and unrelated cleanup stay separately owned.

## M3.3 remaining production module dependency owners

Owner: current M3 implementation chat; LINK-TARGETS-01 #184 / LINK-01 #49.
Status: merged in PR206 as `856e9e4efb2a8439f714060fb2dc71273ab7a9cf`;
canonical signature/DCO/tree verified; branch retired.
Selected after merged PR205, 2026-10-25.
Outcome: replace broad link bags for FvwmAnimate, Backer, Buttons, Form,
IconMan, Ident, Pager, Script and fvwm-root with their actual runtime owners.
Make Script's private libWidgets compile requirements non-propagating too;
preserve its existing source/archive structure and ordinary link_with. Reuse
existing full dependency objects and all_compile_deps visibility. Prefer simple
named shared groups where real extracted-object owners match; do not invent a
framework, split archives, rename APIs or retire optional backends by inference.
Acceptance: before/after compile commands, archive/object identity, link maps,
undefined symbols, actual loader closure, install mapping and size for all nine
production consumers. Rebuild changed consumers, preserve static/transitive
requirements and supported legacy initialization. Run one coherent Linux default
native-X module checkpoint and reduced-profile build/link/load checks. Use six
existing font/widget/timer/layout/session fixture commands with isolated artifact
paths and exact module copies staged at Meson's install mapping. One font driver
covers all six text modules; Buttons/Script session checks retain real SM/ICE
ownership. This is targeted copying, not a complete meson install. Distinguish
instrumented probes and non-executed Animate/Backer/root targets from exercised
production modules. No C/runtime/configuration change or test mirroring Meson text.
Current Linux/BSD dependency objects already have focused M3.1/M3.2 evidence;
this portable target-list batch does not boot BSD absent a changed platform
contract or concrete failure. Full six-target/compiler/default/reduced/optional/
offline install and remaining static coverage stays at combined M3 closure.
No theme/screenshot repeat without changed UI. Due comparison completed at PR204;
performance cadence is 1/5 after merged PR205, 2/5 on this implementation merge.
Dependencies: accepted M2, merged M3.1/M3.2 and existing owner-controlled native
caches. Non-goals: test-target dependency audit beyond affected widget consumers,
M4 backend retirement, dependency/version/toolchain changes, features/tuning,
M6/M7 or release. Lead owns tracker/native execution/integration/evidence;
bounded analysis/implementation and separate final review follow PROJECT.md.
Preserve other owners, builds, stages and VM disks. Retire only fully verified
completed evidence duplicates; stop at one signed reviewable PR with honest
focused results and remaining M3 closure gates.

Outcome: all nine production consumers now use explicit image/graphics/text/
localized/session owners; Script libWidgets is compile-only. Both Linux profiles
retain every compile command, config, ninety shared archive and twenty-one widget
object identities and both archive hashes. Exactly nine link commands change
among 138/128 consumers; 129/119 other commands remain exact. Selected extraction,
direct needed sets and controlled recursive paths stay identical; all sizes are
neutral. Eighteen exact copies follow Meson's install mapping. Six default staged
X contracts pass through font/widget/timer/layout/session fixtures. An initial
four relative argv values used build binaries, so only those four repeat with
absolute staged paths; original passes/mismatch and first two staged checks stay
preserved. Ten total X invocations; no source/build correction or reduced X.
Without LD_LIBRARY_PATH, reduced text modules resolve transitive PNG from the
system path; private build-provider and ambient package versions stay distinct.
Separate source/evidence review finds no actionable defect. Two full-CRC archives
verify 241 manifest payloads plus two manifest-file hashes. Retire 251 completed
guest duplicates (44,657,580 bytes); owned VM powers off normally, with source,
builds/caches/existing stages/disks and canonical host archives preserved.
[Report](../verification/VERIFICATION-2026-10-25-M3-MODULE-LINKAGE.md),
[machine inventory](../verification/VERIFICATION-2026-10-25-M3-MODULE-LINKAGE.json).
Next: combined M3 six-target/compiler/default/reduced/optional/offline install
and remaining static/package acceptance. #184/#49 remain open. Animate, Backer
and fvwm-root direct execution is not claimed by this group; retain that gap at
the combined checkpoint. No new UI/theme/screenshot qualification, BSD boot,
sanitizer matrix or performance comparison. PR204 reference stays 1/5 after
PR205, 2/5 on this merge; M4 and unrelated cleanup remain separately owned.

## M3.4 issue-closure checkpoint

Owner: current M3 implementation chat. Selected 2026-10-25 after merged PR206
and the user's request for completed issue outcomes rather than more partial PRs.
Status: complete after authorized PR207 merge; canonical signature/DCO/tree verified.
All fifteen profiles across six targets validate 99 pure entries, 105 staged
real-X fixtures, 24 extra program checks and 240 native executable install
identities. Fifteen complete installs, static archive/transitive metadata,
selected package/license/size inventory and LIB-05 floors satisfy the finite
#184/#49/#47 criteria; all three closed completed on merge. #35 is completed and #93
is not planned, with 67 open issues confirmed after reconciliation. See the
[combined report](../verification/VERIFICATION-2026-10-25-M3-CLOSURE.md) and its
machine manifest/inventory. Separate review and signed delivery remain required.
Closure targets: LINK-TARGETS-01 #184 and LINK-01 #49 together; include LIB-05
#47 only when its distinct dependency/interpreter-floor inventory is complete.
Reconcile accepted DEAD-01 #35 now: historical source dispositions exhaust its
named scope; do not invent additional inactive-code work or rerun unchanged code.
Outcome: one requirement-to-evidence manifest for all shipped native target
owners, with retained passes and the exact missing six-target/compiler/default/
reduced/optional/offline-install/X/static-transitive/package-size/license checks.
Run missing affected coverage once in reused owner-controlled caches; preserve
original failures, resource ownership and separate release/native/hardware gates.
No new partial production-target slice, renderer/backend replacement or tuning.
A reproduced registration defect is included: non-session Form/Buttons/Pager/
Script fixtures were nested under sm.found(), hiding unrelated reduced-profile
coverage. Move only their test-registration block outside that guard; preserve
default commands/compiled bytes and retain passed default evidence by exact
config/compile/link/selected-fixture/installed-identity comparison.
Keep #11/#13 advisory/vendor and M4 #183/#46 outcomes distinct. M4 mapping may
proceed read-only; actual removal follows accepted M3, as the register requires.
Acceptance: exact frozen sources/targets/config, complete actual installs and
loaded closure, affected policy/X profiles, package/license/installed-size
inventory, finite dependency-floor record and separate final review. Close only
issues whose original owner criteria pass; keep remaining broad owners open with
concrete gaps. Do not lower counts by renaming, silently narrowing or splitting
unfinished work. No fresh full matrix for the bookkeeping-only #35 closure.
Lead owns tracker, native work, reconciliation and signed delivery. Performance
reference PR204 is 2/5 after merged PR206; no comparison is due. Keep new work
bounded to this closure checkpoint and retire only verified completed duplicates.

Read-only M4 preparation identifies one related follow-on batch: verify the
maintained librsvg API floor on supported packages; remove obsolete backend
detection/options and pre-floor initialization/render branches; align feature
checks, package instructions and summaries; qualify maintained SVG plus disabled
SVG/raster fallback, relative resources, scaling and worker limits together.
#183 owns that finite removal. #46 additionally needs an explicit disposition
of its optional renderer comparison; #8 retains wider image/release scope.
No M4 removal starts before accepted M3, and this map closes no issue.

## M4 SVG backend consolidation

Current verification: all seven selected profiles pass: 62 units, 20 real-X
fixtures, 144 exact worker-frame comparisons, 24 paired negatives, SVG-off
refusal and seven full installs/native112 identities. The original OpenBSD
AMD64 preparation reboot failure has zero native credit; its identical-input
retry passes and cleans up normally. #183 completed when PR229 merged as
`1f80945c91e26cf39ece071ba3b338dba683f964`; canonical signature/DCO and
reviewed tree verified, branch retired and Project Done. #46's later renderer
comparison stays open.
[Source, scope and retained failures](../verification/VERIFICATION-2026-10-25-M4-SVG.md).

Owner: current implementation chat; selected 2026-10-25 after the authorized
merge of PR207 (`14604024459b1504869d456d009433027f7f3b2a`). Canonical
signature/DCO and exact reviewed tree pass. #184/#49/#47 are closed completed;
64 open issues remain. M3's accepted dependency/profile evidence is retained.

Outcome: finish SVG-CONSOLIDATE-01 #183 as one coherent removal batch. Use
librsvg >=2.52's existing modern intrinsic-size/render-document API and Cairo;
retire obsolete backend detection/options, pre-floor input/dimension/render
branches, deprecated dimension aliases and old global initialization calls.
Separate this API minimum from upstream maintenance/security policy: use vendor
maintained patched packages; no new security certification or package upgrade.
Use the real M3 link map when dropping initializer-only runtime edges; preserve
full renderer dependencies and archive transitives. No new renderer, toolkit,
C++ package, FVWM configuration migration or rendering algorithm change.

Acceptance: trace callers and actual supported package versions before removal;
configure refuses old enabled APIs/missing Cairo and honors SVG-disabled; keep
relative resources, shipped artwork, raster/XPM fallback, alpha/geometry/scale,
refusal/cancellation and worker bounds. Update options, package instructions,
manuals, dependency/license/size inventory together. Run one combined affected
Linux gate, early affected BSD configuration/link check, and required selected
six-target SVG/fallback/worker acceptance using reused caches and exact valid
M3 evidence where unchanged. Do not repeat the entire M3 fifteen-profile suite
or qualify unrelated session/controller/Go code. Record missing coverage rather
than closing #183 prematurely. #46's later alternative-renderer evaluation stays
separate; no inferred LunaSVG adoption or blanket parent closure.

Lead owns tracker, integration and native execution. Bounded native-source
implementation and separate final review may use the selected routing policy;
observed model metadata remains unverified when unavailable. Performance PR204
is 3/5 after PR229; no benchmark or tuning is due.
