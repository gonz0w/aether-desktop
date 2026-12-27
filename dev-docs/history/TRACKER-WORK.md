# October and November work log

These records carry the dates, decisions, failures and pending checks
of the original work. Read “current” as of each entry. Follow the
[tracker](../PROJECT-TRACKER.md#execution-order) for priorities and
[current platform scope](../decisions/AETHER-DESKTOP-2026-12-18.md)
for qualification. Moving a record does not close its issue.

Updated: 2026-11-07. This is the active tracker. Retired milestone planning and
upstream notes live under [history](../history/README.md). Update status with
evidence, not estimates; use [the current index](../README.md) for project guides.

Current findings and verification gaps are summarized in
[SECURITY-STATUS.md](../SECURITY-STATUS.md).

Current work Z1 — workspace tools, #221/#223, 2026-11-07.
PR373 is merged as670b2d989fc2093f7bf89dd1fa8c9ed0aeb69e56; canonical
signature/reviewed tree/parent/Cam DCO verified. #214/#215 closed/completed;
Project Done, clean main synchronized and completed refs retired.
Lead owns integration/GitHub/native execution on codex/r1-workspace-tools.

Selected related R1 feature issues: named scratchpads #221 and compositor-free
window/workspace overview #223, using accepted #213 identities, #212 native
layout, #215 icon/text fallbacks and #70 snapshots. No #220 layout algorithms,
#222 docking restoration, compositor, thumbnail capture, mandatory app/font/
toolkit, matching language, arbitrary user-file rewrite or new state authority.

Bounded outcome: structured actual-pixel workspace/window facts; generation-
checked switch/move/interactive pointer move; searchable virtualized overview
as a mutually exclusive mode of the current palette; coalesced updates and
focus/teardown handling; up to16 named exact class/optional-instance scratchpads
with literal user argv, unambiguous claims, one pending launch and desired-
visibility coalescing; summon/dismiss/work-area placement and guarded focus
return. Core owns live state/identity/claim leases; Go owns observed UI/config
and the existing isolated literal-argv launch path, never authoritative windows.

Prefer a live claim, otherwise exactly one match; ambiguity or unsupported
transient/sticky/fullscreen relocation refuses without launching another app.
Pending launches survive helper loss as bounded core leases. Expiry becomes
uncertain, requiring explicit retry after a fresh scan; no automatic second
launch. Full WM Restart is conservatively uncertain for unmatched definitions;
existing matches remain claimable. No persistence journal is implied.
The [wire/ownership contract](../decisions/WORKSPACE-TOOLS-2026-11-07.md) freezes
the two implementation lanes before coding.

Acceptance: complete both frozen five-criterion maps: keyboard search/switch/
move and selected native pointer drag; stale/disappearing/large collections;
identity reuse, delayed/rapid/failed launch, helper/core restart, ambiguity,
unsupported flags, topology/workspace/scale changes and focus ownership.
Preserve supported configuration and command ordering. Implement the entire
related batch with pure regressions before combined checks. Reuse unchanged
passes; one affected policy/build/native-X checkpoint with three configurations
and screenshots, plus only concretely affected target/sanitizer gates. Do not
add marginal measurements or a full matrix for PR creation. The named native
input/executor/attempt budget freezes before execution. Separate integrated and
signed-head review precede one PR, with Closes markers only for complete maps.

Z1 implementation is source-complete; live interaction fixture is being finalized.
Separate source review found two Go decoding defects (signed observed source
pages and the definite launch-failed reply code); both have scoped regressions
and are repaired before execution. No Z1 build/runtime pass is claimed yet.
The selected combined checkpoint uses the existing owned Linux ARM64 profile,
unchanged 2 GiB VM/container/SDK/library identities, source/control hashes and
foreign-process admission guard. One affected incremental core/Desktop/Prompt
build; four C policy/snapshot tests; five affected Go packages plus coordinator
race; two isolated recipe-derived ASan/UBSan C targets; one manual render; one
three-theme native scratchpad/overview scene and screenshots. No fresh dependency,
install/default-server/BSD matrix or performance campaign. Maximum 25 minutes
candidate / 30 minutes active lab / 128 MiB exported evidence, one combined run
plus at most two diagnosed focused repairs; retain passing checks. Freeze all
inputs and obtain separate evaluation-input preflight before lead dispatch.
Stop repeated unexplained failure or missing required gate; unresolved frozen
criteria remain open rather than being promoted to passes.

Z1 first combined attempt stopped in incremental compilation: the new core
implementation omitted its palette-policy include. No unit/native suite ran;
Meson regeneration and completed objects are retained. Correct the include and
continue the remaining checkpoint incrementally under focused repair1/2.
Owned container and VM shutdown are confirmed; failed receipts are preserved.
Repair1 conservatively debits180seconds from both cumulative envelopes: at most
1320seconds candidate and1620seconds active lab remain, not fresh budgets.

Z1 repair1 result: the production core/Desktop/Prompt build and all four C
policy/core/snapshot tests pass. Four sibling Go packages pass; the controller
package exposes unconditional scratchpad-Form closure on idle shutdown and a
notice-wrapping test-oracle defect. Repair2/2 preserves the existing owned-view
shutdown contract and checks the complete decoded submission notice. Reuse the
five passing build/C commands and four unchanged Go packages; rebuild only the
changed Go consumers, then finish controller/race/scoped-sanitizer/manual/native
checks. No Z1 native-X run has happened yet. Debit another180seconds from both
shared envelopes: at most1140seconds candidate /1440seconds active lab remain.
Both prior guests shut down cleanly; failed receipts and actual source/build
postimages are preserved. Stop if this final focused repair cannot qualify;
checkpoint remaining acceptance explicitly rather than renewing its budget.

Z1 current result — implementation checks pass; native bootstrap blocked.
Build/core4units, all five Go packages, controller race, both scoped guest
ASan/UBSan targets and manual render pass with valid earlier results reused.
The shared native harness times out waiting for its initial application catalog
before entering the new workspace scene. No screenshots/new UI cases pass;
Dune/Classic are unrun. No cleanup or observer-X errors; owned VM/container
shutdown confirmed. The recorded one-run/two-repair limit is exhausted.
[PR374](https://github.com/gonz0w/aether-desktop/pull/374) is published as a draft.
Feature head5af9435a244c9fde07b6498038a555f4a66fa3a5 has a canonical valid
GitHub signature, reviewed tree/sole parent and Cam DCO. Separate source and
signed-head draft reviews pass. Keep #221/#223 open/in-progress and do not merge.
Read-only diagnosis proves two applications were committed; the old fixture
serialized the third Exec with shell quotes rejected by the shared Desktop
Entry parser. Reuse the existing installed-XDG two-stage serializer in source;
that fixture-only correction is reviewed but unrun at the limit. Next action:
a finite corrected-fixture/UI checkpoint using the retained implementation
passes, then screenshots and frozen closure maps. No mask regression is proven.
[Results and remaining acceptance](../verification/VERIFICATION-2026-11-08-WORKSPACE-TOOLS.md).

Z1 continuation, 2026-11-09. Owner requests remaining PR374 UI qualification.
Use the retained Linux ARM64 binaries and receipts, with only the corrected
Exec fixture overlay. Lead runs the three theme scenes and captures, with
independent input review before dispatch and acceptance review before handoff.
One UI run and up to two diagnosed repairs share a 25-minute active lab
budget. Reuse completed cases where inputs are unchanged. Preserve failures
and stop on an unexplained recurrence or missing prerequisite. No platform,
install or performance matrix. Both issue closures depend on their frozen maps.

Z1 continuation result. The corrected fixture passed 30 native cases across
Slate, Dune and enlarged Classic after two fixture-only observer repairs.
Nine captures are retained. Build, C/Go, race, sanitizer and manual results
were reused. Owned lab shutdown is confirmed. Visual inspection found
right-edge clipping of the enlarged Classic overview and Pointer Move control.
PR374 stays draft. The next bounded checkpoint compacts the overview and
confirms all controls fit in enlarged Classic. #221/#223 remain open for real terminal,
live transient, identity reuse and mixed topology/scale qualification as
applicable. [UI evidence and captures](../verification/VERIFICATION-2026-11-09-WORKSPACE-UI.md).

Z1 layout repair, 2026-11-11. Move the overview actions below the marked
label and shorten the help rows. Keep the existing commands and key bindings.
Rebuild Desktop incrementally, run the overview unit cases and the enlarged
Classic scene with a decorated-frame bounds assertion and screenshot. Reuse
the other theme, core, sanitizer and manual evidence. One focused run and one
diagnosed correction within ten minutes of owned lab time.

Z1 layout repair result. Incremental Desktop, overview units and all eight
enlarged Classic cases pass. The decorated frame fits within 1440 × 1200,
and visual inspection confirms the title bar and every overview control fit.
PR374 is ready for review. The broader #221/#223 qualification maps stay open.
[Focused result and fresh screenshot](../verification/VERIFICATION-2026-11-11-WORKSPACE-LAYOUT.md).

PR374 merged as d74b839072c2ab7e2901f354edb38c4345adc1cb. The signed
squash tree matches the reviewed candidate. The #221/#223 follow-up batches
overview workspace activation, nonzero page movement and live transient
refusal in the existing Slate scene. Reuse the layout checkpoint binaries
and existing theme and policy receipts. One focused scene and one diagnosed
repair within eight minutes of owned lab time. Keep the broader open gates
with their owners for the next shared checkpoint.

PR374 follow-up result. All 16 Slate cases pass on the merged build.
The focused run adds evidence for workspace activation through the overview,
movement to nonzero page (1,0) and live transient refusal without a second
launch. Existing layout, other theme and policy results were reused.
[Follow-up evidence](../verification/VERIFICATION-2026-11-11-WORKSPACE-FOLLOWUP.md).
Keep #221/#223 open for real terminal, identity reuse and topology/scale
qualification as applicable. The next placement feature batch can combine
#220 layout and #222 docking work around committed topology and placement
ownership, then cover the shared monitor cases in one checkpoint.

PR377 merged as f809dadc926cddce26d96e86d28dfb9155219162. The verified
squash tree matches the reviewed candidate. Retain all 16 Slate passes.

Start the #220/#222 layout and docking batch on codex/r1-layout-docking.
The source audit found a missing placement ownership guard shared by both
consumers. Implement that core boundary first, then explicit per-desktop
layout and scoped docking profile restore. Fold #221/#223 mixed-monitor
cases into one owned Xorg dummy session once both consumers are available.
The batch record names the authoritative paths, preservation rules and
shared native checks.
[Layout and docking batch](../decisions/WORKSPACE-LAYOUT-DOCKING-2026-11-11.md).

Layout/docking foundation in progress. Record per-allocation placement
revisions at frame and workspace changes, including recapture, and distinguish
viewport translation. Guard overview move and drag admission with the captured
revision. Add the columns/master-stack planner and exact docking connector
resolver. Build the affected core once and run the five shared policy/core
units together on the retained Linux profile. Reuse the earlier UI evidence
and reserve the mixed-monitor run for the layout and docking consumers.
The initial core build and both new policy tests passed. The overview test
overwrote its prepared row while checking admission refusal. Check the
prepared row before admission reuses its output buffer. One focused test
repair reuses the core and policy results and completes the remaining units.


Layout/docking foundation result. The affected core and all five policy/core
units passed on the retained Linux profile. The two policy units cover both
features. The overview tests check stale placement admission and dispatch.
Keep the foundation in the feature branch while wiring layout and docking
consumers. The combined mixed-monitor run remains queued with #221/#223.
[Foundation evidence](../verification/VERIFICATION-2026-11-11-PLACEMENT-FOUNDATION.md).

Layout/docking command checkpoint. Wire explicit WorkspaceLayout columns,
master-stack and floating, and named same-session WorkspaceDock Capture and
Restore, through a shared guarded placement path. Preserve newer geometry,
honor constrained sizes and retain client pixels during dock moves. The
profile persistence, cross-restart matching and panel/settings fields remain
open. Reuse the foundation build and prior policy and theme evidence.
Run one affected core build, its changed workspace unit, command metadata
unit and a single Xorg dummy mixed-monitor scene for #220/#221/#222/#223.
Capture the shared scene. Budget one run and one diagnosed correction in
twelve minutes of owned lab time.
The first run stopped in the affected build because the new command sources
need execution-context declarations before the command table header. Retry
only this checkpoint with the corrected include order and the existing build.
The affected Linux ARM64 build, workspace core unit and Go metadata unit
passed with 34 prior commands reused. The mixed Slate scene reached the
two-output topology at scales 1× and 2× and confirmed the primary strut.
The columns assertion then timed out before any completed cases or captures.
Retain the passing build and units for a fixture-only diagnostic run. The
fixture now saves both geometry samples and attempts an early failure
capture. All four issue qualifications remain open.
[Mixed checkpoint evidence](../verification/VERIFICATION-2026-11-11-WORKSPACE-MIXED.md).
The columns timeout was traced to the new guard treating the legacy
rectangle comparator's zero result for identical coordinates as false.
With the owner's request to continue, compare the four fields directly
and run the affected core build and the shared Xorg scene. Reuse the
passing workspace core and Go metadata units. Lead owns execution in the
same Linux ARM64 guest. Allow one run and one diagnosed correction within
twelve minutes of owned lab time. Capture columns and the overview after
replug. Persistent profiles, restart matching and full release gates
remain separate. The resumed scene observed two valid columns and a
hinted window left in its original geometry. Its nearest-grid width
rounded one pixel above the cell. Retry the constrained size once below
the rounding midpoint and keep the final cell bounds guard. Rebuild
only the core and rerun the same scene as the diagnosed correction.
That run passed the first five cases and captured columns. The unplug
oracle incorrectly required cached workspace rows and the committed
active topology to contain the same names. After preserving that result,
run one fixture-only checkpoint against the exact passing core build.
Select active workspace rows by the committed topology and keep the
independent overview assertions. Reuse all passing builds and units.
Stop after this owned Xorg scene and record any remaining failure.
The fixture-only run passed six of nine cases. Overview refresh
after unplug passed, and dock fallback reported three placements.
The pixel assertion used sizes from before a preceding ordinary
cross-scale move. The fixture now records immediate pre-restore and
post-restore geometry. Keep the passing binary and columns screenshot.
Fallback, scratchpad summon and replug assertions await the next run.
Owner cadence update. Complete the accepted feature batch before running
the shared acceptance checks. Capture the finished feature after the
assertions pass, with intermediate captures limited to debugging.
For this batch the remaining question is fallback pixel preservation,
scratchpad summon and replug restore. Run the existing combined scene
once in the owned Linux ARM64 guest, reuse the exact core and passing
checks, and allow one diagnosed correction. Lead owns review and PR
preparation. Full platform qualification remains at the release gate.
Final combined scene passed all nine cases using the same core binary.
Retain the final post-replug capture and integrate the command slice
as one PR after review. Remaining issue-level acceptance stays tracked.





Y2 current result — PR373 expanded #214/#215 checkpoint passes, 2026-11-07.
Four component-setting stories plus shared invalid-image fallback for three
consumers are implemented. Five affected Go packages, normal/disabled helper
builds, all six Go OS/architecture profiles, three manuals, corrected Classic's
four component cases and final13 mixed-icon cases pass. All23 preceding command
passes are reused after two fixture-only repairs. Nine new captures inspected;
all owned labs stop, foreign VM untouched. The five-criterion
closure maps are complete; integrate after separate review to close #214/#215. #75/full R1 release gates stay separate;
no cold-SVG self-destroy, native BSD or full install/release claim is made.
[Combined results and frozen maps](../verification/VERIFICATION-2026-11-07-COMPONENT-COMPOSITION.md).

Y2 current batch — expanded PR373, #214/#215, 2026-11-07.
Owner directs implementation before combined testing. Lead owns integration,
tracker/GitHub and native execution; one icon implementer owns the shared
renderer and menu/directory/tray adapters. Preserve other owners' work.

Outcome: deliver Y1's four component stories together with invalid-image
fallback and healthy-sibling isolation for application menus, directory roles
and tray batches. Classify asset-local malformed/vanished inputs separately
from cancellation, invalid requests, aggregate limits and publication failure.
Keep strict rendering available; optional consumers share one fallback path.
Malformed selected theme metadata yields explicit text fallback without inventing
new inheritance precedence. Keep usable labels/actions and bounded diagnostics.

Analyst/source reconciliation finds no six additional mandatory features:
launcher/Form roles satisfy the finite component mapping; no panel API/schema,
new cache quota/garbage collector/watcher, resolver/asset rewrite or marginal
tuning is selected. Exported immutable images retain their references; worker
exit is not a last-reference acknowledgement. Existing per-job bounds remain. Select A5's explicit durable-export lifetime
contract in the named-icon decision: manually retire only after all live/saved/
copied references disappear; no cumulative disk quota or automatic GC claim.
#75 consumes this evidence; its physical/assistive/release criteria stay owned.

Acceptance: compose retained settings/migration/recovery/role passes with new
asset-local fallback and mixed healthy/bad-item regressions, while hard failures
still refuse the job. Finish corrected Classic Form/editor/reset acceptance,
invalid/disabled-format text fallback, fresh-generation replacement, and updated
manuals/examples/screenshots in one combined checkpoint after implementation.
Reuse passing checks whose inputs/contracts are unchanged. Review both frozen
five-criterion maps before using Closes #214/#215; an unavailable gate is not a
pass. Reuse accepted numeric contrast, resolver, asset/license/install and native
consumer evidence; full R1 release qualification stays separately owned.

This expanded owner-selected delivery supersedes Y1's small source boundary.
Before native execution, record the finite combined inputs/executor/commands
and one diagnosed focused-correction allowance; stop repeated unexplained
failure. It does not renew Y1's exhausted campaign. No per-helper campaigns or
all-OS rerun solely for a PR; one compact summary/evidence index for Y2.

Y2 implementation complete; selected combined checkpoint (lead execution only):
five affected Go packages; one incremental menu/directory/worker build; two
compiled icon-format-disabled producers; five additional OS/architecture Go
cross-builds of those three helpers (native Linux ARM64 supplies the sixth);
three affected manual renders; corrected Classic component scene only; one
mixed-invalid/healthy icon scene across three configurations, quarter scale,
source replacement and disabled-format text fallback. Reuse five unchanged
settings packages, normal C request unit, earlier Slate/Dune component scenes
and two unchanged manuals. No C rebuild/install/all-platform X matrix or new
benchmark/sanitizer/race campaign: no changed C, concurrency or OS API.

Admit only the existing stopped owned Linux ARM64 profile with fresh host/VM
inventory and unchanged resource identities. Freeze source/control inputs before
dispatch. Combined candidate cap25min, active-lab30min,128MiB evidence; existing
shutdown-only reserve remains. One combined run plus at most two diagnosed
focused repairs within that envelope, reusing passing commands. Hard stop on
repeated unexplained failure or a missing executor/gate. Cross-build outputs
are hashed then retired immediately; preserve current reusable build/cache.

Y2 admission-only stop: the unrelated VM restarted (PID57455 became73238),
so the exact-PID guard refused before any owned start or product command.
Preserve that receipt. Resource admission now allows at most one foreign
qemu-system-aarch64 process with RSS at most8GiB plus one owned2GiB Podman VM
on the128GiB host. Recheck count/name/RSS and owned stopped/idle identities
before starting. This avoids treating another owner's routine restart as our
workload identity; no foreign control or performance claim is selected.
Zero product work or owned VM start occurred in the stopped admission. The
holder's final receipt now treats cleanup as inapplicable when start was never
attempted; attempted owned resources still require confirmed shutdown.

Y2 first combined result: all23 preceding commands pass, including all five
Go packages, three normal/two disabled producers, fifteen cross-builds, three
manuals and corrected Classic's four cases. Mixed icons pass application and
directory cases in Slate/Dune plus Classic application, then fail to remap the
Classic directory. Source diagnosis finds the fixture retries Popup after its
DynamicPopDownAction has destroyed the directory menu. Production is unchanged.
One focused fixture correction republishes before directory retries, records
attempt/map/pixel state and deliberately witnesses directory dismissal/recreation.
Retain strict pixel thresholds and timeouts. Reuse all23 passes; run only this
failed mixed-icon scene with a10min candidate/15min active cap inside Y2's
original envelope. Owned shutdown is confirmed and foreign VM is untouched.

Y2 first focused result: only the mixed-icon scene ran. Remapping succeeds,
but Dune directory's image stays unready through repeated recreation. Source
analysis identifies deferred displayed-menu image commits plus last-subscriber
cancellation on self-destruction; repeated publication also changes file inode
identity. Pointer movement or more retries would not establish readiness.
Final focused correction reuses the accepted Lucide exact-path persistent
readiness-menu pattern after each completed publication, retaining the image
reference while checking the original unmodified directory menu. Keep strict
pixels and lifecycle remap witnesses. This qualifies ready-image presentation
and per-item fallback, not cold SVG activation for self-destroying menus.
Only this scene runs again; all23 passes remain reused. Last diagnosed repair,
8min candidate/12min active cap within Y2's original envelope; hard stop on any
further failure. Both executed labs shut down and preserve raw failure evidence.

Y1 current outcome — draft checkpoint, 2026-11-07. Four #214 component stories
are implemented with eight settings and compact editors. All five Go packages,
targeted native/Go builds, corrected request unit and both manuals pass.
Slate5/Dune4 native cases pass; the real maximum-font reply is10801bytes.
Seven raw captures are inspected. Classic stops on strict menu-width growth;
remaining enlarged Form/editor cases are unrun. Static review identifies the
cross-family width oracle; a same-family/geometry-recording fixture repair is
source-only and unqualified. All owned resources stop.
The remaining-only execution is exhausted: no further native run this turn.
Preserve passing checks and unresolved Classic acceptance in the draft PR;
#214 stays open. See [source-bound results and continuation](../verification/VERIFICATION-2026-11-07-COMPONENT-COMPOSITION.md).
No all-OS/install/benchmark repeat or marginal tuning joins the batch.
The pickup plan and diagnosed amendments below remain historical evidence.

Current work, Y1 — independently composed desktop components under #214,
2026-11-07. PR372 merged as `0333fe370db7d1924470228dc439864ac16c11c1`:
reviewed tree, valid canonical signature, expected parent and one Cam DCO verify.
#218 is closed/completed with all five criteria linked; PR/issue Project states
are Done and the completed branch is retired. Lead owns integration, tracker,
GitHub and native execution on `codex/r1-component-themes` at that base.

Selected issue: #214. Four related feature stories: independent launcher
flat/relief styling; separate launcher item/title fonts; separate future owned
Form body/input/button fonts; independent launcher/Form density overrides.
Reuse the existing global desktop defaults, border/icon controls and one private
atomic preference store. Eight inherited-by-default keys use schema12; exact
older schemas load without rewrite. Effective scoped key wins over effective
desktop default, then configured profile baseline. Version2 component roles
report this fallback and fixed native corner radius0 honestly. No per-widget
source claim. Use compact shared editor scopes for defaults/launcher/forms,
keeping full group:desktop IPC scope and its existing metadata factoring.

Settings implementer owns registry/migration/pure projection/query/UI plans and
its tests; controller implementer owns command publication, submitted tuple,
scoped native editors and consumer regressions. Lead owns manuals, combined
native fixture/captures, evidence and final review. Preserve all other edits.
No icon resolver/asset reimplementation, live-panel font/layout API, live Form
font replacement, new C renderer, arbitrary user-file rewrite, rounded-corner
engine, marginal tuning or performance comparison joins this batch. #215's
accepted resolver/assets stay accepted; broader #214 acceptance remains open.

Acceptance: independent scoped values persist/reload/reset and retain module
precedence; inherited font/density and style restoration use documented profile
baselines; only SlateLauncherStyle and new owned Forms consume the new axes.
Existing Form identity/font remains unchanged. Deferred resource preview keeps
using the submitted tuple until recovery. Reject unrepresentable fonts before
publication. Preserve the existing8KiB provider reply ceiling with shared metadata factoring
and compact enlarged-text editors.
Implement the entire four-story batch before focused affected Go builds/tests;
run one combined native three-configuration scene and capture new UI once.
Reuse X1 and earlier unchanged checks, no all-OS/install/benchmark repeat.
Separate source and signed-head review plus canonical proof precede one PR.
Native campaign admission/attempt budget is recorded before execution; routine
checks run once, diagnose actual acceptance failures, stop repeated unexplained
failures instead of adding optional work. Pure policy regressions are written
with the behavior; test-first native execution is deferred to that combined
checkpoint because this host is macOS. No unexecuted pass is claimed.

Y1 combined checkpoint selection: five commands after the whole implementation:
five affected Go packages (settings/controller/inspector/worker/completion), one
incremental build of Desktop/worker/Prompt, two manual renders and one real-X
component scene across Slate/Dune/enlarged Classic. Prompt is included because
completion enumerates the expanded registry. Its old owned-build identity is
measured before replacement; it is not executed. C/core/native module binaries
and archive remain unchanged, reusing X1 ownership/sanitizer qualification.
No new concurrency or OS API requires a race/C/all-platform campaign here.

The scene checks launcher versus Form geometry independence, separate next-start
Form font roles with unchanged existing windows, scoped reset isolation, compact
editor keyboard navigation and Cancel, with three captures per configuration.
Inspector v2/fallback validation and its unchanged128row cap receive focused Go
coverage; the public provider/MFL8192byte ceiling remains intact and its maximum
valid setting/override fixtures run in that same composed test command.

Lead alone admits the existing stopped/idle Linux ARM64 profile after fresh
128GiB/no-other-VM inventory, with unchanged CPU/RAM/disk, source/ELF/metadata/
SDK/tool controls and confirmed shutdown. One qualification plus one separately
reviewed diagnosed correction,30min active-lab/128MiB maximum, with a20min
candidate cap reserving admission/export time. Shutdown-only cleanup remains
separately bounded to10min so a failed check cannot strand owned resources.
Stop/replan repeated unexplained failure. Export actual metadata before assertions. Preserve successful affected
checks instead of rerunning them after a correction. Source and inputs freeze
before dispatch; no new packages, dependencies, installs or benchmark work.

Y1 first qualification: four Go packages pass; the controller's sole failure
is the complete maximum-string/override reply fixture, up to11272bytes against
the old8192byte ceiling. No native/UI/manual or binary build ran. Allnine ELF,
archive and metadata controls remain unchanged; owned resources stop cleanly.
This is a real acceptance failure, not a passing8KiB result.

Lead amends the bounded reply choice for this feature prerequisite: preserve
ordinary readable JSON and raise only desktop settings query/set/reset/reload/
validate results to16KiB (64existing256byte chunks). File/provider/session/
operation replies retain8KiB, core queries32KiB; request limits, queue/client/
wait caps and deadlines remain. Pending reply storage is allocated on demand;
settings assembly can use up to8KiB additional bytes per active request. No
new codec, parser, store or dependency. Existing internal protocol-change
policy permits this consumer/documentation update without a configuration
migration; separate analyst review finds no conflicting product requirement.
This supersedes Y1's initially selected8KiB desktop-result bound above, not
other resource limits. Actual regression coverage must pass the new bound;
never describe the previous8KiB failure as successful qualification.

The single diagnosed correction owns the Go producer, exact MFL result-kind
limits, boundary/roundtrip tests and manuals. Reuse the four passing Go packages;
rerun the affected controller only, incrementally build MFL/request-unit plus
three Go consumers, execute the request unit once, then the previously unrun
manual/UI commands. C allocation/ownership/framing is unchanged; both fragment
assembly and final JSON validation share the same explicit limit selector.
Retain original receipts and the same attempt/resource budget; no new campaign
or marginal tuning is selected. Review the correction before dispatch; another
unexplained failure checkpoints rather than renewing the attempt.

Y1 campaign STOP/checkpoint: the selected qualification and its one correction
are exhausted. Corrected controller tests and the combined MFL/request-unit/
three-Go build pass; the first request-unit execution aborts in its new fixture.
The fixture incorrectly puts synchronous files-list/register operations in the
asynchronous fragment table; production correctly refuses those fragments.
No manual/UI run occurred. Both failed receipts and all passing package/build
results remain intact; all process groups and owned resources retire.

Explicit remaining-only replan under the same lead/work/execution authority:
change only that test classification, retaining all real asynchronous16/8/32KiB
boundary cases and adding explicit local-operation fragment rejection. No
production source, protocol, feature scope or executor changes. A separate
review confirms the cause and permits this finite replan after checkpointing;
it grants no new authority. Reuse all five package passes and the MFL/Go build.
Admit the actual post-build source/ELF/archive/metadata controls, then run only
one incremental request-unit rebuild, that unit, the two unrun manuals and the
unrun three-configuration UI scene. This is a new remaining-check plan, not a
reset of the stopped campaign or a repeated broad qualification.

One remaining execution only, hard stop on any further failure. Keep the original
128MiB overall output budget and30min active-lab envelope; prior native work
used12.798seconds. Reduce remaining candidate execution to15min and active-lab
allowance to28min, retaining the separately bounded shutdown-only reserve.
Preserve all historical evidence and re-review the exact remaining plan before
any native effect. Do not rerun Go/MFL/Prompt checks or add optional work.

Historical X1 — finish #218 static theme provenance, 2026-11-07.
Cam directs substantial feature implementation and issue closure; marginal
measurements and polish wait. PR371 merged as
`91390eb1e1c158b0404a33fe1e5073220d93f348`: exact reviewed tree, valid canonical
signature, expected sole parent and one Cam author DCO verify. Clean main is
synchronized and the completed branch retired. Lead owns tracker/GitHub writes,
integration and execution on `codex/r1-theme-provenance-closeout`.

Selected owner: #218. One coherent batch completes source ownership and truthful
replacement/copy/preview explanations for existing static Colorset, MenuStyle
and decoration query inventory, bounded redacted inspector presentation and a
five-criterion acceptance reconciliation. C and Go implementation have separate
file ownership after read-only lifetime analysis. A routine #214/#215 evidence
inventory informs later selection only, not another implementation lane.

Acceptance: file/span/include survives closed files and follows asynchronous
publication, copies and restored previews without dangling references. Latest
aggregate definition operations never claim every field or a dynamic winner.
Default/unavailable/preview/copy states are explicit; retained sources have a
shared finite cap. Preserve query bounds, redaction, generation and read-only
behavior. Write focused ownership/serialization/projection regressions and one
combined real-X fixture. Exclude per-bit/per-face history, new theme options,
rendering polish, broad refactors, full matrices and marginal benchmarks.

Implement the whole related batch before affected incremental builds and
separate review. Reuse accepted unchanged checks; required new runtime coverage
runs once at the major-feature checkpoint with representative theme captures in
that same run. No per-domain campaigns. Record remaining acceptance honestly;
merge cannot promote queued checks to passes. Routine checks get one run and
diagnosis; a larger native campaign gets a bounded admission before execution.
Stop/replan repeated unexplained failures. Reviewed signed-head and canonical
verification precede integration. Close #218 only with linked frozen-criterion
results; incidental discoveries do not become extra R1 prerequisites.

X1 combined checkpoint selection: one existing native Linux ARM64 profile,
13 commands for the entire three-domain implementation: incremental core/two
unit build, two normal units, inspector/worker Go tests, two configured helpers,
two scoped ownership sanitizer build/runs, two candidate manual renders and one
native scene across Slate dark, Dune light and enlarged Classic. No dependency,
concurrency, package or install contract changed: no extra library-closure/race/
all-OS campaign or comparative benchmark is selected. Prior concurrency and
six-target source foundation results retain their original scope; release gates
remain separate. Native scene covers nested sources, same-value/rejected menu
and decor clauses, copy donor destruction, scalar preview restoration/confirmation/
expiry/conflict and read-only keyboard/source presentation with three captures.

Lead alone executes the frozen source/driver in the existing owned reusable
workspace. Fresh inventory:128GiB host, zero other VMs, owned machine stopped;
retain strict zero-other-VM/idle/identity/shutdown controls and unchanged CPU/RAM/
disk. One qualification plus one separately reviewed diagnosed correction,
45min/128MiB total. Verify current W2 source/build/tool/SDK controls before sync;
write changed files with fresh timestamps. Export actual metadata before shape
checks; preserve failed receipts and successful unaffected commands. Inspect
unmodified captures and manuals; no repeated matrix or marginal measurement.

X1 implementation and combined checkpoint complete. All13commands pass in
29.968seconds across the whole three-domain change, including three material
configurations/enlarged text and three unmodified inspected source-page images.
All2532source files and immutable controls verify. New normal/scoped sanitizer
ownership/query units, ordinary inspector/worker Go tests, configured helper
builds, two native manuals and all three case groups in each native-X profile
pass. Every command group retires; no unexpected X/cleanup error; owned lab is
stopped. A failed runner admission ran zero product commands/wrote no source;
its single reviewed correction and unchanged controls remain recorded.

Separate source/preflight/evidence review reconciles allfive #218 criteria with
accepted PR266/268/368/369/370/371 and this completed static theme inventory.
#218 is selected to close on integration, with full R1 release/platform gates
still separately open. No current OS API, dependency, installed contract or
consumer ABI warrants another all-target run for these portable metadata owners.
No per-field/history/dynamic-window or performance gate is added. Both manuals
render and60/80column content is reviewed; final plain-text copy-availability
clarification receives source review without claiming a rerender of those bytes.
[Acceptance map and receipts](../verification/VERIFICATION-2026-11-07-THEME-PROVENANCE.md).
Integrated review passes, including all736exported logical file identities.
One shared make verify run passes (maintenance126tests/21explicit skips);
repository/whitespace checks pass after a README word-limit correction.
Signed-head review and PR delivery remain; do not repeat passing checks. The source-aware inspector status remains R1 development; status-wrap
polish and the periodic performance comparison are deferred, not passing results.

Historical W2 — qualify PR371 policy provenance, 2026-11-07.
Cam explicitly requests qualifying the Go fix, finishing remaining checks and
capturing new UI, reusing the passing C build and units without a full matrix.
Lead owns tracker, native execution, integration and ready state on the existing
`codex/r1-policy-provenance` at signed draft
`fa734751f2db1b8d59275e441d847ffa2f36aead`. W1 below remains stopped history.

Bounded outcome: apply only the reviewed Go ordering fix to the retained native
source, verify all2526source files and post-C ELF/archive/metadata controls, then
run the13remaining commands: affected inspector/worker race packages, two exact
configured helper builds, two scoped sanitizer build/executions, library closure,
four candidate/base manual renders and the genuine native policy scene/two
captures. No Ninja, Meson regeneration, normal C compilation/unit execution,
package/SDK/install matrix or optional benchmark repeats. The prior C build/two
unit passes remain source/output-bound; failed/unqualified Go history remains.

Acceptance and exclusions remain W1's four-story contract. Source/fixture fixes
are limited to reproduced current acceptance failures, separately reviewed before
execution. One qualification plus one separately reviewed diagnosed correction,
45min/128MiB maximum, lead-only existing owned profile; stop/replan a repeated
unexplained failure or exhausted budget. Fresh inventory finds128GiB host RAM
and zero other VMs; use strict zero-other-VM admission, preserve all other owners
and existing idle/identity/shutdown guards. Do not resize resources or renew old
exceptions. Separate source/evidence and exact signed-head reviews plus canonical
verification precede ready state of PR371. Stop there; #218's other provenance
and platform/release gates remain open. Inspect and publish unmodified new UI
captures, reusing prior alternative-theme evidence at its original scope.

W2's13fresh commands pass in10.004seconds, reusing the42-step C build and both
C units without Ninja/normal-C repeats. Both corrected Go race packages, two
helpers, two scoped leak-enabled sanitizer units, closure, four manual renders
and all three native policy cases pass. Current2526source bytes, eight ELF
admission identities, archive and full metadata controls verify. Six C executables
and archive remain unchanged, only two Go outputs change; all command groups and
owned resources retire. A transient other VM declined initial host admission,
then ended without our control; the identical plan/bundle ran with strict guards.

Lead and separate product review inspect two unmodified Slate source pages and
60/80column manual output. Modifier bad.config2-2 and drag leaf.config3-4 are
legible with last-change/partial labels. Include entry.config2-2 exists in query/
filtered data but is not visible in the drag screenshot. Existing status prose
still wraps/clips. Native manuals render; inherited lint families remain nonzero
(Desktop3/3; MFL4/4), with six additional long-input diagnostics per candidate and
no other count/family changes. Prior alternative-theme/lifecycle evidence stays
source-bound; no new performance, hardware/assistive, full matrix or #218 closure
is claimed. Final integrated/signed-head review and canonical delivery pending.
[Closeout and receipts](../verification/VERIFICATION-2026-11-07-POLICY-PROVENANCE-CLOSEOUT.md).

Historical W1 — placement/modifier provenance under #218, 2026-11-07.
Cam requested merge/cleanup of PR370, then the next related provenance batch.
PR370 merges as `cba50a36de33bfcbad069bb83f2cb81204b5fae5`; exact reviewed
tree, valid canonical signature, sole parent and Cam DCO verify. Clean main is
synchronized and the completed branch retired. Lead owns integration, tracker,
native execution and delivery on `codex/r1-policy-provenance` at that base.

Four selected stories: retain last value-changing source for both placement
finish masks; retain the ignored-modifier policy's last value-changing source;
add truthful bounded version1 group metadata to existing providers; and show
strict redacted policy sources/explanations before binding rows exhaust the UI
budget. These are aggregate-mask origins, not ownership of every bit/button.
No history or per-event/window winner is inferred. Preserve placement actions,
button-zero behavior, invalid-input effects, values and shared generation rules.
Same-value commands retain the earlier source. Preserve placement's existing
conservative generation invalidations, including no-op/rejected input; no generic
binding-generation optimization is selected. Same-value modifier commands retain
their earlier generation as already qualified. Preserve malformed
IgnoreModifiers' existing resulting-mask behavior and expose parse-error effect
when that command actually changes the mask. XKB exclusions are compiled policy;
the used mask is derived, with no fabricated configuration source.

Schema: additive `provenance` object with `version:1`; placement includes `drag`
and `interactive` entries, binding-policy includes `ignored_modifiers`. Each
entry has exactly `basis`, `source`, `effect`, `retention`: basis is
`builtin-default` or `last-value-change`; source reuses existing version1 origins;
effect is `builtin-default`, `applied` or `parse-error`; retention is
`not-applicable`, `retained`, `unavailable` or `budget-exhausted`. Builtin entries
use builtin effect/not-applicable retention and unavailable source. Changed
entries use applied/parse-error effect and the applicable retained/unavailable/
budget result. Retain before release; three fixed slots each charge at most64KiB
of complete source/parent allocations (192KiB maximum additional retention).
Retained snapshots can themselves describe unavailable coordinates; retention
describes ownership, not guaranteed file availability. Unavailable/budget entries
carry unavailable sources. Metadata limits preserve policy behavior. Three static slots share the core policy
state's process lifetime; replacement releases old references, and helper clear
supports unit cleanup without new core teardown hooks. No packet/grammar/dependency change.

C ownership: source slots, placement/modifier mutation hooks, provider snapshots,
JSON and focused ownership/query tests. Go ownership: strict policy projection,
redaction, bounded source continuations, row ordering and regressions. Lead owns
manuals, native fixture, evidence and integration. Reuse existing source decoder
and helper lifetimes; no broad rewrite or project build-graph cleanup is selected.
Exclude Colorset/menu-style/decor lifetimes, exact per-button/bit lineage and all
other release gates. #218 stays open for those remaining finite domains.

Acceptance: origins survive nested Read/include/file closure; only changed groups
replace origins; no-op/rejected placement preserves source and conservative generation behavior; malformed
modifier changes are truthful; fixed-slot release/budget behavior and exact JSON
validate; genuine inspector preserves read-only state and exposes these policy
rows within existing limits. Run affected incremental core/unit/Go builds and
focused tests together, then one native query/inspector capture in the existing
owned Linux profile; reuse prior binding/theme/lifecycle evidence, no full OS/
install matrix. Lead alone admits after fresh inventory,45min/128MiB maximum,
one qualification plus one separately reviewed diagnosed correction; stop/replan
repeated unexplained failure or budget exhaustion. No packages/SDK/storage or
resource-limit changes, optional benchmark or unrelated discoveries join this
batch. Separate final integrated/signed-head review and canonical proof precede
one new PR; stop there. New UI captures are inspected and published as development
examples, retaining existing alternative-theme checks at their original scope.

W1's inherited quiet-host guard declines before owned start/native dispatch because
another owner's QEMU PID52321 is active. Preserve that receipt; no qualification
attempt ran. Fresh read-only inventory observes128GiB host RAM and exactly that
one VM. Under WORKFLOW's current resource-bounded concurrency, select task-local
functional admission of one owned otherwise-idle Linux VM plus at most that exact
other VM (two total), allowing zero if it ends and refusing unexpected additions.
This is a fresh bounded selection, not activation of a historical exception.
Leave the other VM untouched. Keep current owner/identity/idle/shutdown guards,
CPU/RAM/disk settings and all per-job/source/command/time/export limits. No global
policy, executor, performance observation or other-resource authority changes.
Separately review the host-only refreeze; preserve the byte-identical native
bundle and unexecuted qualification. No native attempt budget is renewed.

W1 first qualification stops during Meson regeneration after0.884seconds, before
any C compilation or tests: the retained guest lacks the already-merged
`tests/test_graphics_eval_bsd.py` referenced by current tests/meson.build. Sync
that exact cba50a36 file and its existing `tests/live_x/graphics_eval_bsd.py`
import dependency; neither is a new product change or a new W1 test. Other absent
committed XCB research fixtures are unrelated and stay unsynced. Preserve the
failure/command receipt and confirmed owned shutdown; the other VM was untouched.
The one diagnosed correction verifies all2524already-applied source bytes and
all original ELF/config/SDK/tool controls, skips rewriting those22overlays, and
copies only the two proven committed support files. Retry the same16commands
in the same incremental build, with unchanged metadata guard/acceptance/budgets;
no compiler/runtime pass is inferred from the failed regeneration. Stop/replan
on another unexplained failure, without renewing this native correction budget.

The correction's admission refuses before commands or support writes: only
`meson-info/meson-info.json` changes from the earlier recorded index; all seven
other metadata files,2524source bytes and six ELF identities match. The later
SDK/tool/library controls did not run in that refusal and are not fresh passes.
The index's actual contents/semantic change are not yet exported; do not infer
an error flag. It is not used to select inputs by this direct Ninja runner;
tools/maintenance/build.py does consume it and is not changed or relaxed.

After bounded analyst review, amend only this unexecuted correction's admission:
preserve baseline and both failed receipts; require the full exact index identity
transition from1137bytes/c49fa33f5ad34acb2223e1ba98d006bf6b1484083790b029804d16984ebb6c67
to1214bytes/e7276afbf493ffb9d36cc191a8b609311e93026afe5e0447293bec864e850821,
same path/realpath and metadata keyset, with every other record exactly baseline.
Export actual current index bytes/pin during admission. No metadata file class is
ignored, no arbitrary hash accepted, and no historical baseline overwritten.
Recheck all remaining source/ELF/config/SDK/tool/library/regenerator controls
before either support write. All post-build metadata/target/config checks remain.
Deduct this refusal's actual time and output as well as the first failure's cost;
zero commands is not zero resource use. Preserve the16commands/two support files,
source overlay, executor and acceptance. This is a reviewed exact admission
transition, not a second correction or renewed attempt budget. A further drift,
unexplained failure or exhausted aggregate budget stops the correction; no
automatic additional pin or retry. Separate review binds the amended inputs.

W1's admitted correction compiles42incremental steps in5.097seconds; both
policy-origin and core-query-json units pass. Actual319target metadata validates
all bounded additions/order/other fields. It then fails the Go inspector race
package at three unavailable-source state assertions; worker package passes
against that pre-fix dependency. The helper marked an empty section unavailable
before inserting known policy facts. A separately reviewed source-only fix moves
the status update after row insertion, preserving tests/schema/redaction/bounds.
The fix is unqualified. Native attempts stop; no further execution is selected.

Preserve current C compilation/units, exact post-C ELF/archive and metadata pins.
Go helper builds, scoped sanitizers, library closure, manuals and the native
scenario/two screenshots were not reached. The raw index is now exported and
shows error=true with the missing BSD-file message; no earlier claim assumed its
contents. All command groups and owned resources retire, other VM untouched.
Prepare one draft PR with explicit remaining gates and finite continuation;
#218 stays open. No full matrix, performance or screenshot pass is inferred.
[Draft checkpoint and receipts](../verification/VERIFICATION-2026-11-07-POLICY-PROVENANCE.md).

Historical V2 — finish PR370 binding-provenance qualification, 2026-11-07.
Cam explicitly requested fixing the build-metadata guard and completing the
remaining checks/screenshots, reusing the passing C build without a full matrix.
Lead owns integration, tracker, native execution and final ready state on the
existing `codex/r1-binding-provenance`, starting at signed draft head
`f536ccfd0e86031d9c150eaa4291e37a383665f7`. V1 below remains stopped history.

Bounded outcome: verify actual generated browser target inputs against exact
expected duplicate multiplicities, relative order and all remaining fields;
finish the three C units, four Go race packages, two configured helper builds,
two scoped ASan/UBSan units, library closure, two candidate/base manual renders
and one actual-X binding/inspector capture. Retain passing C compilation and all
unchanged source/tool/library/theme/lifecycle evidence. No source overlay replay,
C rebuild, OS/install matrix, optional benchmark or unrelated feature is selected.
The ten expected unique additions are each registered twice by the existing
absolute finder plus relative explicit list. Export the actual target metadata
before checking the exact multiset; unsupported differences remain failures.
Do not change the project build graph merely to satisfy a private observer.

Acceptance remains V1's four-story contract. Source fixes, if needed, are limited
to reproduced current acceptance failures, separately reviewed before execution.
Lead uses only the existing owned Linux profile, strict fresh host admission,
45min/128MiB maximum, one remaining-check qualification plus one separately
reviewed diagnosed correction; stop/replan a repeated unexplained failure or
budget exhaustion. No package/SDK/storage/resource-limit changes. Separate final
source/evidence and exact signed-head reviews plus canonical proof precede ready
state of PR370. Stop there; #218 remains open for its other provenance domains.

V2 qualification passes all18remaining native commands in22.996seconds. The
9.043second C build is reused. Three C units, four Go race packages, two helpers,
two scoped leak-enabled sanitizer units, library closure, four manual renders and
all three actual-X case groups pass. Actual browser metadata is752entries/732
unique, with the precise ten additions registered twice; old order and every
other target field verify. Current2518source files and final tool/SDK/library/
unrelated-binary controls match; all command groups and the owned container/
machine retire. No production C rebuild, package change or full matrix occurs.

Lead and separate product review inspect the unmodified Slate dark source capture
and60/80column candidate/base manual text. New source rows are readable; existing
status prose wraps/cuts off and the inventory is truthfully partial. Mandoc lint
remains nonzero with identical paired families/counts (Desktop3/3; MFL4/4); the
initial host wrapper's lint0/3 assumption is corrected and recorded, not treated
as a product failure. Prior three-theme/lifecycle evidence remains source-bound;
no fresh alternative-theme, physical/assistive/release or performance claim is
added. The comparison remains due. Final review/signed delivery are pending.
[Closeout and receipts](../verification/VERIFICATION-2026-11-07-BINDING-PROVENANCE-CLOSEOUT.md).

Historical V1 — binding-definition provenance under #218, 2026-11-07.
Cam requested merge/cleanup of PR369 followed by a related provenance batch.
Lead owns integration, tracker and native execution on
`codex/r1-binding-provenance`, base `c2d1ebecd3bdbc2d7d8808d6f0b0f4750116ef54`.
PR369 merged with the exact reviewed tree, valid canonical signature, sole
expected parent and Cam author DCO. Clean main is synchronized; its completed
local/remote branch is retired. #217 is closed by the merge; reconcile its issue
and PR Project records to Done; those mirrors now verify Done. #218 is the sole
feature owner for this batch.

Bounded outcome: four related stories deliver current-definition origins for
Key/PointerKey/Mouse records, menu/fallback origins, truthful replacement and
selection facts in existing paged queries, and native file/span/include display.
Reuse immutable `fvwm_config_origin` snapshots, shared bindings and existing
query/inspector machinery; no second grammar or executable inspection. Preserve
binding syntax, action ordering, precedence, unbind behavior and generation/page
contracts. Metadata failure must preserve behavior and report unavailable data.

Retained binding-origin storage is capped at1MiB per process, conservatively
charging each reference's complete allocation/parent chain, not serialized bytes
alone; release charge exactly once with its owned binding. Static unavailable
sources need no retained heap charge. Budget exhaustion is explicit metadata,
not a binding-capacity limit. Share the current strict Go origin-schema decoder
between controller and inspector; keep packet-pair ownership in the controller.
Display complete bounded location continuations or label incomplete metadata;
redact unknown roots, action arguments and window patterns.

Version1 binding `provenance` JSON contains `source` (existing version1 origin
object), `replaced_existing` (boolean), `position` (absolute query list offset),
`selection` (`window-specific-before-global` or `menu-before-fallback`) and
`effective` (`requires-event-context`). Facts describe current definition/order,
not a universal winner or retained history. Source kind distinguishes a literal
file from generated/invocation enclosing context; NULL/limits stay unavailable.
No native packet type/mask changes; compile affected Binding-layout consumers.

Exclude theme field/group origins (including async Colorset/menu-style/decor
copy/swap lifetimes), placement/modifier-policy origins, historical override
chains and per-event/window resolution. #218 remains open for those finite
remaining domains; do not manufacture exact dynamic provenance or close it here.

Acceptance: owned origins survive Read/include/file closure, keycode expansion,
replacement/list movement/unbind/teardown and retention exhaustion; native query
source/order facts and strict consumer validation remain bounded and truthful;
inspector distinguishes static definition/enclosing context, redacts paths and
labels row/source truncation. Preserve all accepted PR266/268/368/369 evidence.
Run affected incremental Linux core/library/MFL/FvwmScript and Go builds plus
focused C ownership/query and Go decoder/controller/projection checks together.
Select one focused native-X origin/inspector capture at this coherent checkpoint;
reuse prior themes/lifecycle/manuals except affected manual text. No full matrix,
install campaign, renderer/dependency change or quiet-host performance claim.
Lead alone admits an existing owned profile after fresh inventory, at most45min/
128MiB, one qualification plus one separately reviewed diagnosed correction;
stop/replan repeated unexplained failure or budget limit. No packages/SDK/global
workflow changes. Separate integrated/signed-head review and canonical proof
precede one new PR; stop at that PR, with remaining owner/release gates explicit.

V1 source preflight found that independently filtered generic metadata rows
could hide a matching binding's origin. All related row labels now carry its
binding identity; a regression uses F12 with generic leaf/include filenames,
so the fixture does not disguise the gap through tailored names. A separate
fixture correction also treats late X errors discovered during display cleanup
as failure before final evidence. Neither correction followed a native attempt.

The one Linux checkpoint uses at most24 bounded commands: affected incremental
core/library/MFL/FvwmScript/FvwmIconMan and existing unit targets; three C units;
four affected Go race packages; two configured helper builds; two focused
ASan/UBSan ownership/query units; candidate/base renders of two affected manuals;
and the one binding-origin X/UI capture. Binding layout also affects IconMan.
Legitimate Meson regeneration may add the declared Go source/test inputs while
options/config/toolchain/recipes and unrelated binary controls stay unchanged.
New Ninja/Meson and previously unpinned Script/IconMan admission measurements
are identified as observations, not invented historical byte provenance.
Affected Go/build checks replace their old results; prior lifecycle/themes remain
accepted history, not fresh whole-binary qualification. No install/matrix run is
selected. A transient other-owner QEMU process declined quiet-host admission
before any owned start; it later ended without our control. The optional due
comparison is disabled and remains due; no timing claim follows. The strict
zero-other-VM guard remains in the functional checkpoint.

The first preparation then stopped before source overlays or commands because
FvwmScript had never been built in this incremental directory. Existing required
core/MFL/Go identities passed. Record absent Script/IconMan outputs explicitly
instead of inventing previous hashes; require all six affected binaries after
building. No product/runtime test failed or ran. The owned container and machine
shut down cleanly; preserve the small admission/preparation receipts. A fresh
job name continues the same qualification after separate input review, without
changing acceptance, packages, build options or the native correction budget.
A second preparation stopped at a guessed `/usr/bin/meson` path, again before
source overlays or any command. Preserve that failure and confirmed shutdown.
Preparation is replanned to read the configured regeneration command from the
existing Ninja build instead of guessing the Meson installation. No package
installation, reconfiguration or test-budget renewal follows. The actual native
qualification has not begun; require separate input review before continuation.

The first native qualification passes Ninja/Meson version observations and the
125-step affected incremental C build in9.043seconds, including all four native
consumers and three unit executables. It then stops at a private browser-target
metadata guard, before executing units, Go tests/builds, sanitizers, manuals or X.
That guard expected only four new Go inputs. The pinned source inventory also
contains six previously accepted reload/palette files absent from the old target
inventory. The one diagnosed correction must require exactly those ten added
inputs, unchanged prior order/other target fields, and current metadata matching
the captured post-build hashes. Resume all source/tool/SDK/unaffected controls
against the retained receipt; reuse the passed build rather than rerun it. Record
new C output identities on resumption; no prior missing identity is invented.
The remaining checks get one bounded continuation, with no further native
correction after an unexplained failure. Preserve this stopped qualification and
confirmed container/machine shutdown. No product defect or UI pass is claimed.

V1 continuation stops before all fresh commands at the expected `old+10` input
list length. The later set/order/other-field guards do not run. Separate source
review identifies absolute finder results versus relative explicit-list membership
checks: old target metadata has732entries/722unique, including ten duplicate
explicit inputs. The current construction predicts twenty added entries for ten
unique files, not ten entries; the actual new list/count was not exported.
This is a source-supported private-runner diagnosis, not a runtime guard pass.
The native campaign is stopped; do not renew it or broaden scope. Publish this
coherent implementation as a draft PR with the passed C build retained and all
remaining qualification explicit. No new screenshot was produced. A future
bounded continuation must capture the actual normalized input multiset and
validate exact expected multiplicities/order/other fields before remaining tests;
it should reuse compilation and all unchanged evidence, without a full matrix.
[Stopped checkpoint and pending gates](../verification/VERIFICATION-2026-11-07-BINDING-PROVENANCE.md).

Historical U2 — PR369 lifecycle completion, 2026-11-07.
Cam explicitly requested this continuation: repair the replacement-wallpaper
fixture, finish its remaining checks, reuse passing evidence and avoid a matrix.
Lead owns tracker, native execution and integration on the existing
`codex/r1-authoring-closeout`, starting at signed head `c77748777b13f8ee87e0c0e36ea03b4e73f7e808`.
U1 below remains a stopped historical campaign; its failures are not renewed.

Bounded outcome: qualify replacement baseline, ordered native preview recovery,
external conflict retention and closed-inspector late-result retirement, then
make the same PR369 ready if its applicable gates pass. #217 may close only if
its complete map passes; #218's static theme/binding provenance stays open.
No production change is selected without a reproduced current contract defect.
No source/provenance engine, OS API, package, build, install or broad audit change.

Approach: source-backed readiness must distinguish the new selected root from
its valid predecessor, after the replacement controller's exact submitted
Colorset20 source and command barrier. Ownership/corner pixels or Colorset idle
alone are insufficient. Preserve expected/current diagnostics and strict full
root equality after the new baseline. Add a focused tail mode to the existing
fixture; skip eight qualified U1 cases rather than replaying their acceptance.
Genuine worker/preview operations supply necessary setup; no fabricated results.

Reuse U1's eight distinct passes, inspected stale capture, PR368's three themes,
five Go package passes, both helpers and manuals after relevant identity checks.
One existing native Linux ARM64 tail session, lead only, at most45minutes/128MiB:
one qualification plus at most one separately reviewed diagnosed correction;
stop/replan unexplained repeated failure or limit. Fresh inventory, one owned
otherwise-idle guest plus at most one known other VM; preserve other owners.
Exact source/input review precedes dispatch. No full OS/install/build matrix,
new SDK or performance claim; the shared-host comparison remains due. Finish
source/static/evidence and separate integrated/signed-head review on this PR;
mark ready only after observed tail results. Do not merge in this continuation.

U2 result: the first focused native Linux ARM64 command passes all four tail
cases in 4.877seconds; eight U1 cases are reused, not rerun. The controlled
replacement source now publishes root2097684 instead of retained2097260 with
matching PNG pixels; strict full-root checks subsequently pass. Actual native
preview recovery precedes color publication/success, external conflict preserves
its exact owner state, and closed-inspector work drains before successor/frame
checks. All 89 exports/archive verify; no observer X/cleanup errors occur,
command group retires and both owned resources stop. No builds, Go tests,
manual/theme repetition or full matrix ran. The unused correction budget stops
here because evidence is sufficient. Relevant sources/binaries/tools are pinned.

[U2 report and frozen criterion map](../verification/VERIFICATION-2026-11-07-AUTHORING-TAIL.md)
composes four fresh/eight retained cases with accepted PR368 themes and policy.
#217 is a closing candidate on PR369 merge, subject to final separate delivery
review; #218 keeps static theme/binding provenance. Finish integrated/signed-head
review, canonical signature/tree/parent/DCO proof and mark the existing PR ready.
Do not merge here. Its issue/Project mirrors must distinguish Review from Done;
release/platform/hardware and due performance obligations stay with their owners.

Historical U1 — bounded reload/inspector checkpoint, 2026-11-07.
Delivery: [draft PR369](https://github.com/gonz0w/aether-desktop/pull/369), source checkpoint
`e50da5996356c38d6cc26267edd23b0d61b4c9b1`, has canonical valid signature,
reviewed tree/parent and Cam author DCO. Source/static/evidence/visual review is
clear for draft publication only. The native campaign below is stopped; the PR
is not ready for merge and neither owner is closed. Continue on this branch/PR
with the named replacement-baseline diagnosis, not a duplicate delivery.

Selected owners: RELOAD-01 #217 and INSPECT-01 #218. Lead owns integration,
tracker and native execution on `codex/r1-authoring-closeout`. Cam directed merge
and cleanup of PR368, followed by a related R1 batch focused on issue closure.
PR368 merged as `656a4cc7316faf873e4aa97c098f11d843cfc4ff`: reviewed tree
`eb63ae90e8cbfeaf01ab6a74e23a3950af5ea4ba`, sole expected parent, canonical valid
signature and single Cam author DCO verify. Clean main is synchronized; completed
local/remote branch is retired and Project PR368 is Done.

Bounded outcome: finish the existing finite palette reload and read-only inspector
contracts, then propose Closes #217/#218 only if the complete criterion map passes.
Four related completion stories: repeated/no-op/failed preparation retains working
state; stale preparation and actual preview recovery/conflict fence publication;
pending work retires across worker/controller loss and callback/provider teardown;
inspector identity and stale-color results remain truthful during these reloads.
Reuse accepted PR266/268/368 source inventory, completion, large state, provider,
keyboard/focus, three-theme and diagnostic results. No new provenance engine,
text/renderer evaluation, theme store, resource domain or broad audit is selected.

First implement only missing focused native cases using the existing live-X
fixture, real bounded worker gating and existing preview operations. Genuine
production requests/results must pass through unchanged. Do not fabricate worker
success, weaken failure expectations or invent a defect to fill this batch. Fix
only a reproduced current contract failure; record the cause and affected files
before changing production. A production change invalidates only its affected
policy/build evidence. Capture newly visible inspector/error UI; reuse the four
unchanged normal-theme captures instead of repeating them for every lifecycle case.

Acceptance: one admitted preparation/no redundant publication; missing/partial/
failed input refuses and a fresh request recovers; changed settings/old provider
cannot publish old work; actual preview recovery precedes publication and conflict
or provider loss cannot overwrite the current owner; pending shutdown cannot emit
late commands or reopen a closed inspector. Preserve surviving draft/selection/
focus/settings identities with explicit expectations for intentional settings or
controller replacement. Retained source/native resource leases retire only through
their existing terminal paths. Reconcile every frozen issue criterion, including
honest capability/unavailable reasons; exact dynamic runtime origin and per-widget
attribution stay explicitly unavailable, as already accepted. Broader six-target
install/hardware/release checks retain their existing owners and are not waived.

Checks: reuse the five passing Go packages, two helper builds, three native theme
profiles, manual results and admitted extra-helper identities while their relevant
inputs match. One coherent Linux ARM64 lifecycle checkpoint, no full OS/install
matrix without an actual changed platform contract. Exact source/evidence review
precedes lead-only native dispatch. One diagnostic run plus one separately reviewed
diagnosed correction, at most45minutes/128MiB, one owned otherwise-idle guest and
at most one other known VM under current resource-bounded workflow. Recheck current
inventory before freezing; do not reuse old PID assumptions. Stop unexplained
repeated failure/attempt limit, preserve results and replan explicitly. No SDK,
package, credentials, other-owner resource or global workflow change is selected.
Use existing performance reference/tooling at this shared checkpoint where valid;
core-identical controls may be reused with explicit source identity and no gain
claim. The existing due comparison remains recorded, not silently marked passed.
Finish source/tests/docs/evidence and independent signed-head review as one new PR;
stop at that PR. No issue closure follows merely from source or authored tests.

U1 native diagnostic1 runs 7.064 seconds and passes eight lifecycle cases,
including stale-color inspector identity and a prepared theme worker/controller
loss with actual native preview recovery. It stops on the replacement settings
query's documented transient `provider_not_ready`; the fixture accepted only
`not_ready`. No production defect is demonstrated. All 103 export files/archive
verify, the command group is absent and owned container/machine shutdown confirms.
The source correction retries `provider_not_ready` only in the readiness query,
within its existing ten-second deadline, preserving all owner/pixel/root/draft
assertions. Separately review one corrected job from the verified applied
2513-file guest state; reuse Go/build/manual/theme inputs. This is the sole native
correction; preserve the first failure and stop/replan if the next run fails.

The sole corrected source is separately reviewed, but its host preflight refuses
before any machine/container start or native dispatch: two other VMs (3933 and
53331) are present. The owned machine is observed stopped; no other VM is touched.
This does not consume the unexecuted native correction. Keep the two-total-VM
cap and resume the same correction only when its reviewed admission is available.
[U1 evidence and remaining acceptance](../verification/VERIFICATION-2026-11-07-AUTHORING-CLOSEOUT.md).

U1 native campaign is now stopped at its attempt limit. After the other VM ends,
the byte-identical correction resumes in fresh host output paths. It runs 7.156
seconds, passes the same eight lifecycle cases, and fixes replacement readiness;
then exact wallpaper-root equality fails after replacement editor setup. All 107
exports/archive verify; no observer X/cleanup errors occur, command group retires
and owned container/machine shutdown confirms. The baseline was sampled before
editor setup, and core source permits an old owned root while replacement is
pending. The differing expected/current pair was not retained, so its exact
field and any production cause remain unknown. Source-only diagnostics now retain
both roots before the unchanged assertion and name the replacement baseline;
that diagnostic addition is unexecuted. No third native attempt is selected.
Prepare a draft PR with the eight distinct passing cases and inspected stale
capture; no Closes marker or full lifecycle claim. #217 keeps the replacement
baseline diagnosis and normal recovery/conflict/closed-result tail. Next work
must establish latest-source completion and independently review a bounded tail
checkpoint before native execution, reusing current passes. Do not reset this
stopped campaign or rerun an OS/install matrix to publish the draft.

U1 separate closure review distinguishes a remaining #218 acceptance ambiguity:
settings resolution/default/saved/source class and literal spans are covered, but
the frozen theme/binding rule inventory still requests ownership/effective-rule
explanations beyond the observed core definitions. Dynamic exact origin remains
explicitly unavailable; that limit alone does not discharge the static inventory
criterion. Do not close #218 from lifecycle passes. Preserve the concrete gap for
the next bounded provenance batch/authorized scope clarification; do not silently
add a new provenance engine here. Continue current #217 lifecycle acceptance.

Merged checkpoint, PR368 — UI/manual gates complete, 2026-11-07.
The source-backed fixture repairs qualify all three native configurations in
4.198 seconds with exact wallpaper root/pixel equality after reload and refusal,
retained editor/browser/settings identity and real draft callback validation.
All four unmodified captures are inspected. Candidate/base manuals render, and
60/80-column reading checks pass; inherited formatter families/counts are recorded.
Five Go packages and both helper builds are reused, not rerun. Ninety-four success
exports/archive and owned shutdown verify. No production Go changes were needed
in this continuation. [Closeout and gallery](../verification/VERIFICATION-2026-11-07-THEME-UI-CLOSEOUT.md).

[PR368](https://github.com/gonz0w/aether-desktop/pull/368) has completed separate
integrated/signed-head review and canonical delivery, and is now merged as recorded
above. Its broader issue/platform/release and due performance gates retain their
owners. The previous failures below remain historical evidence.

Historical continuation, T2 — finish PR368 UI and manual qualification, 2026-11-07.
Cam explicitly requested continuation of #368: diagnose its UI failure, reuse
passing checks, finish manuals and capture the new UI, then make it merge-ready.
Lead owns scope, execution and integration on `codex/r1-live-theme-reload`,
base/head `22ee9ff545a9dcc8aeee31985e8f4b7058591a55` (draft PR368).
T1's campaigns remain stopped and their failures retained; this is the newly
requested diagnostic continuation, not an automatic renewal.

Bounded outcome: establish the original UI failure with the committed diagnostic-
preservation fix; repair only current fixture/product acceptance; qualify reload,
retained state and include ancestry in Slate, Dune and enlarged Classic; inspect
new actual captures; render/lint the affected manual; separately review and mark
PR368 ready. Do not merge it in this continuation. No new feature scope, profile,
SDK/package/install change, broad matrix or benchmark is selected.

Reuse the five passing Go packages and two configured helper builds; verify their
source/binary identities instead of rerunning them. One owned Linux ARM64 UI
session, at most 45 minutes/128 MiB export, one diagnostic run plus one diagnosed
separately reviewed correction. Stop unexplained repeated failures at that limit.
Run independent manual generation before UI so a fixture failure cannot hide it.
Exact inputs need separate review before lead execution. The retained source
postimages, SDK/library/font pins and built Go helper identities bind admission.
Functional-only work may share the 128 GiB host with one other VM: fresh inventory
shows PID3933 `qemu-system-aarch64`; preserve it untouched, allow zero if it ends,
reject unexpected additional VMs, and retain owned stopped/idle/cleanup guards.
No performance claim follows from the shared host. New unrelated findings return
to existing milestone ownership. Screenshots/manual/source/evidence and signed
DCO delivery remain one PR; no native check solely for publication.

T2 diagnostic run identifies the exact first failure: initial panel color passes,
then the fixture times out waiting for an owned wallpaper before reload is
exercised. The fixed cleanup retains traceback, stage and native logs with no
observer X errors. Candidate and PR367 baseline manuals independently render
successfully before UI. Nineteen exported files/archive verify, all three command
groups retire, and both owned resources stop.

Source diagnosis: PNG and solid root preparation also use the image worker;
`image_background_client.c` selects FVWM_IMAGE_SVG_WORKER or an installed path.
The build-tree fixture omits that override, unlike the working composition
fixture. Select its explicit retained build worker and require/admit the existing
Backer, image worker and browser executables before UI. Preserve strict owned-
wallpaper and unchanged-root assertions. Record extra helper identities at
admission and recheck afterward; do not invent historical byte provenance or
compile/install speculatively. Missing prerequisites must fail clearly.
This is the sole reviewed diagnosed T2 correction; reuse both manual renders,
five Go passes and two helper builds. Host 60/80-column manual rendering is
readable; lint retains Asciidoctor GNU mso/LINKSTYLE, long-input-line and paragraph
families (baseline/candidate exit3), not a clean-lint claim. Exact results remain
with the continuation evidence. No further feature or platform campaign joins.

T2 has stopped at its two-run limit. The explicit image worker repairs initial
wallpaper setup; helper prerequisites and library checks pass. Valid reload
changes the panel while retaining browser/editor/settings state, then the root
witness equality fails after 0.875 seconds. No unexpected X errors or cleanup
failures occur. Thirty-two exports/archive verify and all owned children and
resources stop. Both root snapshots were saved only after the assertion, so the
actual differing field is unavailable. Relay confirms no colorset20 publication
by reload; asynchronous startup or root-resource identity churn is a hypothesis,
not an established cause. Do not weaken the wallpaper requirement from that guess.

Select T3, a narrower root-witness diagnosis for the newly reached assertion:
retain initial/current root samples before comparison and run Slate only once
against the unchanged strict oracle. No tests, builds, manuals or other themes
repeat. If the captured difference establishes a specific fixture/product cause,
allow one separately reviewed minimal correction with the full three-profile
acceptance/captures. Retain all previous failures; stop on unexplained repeat or
exhausted T3 limit. This is a new observed-field diagnostic checkpoint, not a
renewal of T2's setup run. Existing owner, profile, input guards, shared-host
resource bounds,45-minute/128MiB limits and independent review remain binding.
No new product domain or compatibility decision is inferred. Five Go passes,
two builds and manual results remain reused. Lead alone executes exact reviewed
inputs, and the PR stays draft until actual UI qualification passes.

T3 source diagnosis establishes a missing baseline precondition: a valid current
owned root may coexist with pending replacement; it does not mean the final
selected wallpaper has finished loading. Startup submits light then dark assets.
Adopt the existing composition readiness queries (root_owned and colorset20 idle),
a desktop barrier after editor/browser setup, and independently known corner
pixels from the admitted selected PNG at fixed fixture geometry. Bind those
expected samples to each asset hash. This distinguishes the selected image from
an intermediate solid/opposite-phase root, without a timing sleep or a new decoder.
Save all root/readiness samples before assertions. Preserve exact root dictionary
and pixel/hash/identity equality after success and refusal.

This source-backed precondition repair replaces the proposed opaque Slate-only
observation: select one full three-profile UI qualification with retained failure
diagnostics, then at most one specifically diagnosed reviewed correction within
T3 if evidence warrants it. Five package passes, built helpers, extra-helper
identities and both manual results remain reused. No product change or root-
identity compatibility waiver is selected. Original root field difference remains
unobserved; successful execution is required before resolving the race diagnosis.

Historical checkpoint, T1 — identity-preserving semantic theme reload, 2026-11-07.
Current delivery status: source and composed five-package policy checks pass;
both configured helpers build. Native UI qualification failed without usable
profile diagnostics. New screenshots and manual rendering remain pending.
Prepare a draft PR after source-only fixture cleanup and separate review; no
further native execution or issue closure is selected in this checkpoint.
[Exact results and continuation](../verification/VERIFICATION-2026-11-07-THEME-RELOAD.md).

Selected issues: RELOAD-01 #217, its THEME-02 #214 role consumer and
INSPECT-01 #218 literal include provenance. Lead owns
scope, tracker, native execution and integration on `codex/r1-live-theme-reload`.
PR367 merged at `1ad74db32e0abe3f1bf4fd3ea44735538b9b652d`; its reviewed
signature, tree and Cam DCO verify. #211/#212 are closed; R2 #366 retains only
the explicitly deferred rejected-prototype research. Completed branch is retired.

Outcome: explicitly reload the existing `palettes.json` semantic color component
without restarting the desktop or discarding open Forms, browser identities,
selection, drafts or saved preferences. Four related stories share this batch:
strict bounded source-aware palette validation; asynchronous preparation through
the existing private worker; preview-recovery/generation-fenced publication to
existing native color roles; and a discoverable settings-menu action with clear
success/refusal diagnostics and documented limits. A fifth related authoring
story exposes the checker's already-recorded include ancestry in the inspector,
using root-relative labels with line spans and explicit redaction outside known
roots. Keep literal candidate provenance distinct from exact runtime origin.
Preserve the last working
projection on invalid/missing data, preparation failure, stale completion or
conflicting recovery. Ordinary reload-settings keeps its existing semantics.

Supported reload domain is the existing named palette/phase/color roles and
native colorsets 0–8 and 10–14. Wallpaper image assets, fonts, geometry, arbitrary config
commands, shell actions, external Colorset overrides and service restart are
excluded. Existing fonts/density/borders/motion/icons are already implemented;
do not reimplement them from stale issue summaries or add a second settings
store, parser, image engine or evaluation framework. Wallpaper resources remain
with their existing owner. No production renderer/dependency adoption is selected.

Acceptance: reject incomplete/duplicate/oversize/non-color data with source
context before live mutation; bounded worker ownership and stale-generation/
teardown/refusal behavior; retain settings generation/revision and surviving UI;
republish changed role content even when preference names are unchanged; retain
preview ownership until recovery succeeds. Update the primary manual and source-
bound report. Separate integrated and signed-head review precede publication.
Per-PR source/static checks and affected compilation apply; authored runtime
coverage joins the next shared major-feature checkpoint, with new UI captures
from one focused Linux session if needed. No full platform/install campaign.
The due periodic comparison remains queued for that shared checkpoint.
Implementation has one bounded pass plus one diagnosed review correction; stop
and checkpoint on repeated unexplained failure. Any native job requires its exact
input review and one owned otherwise-idle Linux session, at most 45 minutes,
one attempt plus one diagnosed correction and 128 MiB export. Lead alone executes.
Broader #214/#215 and R1 release gates stay open; do not claim whole-issue closure
until each frozen criterion has observed evidence. T1 implements the finite #217
component; its remaining runtime acceptance is tracked separately from source.

T1 source review found a required identity/freshness repair before native freeze:
calling the existing inspector stale helper recreates its Form, and an in-flight
inspection's old color snapshot can appear fresh when settings identity and
palette names deliberately survive reload. Keep the open inspector frame/filter
intact, retain stale status for the next explicit view action, and compare its
captured colors when accepting a delayed result. This is current T1 acceptance,
not a new inspector feature or native campaign. Add it to the one composed
controller check and separately review the diagnosed correction. No failed
runtime attempt or additional test matrix is implied.

T1 predispatch review rejected the initial private job: its direct desktop Go
build omitted the configured Meson linker definitions. No native attempt ran.
Preserve those exact retained build values in the incremental recipe before
refreezing; the worker recipe has no corresponding linker definitions. Add one
focused actual include-ancestry capture to the same UI session, rather than
running the full inspector suite. Source checks passed; execution waits for
separate review of the corrected exact inputs.

T1 native attempt 1 stopped at the composed Go tests (5.12 seconds), before
product helper builds, UI or manual execution. Settings, worker and worker-command
packages pass; controller and inspector fail. Five exported files verify, and
owned container/machine shutdown is confirmed. Preserve the failed frozen plan
`5425e8047506e559c7374fdb2a73ae501776756603043aa69db6d5cf3a7e1f05`.
The unchanged-data check compares named and unnamed Go map types, so it wrongly
republishes equal palettes. Existing inspector tests also expose its stale reader
of current desktop-metric/icon metadata and an outdated registry count. These
are selected current #217/#218 acceptance repairs: use consistent palette domain
types and update only the finite registry consumer/fixtures, preserving rejection
of malformed metadata. No assertion is weakened or unrelated audit added.
Prepare the sole diagnosed correction from the verified applied 19-file guest
source state. Recheck unchanged binaries/tools and original failed evidence,
review exact replacement inputs, then run affected checks once in the same owned
profile. The one-failure/one-correction budget remains; stop on another failure.

The correction's host preflight refused before starting the owned VM or dispatch:
another owner's `qemu-system-aarch64` (PID89493) is running. The sole native
correction has not executed; preserve that preflight receipt too. Read-only
inventory finds 128 GiB host memory and one other VM. Under WORKFLOW's existing
resource-bounded VM concurrency, select a task-local shared-host admission:
one owned otherwise-idle Linux guest plus at most that one other VM (two total).
This run contains no performance/latency/RSS/wait measurements. Preserve the
other VM untouched, reject unexpected additional VMs, and keep own profile
identity/idle admission, execution limits and shutdown guards. Prepare a new
host path with identical native bundle, source/driver expectations and deadlines;
separately review its host-only admission change before execution. This changes
no global policy, executor, other-owner authority or native attempt budget.

T1's original native campaign is stopped at its two-attempt limit. The sole
correction passes controller, settings, worker and worker-command packages;
only the inspector fails its existing 128-row bound after accepting complete
current metadata. The two-row compaction forecast was insufficient. Both owned
resources stopped, and its five diagnostic exports/archive verify. Product helper
builds, UI and manual have not run. Preserve both failures as failures.

Replan T1-C1, a finite inspector-presentation closeout within accepted #218:
fold every finite choices/range field into its existing metadata row uniformly,
retaining content and the 128-row/200-rune limits. This replaces the brittle
Desktop-only exception and reduces redundant native pages. Keep complete-registry
and malformed-state assertions; do not raise bounds or omit fields. Exact fixed
registry descriptors bound row lengths. Global persistence errors may still
legitimately produce explicit truncated inventories.

Reuse the four now-passing package results. Select one changed inspector package
check, two affected configured helper builds, the first actual three-profile UI
run/four captures and one manual render. Do not repeat the other package suites,
baseline, full inspector/browser, performance or platform campaigns. One new
source-bound closeout run only, with unchanged driver oracles, resources and
budgets, independent input review and existing shared-host admission. This is an
explicit diagnosed smaller checkpoint, not renewal of the exhausted campaign.
Stop and report any further failure; no automatic additional retry is selected.

T1-C1 has stopped on its first UI execution; no more native execution or replan
is selected. The changed inspector package passes, composing with the four
previous package passes. Both helpers build successfully using the exact
configured commands. The UI driver exits after 10.41 seconds with an X connection
error and no exported profile diagnostics or screenshots. Its teardown stops the
X server before closing the observer connection, which can terminate Python
before preserving the original failure. The initial UI failure cause remains
unestablished; do not classify it as a product pass or a diagnosed product defect.
All eleven exported files/archive verify and five command groups retired. Owned
container and machine shutdown is confirmed; the other VM was not controlled.

Delivery disposition: source-only diagnostic preservation correction to the
focused driver, syntax/source checks and separate review, then a signed DRAFT PR.
Do not rerun the fixture, boot a guest, recover guest logs, waive the UI gate or
close #217/#218. Manual rendering was not reached. Native UI qualification,
new screenshots and manual render remain explicit blockers for a future selected
checkpoint. Preserve the built helpers and current source for that continuation.

Merged checkpoint, G16 — native layout issue closeout, 2026-11-07.
Cam directed a return to GitHub issue completion after the evaluation-heavy
G7–G15 sequence. Lead owns scope, tracker, native execution and integration on
`codex/r1-native-layout-closeout`. PR365 merged at
`477fea09c07258d7709ef0c843eaab40aceadf40`, preserving reviewed tree
`87f4128a7610c8324210d9e5d20bd7e18c1429e1`, expected parent,
GitHub-verified signature and Cam author DCO. Its local branch is retired;
Project PR365 is Done.

First reconcile #211/#212's existing release checkboxes against accepted
component evidence and identify concrete missing native Form/panel/browser
behavior under #212. The bounded discovery output is an acceptance map and
three to five source-supported related fixes, or an explicit smaller complete
owner slice. Select their exact behavior and files here before implementation.
Do not invent product defects to fill a batch, repeat qualified comparisons,
add optional measurement tooling, waive frozen acceptance or close a broader
issue without its required results. Existing Cairo/Clay R1 non-adoption stands;
their remaining rejected-prototype evaluation and OpenBSD cost requirements
move to the owner-approved R2 follow-up below. Production requirements stay R1. Separate reviewer remains
required; native checks follow the shared major-feature cadence, with affected
incremental compilation and reproduced-defect checks only during development.
No new VM or test campaign is selected by this discovery step.

G16 selected native slice: repair Form collection paint boundaries under #212.
Source inspection found long core/fontset captions bypass the existing paired
GC/string-region helper, and valid narrow `ListViewport 1 8` cells can produce
nonpositive icon extents passed to unsigned X drawing dimensions. Reuse the
shared clipped-string helper, admit only positive icon interiors and clip both
list/grid icon branches to the prepared cell. Preserve cell/hit geometry,
provider identities, focus, selection and supported configuration syntax.
Owner files are `modules/FvwmForm/list_widget.c` and the existing native-layout
regression driver, with narrowly necessary related declarations only.

Acceptance is source-bound clipping/positive-size behavior for long labels and
small cells in list/grid modes, pointer/keyboard state retention, affected Form
incremental build, focused native regression and representative screenshots.
Use one owned Linux ARM64 session: reproduce on the retained baseline, apply
only the accepted source overlay, compile the affected target and run the
combined regression. Reuse earlier scale/resize/browser/race evidence; do not
repeat their suites or boot BSD for unchanged X11/helper contracts. Limit the
native job to one attempt plus one diagnosed reviewed correction, one owned
otherwise-idle guest, 45 minutes total and 128 MiB export. Freeze/review inputs
before lead execution, preserve failed evidence and stop at the limit.
Cam approved the [R1 cutoff](../decisions/REJECTED-PROTOTYPE-R1-CUTOFF-2026-11-07.md):
remaining rejected Cairo/Clay research moves to [R2 #366](https://github.com/gonz0w/aether-desktop/issues/366).
The named implicit-wait operation comparisons, both OpenBSD prototype package
closures and remaining frozen prototype-specific comparisons cease to block
R1 #211/#212 closure. Retain their unavailable values and source-bound evidence.
Native consumer fixes, production text/accessibility, safety, configuration
compatibility and Linux/FreeBSD/OpenBSD release qualification remain in R1.
Existing feature evidence plus the current native paint-boundary repair determine
#212 implementation acceptance; broader release checks retain their own owners.
#211 can close with the accepted reject decision, published available comparison
and honest limitations once this changed contract is reviewed and integrated.

G16 native campaign stopped at its attempt limit. The first run's fixture
quoted raw Form color values and failed before useful paint observations. The
reviewed correction preserves the original pixel expectations and reproduces
both actual baseline caption spills (66 gutter pixels in list and grid) and
3-pixel cells painting marks. Baseline pointer/keyboard checks pass. The
candidate build then stops on the new diagnostic's missing `libs/log.h`
declaration; candidate execution has not run. Both failures and shutdown
receipts remain retained. Correct only that include.

Replan G16-C1 under the lead's existing accepted repair/execution authority:
reuse the verified baseline and unchanged corrected driver; select one affected
Form build and three-profile candidate regression, with no baseline repetition,
new benchmark, new executor or profile. Freeze and separately review the exact
include-only change, previous result/binary/source identities and incremental
cache before one bounded run. This is a separate diagnosed compilation closeout
checkpoint, not a renewal of the exhausted baseline campaign. Limit it to one
run, 15-minute build, 180-second candidate driver, 45-minute owned session and
128 MiB export; stop and report any further failure without another retry.
Native candidate acceptance remains pending until actual results pass.

G16-C1 passed the affected Form build, all three candidate paint profiles and
one manual render. Core caption gutter spill is 66→0 pixels in both modes;
3-pixel icon cells change 30→0 and 4→0 pixels. Pointer/keyboard state remains
correct. All four candidate captures were inspected; examples and the exact
acceptance map are in the [G16 report](../verification/VERIFICATION-2026-11-07-NATIVE-LAYOUT-CLOSEOUT.md).
All 34 successful export hashes and four command retirements verify; the
container and machine are stopped. The two earlier campaign failures retain
12/19 verified diagnostic files. #211/#212's revised R1 component criteria
are complete for integration and issue closure; R2 #366 and production release
owners retain their explicit remaining scope. No whole-R1 pass is claimed.
Performance is due (5/5) on this implementation merge and joins the next major
shared checkpoint without a separate guest boot or merge delay.

Merged checkpoint, G15 — fragmented XCB packets and package costs, 2026-11-07.
Cam selected this coherent #211/#212 checkpoint after PR364. Lead owns native
execution, tracker, evidence and integration on
`codex/r1-xcb-fragments-package-costs`. PR364 merged at
`b076e3f309be463435bc70cccb3154e515a93726`, with the reviewed tree
`96298f1a6872760b7156818a4b27fee3d4303edb`, expected parent,
GitHub-verified signature and Cam author DCO. Its local branch was retired;
the remote branch was already absent after merge.

Bounded outcome: qualify the private XCB partial-read wait branch using an
owned deterministic fragmented-reply transport with complete byte/request
identity and an unfragmented negative control. Keep reply-context, logical
wait and partial-read counters distinct. Extend complete installed package
closure accounting to the remaining Linux/OpenBSD snapshots where the
recorded graph and exact library ownership can establish it. Validate package
versions, providers/alternatives and base/private-file exclusions explicitly;
never treat missing graph data as zero. Reuse accepted FreeBSD costs and the
six logical controls unless affected inputs change. No production library or
renderer adoption, general X proxy, new toolkit or broad WM changes.

Acceptance: reviewed private fixture and data-only graph parsing, focused
policy checks plus one affected Linux ARM64 native run, source-bound package
captures/calculations, verified exports and owned-resource teardown, and a
separate integrated review in one PR. Frozen native jobs require separate
predispatch review. Each selected profile has one attempt plus one diagnosed
reviewed correction, one owned guest, 45 minutes total, 15-minute private
build and 128 MiB export. Wait controls require an otherwise idle host;
metadata-only captures retain the established total-two VM bound. Stop at
an unexplained failure or limit, checkpoint with evidence and remaining gaps.
Complete implicit waits, FVWM draw-operation integration, broader consumers
and release coverage retain their existing acceptance; they do not expand
this batch automatically. Full platform/theme/performance reruns are not
selected for private fixture and metadata changes. Whole-WM ledger stays 4/5.

G15 progress: the single Linux ARM64 run passes the native ABI2 observer
unit, both deterministic packet controls and the six existing logical controls.
The fragmented packet enters one logical and one partial-read wait; the
complete packet enters no partial-read wait. The fresh nine-field package
snapshot resolves all 529 packages and 1,714 edges with exact comparison-library
owners. All 26 version comparisons agree with native dpkg. Cairo adds
2,302,976 nominal package bytes over isolated native drawing roots; Clay adds
zero. All 201 export files and the archive verify, all 16 outer and 82 metadata
command groups retired, and container/machine shutdown is confirmed.

Linux AMD64's first metadata capture succeeded with 668 packages, but its
wrapper expected 500 and stopped before the final executable recheck. The
original G6 raw manifest independently contains the same 668 name/version
pairs. Preserve the 165 verified diagnostics and normal shutdown/unchanged
backing-chain evidence. The sole reviewed correction passed: 668 packages,
2,171 edges, all 26 dpkg version comparisons and all eight executable/library
rechecks. Cairo adds 2,471,936 nominal package bytes; Clay adds zero. All 165
successful export files and the archive verify, and all 82 metadata command
groups retired. QEMU exited normally; the full backing chain and seed remain
unchanged. The superseded failed COW child was retired after independent
replacement qualification and verified diagnostic preservation. No ARM64 or
full WM suite repeated for that wrapper repair.

OpenBSD's strict package adapter passes seven host policy tests; nine Debian
adapter tests pass. OpenBSD graph captures remain unavailable through the
retained guests because their ephemeral job login keys were retired by the
canonical prior-job cleanup. Preserve the exact status/missing-key records.
Do not change retained authentication or boot configuration for this batch.
A future bounded cost checkpoint can use the existing fresh canonical profile
route. Both OpenBSD package closures stay open, with the prepared collector
explicitly unexecuted. See the
[G15 report](../verification/VERIFICATION-2026-11-07-XCB-FRAGMENTS-PACKAGE-COSTS.md).

Completed native continuation, 2026-11-07: Cam selected completion of draft
[PR #364](https://github.com/gonz0w/aether-desktop/pull/364), with the lead retaining
execution and integration ownership. Fix the diagnosed protocol-generation
ordering in the frozen Linux ARM64 job: generate the three protocol source
and header pairs, require nonempty outputs, then build the private library
separately. Run the native observer unit and six controlled XCB/Xlib cases.
Keep the same source and dependency pins and preserve both earlier failures.
This is a newly selected bounded continuation after that checkpoint, with
one attempt and at most one separately reviewed diagnosed correction, using
the existing guest, time and export limits. Stop and preserve evidence on an
unexplained failure or exhausted limit. Acceptance is a source-bound private
library, native unit and all six controls, verified teardown and separate
integrated review before marking the draft ready. Partial-packet, FVWM drawing
integration, complete implicit waits and package-graph work retain their own
pending acceptance; this continuation does not expand into those outcomes.
No broad platform or whole-WM performance rerun is selected.

The first continuation attempt generated all six files, built the private
library and passed the native observer unit. Async, buffered and direct-XCB
controls passed. The Xlib control exposed an incorrect fixture expectation:
Xlib retains the prior successful reply node and revisits it before the
current reply. The separately reviewed correction checks both exact request
identities and their reply availability, with one logical wait on the prior
node and zero on the buffered current node. The corrected native unit and
all six controls pass. All 30 export files and the archive matched their
hashes; all 13 command groups retired, and container/machine shutdown was
confirmed. Preserve the failed run and its 27 verified diagnostics. The
[report](../verification/VERIFICATION-2026-11-06-XCB-WAIT-OBSERVER.md#native-continuation--2026-11-07)
records exact plans, native results and remaining boundaries. Native acceptance
is complete; separate final review and the signed source/evidence identity
control the ready-for-review transition for PR364.

Merged G13 private XCB wait observation and remaining package costs
under #211 and #212, selected by Cam after PR363. Lead owns execution and
integration on `codex/r1-xcb-wait-observer`. PR363 merged at
`e56489d442303fc14a0c437cce977a5f90cf243b`. The signed canonical tree
`24e403479634329b9521421d498608fd5cf16607`, expected parent and Cam
author DCO matched. The merged branch was retired.

Implement a private matching-source XCB observer at the reply-unavailable
branch and the partial-read wait path, scoped to a registered connection
and request. Use bounded value counters and explicit invalid/overflow
results. Distinguish logical wait entries and partial-read wait calls from
kernel sleep. Qualify a single Linux ARM64 profile with asynchronous,
buffered, outstanding Xlib, direct-XCB and other-connection controls before
using it for any candidate drawing measurements. Build from pinned source
in a private directory with existing compiler tools and source generator
assets where required. The private library is excluded from production
and system install paths.

Reuse the G12 complete package graph capture and calculator for the
retained FreeBSD AMD64 profile, with exact library and owner identities.
Keep the actual snapshot and baseline selection explicit. Linux and
OpenBSD package closure gaps remain when this batch cannot establish
their complete graph contract.

Dispatch only frozen, separately reviewed inputs. Limit each selected
profile to one attempt plus one reviewed diagnosed correction, one owned
guest at a time, 45 minutes total, 15-minute private build and 128 MiB
export. Metadata-only package reads may share the host with one other VM
under the established total-two bound. Wait control execution requires
an otherwise idle profile. Stop at an unexplained failure or limit.
Run focused observer and calculator checks, relevant private compilation
and the single selected control set. Complete wait coverage, broader
consumer/release qualification and the whole-WM ledger remain explicit.
The ledger stays at 4/5. Preserve the parked #257/#258 and other owners.

The [G13 source and cost checkpoint](../verification/VERIFICATION-2026-11-06-XCB-WAIT-OBSERVER.md)
records the private observer, source installer, six-control probe and tests.
Four patch tests and the pure observer host unit pass. At draft publication,
native Linux qualification remained pending after two build attempts. The
first required preservation of release extraction timestamps; the retry
exposed the missing generated-protocol header barrier. That attempt budget
stopped at the diagnosed prerequisite. The separately selected continuation
above now records successful generation, build and logical-wait controls.
Both earlier failures remain preserved.

The FreeBSD AMD64 package capture passed with 603 packages and 1,082 edges.
Cairo adds 359,582,746 nominal package bytes over the isolated drawing
closure, or zero when the recorded librsvg package is required by both
baselines. Clay adds zero packages. All 107 export hashes and 53 query
retirements passed. The two Linux exports retain 529 raw package records;
their complete graph interpretation remains pending. Both Linux machine
and container shutdowns were confirmed. The native continuation above qualifies
the private library and six logical-wait controls; partial-packet and broader
wait coverage remain open.

Completed G12 implicit-wait feasibility and installed dependency costs
under #211 and #212, selected by Cam after PR362. Lead owns execution and
integration on `codex/r1-waits-installed-costs`. PR362 merged at
`a27795528b7a0fcdf8b69ad22227736ad9717d2b`. Canonical signature,
reviewed tree `281719cde76a609deeb83f0cb5a96242b8499f6c`, sole parent
and Cam's author DCO matched; the merged branch was retired.

First select one pinned Linux profile for a finite reply-wait observation
feasibility probe. Require controls for an asynchronous operation, a buffered
reply, an actual outstanding reply, direct XCB and an unrelated connection.
Resolve library coverage and the observation boundary before relying on a
count. An incomplete seam records unavailable coverage and stops the collector
claim. Preserve the existing complete implicit-wait requirement.

For installed costs, use one retained FreeBSD ARM64 profile in an isolated
COW child to capture the local package dependency graph, exact owners of
the compared native/Cairo library closures and nominal package sizes.
Compute complete owner-package dependency closures and their set difference.
Keep base-system and private PNG file costs explicit. Retain missing data
as unavailable. This is a local package metadata check with bounded pure
closure coverage; full staged and release qualification remain open.

The lead dispatches after separate frozen-input review. Limit this delivery
to one attempt per selected profile plus one reviewed correction of a
diagnosed defect, one owned guest at a time, 45 minutes per job, 128 MiB
export and bounded command/output limits. The first package admission found
one unrelated project VM and stopped before creating a child or booting.
Package metadata collection may share the host with that single VM, within
the existing two-job resource bound. Its result depends on data identity;
command timings are diagnostic only. Performance probes require an otherwise
idle VM profile. Preserve the original admission receipt. Use focused host checks and an affected
probe compile. Stop at an unexplained failure, unavailable required seam
or a resource limit. New tracing infrastructure, package installs and broad
runtime or release suites require their own selected work. Preserve the
parked #257/#258 and other owners' resources. The whole-WM ledger stays 4/5.

The [G12 wait and installed-cost record](../verification/VERIFICATION-2026-11-06-WAITS-INSTALLED-COSTS.md)
identifies the internal XCB reply and partial-read paths and the lack of
a qualified complete-wait seam. The five native controls remain unexecuted.
This stops the collector claim at its prerequisite. The concrete next
candidate is a matching private XCB observation build.

The FreeBSD ARM64 package capture passed after one diagnosed empty-row
parser repair. Its 596 records and 1,067 edges resolve completely, with
exact owners for the eight module closures. The pure closure helper and
seven focused tests cover shared/transitive/cyclic dependencies and missing
metadata. Cairo adds 359,457,073 nominal package bytes over the isolated
native module closure in this snapshot; including the recorded librsvg
package in both root sets makes the package increment zero. Clay adds
zero packages. All 107 export hashes matched. Both guest exits and backing
chain guards passed. Other platform package closures, implicit waits and
broader acceptance remain open.

Completed G11 remaining BSD drawing and layout pairs under #211 and
#212, selected by Cam after PR361. Lead owns execution and integration on
`codex/r1-bsd-paired`. PR361 merged at
`7794e94d4047f456f94b11f4d5bfc7962762663b`. The signed canonical commit
matched reviewed tree `766d5355464154beadb13435f7b61ec51e1bbdf7`,
the expected parent and Cam's author DCO. The merged branch was retired.

Select FreeBSD ARM64 and AMD64 and OpenBSD 8.0 ARM64. Use the two retained
FreeBSD builds through isolated COW children. Verify their parent chains
and private dependency identities. Prepare a stock ARM64 OpenBSD guest
with the existing signed package and pinned PNG/Go recipe. Use the G10
Slate dark workload with tracing off, one build per profile and two
reversed blocks of five cases. Each case requires six actions per module,
six reflows when layout is selected, eight process samples and both
module exits. Bind results to the same source, build and server per profile.
Reuse the G10 OpenBSD AMD64 observations at their original identity.

The lead dispatches after separate frozen-input review. Run one selected
guest at a time with a 45-minute outer ceiling, 15-minute compile ceiling,
75 seconds per case and 128 MiB export limit per profile. One reviewed
repair is allowed for a diagnosed in-scope defect. Stop dependent work at
an unexplained failure or limit, preserve the evidence and continue the
other selected profiles when independent. Separate integrated and signed
candidate review remain required.

This slice addresses nested-X process and timing comparisons. Implicit X11
waits, installed costs and broader consumer and release gates remain open.
The whole-WM ledger stays at 4/5. Preserve other owners' resources and
the parked #257/#258.

The [remaining BSD paired record](../verification/VERIFICATION-2026-11-06-BSD-DRAWING-LAYOUT-PAIRS.md)
records 30 passing cases across the three profiles, 360 actions, 72 reflows
and 240 process samples. Cairo RSS was higher in all six new pairs. Clay
used more Buttons RSS and its FreeBSD AMD64 reflow difference changed
direction between blocks. All 309 exported files matched their receipts,
QEMU exited with status zero on each profile and both FreeBSD backing
chains and firmware sources retained their admission identities. Together
with G10 this completes the four-profile BSD paired fixture slice.

Completed G10 OpenBSD AMD64 drawing and layout comparisons under #211
and #212, selected by Cam after PR360. Lead owns execution and integration on
`codex/r1-openbsd-amd64-paired`. PR360 merged at
`d78aa544f3ee4caba3214572c1cd99e264e9378a`. The canonical signature,
reviewed tree `08bd1ed588f8baf35f66321419ec20154741dc8d`, parent and Cam's
author DCO matched. The delivery checkout fast-forwarded and the branch retired.

Use one stock OpenBSD 8.0 AMD64 QEMU TCG guest, one build and the existing
private Slate dark Xvfb fixture. Reuse the retained same-profile PNG 1.6.59
prefix only after checking the pinned archive, historical upstream suite,
compiler, installed-file identities, vendor ABI and current loader/version
probe. Prepare the normal signed packages and pinned private Go SDK.
Use two reverse-order blocks of ordinary, native drawing, Cairo, native
layout and Clay, with six action samples per module and six reflows per
layout case. Keep trace disabled. Bind every result to the same source, build
and server profile, with both module exits and eight valid process endpoints
per case. Preserve order and individual medians. The ordinary baseline
describes end-to-end workload cost; paired variants isolate the comparison
within their private control contracts.

Dispatch after separate frozen-input review. Use one owned guest, one
initial attempt, a 45-minute runner ceiling, a 15-minute compile ceiling,
75 seconds per fixture invocation and at most 128 MiB of evidence.
Stop at a resource limit or unexplained failure. Allow one reviewed repair
for a diagnosed in-scope defect. This emulated profile can supply descriptive
same-profile evidence. Other BSD pairs, implicit waits, installed costs,
consumer and release qualification remain open. No installs, theme replay
or whole-WM run. The whole-WM ledger stays at 4/5. Preserve TEMPER-07,
other owners' resources and the parked #257/#258.

The [OpenBSD AMD64 paired record](../verification/VERIFICATION-2026-11-06-OPENBSD-AMD64-DRAWING-LAYOUT.md)
records ten passing cases, 120 actions, 24 reflows, 80 process observations
and both module exits in every case. One ten-target build and the verified
retained PNG prefix served the complete run. Cairo used more RSS and had
higher Buttons action medians in both blocks. Clay had lower reflow medians
with a smaller difference in the second block. The AMD64 loader identity,
42 package entries and both order blocks are retained. The 130 export
hashes matched and QEMU exited with status zero. R1 native decisions stand.

Completed G9 first OpenBSD drawing and layout observation under #211 and
#212, selected by Cam after PR359. The lead owns execution and integration on
`codex/r1-openbsd-drawing-layout`. PR359 merged at
`8ae512a6ea5c260ef0bb9597c105dac72dc0e1f1`. Its signed canonical commit
matches reviewed tree `2baec768a98b8db4f6827857f2c40f0b9b9b00f6`,
the expected parent and Cam's author DCO. The checkout fast-forwarded and
the merged branch was retired.

Use the pinned stock OpenBSD 8.0 ARM64 profile with HVF and the existing
signed package and private PNG/Go preparation. Build the core, MFL, Form and
private native layout Buttons target. Run one ordinary drawing fixture with
two samples per module on private Xvfb. In the same boot, record the compiler,
dependency versions, selected binaries and their resolved libraries. Require
source and profile binding, four action samples, two resizes, both modules'
workload and idle process observations, bounded export and normal teardown.

The lead dispatches after separate frozen-input review. Limit this to one
owned guest, a 45-minute runner ceiling, a 15-minute compile ceiling, a
75-second fixture ceiling and 128 MiB of exported evidence. Allow one reviewed
repair for a diagnosed defect within those limits. Preserve the result and
stop at an unexplained failure or a resource limit. Separate integrated and
signed candidate review remain required.

The first OpenBSD attempt built all four targets and recorded all required
action, resize and process samples. The fixture then failed before requesting
module exit. OpenBSD rejected its cross-session process-group query. The one
repair uses a BSD PID existence check that delivers no signal. The source
change is limited to the fixture's existing exit predicate.

The [OpenBSD ARM64 observation](../verification/VERIFICATION-2026-11-06-OPENBSD-DRAWING-LAYOUT.md)
records the successful retry, four action samples, two resizes, both module
exits and all eight process samples. The four binary hashes and 41 package
records match the first attempt. Both QEMU runners exited with status zero
and both exports passed hash checks. The superseded first disk was retired.
The 26 focused host graphics tests passed.

Reuse the existing FreeBSD and Linux observations. AMD64 runtime, paired
comparisons, implicit waits, further package and loader costs and shared
qualification remain open. No product install, VESA or default-server changes,
theme replay or whole-WM run in this slice. The whole-WM ledger stays at 4/5.
Preserve TEMPER-07, other owners' work and the parked #257/#258.

Completed G8 first BSD drawing and layout qualification under #211 and #212.
Lead owns one FreeBSD ARM64 positive performance fixture, incremental core and
MFL build where needed, and the related loader and package metadata capture.
Base is merged PR358 and the branch is `codex/r1-drawing-layout-qualification`.
Preserve TEMPER-07 and other owners' resources.

Reuse the stopped G6 FreeBSD ARM64 build via an isolated COW child. Verify
current source, selected module binaries, private dependency identities and
execution inputs. Run one ordinary drawing fixture with two action samples
per module to exercise both ownership checks, workload and idle endpoints,
and bounded exit. Collect the executable interpreter and local package
records on the same guest. Bind actual results to the source and profile.
Lead executes after separate input review. Use one guest, one initial attempt,
bounded build and fixture commands, and unconditional teardown. A diagnosed
current defect may receive one reviewed affected repair within scope. Stop
and preserve the result at an unexplained failure or resource limit.

The first guest stopped before compilation when Meson rejected the ambiguous
`fvwm3` target name. The failure receipt, normal shutdown and unchanged parent
checks are retained. One affected correction selects `fvwm3:executable` and
keeps the prior inputs and limits.

The [FreeBSD ARM64 positive and cost record](../verification/VERIFICATION-2026-11-05-FREEBSD-DRAWING-LAYOUT.md)
records four action samples, two resizes and all eight required process endpoint
samples. The local package manifest has 596 rows. All eight retained module
outputs share the measured 116,920-byte interpreter. The successful COW is
stopped and both parents are unchanged. The first failed COW image retired after
the replacement passed. Its compact failure evidence remains.

This starts the shared checkpoint. OpenBSD 8.0 needs its own fresh authenticated
profile. Paired timings, implicit wait qualification, all-target cost coverage
and broader native consumer and release gates remain pending. No install,
theme replay or whole-WM comparison joins this slice. Daybreak #257/#258 stay
parked. The whole-WM ledger remains 4/5.

PR358 merged at `5dfdb9e60c3f1fa50bfc05e072fc11a0ddea4132`.
Reviewed head `1d3e1de0bb8ebb7be4fb8e2c0df9369fd14e32c9`, tree
`234152bdfa4a4b96457b14eb71475447f421a73f`. Canonical signature, tree,
parent and Cam author DCO verified. The delivery checkout fast-forwarded.

Completed G7 portable drawing and layout observations under GRAPHICS-02 #211
and LAYOUT-01 #212, selected by Cam after PR357. Lead owns integration on
`codex/r1-drawing-layout-observation`. Preserve the independent TEMPER-07 lane.

G7 prepares BSD process identity, CPU and resident-memory observations for the
existing private Form/Buttons drawing and layout comparison. Use base-system
process observations and the existing owned WM fixture. Preserve Linux receipt
semantics. Require exact fixture invocation and parent identity, reject missing
or ambiguous observations, and label BSD precision and executable identity
limits. Preserve timing outside process queries where applicable. Add focused
offline parser and identity regressions and integrate both module consumers.
Review remaining roundtrip and cost prerequisites for the next checkpoint.

Acceptance is one source batch with focused host tests, repository checks and
separate review. BSD behavior and measurements need later native qualification.
Preserve G5/G6 results, both native production decisions, and all pending
roundtrip, package/loader, consumer and release acceptance. Production source,
defaults and dependencies are outside this batch. No broad VM or theme replay.
The periodic whole-WM ledger stays at 4/5 for this fixture-only batch. Daybreak
#257/#258 stay parked.

The [G7 evidence record](../verification/VERIFICATION-2026-11-05-DRAWING-LAYOUT-OBSERVATION.md)
covers the BSD observer and both fixture consumers. The 32 focused host tests
passed. Existing FreeBSD receipts provide six package records across the two
architectures. Complete loader and package costs, native sampling, implicit
roundtrips and broader qualification remain queued. The next shared checkpoint
starts with one positive observation on each BSD family.

PR357 merged at `1b561bd2455f2dbfcab213c2b6d85989bde330e2`.
Reviewed head `9be28a15333214c3d9ce478220aea746a78942c3`, tree
`c184e69363fcc139fcc9c5aa5f4956a34af3f80e`. Canonical signature, parent,
tree and Cam author DCO verified. The delivery checkout fast-forwarded and the
merged branch retired.

Completed G6 platform costs and adoption decisions for GRAPHICS-02 #211 and
LAYOUT-01 #212, selected by Cam after PR356. Lead owns integration; branch
`codex/r1-drawing-layout-decisions`, base
`5bfed2f08aa0511ccdc2b5e4514ac01136befd44`. Source/evidence and the bounded four
outcomes are complete: reconcile G5, publish the six-target cost ledger, record
Cairo/Clay production decisions and map remaining frozen acceptance. Preserve
independent TEMPER-07 ownership and one active product delivery.

[Costs, failures, exact inputs and remaining gates](../verification/VERIFICATION-2026-11-04-DRAWING-LAYOUT-COSTS.md)
and the linked structured receipt record eight outputs per profile: five affected
current-source builds and unchanged G5 Linux ARM64 reuse. No WM GUI/runtime,
whole-WM performance or full install/default-server suite repeats. Six host
metadata-parser oracles pass; the fresh OpenBSD dependency bootstrap separately
runs its 36 upstream PNG tests and version/ABI probes. That dependency work is not
WM qualification. Periodic whole-WM ledger remains 4/5 after PR356.

Retain native production drawing and responsive layout. Reject only the evaluated
private Cairo painter and Clay row solver for R1 production integration; both stay
default-disabled and excluded from install while evaluation acceptance is open.
No mandatory dependency, public configuration change, broad source removal or
new UI is selected. G5's Linux correctness/performance/three-theme evidence is
reused with its exact bindings and known baseline clipping/contrast limits.
No demonstrated speed gain or universal native superiority is claimed.

The first FreeBSD configuration failure is diagnosed from installed Meson 1.10.2
source/cache metadata; one cache-preserving refresh loads the new option names
before the original full configuration. OpenBSD's first tool-identity guard fails
before configure; one reviewed trusted-tool hash-bound correction records the
125,362,240-byte compiler and permits regular build tools up to 256 MiB. Other file,
output and build bounds remain. Preserve both failures, the resource-admission
rejection and bounded read-only diagnostics; no blind retry, cache wipe or automatic attempt
renewal occurred. All owned guests stop, retained parent media stay unchanged;
Linux AMD64's recorded force-stop fallback remains explicit. Two superseded ARM
failure images retire after replacement builds pass, freeing 3.55 GiB, with compact
logs, latest builds, caches and other projects preserved.

#211/#212 remain open: complete implicit-roundtrip collection is unqualified;
BSD process/runtime/idle comparison is unavailable with the Linux/proc fixture;
FreeBSD loader-inclusive totals and some package/license/nominal-install data
remain unavailable. Broader text/mixed-scale/accessibility/native-consumer and
support/install/release criteria retain their owners. Published unavailable cells
are not zero or passing evidence. No gate is waived by justified non-adoption.

Applicable source/link/whitespace checks, separate integrated and exact signed-head
review, canonical signature/tree/parent and Cam actual-author DCO precede delivery.
The next dependent measurement or qualification work needs its own finite
selection under these preserved criteria; no optional work joins G6. Daybreak
#257/#258 remain parked. Actual backend role/model routing remains unverified.

PR356 delivery is complete: reviewed head
`8e50ddf040e693d78af79c32118ae7d5dcff6e23`, tree
`e72e0161db5c4a37881a027d9ee1212e6dfa5b54`, canonical merge
`5bfed2f08aa0511ccdc2b5e4514ac01136befd44`; signature, tree/parent and Cam DCO
verify. Main synchronized clean; matching owned refs retired; Project PR Done,
#211/#212 In progress and R1's50open issues verified. Issue bodies now link G5
evidence while preserving all prior release contracts and results.

Completed G5 drawing/layout Linux checkpoint for GRAPHICS-02 #211 and
LAYOUT-01 #212. Owner Cam; lead owns integration; branch
`codex/r1-drawing-layout-checkpoint`, base merged PR355
`aa24c75d26109950b3c0c6d00d9f98a62ce82de5`. One active product batch; preserve
independent TEMPER-07 ownership. Implementation and scoped qualification are
complete; separate integrated review and signed-head delivery completed in PR356.

Four outcomes fix Clay shared-boundary quantization and Cairo scratch allocation
on destination retirement, repair actual-state/outer-geometry/reflow oracles, and
collect the composed comparison. Five native C/sanitizer executions, nine Python
methods and 55 GUI invocations cover all54selected cases plus one affected Cairo
positive. Nine inspected screenshots span Slate dark, Dune light and enlarged
Classic, with shared fixture/baseline caption, label-contrast and tile-clipping
limits recorded for later prioritization rather than added to this batch. Fifteen uninstrumented performance runs retain raw samples; they do not
show a demonstrated speed gain. Cairo adds about1.3MiB Buttons RSS in this scope;
Clay has a414400-byte arena and measured reflow slightly slower than native.
[Report, failures, exact input bindings and screenshots](../verification/VERIFICATION-2026-11-04-DRAWING-LAYOUT-CHECKPOINT.md).

All prior passes keep their actual source/ELF scope. First-ten direct-value Form
receipts do not prove selection; later conditional receipts do. Current Cairo
positive/probe/destroy/themes/performance cover the repaired painter. Only three
private Cairo targets rebuilt (0.437s); seventeen other inputs stayed unchanged.
No repeated full matrix/install/package/disk change occurred; all owned groups,
UID tasks, container and VM are retired/stopped. Daybreak #257/#258 stay parked.

Acceptance before merge: applicable source/link/whitespace checks, separate
integrated and exact signed-head review, canonical signature/tree/author-DCO
verification and current R1 merge authority. Default-off/noninstalled prototypes
remain private. #211/#212 and R1 stay open: complete six-target support/cost,
implicit-roundtrip measurement and frozen adopt/defer/reject gates remain.
Periodic whole-WM ledger3/5,4/5 on this implementation merge; no reset from this
component comparison. No new tool/collector, dependency adoption, full platform
campaign, release or unrelated feature/cleanup is authorized by these results.
After integration, select the next finite remaining evaluation-acceptance batch
from these owners; assess missing inputs before any further native execution.
Actual backend model routing remains unverified.

<details>
<summary>G5 selected scope, failed attempts and finite repair dispositions</summary>

Current work: G5 combined drawing/layout comparison input assessment for
GRAPHICS-02 #211 and LAYOUT-01 #212. Owner Cam; lead owns tracker/integration;
branch `codex/r1-drawing-layout-checkpoint`, base merged PR355
`aa24c75d26109950b3c0c6d00d9f98a62ce82de5`. G1–G4 source preparation is delivered;
select one finite native comparison campaign before execution. Preserve the
independent TEMPER-07 owner and one active product batch.

Outcome: refine the smallest staged Linux ARM64 policy/real-X comparison using
current source18, 13 bound ELFs and existing stopped owned lab. Reuse the existing
ordinary/native/Cairo drawing and native/Clay layout fixtures, semantic geometry/
input/lifetime controls, three theme captures and repeated process measurements.
First establish policy/painter/primary-positive evidence; do not spend the broad
case set after a prerequisite failure. Name positive/negative oracles, comparison
order/repeats and metric limits before observing results. Return a frozen bounded
execution disposition, input closure and failure/cleanup plan, or a concrete
missing prerequisite. One analyst assessment plus one routine harness/binary/
profile inventory; no nested helpers, candidate execution or source changes by
assessment. Existing source and focused host checks are reused.

Exclusions: no production adoption, new dependency/tool/proxy/trace framework,
package/install/default-server/full OS campaign, physical display/compositor
claims, unrelated bug cleanup or feature expansion. Complete implicit-roundtrip
measurement still has no qualified collector; NextRequest means issued requests
only. Preserve that specific unavailable metric without inventing zero or
blocking independent scoped checks. All-six-target cost/support and the frozen
adopt/defer/reject gates remain binding; Linux-only results do not close either
owner or R1. Periodic ledger is 3/5 after PR355; the component comparison is
required by these owners, not an excuse for another full-WM/per-PR matrix.

Acceptance: exact source/generated config/ELF/server/tool/profile binding;
finite selected cases/repetitions/capture count and expected failures; bounded
owned process work, export and confirmed shutdown; staged stop conditions and
reuse of valid results. Lead records disposition, resource/effect authority and
separate execution-input review before dispatch. Missing decisions, unavailable
required executors or unexplained repeated failure checkpoint the campaign;
do not renew G4's completed attempt. Actual backend model routing remains
unverified. Do not label authored fixtures or compilation as runtime passes.

G5 assessment disposition: select one coherent Linux comparison campaign with
four related outcomes, using the delivered G2–G4 code and existing stopped lab:

1. Repair the demonstrated layout-performance gap before execution. Existing
   samples exercise focus/actions but not row reflow. Only the private layout
   performance branch alternates actual 800/880px client widths per sample;
   require a size change and both client geometry and complete queried prepared
   rectangles at the requested content extent before timing completes. Record
   reflow latency separately from action latency; old geometry or Echo alone
   cannot qualify. Author negative endpoint oracles. Drawing performance remains
   unchanged; private observation stays off during performance.
2. Run a staged prerequisite set once: three newly authored native C oracles,
   focused endpoint/publication Python coverage, and scoped native ASan/UBSan
   Clay/observer policy ownership checks (new arena/context/export boundaries).
   First ordinary/native/Cairo drawing and native/Clay layout positives must
   pass before the broader campaign. Embed the shape/preservation/resource probe
   in the initial Cairo positive. No unchanged broad policy/Go/race suite joins.
3. Select exactly 39 correctness GUI cases: five Slate primary positives;
   eighteen representative drawing controls; ten layout update/fallback/live-
   geometry controls; six Dune/enlarged Classic ordinary/Cairo/Clay positives.
   Capture only ordinary/Cairo/Clay positives in each theme: nine screenshots.
   Qualify token/control/stimulus/lifetime/resource/error evidence and existing
   semantic actions, draw/hit rectangles, Form identities and collection state.
   Missed active interruption is inconclusive, never retried to force a pass.
4. Run exactly fifteen observation-off Slate performance cases: three fixed
   orders of ordinary/native/Cairo drawing and native/Clay layout, twelve samples
   each. Keep raw per-run startup/action/reflow/CPU/RSS/HWM/idle observations and
   median/range; no inferential significance or whole-desktop gain claim. Native
   row resizing is the explicit solver workload, with current-inset/full-coverage
   endpoint. Metric limitations and all-six-target/adoption gates remain open.

The fixed five-variant orders are ordinary/native/Cairo/native-layout/Clay;
Clay/native-layout/Cairo/native/ordinary; Cairo/Clay/ordinary/native-layout/native.
Drawing controls are Cairo reduced/equal/refusal/choice-only/replace/press/move/
resize/palette/unmap/destroy, native reduced/equal/choice-only/replace/unmap, and
ordinary unmap/destroy. Layout controls are native+Clay weighted/compressed/update/
resize plus Clay refusal/move. Negatives stay Slate; no theme-by-OS multiplication.
A broader native 4096-entry collection pass remains existing baseline evidence,
not an additional unrelated campaign selected here.

Lead owns execution inputs, existing process/group/export/shutdown integration,
reports/captures and tracker. Implementer owns only the selected fixture endpoint
and regression source. One bounded source correction and separate review; then
one staged campaign with a 30-minute lab ceiling and finite case/command limits.
Stop dependent stages at first failure, preserve completed evidence, diagnose
before any narrowly selected current-acceptance repair, and never repeat valid
stages or broaden the campaign automatically. Resource identities/configuration
stay unchanged; no package/tool installation, privilege/control/mount changes,
full matrix or other project effects. Freeze source, 13 compiled ELFs, extra
helper/server/tool/library/font inputs and scoped sanitizer outputs before their
candidate execution; require separate frozen-input review. This is one G5 batch,
not one PR or test campaign per stage. Actual routing remains unverified.

G5 first campaign checkpoint: drawing policy and observer C oracles pass on the
bound native Linux ARM64 profile. The third Clay oracle aborts at its unchanged
32767px/1..256-control ready assertion. No Python/sanitizer/shape/GUI case ran,
no screenshot or performance sample was generated, and dependent stages stopped.
All three groups retired with no remaining UID tasks; container/machine shutdown
is confirmed. Preserve the failed campaign receipt rather than label compiled
Clay as qualified. Select one bounded source/failed-oracle diagnosis before any
repair or new execution; no tolerance, expectation or support-limit change by
inference. Existing passed drawing C checks remain valid and must not repeat.

G5 diagnostic disposition: one isolated, observation-only copy of the Clay
adapter and one execution of its existing unchanged C test. Keep vendor, limits,
0.125px tolerance, initialization/prelude/count loop/assertions and original
failed binary unchanged. Record only the first failing row's count, guard/index,
upstream numeric error/failed flags, first/last box scalars, float/double endpoint,
double width sum and maximum adjacency error; at most 4 KiB diagnostic output.
Compile a distinct executable, run unprivileged for at most 30 seconds, preserve
its original expected failure/abort and reuse all current input bindings. This
is diagnosis, not a passing regression or a repair. Separate source and frozen-
input review precede the one observation. No debugger/install/GUI/memory dump or
repeat of passed drawing checks is selected. After the single result select a
mechanism-specific current-acceptance repair or checkpoint the remaining unknown;
no epsilon, positive assertion or advertised range change by inference.

G5 single diagnostic observed the original failure at 190 controls: no upstream
callback or pre-validation failure, guard 15 at the last box. Binary32 right
overshoots 32767 by 0.130859375px; the double sum of widths overshoots by
0.07366943359375px, and float adjacency error is zero. The requested arena is
414400 bytes, not RSS. The unchanged positive assertion still aborts; this is a
diagnostic observation, not a passing test. Its distinct ELF and scalar record
are retained; all groups/UID tasks retired and lab shutdown is confirmed.
Select a source-only mechanism/repair assessment of consistent shared-boundary
pixel quantization before changing code. No arbitrary epsilon widening, vendor
edit, support-limit reduction or positive-assertion weakening is authorized.

G5-R1 repair disposition follows the single scalar observation and analyst
assessment: use one shared-boundary nearest-pixel rule for every right edge,
including the last. Keep all identity, finite/positive/monotonic/adjacency/y/
height/minimum and atomic-output guards, with epsilon still 0.125px for those
geometric comparisons. Bound a finite positive right strictly below
`(double)available + 0.5` before conversion; quantize as
`(int)((double)right + 0.5)` and require every pixel to advance within available,
with the final pixel exactly equal to available. Remove only the conflicting
floating final/upper coverage check and unconditional final assignment. This
is exact pixel-grid validation, not proportional rescaling or arbitrary clamp.

Implementer owns only the private adapter C file and its C oracle. Before the
adapter change, add the captured190-box binary32 reconstruction, unchanged full
1..256/max32767 positives, and half-pixel/nextafter boundary plus unchanged-output
negatives. Preserve existing malformed/identity/one-pixel gap/overlap failures.
One narrow correction, separate source review, one affected incremental rebuild
of the Clay oracle/consumer and scoped sanitizer oracle, then focused original+
new Clay qualification. Reuse passed drawing C checks and unaffected binaries;
resume only still-unexecuted G5 jobs after the repaired prerequisite passes,
under refreshed frozen inputs. Another unexplained boundary failure checkpoints
this repair; it does not renew epsilon/range/acceptance or the campaign.

G5-R1 qualification checkpoint: the repaired full Clay C oracle passes, all
seven focused endpoint/publication Python checks pass, and both scoped native
ASan/UBSan Clay/observer oracles pass. Together with the reused drawing policy/
observer passes, Stage A is complete. The first ordinary GUI case then fails the
fixture's 9,4 inset/56px height expectation before capture or experimental cases.
Its mapped client is 800x64, no unexpected observed X errors occur, all UID tasks/
groups retire and lab shutdown is confirmed. Preserve this baseline failure and
all six completed top-level prerequisite passes; no valid check should repeat.
Select one narrow configuration/source/retained-native-baseline diagnosis of
root defaults versus actual root-container fields before another GUI attempt.
No renderer/layout change or weakened pixel oracle is selected by this checkpoint.

G5-R2 disposition: source and retained native-layout baseline establish a
fixture mistake. Top-level Frame/Padding set container defaults for children;
root-container own flags remain unset, so SetButtonSize keeps the full client.
ExpandButtonVars uses get_button_root_geometry (outer buttonWidth/Height and
position), not GetInternalSize (per-child content inset 9,4 and reduced height).
For the flat 800x64 row, queried outer rectangles start at root origin, have
height64, are adjacent and cover800. Preserve the same configured child defaults;
no product/root semantics or renderer change is needed. The earlier source-only
G3 nonzero-root-inset claim receives an explicit erratum, not passing UI history.

Implementer owns only fixture/endpoint Python and focused regression source:
correct outer-rectangle coverage, reject child-content/old assumed-root rectangles,
and retain the latest bounded raw replies/tokens/root/client snapshot before
assertion. Lead owns current contracts/report errata and refreshed execution inputs.
One narrow source correction and separate review, then only the affected seven-
method Python oracle and failed/unrun54GUI cases under a new frozen plan. Reuse
all five successful C/sanitizer executions and unchanged20compiled/config inputs;
no compiler, OS/install matrix or passed nativeC rerun. Another unexplained GUI
failure checkpoints this continuation for diagnosis rather than weakening an
oracle or retrying a timing window until it passes.

G5-R2 continuation checkpoint: all seven Python methods and ten GUI cases pass
(five primary variants; Cairo reduced/equal/refusal/choice-only/replacement).
The next Cairo press case fails its final Form action expectation. Source and
the published Form contract establish that direct choice `$(flag)` always emits
its configured value, independent of selection; the fixture incorrectly expected
an empty value when off. Existing Form command C coverage already distinguishes
direct and conditional expansion. Preserve those ten functional passes, but their
direct-value receipts do not establish selected state. No Form product change or
timing retry is selected. One state-sensitive fixture correction uses
`$(flag?yes)` and retains actual/expected action evidence before asserting.

The initial image preview displayed incomplete captures. File verification
corrects that impression: ordinary and Cairo PNGs are byte-identical, and the
decoded Form-region RGB band is identical in all three captures (156240 nonzero
bytes). The isolated Cairo preview shows both controls. Preserve all three
captures; no capture defect or repeat is selected. The lab is stopped; all owned
groups/UID tasks retired, with no unexpected observed X errors. Reuse the five
C/sanitizer passes and ten completed GUI cases. After separate source/input
review, run only the affected Python methods and failed/unrun44GUI cases, with
six remaining theme captures. No compiler or platform matrix rerun is selected.

G5-R3 qualification checkpoint: nine focused Python methods pass. The corrected
Cairo press case proves initial on and final off; move, resize, palette and unmap
also pass. Together with retained results, fifteen GUI cases are complete. Cairo
destroy then fails because the retired Buttons PID has no observer stream,
although Form exports a complete stream. Preserve that failure, all prior passes
and three captures. The lab is stopped and all groups/UID tasks are retired.
Select one source/log diagnosis of Buttons destruction, normal exit and observer
export before deciding a repair. Missing stream remains a failure; no timing
retry, skipped owner or automatic expansion is authorized.

G5 destroy diagnostic disposition: source suggests (but does not establish)
an asynchronous scratch-allocation failure after destination destruction, followed
by fatal dependent-resource errors before atexit export. Select exactly one c15
observation with existing verbose/stderr logging (`-v -o -`) enabled in a frozen
scratch fixture copy. Keep all binaries, error handlers, timing, assertions and
stimulus unchanged. No C instrumentation, compile, package/tool or signal-handler
change is needed. Retain raw logs and classify it as diagnostic development
evidence, never a product pass. A non-reproduced or unexplained result stops this
diagnosis without another timing attempt. Separate input review and existing
owned-lab bounds/shutdown remain required before execution.

The single logged diagnostic reproduces Buttons' fatal BadGC (13), FreeGC
request60, after destination destruction. Its later observer-sequence error is
diagnostic-log interleaving, not a new product qualification result. Logging,
source and all twenty compiled inputs are retained; no product pass is claimed.
The owned lab shutdown is confirmed. This establishes the dependent scratch
resource failure predicted by source analysis; no second diagnostic is selected.

G5-R4 repair disposition: allocate private Cairo scratch pixmaps from the stable
default-screen root at the already validated default visual/depth24, rather than
from the disappearing destination. Preserve destination copy requests and the
existing asynchronous lost-window error policy; no new synchronization barrier,
handler suppression, server grab or mapping-based race check. Implementer owns
only libs/graphics_eval.c and tests/test_graphics_eval_x.c. Add a deterministic
destroyed-destination case before the fix: allow only its two destination-copy
BadDrawable errors, reject all scratch/GC/picture errors, and require all own
resources retired. Existing valid-window clipping/shape/fallback checks stay.
Separate source review precedes one affected incremental build of the two Cairo
modules and X probe. Run that affected X probe once, then failed/unrun39GUI cases;
reuse all fifteen valid GUI cases, nine Python methods and five C/sanitizer passes.
Record changed Cairo input identities; no ordinary/native/Clay rebuild, compiler
profile, full OS/install matrix or performance repetition joins this repair.
Any further unexplained failure checkpoints the campaign rather than renewing
the same attempt or weakening lifetime/geometry expectations.

R4 runtime preflight rejected the proposed probe embedding in destroy: the
existing fixture permits shape-probe only in a Cairo positive. Nothing executed.
Preserve that rejected plan and use one affected Cairo positive prerequisite
with the new probe, followed by the same failed/unrun39 cases. This rechecks the
changed painter on valid and retired destinations without changing CLI oracles
or repeating a suite. No new captures or Python/C sanitizer reruns join. The
finite runtime continuation is forty GUI invocations; source and other inputs
stay unchanged. Separate refreshed input review remains required.

</details>

PR355 is merged after separate integrated and exact signed-head review. Head
`8a6468aad6a656f0ebd361869eed0e56b41b7df5`, tree
`711e7b11a7c24d40de542608b99c8336a0ad9972`, canonical merge
`aa24c75d26109950b3c0c6d00d9f98a62ce82de5`; canonical signatures, author DCO and
reviewed tree/parent verify. Main was clean and synchronized; matching owned
refs are retired. Project PR Done and #212 In progress verify; R1 remains 50 open
issues. [G4 report](../verification/VERIFICATION-2026-11-04-CLAY-LAYOUT.md) retains
six host regressions, the failed build and focused restored compilation, executable
costs and confirmed lab shutdown. Native C/GUI/themes/full-cost/adoption remain
open. Periodic ledger 3/5. No production dependency or issue closure follows.

<details>
<summary>G4 completed source checkpoint and its historical acceptance record</summary>

Current work: G4 optional Clay row source checkpoint for LAYOUT-01 #212,
coordinated with #211's private drawing comparison and #210's native baseline.
Owner Cam; lead owns integration and tracker; branch `codex/r1-layout-comparison`,
base merged PR354 `85e4120e3d772b953bd8f6ea00e4e9238b689e04`.
One active product batch; the independent TEMPER-07 owner above is preserved.

Outcome before implementation: identify the smallest isolated optional Clay
consumer comparison that preserves the accepted native panel/collection owners.
Assess one immutable upstream source and license, arena/error/text callback and
output ownership, C/toolchain/dependency footprint and draw/hit integration.
Map current responsive Buttons row and Form collection prepared geometry, focus,
selection, clipping and provider/resize lifetimes. Return a finite disposition
for one coherent comparison prototype and meaningful positive/failure oracles,
or a named missing prerequisite; record the disposition before coding.

Selected scope: #212's optional comparison preparation and source/contract mapping,
with reuse of #211's observation/measurement owners. No production adoption,
mandatory dependency, toolkit/input/accessibility rewrite, automatic legacy
geometry migration, package installation, new runtime lane or tracing framework.
Existing configured geometry and native behavior remain the baseline. G2–G5 is
the named combined runtime/three-theme checkpoint; full support/cost acceptance
and adopt/defer/reject remain binding. A source assessment does not close #212.

Acceptance: exact baseline/candidate source identities and license; named data/
resource owners and failure behavior; bounded arena/element/render-output/input
limits; integration alternatives and maintenance cost; three-to-five related
implementation stories with observable checks and a stop rule. Lead records the
selected scope, acceptance and exclusions before implementation. One complex
assessment and one routine native-layout/evidence inventory, no nested helpers
or execution. Missing required inputs or repeated unexplained failure checkpoint
this attempt; do not renew a completed batch's budget. Actual backend role/model
routing remains unverified.

G4 assessment disposition: exact Clay commit
`e6cc36941ab2af5d81107617039d6f527a1c660b`, header blob
`7d9cf4cc7a918d1bdd766867c180851c949a3310` (303,701 bytes; SHA-256
`54aef6d5f96b14e296bebb6db4a755543e98fd7e6c188411afb2f22a4b4f7728`),
and its 891-byte zlib license are retained for a private source experiment.
The existing small integer policy remains the simpler production baseline.
Clay has no weighted-grow field and equalizes small controls before distributing
surplus; native adds weighted surplus to minima. Even equal weights with unequal
minima can yield different widths. This is an explicit experimental policy
comparison, never a claim of exact native sizing or production adoption.

Select four related implementation stories under #212, coordinated with #211:

1. Pin the unchanged optional header/license/provenance and default-disabled,
   non-installed native-control/Clay Buttons targets. No ordinary/shared target
   or installed consumer acquires Clay. Portable initial C11 profile disables
   upstream SIMD; no new package or compiler is installed.
2. Implement a private pure row adapter with copied numeric inputs, one retained
   arena/context, at most 256 controls/512 Clay elements/512 word slots, extents
   1..32767 and a 2 MiB hard arena ceiling. Use existing text/icon measurements,
   no Clay text/image/input/scroll/transition elements. Unequal positive weights,
   compression, explicit refusal, capacity and invalid input/output fall back
   to the existing native policy; no native-final widths are fed into Clay.
3. Copy and validate every candidate child rectangle before existing atomic
   geometry publication: finite ordered bounds, matching stable IDs, height,
   positive adjacent integer widths and exact content coverage. Native draw,
   hit, focus, action, updates and root insets retain their owners. Retain no
   arena-backed result pointer, clear current context before arena retirement,
   and export a bounded once-exit comparison witness without widget access.
4. Author input/output/refusal/ownership oracles and extend the existing layout
   workload with explicit private variants, committed/fallback witnesses and
   semantic geometry/action checks. Preserve intentional distribution differences;
   no false sizing-parity expectation. Source/profile/ELF inputs and repeated
   costs join G5, including three themes and the Form collection native baseline.

Lead owns Meson, immutable vendor source/provenance, fixture, integration, tracker
and evidence. The implementer owns the private C adapter/module hooks and pure C
oracles; product documentation has a separate bounded owner. One implementation
attempt and one diagnosed source correction; source/static review and one affected
incremental compile after the coherent set, with no runtime/install campaign in
this batch. Separate source and frozen execution-input review precede any selected
check execution. Stop/replan on a missing required input or unexplained repeat;
no acceptance or attempt budget is renewed by this disposition. G4 removes no
production code and adds real arena/adapter/upgrade burden to the comparison.

G4 source/oracle attempt checkpoint: six focused offline host regressions pass
after the retained fixed-vector correction. The first native compile configured
successfully and linked the ordinary and two graphics Buttons controls, then
failed compiling the private driver. Including the existing module header exposed
its `buttons_layout_count` declaration and legacy `byte` macro, colliding with
new private helper/local names. The bounded build stopped; all groups are absent
and container/machine shutdown is confirmed. No C/GUI runtime or install ran.
Do not describe the incomplete six-target build as passed. Original receipts
remain under the owned layout checkpoint, `compile01` and `compile02`.

Replan the current acceptance as G4-C1, not another prototype cycle: resolve only
those demonstrated private names and consume the bounded write result. No pure
adapter, sizing policy, vendor, fixture/parser, public API or ordinary solver
change is selected. Lead owns integration; implementer owns only the private
driver. Existing source and six host-test evidence remain valid outside that
file. After narrow separate source/input review, use one focused incremental
build for the two unfinished layout modules and their compiled-only C oracle.
Reuse the already linked controls and original preserved G3 baseline; bind the
partial owned build state explicitly rather than pretending it is the old ELF.
This finite repair ends at restored compilation and final integrated review.
Any unexplained failure or further acceptance defect checkpoints the batch for
owner-directed continuation; no automatic retry or broader repair is selected.

G4/G4-C1 source, focused host regression and affected compilation are complete;
final integrated/signed review is next. The six host regressions pass; the first
native build failure remains retained and the narrow three-target repair passes.
Ordinary/G3 graphics Buttons text/data/BSS stay unchanged; core/Form are byte-
identical. Private Clay adds measured executable cost, not a performance gain.
All build resources are confirmed stopped. [Source/checks/costs and remaining gates](../verification/VERIFICATION-2026-11-04-CLAY-LAYOUT.md)
keep native C/GUI, three themes/screenshots, complete support/cost and adoption
pending at G5. No issue closure; periodic ledger remains 2/5 until delivery.


</details>

PR354 is merged after separate integrated and exact signed-head review. Head
`756bd1d415397413ee15036ad42281fda78ea151`, tree
`b15e0c041b5fa5d12a6bc0931db701bf146f24fe`, canonical merge
`85e4120e3d772b953bd8f6ea00e4e9238b689e04`; canonical signatures, actual-author
DCO and reviewed tree/parent verify. Main was clean and synchronized; matching
owned local/remote refs are retired. Project PR Done and #211 In progress verify;
R1 remains 50 open issues. [G3 source/unit/build evidence](../verification/VERIFICATION-2026-11-04-DRAWING-OBSERVERS.md)
retains 14 offline host tests, one nine-target affected Linux compile, exact source
and ELF costs and confirmed build-resource shutdown. C/GUI runtime, three-theme
captures, six-target costs and adoption remain open. Periodic ledger 2/5.

<details>
<summary>G3 completed source checkpoint and its historical acceptance record</summary>

Current work: G3 comparison-observer input assessment for GRAPHICS-02 #211,
coordinated with #210's native drawing baseline and #212's later layout decision.
Owner Cam; branch `codex/r1-drawing-observers`, base merged PR353
`658869663e091c39fcef02f1221c057817dbf0ee`. The G2 delivery is complete; select
one bounded assessment before further source implementation.

Outcome: identify the smallest private observer and matching native workload
needed to compare the ordinary, native-evaluation and Cairo-evaluation variants.
Trace existing native-layout/keyboard/collection fixture owners, private module
transition/painter counters and source/profile/binary binding. Return a finite
three-to-five-story implementation disposition and observable acceptance, or
name a concrete unavailable prerequisite. One complex observer/measurement
assessment and one routine harness/contract inventory; no nested delegation.
Lead records the disposition before coding. Preserve one active delivery batch.

The intended boundary is private, bounded observation plus reused real-X workload
recipes: prove transition activity/cancellation/idle without retaining a widget
pointer, admit the existing three themes and semantic interruption controls, and
freeze repeated latency/CPU/RSS/startup/source/dependency inputs. A wire proxy,
new general trace framework, public module protocol, production renderer/layout
adoption, package installation or new runtime lane is excluded. Do not describe
NextRequest as implicit roundtrips; establish an actually supported observation
method or retain that specific metric prerequisite. No native execution is
selected by assessment. Existing required support, cost, adoption and runtime
gates remain open; G2–G5 is the combined evaluation checkpoint, not a per-PR test.
G4 layout/Clay assessment and G5 runtime are future refinement within the existing
owner contracts, not additional active implementation batches.

Acceptance for this assessment: exact producer/consumer ownership, finite inputs,
expected positive/refusal/lifetime observations and selected check scope. Stop
on a missing required decision or an unexplained repeated failure; preserve the
result and replan under current authority. Do not renew G2's completed attempt
budget. Actual backend model routing remains unverified.

G3 assessment disposition: source and primary Xlib/RECORD documentation support
one private observation route; no existing qualified collector establishes complete
implicit synchronous roundtrips. That metric stays a named prerequisite and does
not block the independent source boundary. Select four related stories:

1. Add a private fixed-cap observer (256 value records per module, saturating
   counters and explicit overflow/truncation failure). Collect lifecycle/timeline
   facts without pointers, dynamic growth, per-frame I/O or observation timers.
   Export copied values once on orderly exit to existing owned stderr logs. Cover
   choice-only Form startup despite its conditional existing native cleanup;
   export performs no X/widget access or borrowed-resource cleanup.
2. Bracket the complete named draw operation through native fallback with
   operation-local NextRequest snapshots. Keep paint-only issued-request deltas,
   synchronous initial redraws, delivered service frames and own Cairo scratch/
   copy counters distinct. No new XSync and no zero-valued substitute for missing
   ordinary-binary counters. NativeEval/CairoEval share observation overhead;
   ordinary binaries remain the external behavioral/cost baseline.
3. Reuse the native-layout/input/capture owners in a private matching fixture:
   ordinary/native/Cairo module symlink views, controlled toggleable Form choice
   and distinct Buttons focus foregrounds, three existing themes and semantic
   action/geometry barriers. Author full-motion positive, reduced/equal, refusal,
   replacement/press, resize/resource, live move and unmap/destroy controls. Parse
   records only after owned exit; interruption needs active-before-cancel evidence,
   otherwise it is inconclusive. Missing/overflowed/partial records fail evidence.
4. Freeze exact source/generated config/ELF/fixture/tool/server/profile inputs,
   repeated order and metric endpoints in the existing evidence shape. Separate
   instrumented correctness from observer-disabled performance, retain samples
   and variability, and label action/query latency and Linux proc metrics honestly.
   Complete implicit-roundtrip and all-six-target cost/support remain pending.

Lead owns integration, Meson, fixture/evidence and tracker; the implementer owns
accepted private C observer/adapters/hooks and C policy tests with nonoverlapping
write scope. One implementation attempt plus one diagnosed affected repair;
repeat unexplained failure returns to analysis rather than a renewed budget.
Author meaningful pure/pixel/lifecycle oracles before affected implementation;
perform source/static checks and one affected incremental compile when complete.
No product/runtime/install/package campaign is selected here. Runtime and three-
theme captures join G2–G5 after related preparation, as already required. A new
framework, public protocol or renderer adoption is outside this boundary.

G3 source, reviewed correction, offline contract unit and affected compilation
are complete; final integrated/signed review is next. Fourteen host Python tests
pass (fake cleanup/no display); ordinary/private consumers, C tests and shape probe
compile on the reused native Linux ARM64 profile. C/GUI runtime remains queued.
The core and ordinary module text/data/BSS remain unchanged; the measured fixed
observer storage belongs only to private variants. All owned build resources are
confirmed stopped. [Source/unit/build evidence and remaining gates](../verification/VERIFICATION-2026-11-04-DRAWING-OBSERVERS.md)
keep G2–G5 runtime, three-theme captures, six-target costs and #211's decision open.
No issue closure or production performance gain follows. Periodic ledger 1/5.

G3 first source review found two acceptance defects before execution: lifecycle
qualification could combine unrelated tokens or warmup cancellations, and a later
HarnessRuntime cleanup failure could leave an early passed receipt. One diagnosed
source correction binds samples to admitted token/identity/revision/RGB and the
owned stimulus interval/control, and publishes final status only after outer
runtime cleanup. Negative synthetic admission/stimulus and simulated cleanup-
failure oracles accompany the correction. No candidate/runtime test has run and
no native attempt budget is renewed. The C observer/adapter subset had no source
lifetime/isolation finding. The narrow source and execution-input reviews cleared
before the single successful host-unit/affected-compile dispatch.


</details>

PR353 is merged after separate integrated and exact signed-head review. Head
`38e2e0fe28d3e684ef39453e56684aafd0220b82`, tree
`73571027e37480bf8996b81a7d6dcfc7bd2ce78e`, canonical merge
`658869663e091c39fcef02f1221c057817dbf0ee`; canonical signatures, actual-author
DCO and reviewed tree/parent verify. Main was clean and synchronized; matching
owned local/remote refs are retired. Project PR Done and #211 In progress verify;
R1 remains 50 open issues. The [source/build report](../verification/VERIFICATION-2026-11-03-DRAWING-EVALUATION.md)
retains the two-private-Buttons repair, final indentation-only reconciliation,
historical unit limits and pending runtime/six-target/adoption acceptance. Owned
build resources were confirmed stopped. Periodic ledger is 1/5 after PR353.

<details>
<summary>G2 completed source checkpoint and its historical acceptance record</summary>

Current work: G2 private drawing prototype for GRAPHICS-02 #211, with #210's
accepted native baseline and #212's later layout comparison coordinated.
Branch `codex/r1-drawing-evaluation`, base merged PR352
`0e6fd93ccf55d795392beb1ad722f7c2cbfd6298`. Owner Cam. The finite assessment selected the source boundary below; no renderer/backend/
dependency adoption follows.

Trace the two qualified Form/Buttons workloads and existing Cairo/SVG linkage,
text/resource/clip ownership and fallback. Return one bounded optional comparison
prototype design, exact observable acceptance and source/profile/cost inputs, or
record a concrete unmet prerequisite. Reuse accepted drawing/lifetime primitives;
no direct core rewrite, mandatory Cairo/Clay/toolkit/GPU, new package installation
or native execution is selected. Keep #211's frozen evaluation/decision and six-
target cost requirements. Source inspection alone cannot close the issue.
One analyst assessment, with routine contract/dependency inventory from workflow;
lead records a finite disposition before coding. Clay #212 is coordinated context,
not an automatic second implementation lane. Continue the batched compile/check
cadence; next runtime belongs to a named combined evaluation checkpoint, not PR
creation. Source-derived costs and actual executed results remain distinct.

G2 assessment disposition: no blanket prerequisite blocks an evaluation-only
prototype. Select one four-story implementation boundary before coding:

1. Add explicitly default-disabled, non-installed native/Cairo evaluation targets
   from the existing Form/Buttons source lists. Check the direct Cairo Xlib API
   independently; optional SVG linkage alone proves neither that API nor adoption.
   Keep Cairo out of shared compile/runtime dependency owners and normal targets.
2. Add a small evaluation-only prepared shape painter: lines/rectangles/arcs and
   one bounded linear gradient. Borrow Display/drawable/visual, actual-pixel
   rectangle/clip and caller colors synchronously; retain no font/item/picture.
   Initial candidate accepts the recorded root TrueColor depth24 RGB8 visual;
   unsupported visual/geometry or client preparation failure takes native fallback.
   Cap each side at 2048 pixels and scratch area at 262144 pixels; use one scratch
   pixmap/GC/surface, preserve needed destination pixels, finish/status-check Cairo
   before ordered copy, then retire resources. Count all copies/allocations; client
   status is not asynchronous server acknowledgement. No general renderer vtable,
   cache, text/layout engine, core renderer or compositor is selected.
3. Wire only the named Form list/choice outlines and Buttons focus/indicator
   shapes into private evaluation variants. Keep Flocale text, picture leases,
   draw/hit rectangles and font/scale/resource publication with current owners.
   Prototype one local focus/pressed-color transition per module, at most eight
   frames over120ms, only visible changing content, immediate reduced-motion
   completion, no retained item/font pointer and no idle timer. Cancel/replace on
   interruption, unmap/destroy and incompatible geometry/palette/resource change.
   Service due work before the final FPending check and only shorten poll timeouts;
   preserve existing command/dispatch ordering and Form countdown ownership.
4. Author pure budget/transition coverage and matching real-X/fallback/lifecycle
   oracles, with the existing three-profile workload plus a small shape supplement.
   Freeze source/ELF/profile and six-target cost inventories and comparison recipes.
   NextRequest supplies issued-request deltas only. Complete implicit roundtrip
   observation remains an explicit measurement prerequisite, not an invented
   count. Reuse accepted font/clip/image owners and native geometry assertions.

This is source implementation and affected compile/check selection. No candidate
runtime, package installation, production renderer integration or new mandatory
dependency is authorized by this disposition. Runtime comparison joins the named
G2–G5 evaluation checkpoint after the related prototype work is complete. Early
platform-sensitive compile/API checks remain applicable. Preserve #211's repeated
cost/latency/startup/CPU/RSS/idle, all-six-target and real-X acceptance; no adopted
choice or issue closure follows from source/compile success. One implementation
attempt with one diagnosed source/build repair; an unexplained repeat returns to
analysis. Retire unnecessary experimental hooks when the final decision rejects
them; do not keep an unbounded alternative renderer by inference.

G2 source and affected native Linux ARM64 compilation are complete; integrated
and signed delivery review are next. Default-off target isolation, direct Cairo
Xlib API linkage and all four private variants compile; ordinary modules gain no
Cairo linkage. A reviewed actual-dimension correction rebuilds only the two
private Buttons variants; other successful results are retained. No runtime/
install/package jobs ran. Current PR352 ELF controls
are preserved and the owned container/machine are stopped. [Scoped receipts,
ELF costs and queued lifecycle oracles](../verification/VERIFICATION-2026-11-03-DRAWING-EVALUATION.md)
keep G2–G5 runtime and all-six-target acceptance pending. The historical host
pure-policy pass predates whitespace/comment reflow; current exact policy was
compiled, not rerun. Lead fallback handles the unavailable implementer role;
actual backend model routing remains unverified. #211 stays open. Periodic
production-performance ledger remains 0/5 after PR352. The final staged check
caught one indentation error in the new Form adapter. One bounded whitespace
correction removes only a leading tab, verified against the compiled overlay;
its failure and exact-source qualification limit are retained in the report.
No native attempt budget is renewed and no build/runtime campaign is repeated.


</details>

PR352 is merged after separate integrated and exact signed review. Head
`e142469f782fd1274dd3aeba28ffa105e123710c`, tree
`8c605bcb93043970533adc53330eb17e8f87b8b6`, canonical merge
`0e6fd93ccf55d795392beb1ad722f7c2cbfd6298`; author DCO, verified signatures,
reviewed parent/tree, clean synchronized main and matching completed refs verify.
Project PR Done and #210/#214/#215 In progress verify; R1 has 50 open issues.
[Composed drawing/glyph results](../verification/VERIFICATION-2026-11-03-DRAWING-GLYPHS.md)
and [complete three-profile captures](../../doc/screenshots/lucide-menu-manifest.json)
retain remaining support/scale/sanitizer/optical criteria. The due core comparison
is delivered: periodic ledger resets to 0/5. All owned labs are stopped. The
separate settings-query cost remains recorded; parked Daybreak work is untouched.

<details>
<summary>PR352 completed candidate and acceptance scope</summary>

Current work: combined G1/A7 appearance checkpoint under #210/#214/#215,
branch `codex/r1-shared-drawing`, base PR351
`aa4792c665622bb222b3939f7354f485b54bf05e`. Implementation and scoped composed
Linux acceptance are complete; final integrated/signed review and delivery are
next. Cam approved exactly the small optional Lucide set on 2026-11-02.
Lead implementation fallback remains recorded; actual backend model routing is
unverified. Preserve the independent TEMPER-07 owner above.

Delivered candidate: one paired GC/Xft clip helper adopted by Form/Buttons,
focused real-X failure/state coverage, sixteen optional pinned Lucide glyphs and
full notices/provenance, default-off tagged installation, private palette-tinted
menu example, resolver/parity tests and inspected three-profile captures.
The private install stage has 20 files / 19,201 content bytes; default-off is empty.
[Composed results and retained failures](../verification/VERIFICATION-2026-11-03-DRAWING-GLYPHS.md)
record fontset/Xft/Render-off clips, matched three-profile layout, Go ordinary/race,
A5 source-refresh positive/control and final all-16 glyph readiness/state/contrast.
All owned labs are stopped. The [periodic core comparison](../verification/PERFORMANCE-2026-11-02-DRAWING-CORE.md)
is complete with unchanged measured ELF inputs through fixture repairs; overlapping
bands establish no causal speed gain. Reset its 6/5 due ledger at this delivery.
The separate settings-query cost remains recorded under #29/#226.

Do not close #210/#214/#215: actual quarter-scale/mixed-monitor, full optical and
SVG-disabled native behavior, support/install/compiler/default-server, C sanitizer
and remaining resource acceptance stay under their frozen owners. No Cairo/Clay,
Papirus package, renderer/default activation or Daybreak work is adopted. Complete
final review and canonical delivery, then select the next finite R1 batch from
the execution order without waiting for a per-PR human merge.


</details>

<details>
<summary>G1/A7 selection and checkpoint history</summary>

Current work: G1 shared native drawing under GRAPHICS-01 #210, branch
`codex/r1-shared-drawing`, base merged PR351
`aa4792c665622bb222b3939f7354f485b54bf05e`. Owner Cam; lead implementation
fallback remains selected. This is independent accepted R1 shared-contract work
after the A6 evaluation. Cam explicitly selected the small optional Lucide set
in chat on 2026-11-02. Finish G1 first; the following A7 batch will implement the
reviewed menu-only set, complete notices and optional installation. Papirus stays
user-installed. The accepted choice does not change the remaining qualification.

Select one bounded source assessment before implementation: trace Form and
Buttons clipping, alpha/picture/resource ownership and scale/cache generations.
Use a different existing pair only if the source demonstrates stronger actual
reuse. Identify at most two named common operations not already shared and the
smallest two-consumer adoption, or record that no extraction is justified. Keep
current drawing order, asynchronous-X policy, leases, deferred teardown and
XRender-disabled fallback. Accepted #209 handoff/#183 image-linkage subset supply
actual prerequisites; no blanket owner closure is required.

Return a finite source/design/verification plan for #210, with the matching
baseline workload needed later by #211 and #212. No core renderer rewrite,
mandatory Cairo/Clay/toolkit/GPU/compositor, new backend or native execution is
selected by this assessment. Cairo and Clay remain separate bounded comparisons
with their full frozen acceptance; source inspection alone cannot close them.
One analysis attempt; discoveries need a recorded disposition before coding.
A5–A8 remains the named accumulated appearance runtime checkpoint.

G1 assessment disposition: one extraction is justified. Form fixed labels and
Buttons titles repeat the same temporary Region / GC and Xft clipping lifetime.
Relief, alpha/picture rendering and backing leases already have shared owners;
no second graphics abstraction is selected.

Select three related source stories:

1. Add flocale_draw_string_clipped beside the existing text renderer: borrow the
   font/string/GC and a prepared rectangle, own one temporary Region, apply both
   clipping paths, draw synchronously, clear the GC clip, restore descriptor clip
   fields and retire the Region. Empty rectangles do nothing; client allocation
   failure returns explicit False without modifying caller state. The GC has no
   persistent clip on entry; no query/roundtrip discovers or restores one.
   True is submission/no-op status, not server acknowledgement.
2. Adopt only Form RedrawText's fixed-label branch and Buttons DrawTitle's
   prepared title branch. Keep viewport measurement, background clearing,
   temporary-string cleanup, layout/Expose intersections, font generations and
   all pending image/death-row ownership in their current callers. No input/caret
   or frame-wide clipping scope is absorbed.
3. Author the focused real-X core/Xft clipping/state/failure fixture before the
   helper, and freeze the existing two-consumer native-layout/browser workload
   plus relevant pre-change Form/Buttons binaries. Join the next accumulated
   A5–A8 drawing/appearance checkpoint for runtime, partial Expose, long/enlarged
   text, resize/unmap/destroy, Form resource/scale changes and Buttons pending
   icon/colorset changes. Retain XRender-on/off coverage and exact performance
   metric gaps; this extraction is maintainability, not a speed claim.

Integration acceptance: affected incremental compile/link, syntax/whitespace and
source contract checks, docs/evidence and separate integrated/signed review.
Runtime is queued, not passed. No new dependency, clipping policy, idle repaint,
font/cache owner or X error barrier. No #210 closure: two-consumer metrics,
remaining support/scale/resource qualification and later #211/#212 comparisons
retain their actual acceptance. One implementation attempt with one focused
compile/review repair if needed. The first build holder expired safely during a
user pause before dispatch; no source transfer or compiler/runtime job ran. A
separately reviewed restart ties readiness to immediate dispatch and retains the
failed connection receipts. Other discoveries return to owner selection.

G1 affected compilation is complete: four native targets linked after one
focused Meson metadata refresh; the first real dispatch stopped before compiler
work because the new target was absent from cached introspection. Accepted build
work took 8.91 seconds, including 7.17 seconds compile/link. Zero product/runtime
jobs ran; owned container and machine shutdown verify. Previous core/Form/Buttons
ELFs and source-bound workload remain preserved for the combined checkpoint.
This is compilation evidence, not #210 runtime/performance or release acceptance.

The first combined checkpoint completed: default-off install map is empty;
optional tagged private staging contains exactly 20 files / 19,201 content bytes.
All 15 jobs executed once; eight independent jobs passed, seven failed. Retain
raw failures and all shutdown proofs. Passing work includes source parity,
iconrender/pinboard ordinary/race, both A5 source-refresh positive/control cases
and the due six-run core comparison; do not repeat these for fixture-only repairs.

One focused repair is selected after source/evidence diagnosis: the Go boundary
case needs a logical file over 128 MiB while the harness imposed 16 MiB; both new
optional-theme tests already pass. Raise only those two child soft limits for
that exact failed test, retaining bounded output and other jobs' limit. The font
fixture incorrectly required an XFontStruct although the loader returns XFontSet;
report actual core-font/fontset/Xft and retain all pixel/clip/failure assertions.
The old layout fixture queried 10 of the current 11 leaves; derive the shipped
count while keeping adjacency, positive size and full-width assertions. The new
example placed Greyed as an action; use the supported Greyed label syntax.
Only the seven failed jobs rerun; production drawing and all other ELF inputs
remain unchanged. No XFontStruct-only, whole-desktop or release claim follows
from a fontset pass. Source/plan review precedes this single focused repair.

Repair05 passes six of seven selected jobs: the two sparse-file cases, all
fontset/Xft/Render-off clip checks and both three-profile layout workloads.
The remaining Home selection fixture precondition was diagnosed from source:
Home is supplied by ConfigFvwmDefaults, unlike built-in arrows/Return, and the
minimal build-tree harness did not load it. An exact private Home binding plus
before/after/failure diagnostics produced passing role/contrast observations in
all three profiles. Every other accepted job remained unrerun.

Visual review then found partial asynchronous glyph populations in those first
captures: role-color witnesses alone did not prove all 16 images were ready.
Select one fixture-only readiness correction and one three-profile observation,
retaining every prior non-menu pass. Each approved exact-path glyph must render
in an owned one-entry probe sharing the catalog's retained image before capture;
closing the probe supplies the existing deferred-image commit boundary. Keep
all state/contrast/alpha gates, inspected screenshots and unrelated-color control.
No renderer, async-image ordering or idle repaint change is selected. Stop on
an unexplained repeated failure; do not publish partial captures as complete.

Delivery boundary update after Cam's explicit asset choice: combine G1 and the
following A7 asset integration in one appearance PR to reduce per-PR overhead.
This is owner-requested batching of accepted related work, not automatic expansion
from the drawing audit. G1's source/plan reviews remain source-bound; final review
covers the whole combined result. Existing defaults and unrelated artwork stay.

A7 selected finite stories, owner Cam, lead implementation fallback:

1. Import exactly the approved 16 pinned Lucide glyphs, full ISC/MIT notice and
   source/derived provenance. Deterministically replace only currentColor with an
   explicit source stroke; structural parity rejects other geometry/alpha edits.
2. Add default-disabled optional installation with explicit file ownership and a
   named XDG theme index. Enabling artwork does not enable SVG, acquire a package
   or change renderer/default settings. Measure installed file-content overhead
   against the 32 KiB planning cap; filesystem/package/RSS costs are separate.
3. Supply a separate opt-in, labeled menu example using private menu styles and
   Colorsets for normal/selected/disabled/heading glyph tint. Never tint shared
   application menus, logos, tray, pinboard or native Vector window controls.
   Document palette snapshot/reapplication and nonstandard XDG prefixes.
4. Add source/install/resolver acceptance for the exact theme and bounded file
   mapping, unavailable SVG/assets and installation-off behavior. Queue actual
   normal/selected/disabled/focus/alpha/quarter-scale observations and inspected
   Slate/Dune/enlarged screenshots at A5–A8 alongside G1 and A5 runtime cases.
   No unsupported product action is added merely because its glyph is displayed.

Non-goals: automatic activation, automatic live-palette controller integration,
new icon names/aliases, renderer/resolver rewrite, mandatory toolkit or icon font,
Papirus vendoring and tray/pinboard glyph adoption. Preserve #214/#215 remaining
support/state/provenance acceptance; merge or source parity cannot close them.
One source implementation plus one focused build/review repair; final separate
integrated and exact signed-delivery review. No fresh full OS/install matrix.

PR351 evaluation is merged after separate source/evidence and exact signed
review. Head `4c8aaf9849ff918a46dc5eeaa54e2cd78660a574`, tree
`9a3a2114225c0866d27407a6faf4d3a88ff46e8c`, canonical merge
`aa4792c665622bb222b3939f7354f485b54bf05e`; signature, author DCO, reviewed
parent/tree, synchronized clean main and matching completed refs verify.
Project PR Done and #214/#215 In progress verify; R1 retains 50 open issues.
Source-only evaluation adds no runtime/dependency/artwork and no performance
counter advance. Cam's explicit glyph choice was requested with the concrete
[reviewed proposal](../decisions/ICON-ASSET-CHOICE-2026-11-02.md). Keep current
assets until that answer; independent work continues here. All owned labs are
stopped. General performance stays 6/5/due; supplemental query costs retain
#29/#226 ownership.


</details>

<details>
<summary>A6 delivered evaluation and pending adoption choice</summary>

Current work: A6 finite icon-asset evaluation under ICON-01 #215 / THEME-02
#214, branch `codex/r1-icon-asset-evaluation`, base merged PR350
`85bef183253e1ec175b1762c4934e09b987acd75`. Owner Cam. Select three related
source-only evaluation stories before any asset/runtime adoption:

1. Pin primary Lucide license/source and a small concrete UI-role subset;
   measure exact selected source/license bytes and record attribution, source
   identities and install implications. Compare keeping existing assets/text.
2. Pin primary Papirus license/documentation and assess optional installed-theme
   use through the existing resolver. Distinguish upstream repository/package
   size from measured installed bytes; no full theme download or mandatory
   system package is selected. Record unavailable profile costs honestly.
3. Trace existing SVG/color/state/fallback presentation in the current native
   consumers. State which candidate forms work with current primitives, which
   require bounded adaptation and which adoption choices need an explicit owner
   decision. Deliver one concrete reviewable recommendation with finite scope,
   costs, unresolved checks and a fixed acceptance checkpoint.

One bounded primary-source collection per candidate plus source analysis. No
artwork import into shipped paths, new decoder/toolkit/service, rendering/backend
change, native execution or automatic Lucide/Papirus adoption. No release gate
or asset choice is waived by documentation. Evaluation may finish independently
of adoption; accepted choices then enter a bounded implementation batch. Other
R1 work can proceed while a required asset decision is pending.

A6 evaluation is complete. Primary sources pin Lucide and Papirus; local
hash/byte verification covers 15 requested SVGs plus separately proposed trash
(the requested trash-2 is absent). Sixteen proposed glyphs total 5843 raw bytes,
plus 3208 bytes for the complete ISC/MIT notice. Papirus remains optional;
installed package cost is unmeasured. Existing menu IconTint supplies a scoped
recoloring route; currentColor does not inherit native text foreground in the
SVG worker, tray or pinboard. No artwork/runtime/default was adopted.

[Concrete owner choice](../decisions/ICON-ASSET-CHOICE-2026-11-02.md): recommend a
tiny optional Lucide menu glyph set with complete notices and existing scoped
tint/fallback, keeping Papirus user-installed and defaults/full-color clients
unchanged; or retain current assets/text for R1. Separate source/evidence review
and signed delivery come before requesting the explicit asset choice. Adoption
would join A5–A8 acceptance. Independent R1 selection can continue while waiting.

PR350 is merged after source/build-plan/integrated/exact signed-delivery reviews.
Head `de6f32296b5e54f0432e459597e86d2a8ef461f2`, tree
`9d9b45f4976980c993d4b0862dbe0eddc45ad275`, canonical merge
`85bef183253e1ec175b1762c4934e09b987acd75`; Cam signature, actual-author DCO,
reviewed parent/tree, clean synchronized main and matching completed refs verify.
Project PR Done and #214/#215 In progress verify; R1 retains 50 open issues.
A5 seven ELFs compile, its runtime remains queued for A5–A8. Six supplemental
host settings-projection benchmark processes pass with stopped groups, exposing
higher temporary query costs and smaller wire output; #29/#226 mirrors updated.
All owned labs are stopped. General performance is 6/5/due, not reset by the
supplemental observation. [A5 report](../verification/VERIFICATION-2026-11-02-ICON-LIFECYCLE.md).

</details>

<details>
<summary>A5 delivered scope and retained acceptance</summary>

Current work: A5 named-icon lifecycle under ICON-01 #215, branch
`codex/r1-icon-lifecycle`, base merged PR349
`d2624fb79d0e7634054a6c134a1f31602a76a8c1`. Owner Cam; selected lead
implementation fallback continues (implementer role remains unavailable).

Select one bounded lifecycle assessment before affected implementation: trace
current Source/finder/request cache generations, immutable disk copies and every
shipped consumer's retained references. Establish explicit source-change refresh
and last-reference retirement oracles, distinguishing exported menu files from
private native consumers. Reuse the current resolver and process boundaries.
Return one finite design with three related implementation stories if ownership
can be proved; otherwise name the exact blocker and continue independent R1 work.
One source-analysis attempt; no native execution, new watcher/service, asset
package, decoder, shared-cache deletion or broad rewrite is selected by this
assessment. Missing reference proof is not permission to unlink. Lead records
its disposition and finite acceptance before implementation. Future asset choice
and broader panel roles retain their owner scope.

A5 assessment disposition: shared application/directory export assets have no
last-reference acknowledgement, and retained native menu pictures can load again
at another scale. Their worker's exit or initial load is not a retirement proof.
Do not add a collector or unlink exported assets. Tray batches and pinboard
acknowledged generations already have bounded private retirement; preserve them.
A fresh Source/finder/renderer already observes changed bytes and missing/index
results. The remaining concrete gap is explicit same-profile tray refresh.

Select three related stories for this checkpoint:

1. Explicit tray Refresh/Reload requests a fresh named-icon acquisition with the
   same theme/size/scale. Reuse the existing nonwrapping acquisition fence and
   native cell/menu reset, preserving live identity, visibility and retry policy.
   Incidental topology/unsolicited snapshots do not create source refreshes.
2. Author focused fresh-acquisition regression cases for same-path replacement,
   missing→present and changed inheritance/index, retaining old-generation
   stability/content identity. Extend the existing held-batch native oracle to
   refuse old-path loads after same-profile refresh. Compile affected products
   during development; queue runtime/race/theme acceptance at A5–A8 shared
   checkpoint under the faster cadence. No per-PR runtime or matrix VM run; an affected build-only lab may be
   used when host headers are unavailable.
3. Reconcile the existing private tray/pinboard retirement boundaries and document
   exported application/directory assets as persistent referenced artifacts.
   Add focused authored coverage for actual last-reference/failed-ack retention;
   no age/mtime/generation-only shared deletion. Clarify the published A4 harness
   configuration recipes so their private module/source setup is not presented
   as an installed launch preset.

A5 implementation choice: retain one coalescing explicit-refresh bit through
pending/queued config snapshots. Refuse old completed loads and new requests
while it is pending; consume it only with a valid model/extent after the final
snapshot. Reuse the existing acquisition fence and cell/menu reset before result
admission. Refresh keeps failed-helper retry policy; Reload remains the recovery
operation. Neither clears exhausted acquisition or retirement failure. The held
batch/source-refresh and generation/retention tests were authored before this
production change; execution remains queued by cadence.

Integration acceptance: bounded source changes, affected incremental compilation,
new fixture/policy cases authored before affected implementation, primary manuals
and architecture/decision updates, exact source/evidence and separate review.
Runtime qualification stays explicitly queued, not passed. No new service,
watcher, package, decoder, cache engine or config migration. Whole #215 remains
open for exported-reference lifetime, asset choice and remaining profile gates.
Analyst source review finds no further production ordering/lifetime blocker.
Two authored oracle corrections retain the same acceptance: the private sync
witness now waits for final config completion, and source-refresh requires a
changed content-derived basename (a new private directory alone is insufficient).
The witness does not claim an exact acquisition-generation receipt.

A5 affected build-only plan passes: three tray variants plus iconrender and
pinboard-owner ordinary/race test ELFs compile/link in 3.96 seconds; zero product,
unit or native-X executions. Prior tray ELFs are preserved for the next combined
checkpoint. All source pins and owned lab shutdown verify.

The foreign VM has stopped. The previously frozen supplemental settings-codec
observation now reaches its fixture precondition and stops before timing because
the synthetic Controller omitted ready=true. Preserve that failed baseline and
stopped process group. Select one fixture-only correction, identical on both
immutable source snapshots through a Go overlay; retain exact reconstruction and
8 KiB preconditions, three alternating pairs/500 operations/one CPU and quiet
preflight. No VM/X startup or product change. A successful micro-observation will
not substitute for the still-due general WM/session comparison.

The corrected supplemental host observation completes all six processes with
stopped groups. Median four-setting projection is 33.756→49.001 µs, temporary
allocation 24522→30635 B/op and wire size 1933→1606 bytes. Source inspection
finds the extra scoped metadata passes/merge maps consistent with the allocation
cost. Retain the necessary fixed-cap correctness repair and record this cost
under #29/#226; no tuning is selected. [Samples and limits](../verification/PERFORMANCE-2026-11-02-SETTINGS-PROJECTION.md).
The general WM/session comparison remains due and is not reset. A5 source/build
and queued-runtime evidence is [recorded](../verification/VERIFICATION-2026-11-02-ICON-LIFECYCLE.md);
separate integrated/signed-delivery review is next.

One implementation attempt with one focused compilation/review repair if needed;
new unrelated findings return to owner selection.

PR349 is merged after separate source/plan/integrated/signed-delivery reviews.
Head `5f92c534fda4cdad2399c809c1fa18013c16492f`, tree
`3222f6e2e9b36b16920df77c5b437c810e692982`, canonical merge
`d2624fb79d0e7634054a6c134a1f31602a76a8c1`; Cam signature, actual-author
DCO, reviewed parent/tree, clean synchronized main and completed branch cleanup
verify. Project PR Done and #214/#215 In progress verify; R1 retains 50 open
issues. A4 passes its ten Go ordinary/race jobs, decoder cases and five native-X
UI jobs, with original failures and three-profile raw screenshots retained in
[the checkpoint report](../verification/VERIFICATION-2026-11-02-APPEARANCE-CHECKPOINT.md).
Every owned lab is stopped. Performance is 5/5/due; foreign QEMU prevents the
quiet comparison and is preserved. Broader issue/release coverage remains open.

</details>

<details>
<summary>A4 delivered scope and shared acceptance</summary>

Current work: A4 shared appearance acceptance under #214/#215, branch
`codex/r1-appearance-checkpoint`, base merged PR348
`765191d7b3ba8e6d2f6936cb205f3a853ef83445`. Owner Cam; selected lead
implementation fallback continues. Batch these four related acceptance stories:

1. Run affected desktop policy/controller/worker ordinary and race coverage once
   for the accumulated A1/A2 sources. Retain exact schemas, scoped/no-op effects,
   overrides, preview recovery and icon publication contracts as distinct facts.
2. Extend existing native appearance fixtures with observable named-launcher
   font/spacing/border and future-form metrics, plus retained/submitted metrics
   and icon intent across actual preview recovery. Use actual X/IPC evidence;
   command submission alone is not rendered acknowledgement.
3. Configure the optional private targets in a suitable owned Linux tool profile,
   then exercise both A3 exact-path acquisition traces and the authored ordinary
   tray Refresh visibility/keyboard/fallback cases. Preserve the expected bad
   control outcome separately from product-positive acceptance.
4. Capture and inspect Slate dark, Dune light and enlarged classic UI using the
   real composed binaries, configurations and source hashes. Record finite
   failures/gaps, confirmed cleanup and reused inputs. This is one focused Linux
   shared checkpoint; no automatic full-platform/install/default-server matrix.

Freeze and separately review each native build/execution plan before dispatch;
no runtime is selected by source-only tooling review. Asset-package evaluation,
reference-safe disk-cache retirement and broader panel roles remain their finite
owner work after this checkpoint. C2–C5 clipboard acceptance remains queued and
capture remains off. The two reproduced production corrections advance performance
to 5/5 on merge; its quiet comparison remains due/unavailable, not reset.

A4 focused Linux acceptance now passes: ten ordinary/race Go jobs (644 passing
top-level tests), five decoder cases, four tray jobs and one corrected
three-profile component job. Original failed attempts are retained. Exact
geometry, preview recovery/conflict, icon load positive/control, visibility and
raw screenshots are bound in the [checkpoint report](../verification/VERIFICATION-2026-11-02-APPEARANCE-CHECKPOINT.md).
All owned labs are stopped. Separate integrated/signed-delivery review is next;
#214/#215 retain their remaining acceptance and stay open.

<details>
<summary>A4 attempts and bounded corrections</summary>

A4 execution evidence so far: the existing Meson 1.7 tool configured the owned
PNG/SVG/session-D-Bus profile (NLS/docs disabled), then all 21 selected native
products/probes and ten Go test binaries built. The original ambiguous executable
selector was corrected without repeating configuration. A later continuation
recompiled only two settings test binaries and ran all ten package jobs: settings,
checker, worker and XDG menu pass ordinary/race; controller has 169 top-level
passes and six failures in each mode. UI jobs remain held. All owned labs are
confirmed stopped and failed receipts are preserved.

The controller failures concern overbroad command-text assertions, incomplete
synthetic terminal recovery and stale 26-key public snapshots. Correct those
oracles without changing production recovery behavior. Measure the complete
30-key public response with valid maximum component/application strings,
distinct overrides and exact standalone reconstruction before selecting any
encoding repair. Retain the 8192-byte cap; a size overflow is not yet observed.
Use one focused host pure-Go check to resolve this boundary before another
native continuation; host results do not substitute for Linux/native-X coverage.

A4 focused host regression now reproduces a production reply-budget defect:
the complete default/override snapshot is 8211 bytes and the maximum valid
30-setting cases reach 10668 bytes, exceeding the existing 8192-byte limit.
Corrected command-scope and terminal-reply tests pass; host compiler-limit failure
and all earlier failed native attempts remain preserved. No new UI pass exists.

Select the bounded repair within #214/#215: factor repeated metadata into
explicit group defaults and version-matched desktop metric defaults, preserving
every standalone field/value and the fixed reply cap. Update shipped decoding,
independent reconstruction tests and primary manuals together. Measure exact
roundtrips and maximum-value query/validate replies before the next native
continuation; do not raise the cap or drop rows. Additional value inheritance
is considered only if this simpler factoring cannot meet the measured bound.

The first scoped-metadata repair preserves exact records and passes Python
wire examples, but its strongest host case remains 8907 bytes. Select the
additional measured repair: explicit version-1 value inheritance for equal
saved/effective values, resolution/effective pairs and typed tray/session
requested values. Preserve every unequal or explicit-null value. Update both
decoders and manuals; retain all original fields in expanded/native records.
Share identical group bounds as metadata. No rows, diagnostics or cap changes.

The focused host value-inheritance check passes (10 Go/5 Python cases); the
maximum tested string/override response is 8181 bytes. Before native pickup,
strengthen scalar/enum limits too and complete the natural default→saved→effective
inheritance chain to keep useful headroom. Caller fixtures must expand settings
at their response seams while preserving raw wire evidence and standalone state.
No new Linux/UI pass is inferred from the host result.

A4 remaining Linux controller ordinary/race and Python wire checks now pass.
The first five UI jobs ran independently and failed: component setup could not
read root-built config.h; three modern/session jobs hit the private Unix socket
length limit from the long TMPDIR; ordinary tray exposed unsolicited config
snapshots applying Reload visibility before a preserving Refresh. Preserve all
failures and cleanup receipts; the lab is stopped.

Select the focused correction: automatic unsolicited snapshots preserve visibility
and retry policy, while initial/explicit Reload/M_SENDCONFIG retain existing
semantics. Keep the reproduced hidden/shown regression and add actual Reload
and overlap precedence observations. Separately make the owned public generated
header readable and use an exclusive short temporary directory in the lab.
Do not change product behavior to accommodate those two harness conditions.
Only the five UI jobs need continuation; already passed package checks stay
accepted. The due quiet performance observation is unavailable while another
owner's QEMU VM is running; preserve that VM and do not delay implementation.

A4 native05 passes ordinary tray (including explicit Reload and both overlap
orders), acquisition positive/control and modern appearance. Components fail
only at the external-role predicate: it checks the background slot after changing
foreground. The retained native subscriber log proves foreground publication.
Correct that tuple index without changing production behavior or conflict
expectations; continue only the three-profile component job with existing
binaries. All five jobs reaped their children and the lab is confirmed stopped.

</details>

PR348 is merged after separate source/plan/integrated/signed-delivery reviews.
Head `9ceabfbb062a64daa8a4cd509e7a8ba6beb474f9`, tree
`9dc913e1e0c6489426e95277befaef55e858b66f`, canonical merge
`765191d7b3ba8e6d2f6936cb205f3a853ef83445`; Cam signature, author DCO,
reviewed parent/tree, clean synchronized main and completed refs verified.
The publication DNS failure recovered without rebuilding. PR Project Done and
#214/#215 In progress verify; R1 retains 50 open issues. Ten fresh objects and
two private links pass, 54 exports verify and both build-only labs are stopped.
Actual Meson configuration/runtime traces remain A4 acceptance, not A3 passes.

</details>

<details>
<summary>A3 delivered source/build scope and retained acceptance</summary>

Current work: A3 deterministic tray icon acquisition observation under #214/
#215, branch `codex/r1-tray-icon-observer`, base merged PR347
`04e4e31a97ccad3e5306623b0cbc9daeb13116b0`. Owner Cam; lead implementation
fallback remains selected. Select four related qualification-support stories:

1. A non-installed test-only native observation object with bounded nonblocking
   private control, completed-menu-batch hold/release and exact-path image-load
   records. Hold ready=false and busy=true together; bound wakeups/records and
   always permit cleanup release. No production test hook or new supervisor.
2. Optional private normal/control Tray build targets using the same sources.
   The generated negative-control source disables only the acquisition-mismatch
   predicate and preserves liveness/identity guards; no cross-layer C inclusion.
3. An independent private-bus/native-X fixture extension verifies unchanged menu
   identities across a held batch and changed icon tuple, zero old-path loads,
   a fresh positive load and the failing control. Keep pixel/theme checks separate;
   never infer admission from an eventual screenshot. Preserve ordinary fixtures.
4. Document exact fixture syntax, bounds, cleanup and remaining shared appearance
   qualification. Author meaningful protocol/fixture syntax checks, affected
   compilation and separate review; runtime remains at A1–A4. No product source
   behavior, dependency/default, icon asset or cache-retirement change is selected.

Keep the fixture Linux-specific where linker wrapping is required; ordinary
six-target native acceptance retains its existing scope. Freeze and review any
native build/execution plan before dispatch. Test-only compiler/source work is
not a per-PR runtime campaign. The next periodic performance comparison remains
4/5 implementation checkpoints; this observation-only batch adds no resident
product feature. C2–C5 clipboard qualification stays queued and capture stays off.

A3 source/plan and build-driver repair reviews have no blocking findings.
Repository/whitespace, three Python syntax and three generator checks pass.
Ten fresh Linux ARM64 objects and two private links pass; 54 exports verify.
The first driver stopped before compilation on cached profile selection; its
failure remains preserved. Both build-only labs are confirmed stopped. Native
Meson import/configuration is unavailable/pending. No candidate/native-X fixture
was invoked. Integrated/signed delivery and A1–A4 runtime/theme captures remain
pending; source/build evidence closes neither owner. See the
[A3 report](../verification/VERIFICATION-2026-11-02-TRAY-ICON-OBSERVER.md).

A2 PR347 is merged after separate source/evidence/signed-delivery review.
Head `179d365400c9a50573f5b6e815390b978ac6a204`, tree
`6e9589f6a4f3734e0bdea508c66cf0388d60c36b`, canonical merge
`04e4e31a97ccad3e5306623b0cbc9daeb13116b0`; Cam signature/DCO and parent
PR346 verified. Main synced and owned refs retired. PR Project Done and #214/
#215 In progress verified; R1 retains 50 open issues. Performance is 4/5. Three
P2 source/fixture findings are corrected; two corrected C objects, five composed
Go builds, syntax checks and both stopped build-only labs are recorded. No
runtime/test/fixture outcome or screenshot was claimed. Seven superseded host
compile-only binaries were retired (49,584,974 bytes); latest artifacts,
comparison executables, SDKs/caches and all compact receipts remain.

</details>

<details>
<summary>A2 delivered icon preference and retained acceptance</summary>

Current work: A2 desktop icon-choice adoption under THEME-02 #214 and
ICON-01 #215, branch `codex/r1-desktop-icons`, base merged PR346
`825f3d0156e06709570011e5bf1094522f73d68b`. Owner Cam; lead implementation
fallback remains selected while temper_implementer is unavailable. Select four
related stories before implementation:

1. Add independent desktop_icon_theme to the existing private registry/store,
   compact desktop editor and typed metadata. Empty inherits the reserved tray's
   existing hicolor baseline. Keep application icon_theme and explicit CLI/menu
   profiles independent. Exact old schemas load without rewriting; overrides win.
2. Project the selected theme into the existing atomic SlateTray configuration
   before Reload. Changed native icon choice refreshes the owned alias; an
   unchanged effective choice does not reload or replay global appearance.
3. Fence pending item/menu icon results by the current local acquisition
   generation as well as existing item/menu identities. Theme/size/scale changes
   invalidate old results before publication; retain bounded worker and picture
   release ownership. No shared disk-cache unlinking without reference proof.
4. Author coherent preference/default/reset/override/no-reload and delayed-result
   acceptance, update primary manuals and shipped schema assertions, and preserve
   missing/disabled-format fallback. Fix stale schema9 assertions in the MFL and
   native-settings fixtures as part of this store-schema handoff.

Reuse the existing native resolver/worker, no new discovery engine/store/toolkit
or icon-package adoption. Existing XEmbed client pixels, unrelated tray aliases
and independent installed-menu profiles retain ownership. Asset evaluation,
shared disk-generation retirement, file-change invalidation and wider #215
criteria remain open. Freeze exact native effects/build inputs before any lab
start: only affected incremental C/Go compilation is selected for this batch,
not tests/install/default-X. The C generation gate warrants one reused Linux
native compile; use a separately reviewed finite build-only plan. Runtime/race,
actual-X stale-result/theme/fallback and three-theme/enlarged-text screenshots
join A1–A4 shared appearance qualification; C2–C5 clipboard remains pending.

A2 implementation is authored. Five composed offline Go build results and two
corrected Linux ARM64 C objects pass; the missing host Intrinsic.h remains
unavailable. Separate source review corrected two P2 paths: icon-only Reload
reset visibility, and icon result admission could precede tuple invalidation.
Native Refresh now preserves visibility and tuple synchronization precedes
admission even without bus dirtiness. The authored visibility fixture uses
committed padding geometry and raw hidden-window attributes as its barrier.
The final reviewed build-only plan imports327 exact bindings, takes1.84s build/
export after readiness and confirms container/machine stopped; the earlier
pre-correction object build remains historical. Zero runtime/test/fixture runs
or installs occurred. Three unchanged Go artifacts are retained, two affected
ones rebuilt. [Source/build evidence](../verification/VERIFICATION-2026-11-02-DESKTOP-ICONS.md)
records clear separate source/evidence review after three corrected P2s,
pending signed delivery and A1–A4 qualification. The independent
[load-attempt design](../verification/TEST-DESIGN-2026-11-02-TRAY-ICON-ACQUISITION.md)
still needs its interposition fixture and negative control; no visible stale
pixel or runtime pass is inferred. No broader owner criterion closes.

</details>

A1 PR346 is merged after separate source/evidence and signed-delivery review.
Reviewed head `c7ebbe42cf2db283a95bb8a4835945c9ab1d076a`, tree
`198e5a6766798ab9a99793e86aff7427a6cbe5e6`, canonical merge
`825f3d0156e06709570011e5bf1094522f73d68b`; Cam signature/DCO and parent
PR345 verified. Main synced and completed refs retired. Project PR Done / #214
In progress verified; R1 still has 50 open issues. Performance is 3/5 after merge.
Four composed builds pass; no runtime or new screenshots were claimed. Keep
current artifacts/SDKs/caches and compact failure/review receipts. Thirteen
obsolete owned host compile-only binaries were retired (82,292,346 bytes),
with current artifacts and all receipts preserved.

<details>
<summary>A1 delivered component-metrics scope and queued qualification</summary>

Current work: THEME-02 #214 desktop component metrics on
`codex/r1-theme-metrics`, base merged PR345
`ea6098d692fc459afa7e2d661dc00296d6198175`. Owner Cam; lead implements under
the recorded unavailable-implementer fallback. Select four related stories:

1. Three bounded preferences in the existing store: desktop_font (empty inherits
   configured slate_font), desktop_density and desktop_border (inherit by default).
   Exact old schemas load without rewrite; module overrides retain precedence.
2. A pure versioned role projection with command-safe literal font validation,
   finite menu spacing/border and owned-form text padding. No DPI multiplier.
3. Apply to the named SlateLauncherStyle and future controller-owned Slate forms.
   Initial inherit publishes no new override. Explicit-to-inherit restores only
   documented shipped-profile baselines; never claim arbitrary live-style restore.
   Existing forms and panel/font/strut lifecycle are outside this slice.
4. Compact group:desktop editor/menu and truthful source/resolution/application
   metadata, primary man-page examples and meaningful authored migration,
   projection, serialization, override, unchanged-state and preview-order fixtures.

Keep publication behind the existing resource-preview recovery gate. New keys
are save/apply only, never native PreviewKey; preserve the eight-position color
preview key. No global decoration/font changes, second store, new toolkit,
clipboard enablement or broader owner closure. Affected compilation/static and
separate review serve this source batch. Queue new native behavior and three
materially different theme/enlarged-text captures for the combined appearance
checkpoint (normally four to six related implementation PRs). Do not start a
runtime campaign or claim new screenshots before that checkpoint.

A1 implementation is authored: registry/schema10, pure metrics version1,
command-safe font literals, named launcher/future-form consumers, independent
submitted state, scoped editor/metadata and manuals. Four final offline affected
Go compile/link commands pass (two unchanged artifacts retained, two affected
rebuilds after source review); one initial fixture-method compile failure and
its correction remain recorded. Zero tests, runtime examples or labs ran.
[Source/build evidence and queued gates](../verification/VERIFICATION-2026-11-02-DESKTOP-METRICS.md)
record clear separate source/evidence review after the scope correction and
pending signed-delivery review plus A1–A4 shared appearance runtime/race/native-X,
preview conflict/recovery and three-theme/enlarged-text screenshots. No broader
#214 or milestone completion follows from this source checkpoint.

</details>

C2 PR345 is merged with exact reviewed head
`23089e841e23957f21855e8ce1900d4bc8cd937e`, tree
`380d44ab9603cd1e9fc37120b8de809e3181097f`, canonical merge
`ea6098d692fc459afa7e2d661dc00296d6198175`; Cam signature/DCO and parent
PR344 verified. The docs-only Temper refresh remains intact; all affected code,
build inputs and compiled artifacts retain their reviewed identities. Main
synced and completed branch retired. GitHub PR is Done; #62/#63/#71/#74 are
In progress, remain open and mirror the fixed text defaults and pending C2–C5
runtime checkpoint. R1 still has 50 open issues. Performance cadence is 2/5;
no redundant benchmark or runtime suite ran for integration.

The bounded #225 source analysis found version-dependent provider hooks:
released slock1.7 has a post-lock command, current upstream removed it;
xlock start/end hooks also run under nonlocking configurations. No initial,
external or general unlocked observation is established. Clipboard capture stays
off while that dependency is unresolved; ordinary Start/Wait does not qualify
readiness. Provider qualification remains #225-owned. Parked #257/#258 work
was not inspected or retried. Continue independent R1 shared contracts.

<details>
<summary>C2 delivered source/build checkpoint and retained scope</summary>

Current work: C2 bounded #62 consumer metadata handoff, coordinated with
#63/#71/#74. Owner Cam; branch `codex/r1-clipboard-consumer-handoff`, base
merged PR344 `4d43383ed1a414c5ab912a03c79ec6ce652f82fe`; PR343 runtime source and
C2 affected code/build inputs are preserved through the docs-only rebase.
Select four related stories before implementation:

1. Typed discovery of the current native owner epoch, configured limits,
   required protection/copy contract, state and unavailable/refused outcomes.
   Configured budgets are not promises that an OS will grant future locking.
2. Bounded pages of exact numeric item descriptors and current pin/remove/clear
   actions over existing private session control. Keep CAS/source epochs and
   stale-ref checks; no generic command, payload/preview/label/hash extension.
3. An installed stdlib/vendored Go metadata CLI and primary AsciiDoc reference,
   with finite syntax/capability/result examples reusable by a config consumer.
   Do not call this the full text/image manager, enable capture or expose STATE.
4. Meaningful configured-session start/pause-to-locker/logout fixture source,
   exact metadata client/session protocol cases and docs/architecture/upkeep.
   Source-reviewed C1 orchestration remains runtime-pending until this fixture
   executes at the named combined clipboard consumer checkpoint.

Use affected Go compilation and source/static/separate review in this batch;
author tests alongside it. Reuse C1's unchanged native child and primitive
qualification. Queue runtime for the C2–C5 clipboard consumer shared checkpoint
(normally four to six related PRs), with focused regressions sooner only for a
new reproduced failure. No per-CLI/full-WM/install/all-OS repeat. Add themes and
screenshots when drawn UI is actually introduced; metadata CLI adds none.

The owner selected configurable text defaults on 2026-11-02: 32 items, 1MiB
encoded text payload total, 32KiB per item and a10-minute maximum lifetime.
Physical page/guard charges remain explicit and separate; no OS locking grant
or automatic service enablement follows. The canonical clipboard decision is
updated. Existing capture, sensitivity, persistence and lock policy stays fixed. Qualified actual locker
observations, remaining image/format limits and preview/restore/export copy
contracts stay explicit dependencies for their owning later work, not inferred
permissions. No mandatory GUI toolkit/package, core-loop work, new database,
config migration or claim of broader issue completion. Lead implementation
fallback remains in force; implementer unavailable until Nov4, no route retry.

C2 four-story implementation is authored and [source/build evidence](../verification/VERIFICATION-2026-11-02-CLIPBOARD-METADATA.md)
records five final offline host Go compile/link passes, including the installed
CLI. Zero tests, CLI examples or native labs ran. Separate source review covers
capabilities/pages, operation-bound replies, current-state error facts, CLI,
synthetic configured-Run fixture and frontend-independent read cancellation.
New unexecuted oracles cover mid-page/final-fence locks, held/refused pause,
core exec, logout EOF/Wait and late observation replies. Mutating/State
cancellation remains terminal; Stop rejects new submissions. C1's unchanged C
qualification is retained without extending it to these changed Go paths.
Current step is final static/evidence/signed-delivery review and one coherent
PR. Observe the authored lifecycle at C2–C5 before claiming it passed; broader
issue criteria remain open. No new UI, package, whole-WM build or matrix.

</details>

C1 PR343 is merged after separate source/evidence/signed-head review. Head
`910de1f93cd61c868c39eb0d300eabc1a246f8b0`, exact tree
`f0eb4cce8b89a88dbc96e1f39553de0875376667`, canonical valid signature/Cam DCO;
main synced and owned refs retired. Project PR Done and #62 Backlog / #63/#71/#74
In progress verified; all four issues remain open for wider criteria. R1 has
50 open issues. The [combined C1 evidence](../verification/VERIFICATION-2026-11-02-CLIPBOARD-CAPTURE.md)
passes42 compile/link and8 runtime jobs in50.62s,109 exports verified, owned
labs stopped. Actual child/client and session policy are observed; configured
Run/locker/logout remains explicitly pending. Installed capture stays off;
full platform/install/default-X/physical-lock/UI acceptance remains queued.
Performance cadence is1/5 after PR343; no redundant benchmark ran. Keep current
builds/SDKs/caches and compact review/failure evidence, not obsolete duplicates.

<details>
<summary>C1 selected stories and retained scope</summary>

Current work: C1 clipboard capture/retention delivery under CONTENT-01 #63,
RETENTION-01 #71 and STORE-01 #74, preparing #62. Owner Cam; branch
`codex/r1-session-clipboard-capture`, base merged PR341
`fedd6c3c05f8b9b0af43b6c7eb942eeedecb53c7`. All four selected stories are
implemented. The native child/client and session policy portion passes the
[combined Linux checkpoint](../verification/VERIFICATION-2026-11-02-CLIPBOARD-CAPTURE.md);
configured session Run orchestration remains source-reviewed/runtime-pending:

1. One session-owned isolated native child with explicit process preflight,
   protected owner/observer epoch, bounded numeric-only control, one child slot,
   confirmed Wait and terminal EOF/logout cleanup. No settings-UI lifetime or
   automatic restart. A reserved terminal report survives ordinary log exhaustion.
2. One ordered CLIPBOARD transfer, latest-change coalescing and source/epoch
   fences. Strict TARGETS discovery excludes recognized hint presence and
   malformed/unavailable metadata before payload; reserve/protect first, one
   original deadline and <=32 KiB transient reply. PRIMARY stays untouched.
3. Native window-bounded retention/dedup/pinning/expiry/clear, exact stale-ref
   refusal and incremental cleanup retaining charges until actual release.
   Clear replies only after an ordered source baseline prevents recapture of
   pre-clear notifications. Go receives no payload/label/hash/title/preview.
4. Correlated session metadata controls and lock barriers cancel before pause
   acknowledgement, block access and retain history. UNKNOWN starts blocked;
   locker Start/exit is not qualified state and never resumes capture. The
   installed CLI selects no limits/enabled service; a qualified lock-state source
   remains an explicit dependency, not a reopened owner-policy question.

Separate analyst/final source review corrections are covered by the independent
fixture: two-lease dedup, unequal cursor continuation, control coalescing,
cleanup failure, single deadline with deliberately slow protection, queued
notification -> CLEAR and actual entered-transfer EOF. The frozen reviewed
plan passes 42 compile/link commands and eight top-level runtime jobs on the
reused Linux ARM profile, including normal/private-X, scoped ASan/UBSan and
clipboard Go race. Build/run/quiesce/export took 50.62 seconds after readiness;
109 export hashes and all 101 external thin-archive members verify. No residual
nobody process remains; container/machine stopped independently. Host affected
C/Go compilation is separate; original missing-host-Intrinsic.h failure retained.

Current step: compact evidence, final delivery review, signed/DCO PR and R1
integration. Then select the next bounded #62 consumer handoff from the existing
execution order; do not infer installed capacities/TTL, remaining formats,
preview/restore/export or persistence choices. Full manager configuration/theme
work and qualified locker integration retain their owners. No new mandatory
dependency/toolkit, public Go/Lua payload, core-loop work or configuration
migration. Broader #62/#63/#71/#74 criteria remain open; no false issue closure.
Configured Run start/pause-to-locker/logout observation joins the qualified
lock-state/consumer checkpoint; current actual Go/native coverage drives the
client directly. Full Meson/compiler/feature/platform/install/default-X/hardware
and physical-lock qualification remains queued. No new UI: no screenshot/theme run is due here.

Lead implementation fallback remains recorded because the implementer route was
quota-unavailable until 2026-11-04; no retry/model-hop. Workflow/analyst/reviewer
roles were available; requested backend model metadata remains unverified.
Performance was last observed in PR341; this checkpoint will advance cadence
from 0/5 to 1/5 on delivery, without a redundant benchmark.

</details>

PR341 is merged after separate integrated/signed-delivery review: head
`454f15631d2e1a4e67975704ec0b79e1df17ad8a`, canonical tree
`36e3275d94a861e4d1e278c4fac448eb52b6d49b`, valid signature/Cam author DCO.
Main is synced; owned source refs retired; PR341/#66 Project Done verified.
#66 is closed with all five finite criteria linked. R1 now has 50 open issues.
The [six-target comparison](../verification/VERIFICATION-2026-11-02-DIRECTORY-BACKEND-COMPARISON.md)
passes 42 oracles, 64 verifications and 192 matched cost invocations: keep Go,
defer SQLite/FTS5/JSON cache adoption, preserving both unavailable FreeBSD
SQLite profiles and all metric/source/install limits. The [due core observation](../verification/PERFORMANCE-2026-11-02-PROPERTY-CORE.md)
reproduces the control exactly before one current-property replacement; timing
ranges overlap, text+890 bytes and observed RSS+8 KiB. Cadence resets to 0/5.

All owned labs are stopped/reaped. Current builds, reference binaries, SDKs and
canonical caches remain; 12 obsolete owned image files were retired after proof,
with observed host free-space increase 20,480,000,000 bytes. Original failed
attempts and the transient post-merge DNS failure/recovered verification remain
in private receipts. #71/#74 mirror the [owner defaults](../decisions/CLIPBOARD-PRIMITIVES-2026-10-06.md):
CLIPBOARD-only, PRIMARY off, session-only/sensitive excluded/persistence off,
history retained on lock with capture paused/access blocked, and one bounded
wiped native Xlib reply without a swap-exclusion guarantee. These choices are
fixed; they do not qualify an installed service. #257/#258 and external-Xvfb
server-absence evidence retain their separate owners.

PR339 merged after separate integrated and signed-delivery review: head
`9c984c50b8aa07c6d61fa5048c9a66775223dacf`, exact canonical tree
`579855fb26b124bdc9e35439eb558bce3013f254`, valid signature/Cam author DCO.
Main synced, owned source branch retired, Project Done verified. #22/#63/#71/#74
mirror the composed primitive checkpoint and remain open; R1 has 51 open issues.
Performance cadence advances to 4/5; the next due observation joins a reused
shared session, not a new per-PR lab boot. [Evidence](../verification/VERIFICATION-2026-11-02-SELECTION-OBSERVER.md)
retains normal/scoped-sanitizer positive passes, original adapter failure/fix,
and unavailable external-server absence checks. All owned labs are stopped.

The ordered-source implementation is merged: pure nonrecycling observer
lifetime/generation policy; optional native XFixes subscription/query barriers;
bounded queued-event/current-token integration; and independent public-X
fixtures. [Finite contract](../decisions/SELECTION-SOURCE-OBSERVER-2026-11-02.md)
retains its source/profile limits. #63 criteria2/4 remain open; a scoped component
pass does not complete installed consumers or required missing acceptance.

PR338 merged after separate integrated/signed review: head
`e473e9b6a3c062df9084e357b42be5f267d8e159`, exact canonical tree
`9f2788571e882667f33dda5ff7c11f569077f1c1`, valid signature/Cam author DCO.
Main synced, owned source branch retired, Project Done verified. #22/#63/#71/#74
mirror the four-story source checkpoint and remain open; R1 has 51 open issues.
Performance cadence is 3/5. [Source/build evidence](../verification/VERIFICATION-2026-11-02-CONTENT-SELECTION-SOURCE.md)
records fourteen native compile/link commands, final fixture-only strict host
compilation and zero candidate/X tests. Preserve the exact snapshots and initial
zero-compile PIE preflight refusal. Both owned lab resources are stopped.

Select one early shared Linux primitive-transfer gate across PR338 and this
transport/observer handoff (eight related stories). Actual same-window XFixes
notification semantics are essential to the approach, so verify that affected
target before further capture adoption. Combine authored property/selection/
observer/adapter and pure normal/scoped-sanitizer cases once; reuse unchanged
owner Q1, no WM UI/install/all-OS/theme sweep. This replaces the queued primitive
portion of the later transfer gate; installed capture/retention/actual consumer
acceptance still joins its own combined feature boundary. Per source PR keep
separate review/static and affected compilation; do not repeat runtime just for
PR creation. Public test selections/bytes only; no new UI or installed capture.

The first combined native run compiled/linked all 38 affected commands and
passed normal pure policy/property/legacy selection, then failed a native
adapter success assertion. Preserve its exact source/result and stopped-lab
receipts. Source inspection found a pre-poll queue race: synchronous source
fences can queue a reply after the transfer scan. The affected correction
peeks only this attempt's events after the last fence/service, with a
no-service independent-owner regression that deliberately queues the reply at
that boundary. Reuse exact prior objects/binaries, rebuild/relink affected
sources only, and retain the unchanged policy/property passes. Do not extend
deadlines, add periodic polling or count the failed attempt as passing.

Composed Linux positive primitive qualification now passes: normal/scoped
ASan+UBSan pure source policy, property, legacy selection, native content and
enabled observer, plus compiled-disabled refusal. The corrected native suite
passes the deterministic pre-poll regression and original adapter cases. Actual
same-window generation2→3 and A→B→A generation4→6 precede clean snapshots.
[Evidence](../verification/VERIFICATION-2026-11-02-SELECTION-OBSERVER.md) preserves
all original failed results: adapter assertion, then two external Xvfb aborts
while testing capability absence. **Server-absence runtime remains unavailable**;
implementation/source integration can proceed under the queued runtime cadence,
but that acceptance/release case is not a pass. Preserve all #22/#63 remaining
criteria. No further external-Xserver debugging is selected in this batch.

The correction uses twelve affected compile/link commands; the final sanitizer/
absence tail reuses exact binaries with zero compilation. Unchanged normal
pure/property passes are retained. All 90/40/19 exported hashes verify and both
owned resources are confirmed stopped after each attempt. No whole-WM,
all-platform, install or UI/theme repeat. Final separate integrated and signed
review remain; performance cadence stays3/5 until this checkpoint merges.

Installed copying still needs the explicit Xlib transit contract; lock-time
capture/access is separately pending. Ordered observation itself needs no new
owner decision. Source tokens must not be presented as server evidence before
this helper and its independent real-X gate qualify. #257/#258 remain parked.

PR337 merged after separate integrated and signed-delivery review: head
`83a27c8f9c84fca11bf911bb7cf0cb00d7d85c4e`, exact canonical tree
`0a04cde815be45aafd540fe78be24b784655c6ef`, valid signature and Cam author DCO.
Main synced, owned source branch retired and PR337 Project status verified Done.
#63 criteria 1 and 3 are checked
as completed native-component results; transfer/actions/callback propagation
and independent real-X criteria 2/4 remain open. #71/#74 mirror the checkpoint
and remain open. Performance cadence advances to 2/5; no new WM speed claim.

The [shared Linux Q1](../verification/VERIFICATION-2026-11-01-CONTENT-DEDUP-PINNING.md)
passes across PR336 plus PR337: four normal/scoped-ASan+UBSan policy/owner
executables and four unsanitized production memory controls. Actual no-access/
read-only SIGSEGV and matched nonroot zero-lock refusal are observed. Exact
source/binary identities, raw waits and all 50 export hashes are retained.
Native build/run/quiesce/collection took 3.610 seconds after lab readiness;
this is qualification timing, not a WM benchmark. Owned container and machine
are confirmed stopped; no packages, storage expansion or shared-build edits.
Linux ARM64 guest C scope only: BSD/other-architecture actual owner, full
support/install/default-X/hardware and installed real-X capture remain separate.
No new UI/screenshots or installed defaults in PR337. Its full owner/dedup/pin
acceptance boundary remains explicit; #257/#258 stay parked.

Before installed capture, freeze allowed transient copies and qualify ordered
X-server owner/generation observation. Existing Xlib/property/INCR heap copies
are not protected by inference; the native source-token seam cannot itself
prove server generation or same-window reacquisition. The copy alternatives are
prepared for an owner decision; lock-time capture/access is separately pending.
Continue this transport-only source work independently of both choices.

PR336 source is merged after separate integrated and signed-delivery review:
head `07ce6a9ddb66e5a538584e2bed2f91fc174fb8ff`, canonical exact tree
`3981926a5b58364ffea59c9305ea02e4f8797632`, valid signature and Cam DCO.
Main synced, source refs retired, PR336 milestone R1/Project Done; #63/#71/#74
mirror its five-story native owner and remain open. Strict affected compile/link
passes; zero runtime invocations. The [source receipt](../verification/VERIFICATION-2026-11-01-CONTENT-PAYLOAD-SOURCE.md)
retains review fixes and the explicit native/sanitizer/OS queue. Performance
cadence is 1/5 after this implementation checkpoint; private PR335 comparison
measurement is separate. Implementer roles remain unavailable, with recorded
lead fallback and separate analyst/reviewer; actual routing metadata unverified.

A bounded source handoff inventory confirms FSelection returns a complete
ordinary-memory aggregate (32 KiB cap), with ordinary Xlib/property copies and
no producer chunk sink. Script text negotiation is not binary original-byte
capture; WM_Sn control replies are not clipboard payload transfer. Future
capture must bind exact owner/generation, cancellation and native producer
storage and audit transport copies under #74. Existing requestors are not
claimed protected or adopted by inference. No new transfer/capture work is
selected in this native comparison/pin batch. Lock-time capture/access remains
pending, independently of retaining history while locked.

PR335 is merged after separate integrated and signed-delivery review: reviewed
head `7c6b11a0d3d9b0a0b6d6387dbb8c17efbd805c3b`, exact canonical tree
`fb28ff6bb811407a62bdfb0eaacc31a72ac2b1c7`, valid signature and Cam DCO.
Main is synced; local/remote source refs are retired. GitHub #63/#71/#74 mirror
the comparison and remain open; PR335 is in R1 and Project Done. The R1 issue
count remains 51. Two implementer roles remain quota unavailable; lead fallback
is adequate, with bounded analyst design and separate reviewer. Actual backend
model/effort routing remains unverified.

The selected comparison is complete:
**six profiles, 150 native invocations, 4,320 normal lifecycle rows and 48
observed access/lock controls**. Both candidates prepare all normal fixtures;
matched nonroot positives, actual SIGSEGV controls and genuine zero-lock-limit
refusals pass. [Results and source/profile limits](../verification/VERIFICATION-2026-11-01-CONTENT-MEMORY-TARGETS.md)
retain exact artifacts, timing/CPU/raw RSS, source-derived page models and
complete private dependency costs. Linux AMD64 is Debian 13.7/TCG, not Ubuntu
or native-hardware qualification. No full WM/install/default-X/theme sweep.

[Decision](../decisions/CONTENT-ALLOCATOR-COMPARISON-2026-11-01.md): retain the
base-system allocator direction for the next bounded payload-owner batch;
defer libsodium guarded-allocation integration. Exact native utility macros,
object/archive and explicit static link establish OpenBSD sodium's configured
MAP_CONCEAL path on both architectures. This is not observed dump exclusion.
Process dump guards, checked advice/baseline flags, configured source, physical
models and actual copy boundaries remain distinct evidence. No installed
backend, dependency, persistence, transport/capture/UI or numeric default is
adopted. Go/Lua remain metadata-only. #63/#71/#74 and R1 stay open.

All owned VMs/containers are stopped/reaped. Every exported archive file and
preserved canonical input verified before retiring only stopped owned clones
and duplicate inputs: 16,845,316,096 allocated BSD bytes plus 21,823,488 Linux
COW bytes. Current compact evidence/static SDKs, canonical caches and the
unchanged Linux warm base remain; no disk expansion. The late read-only Linux
AMD status inspection returned SSH255; its separate comparison and shutdown
receipts pass, so the inspection supplies no qualification. Prior PR334 host
unavailable evidence is unchanged. No current candidate/control failure or
unavailable outcome is hidden. Source-only review fixes remain documented.

Integrated/source/evidence and signed delivery reviews passed; PR335 is merged.
The selected next native payload owner uses: checked base mapping/
protection/locking, exact producer/read gates and partial cleanup accounting.
Keep installed capacities, capture/formats and lock-time policy decisions
separate; do not infer them from fixture limits or create an allocator registry.
The existing manager/Script coverage remains accepted; scoped changed policy
sanitizer and broader product integration retain their actual source boundaries.
Parked #257/#258 remain untouched. Performance cadence remains 0/5 for private
comparisons; no production performance improvement is claimed.

Owner defaults: session-only, sensitive items excluded, persistence off,
CLIPBOARD-only capture, PRIMARY sync off and history retained during lock;
logout ends the session. Capture/access during lock and installed numeric/key/
backend guarantees remain separate; the lock-time question is pending.
PR334 Project status is verified Done. Its source-control/default receipt and
canonical signature/Cam DCO remain accepted; source refs are retired. R1 has
51 open issues at the current lookup.

PR333 completed the four-story producer-publication source checkpoint with
reviewed head `4841bac0a228aaacdabf3eaeb689449ea881bc82`, canonical merged tree
`0f7521e1486583de4a1d4834a77a78654ca11b0c`, valid signature and Cam DCO.
Exact reserved writes, atomic actual lengths, write-close-publish/read ordering
and cancellation are merged; source refs retired locally and GitHub already
removed the remote. The [receipt](../verification/VERIFICATION-2026-11-01-CONTENT-PUBLICATION.md)
retains five host compile/link passes and a 0.189-second pure policy pass.
Neither memory candidate executed. Changed native target/protection/cost gates
remain pending; no backend/capture/persistence/default/dependency was adopted.
Issues #63/#71/#74 remain open and mirror this component; PR333 Project
status is verified Done. The owner defaults are mirrored in #71/#74. R1 has 51 open issues at the current lookup.

PR332 completes LIB-06 #48: reviewed head `93b20ddc8a536448fa2f31b6060d2386a3e02643`,
merged tree `0c8b16f7798b178941688a68f5919befc9a4209d`, valid canonical signature
and Cam DCO, source refs retired (GitHub already removed the remote branch).
#48 is closed/Done; six OS/architecture comparison profiles validate 1,842 native
captures, actual isolated MFL parity and eight unchanged status-source bindings.
Retain patched cJSON for R1; defer yyjson integration. The
[decision](../decisions/STATUS-SERIALIZER-COMPARISON-2026-11-01.md) and
[target report](../verification/VERIFICATION-2026-11-01-LIB06-TARGETS.md) retain CPU,
memory/bytes/costs, original failures and unavailable integration metrics.
Linux AMD64 is Debian 13.7/TCG, not Ubuntu/native-host qualification. The finite
CI-01 #17 same-connection evidence prerequisite is complete; the whole issue is
open. Eight capture and 41 runner tests pass; no broad matrix repeated.
Owned VMs/containers stopped; verified disposable BSD data reclaimed
20,910,567,424 allocated bytes and two Linux COW children another 40,370,176.
Canonical caches, reusable builds and current compact evidence remain; no disk
expansion. Performance cadence remains 0/5 for private comparisons.

Two implementer roles remain quota unavailable. Lead fallback is adequate, with
bounded analyst/workflow support and separate review; backend routing metadata
remains unverified. A five-issue closure audit confirms #51/#54/#57/#66/#69 still
have finite uncovered acceptance. Preserve qualified slices without relabeling
those issues or the R1 milestone complete. Continue accepted R1 work under
standing reviewed-merge authority.

Previous source selection (completed by PR331):

Select four related source stories: freeze patched cJSON/current production
call sites and exact yyjson 0.13.0 inputs; add an explicitly selected non-installed
comparison probe plus independent ordinary/stress/Unicode/numeric/refusal corpus;
separate tracked allocation/failure trials from native-allocator timing; prepare
source-bound six-target cost/decision receipts. No production replacement,
new mandatory dependency, generic JSON abstraction or IPC schema change.
Current MFL parses requests/results, unlike the historical October 7 inventory;
a writer-only candidate cannot claim cJSON retirement. Synthetic fixtures do
not qualify actual production-builder or independent MFL parity by themselves.

Acceptance: preserve independent expected keys/order/encoding/numeric outcomes,
report candidate differences/refusals instead of weakening the output contract,
clean every finite allocation-failure path, cap probe work and measure whole
construction/write/disposal. Distinguish copied versus borrowed string ownership,
requested allocation high-water versus RSS/allocator overhead, and executable
size versus installed integration costs. Custom cJSON hooks disable its native
realloc fast path: tracked timing is not production timing. Keep production
and six-target comparison/decision gates explicit; baseline passes alone cannot
close #48. Separate review/static checks and affected compilation during source
work; run one completed comparison checkpoint after assembly, not per helper.
Full WM/install/default-X/themes remain milestone/release work. No new UI.

The [source receipt](../verification/VERIFICATION-2026-11-01-LIB06-SOURCE.md)
records strict host compile/link and one assembled 1.10-second synthetic
observation: 33 mode/cases, 71 allocation ordinals, 66 budget refusals and 27
native samples. Candidate legacy-value/key refusal and numeric lexical
differences remain explicit; no adoption or supported-profile pass. Source
review is clear. The initial Darwin feature-exposure compile failure is retained;
matched `_DARWIN_C_SOURCE` exposure compiles both variants without warning
changes. Current request parsers and production builders remain untouched.

PR330 merged the reviewed manager/content/Script checkpoint as
`55d02b028bf849a218e8ea5b672f4e3b36f7a7ec`, exact reviewed tree
`16f9a3fef663f594f14b383ca24a9a377eecbd58`, canonical valid signature and Cam
DCO. Source branches retired. #67 is closed/Done at 4/4, 55/55; #22/#63/#71/#74
remain open. [Shared evidence](../verification/VERIFICATION-2026-11-01-CONTENT-SHARED.md)
records 14 manager/content and two actual Script passes, retaining original
failures; [Q67](../verification/VERIFICATION-2026-11-01-Q67-NOBUS.md) retains exact
source34 scope. The due [core comparison](../verification/PERFORMANCE-2026-11-01-CONTENT-CHECKPOINT.md)
records mixed timing changes without a causal speed claim; cadence resets at
this observation and the next production batch is 1/5. Owned Linux container/
machine stopped cleanly; unrelated NetBSD guest untouched. Current core/MFL/
Script reference binaries retained; current builds/caches remain reusable.

Two implementer roles remain quota-limited; lead implements under the recorded
adequate-lead fallback with bounded analyst/workflow inspection and separate
review. Backend model/effort metadata remains unverified. Continue accepted R1
work under standing reviewed-merge authority. #257/#258 stay parked; no missing
check or whole milestone is called complete.

Previous source/checkpoint records retain their original observations below.

Merged source checkpoint: STORE-01 #74 protected-memory evaluation and
CONTENT-01 #63 native resource/access prerequisites. Owner Cam; branch
`codex/r1-protected-content-evaluation`, based on merged PR328
`42e00b03f2fde83b01cf99391597b31fe8e8a1c9`.

Select four related stories: freeze a protected-memory/copy/failure contract;
add page-rounded mapped/locked reservations and exact lease-access checks to
the native policy; author two non-installed synthetic candidate probes (base-OS
C and existing libsodium 1.0.22); bind their preparation/retirement/cleanup to
that same content ledger. No installed backend, persistence, native transport,
X capture, cryptography or clipboard UI is selected. The dependency is evaluated
only when explicitly compiled; no mandatory dependency/build-default change.

Acceptance: account physical reservations separately from logical representation
bytes; refuse overflow/cap excess before allocation; exact live leases alone
permit candidate access. Synthetic bytes enter only after checked memory lock,
regional dump restriction and access protection preparation; wipe is observed
while memory is valid before release. Refusal and partial cleanup preserve exact
charges. Compare the same bounded fixture and report unavailable guarantees,
inherited limits, allocator overhead and cleanup observability honestly. Do not
claim protected stack/register/transport/decoder copies or X11 confidentiality.
Installed capacities, capture/formats and lock transitions remain separate owner
policy; fixture values are not defaults. Session-only history, sensitive/password
exclusion and persistence-off remain fixed by the owner's prior answer.

The simpler candidate uses dedicated native mappings and base-system facilities;
libsodium is the named alternative under #74, not a chosen production backend.
Go/Lua remain metadata-only. Freeze exact APIs/source and candidate identities
before comparison. Author lifecycle/refusal/overflow cases with source changes;
use separate review/static checks and affected compilation during development.
Execute the assembled native memory/content/manager shared checkpoint once, with
warranted scoped sanitizers and directly affected target probes. Full WM/install/
default-X and unrelated support suites remain milestone/release work. Existing
Script clean-exit and Q67 gaps remain explicit; parked #257/#258 stay untouched.
No new UI screenshots. Performance counter is 3/5 after PR328.

The [memory source receipt](../verification/VERIFICATION-2026-11-01-CONTENT-MEMORY-SOURCE.md)
records actual strict C11 production/test and both candidate compile/link on the
host using existing libsodium 1.0.22; zero runtime tests. Separate source review
corrects a probe-only epoch reuse and otherwise clears the checked arithmetic,
lease and cleanup paths. Separate final signed delivery review clears head
`4c007d13706e1b98f4dcef2f1005be39be5d2d22`, tree
`1c32b7ed2e2c2ac88559ef1ea1a66aa62d108c10`; merged PR329
`0649fc24a6c1a729a24beaf0b01f8211e4e1f906` retains that exact tree, valid
canonical signature and Cam author DCO. Source refs retired. No
production backend, dependency replacement or protection qualification follows.

Selected parallel acceptance pickup: #67 Q67 only, one fresh OpenBSD 8.0 ARM64
attempt using the unchanged reviewed dispatcher and source34/cache/SDK pins.
All 25 frozen inputs and the 28,947,708-byte source archive verify before launch;
source closure remains `7708bcbf4f45e31bb93cb9f20a140f30922be5e244ff9595699cfdfdb491d6ec`.
Use fresh `arm64-owned-run02`; never resume the retired failed disk. Preserve
HVF/virtio network, 4 GiB/two CPUs, functional deadlines and exact Meson
`licensedir == ''` semantics. Review the generated disabled plan before approving
only D1/D2. No enabled/transfer/full suite repeat. Stop after this attempt on any
phase failure, retain evidence and clean only the owned clone after verified
export. Results remain source34 component evidence, not current manager/memory
qualification. An earlier virtual-network reset is a failure boundary, not a
diagnosed root cause. The existing runner's SIGTERM cleanup is not normal guest
poweroff. Lead owns execution/resource control; analyst's recipe review is read-only.

The two implementation agents remain quota-limited; the lead implements under
the recorded adequate-lead fallback with separate analyst/reviewer support.
Requested backend model/effort metadata remains unverified. User direction on
2026-11-01 is to continue R1 through milestone completion, merging reviewed
checkpoints without waiting for a per-PR reply; release publication is separate.

Merged source checkpoint: CONTENT-01 / RETENTION-01 native metadata foundation
under #63 and #71; default decision also informs #74. Owner Cam; branch
`codex/r1-content-retention-foundation`, based on merged PR327
`2c26920ee2354b0d68e16eea8d5e72a38ff84b6f`.

Owner decision, 2026-11-01: first-release history is session-only, recognized
sensitive/password items are excluded, and persistence is off. This resolves
those default questions, not installed capacities, capture/synchronization,
protection backend or lock behavior. Record these separately before adoption.

Select three related stories: (1) typed native payload-free descriptors and
explicit bounded admission; (2) exact identities, leases, overlapping replacement
and deferred retirement accounting; (3) expiry/clear/pin and safe metadata/action
validation in that same authority. Use caller-owned bounded arrays, no payload
allocation, and no second Go lifetime registry. A Go collection projection waits
for an actual native transport; existing collections remain unchanged. Metadata
lifetime policy is intended for the eventual isolated native content owner;
this does not select a storage backend, service, crypto, database or X capture.

Acceptance: atomic refusal before accounting mutation; nonwrapping epoch/item/
generation/lease identities; expired/retired content cannot publish or acquire;
late work and leases can drain only their exact generation; replacement charges
both generations until explicit backend-cleanup acknowledgement; pinning cannot
waive expiry/caps; no labels, bytes, hashes, paths or keys enter this policy.
All limits and monotonic times are explicit, with structural scan ceilings.
Source hints are typed; absent hints are not confidentiality evidence. Sensitive,
malformed or unavailable classifications are excluded from history admission.

Author boundary/lifecycle regression cases before source implementation. Use
separate final review, repository checks and necessary native pure-C compilation
only. Runtime qualification joins the clipboard major-feature checkpoint; no
new unit/native-X/sanitizer/theme/install suite this PR. No new UI/screenshots or
performance observation is due (2/5 after PR327). #63/#71/#74 stay open for their
remaining owner, payload/protection, transport, configuration and runtime gates.
The [source-checkpoint receipt](../verification/VERIFICATION-2026-11-01-CONTENT-LIFETIME.md)
records native macOS C11 compile/link of the feature-independent production
policy and authored test target with strict warnings; no test was executed or
VM started. Meson registration awaits configured shared qualification.
Separate source and final signed delivery review clear candidate
`e68264669b825e81a02d3224fad5ed6d729b73e3`, tree
`c10c8b50e0c5e538b17f927526155babcf0f9a2c`. PR328 merged as
`42e00b03f2fde83b01cf99391597b31fe8e8a1c9` with that exact tree, verified
canonical signature and Cam author DCO. Branch retired; Project Done. Source inspection corrects the clock floor on refused
observations so stale time cannot resurrect observed-expired content.
The two implementation agents remain quota-limited; the lead implements under
the recorded fallback, with bounded analyst and separate reviewer support.
Actual backend model/effort metadata remains unverified.

Merged source checkpoint: core-manager selection ownership and truthful
conversion completion under #22, owner Cam, branch
`codex/r1-manager-selection-epochs`, based on merged PR326
`90221112121ae200afff1e1de9f2cd1505bbcbb8`. The prior source branch is retired;
canonical reviewed tree/signature and Cam author DCO verify; PR326 is Done.

The coherent batch implements active-epoch/display/role/window/server-clear
admission, a manager-only asynchronous completion queue and modal/ordinary-loop
continuation. Fixed bounds are one active request, sixteen headers, one second
from admission, 128 pairs and a 32-event queue prefix. Direct output is confirmed
once; MULTIPLE confirms data writes then its corrected control list. Exact
serial records survive timeout/loss/Close until safe retirement; errors only mark
owned records. No new core XSync, ownership query, dependency, configuration
migration or generic transport framework. The private per-screen InputOnly marker
avoids NoFocusWin mask restoration. A source review correction closes the saved
marker's return-from-interaction liveness gap while preserving loss/input order.

[Results and queued acceptance](../verification/VERIFICATION-2026-11-01-MANAGER-SELECTION.md)
record source review, actual affected compilation and the
[frozen role/source map](../verification/SELECTION-2026-11-01-ROLES.json). The reused
Linux ARM64 GCC incremental profile passes thirteen commands: six core objects,
three probe objects, two links and two manual generations. An observed missing
manual include dependency is corrected only for the two aggregate pages; exact
manuals render on the host. Repository/whitespace/Python AST checks pass.
No new unit, native-X, sanitizer, theme, install or whole-platform suite ran.
Separate final review clears signed candidate 4bb362fde009185fed9838bc13125468715ddddb; PR327 merged as 2c26920ee2354b0d68e16eea8d5e72a38ff84b6f with the same reviewed tree, verified canonical signature and Cam author DCO. Source branch retired; Project Done.

The authored production-linked probe covers identity, exact serial errors,
phase-two publication, queue expiry/tombstones, close/fork and modal/ordinary
continuation. Independent native-X cases cover real rejected writes and two
actual screen managers. A peer assigning another selection to the core's window
owns it itself, so that discarded test proposal supplies no core-clear evidence.
The Script/Form/file-only component receipts retain their own source/profile
scope. The baseline manager implementation/header match PR148 upkeep; the events
file does not, so no old full-core pass count qualifies these new sources.

The lead implements under the recorded two-agent quota fallback; the selected
analyst, workflow inventory and separate reviewer provide bounded source work.
Actual backend model/effort metadata remains unverified. #22 stays open for the
new manager shared-runtime gate and conditional clipboard-manager handoff.
The Script 320-byte Fontconfig clean-exit failure still needs finite attribution
and affected qualification. #67 remains 3/4, 53/55: Q67 D1/D2 never ran after the
source-copy network failure. Do not retry a broad matrix or resurrect its failed
disk. #257/#258 stay parked. Full support/install/default-server qualification
waits for milestone/release; no performance run is due (1/5 since observation,
2/5 after this implementation merges).

Next shared checkpoint: execute the authored linked manager and independent
ownership/target cases with warranted scoped sanitizers once after the selected
major-feature group is assembled. Keep equivalent-font attribution and Q67
transport preparation finite and separate; prior failures remain failures.
Until then, source review/static checks and necessary incremental compilation
are the per-PR cadence. No new UI or screenshot cycle is selected for manager
metadata changes. Next source selection follows the frozen adopted-role gaps,
then the accepted CONTENT/RETENTION clipboard prerequisites, without reopening
completed Script or file-transfer campaigns.

Previous combined checkpoint record:

Current checkpoint: delivery of the combined Script checkpoint over merged
PR323 transport, PR324 ownership and PR325 consumer adoption. Owner Cam, branch
`codex/r1-script-selection-checkpoint`. All three implementation PRs used source
review/static checks and incremental builds without per-PR runtime suites.
The shared session now passes normal policy/owner/consumer/direct/INCR/modal
coverage and three component palette/font captures. A reproduced 32 KiB paste
stall receives a local character-boundary viewport search and ASCII/multibyte
regression coverage. Separate source review is clear at fixture-freeze07.
[Results and retained failures](../verification/VERIFICATION-2026-11-01-SCRIPT-SELECTION.md)
record exact source, scoped outcomes and the two explained fixture corrections.

The four scoped sanitizer policies and raw transport pass. The actual sanitized
owner run reaches shutdown, then fails with LeakSanitizer reporting 320 bytes /
three allocations through Fontconfig initialization. Keep this failed clean-exit
gate open; no suppression or leak-free claim. Actual model/effort metadata is
unverified. Two implementation agents reached account usage limits; the lead
performed the bounded additions/correction under the recorded adequate-lead
fallback, with separate analyst/source/delivery review. No model substitution.

Q67's fresh owned OpenBSD 8.0 ARM attempt fails SSH source upload with a virtual
network reset before preparation/tests. Zero new groups; D1/D2 stay pending and
#67 remains 3/4, 53/55 service groups. The reviewed Meson empty-directory setup
correction is not qualified by this failure. Do not retry a whole matrix or
resume the failed disk. #22 remains open for its frozen register reconciliation,
clipboard-manager handoff and explicit support/sanitizer gates; parked #257/#258
remain untouched. Full platform/install/default-server qualification waits for
milestone/release; unrelated R1 work can proceed independently.

The due [paired core observation](../verification/PERFORMANCE-2026-11-01-SCRIPT-CHECKPOINT.md)
is complete using existing PR305/PR325 binaries. Command/timer ranges overlap;
core file +142,768 bytes and median peak RSS -20 KiB are observations, not a
causal speed/memory improvement. No Script workload claim. Current core/MFL and
Script/Form reference binaries are retained at `r1-script-reference-20261101`
in the owned Linux workspace. Performance cadence resets at this observation;
the local TextField correction is the next implementation batch on merge.

Next bounded source pickup: reconcile the frozen #22 role rows against these
results and existing manager/Form/file-only participant evidence; identify only
required missing R1 consumer contracts. Do not turn wider historical race/flood
or physical acceptance notes into an unbounded prerequisite. Keep the 320-byte
sanitizer clean-exit and Q67 infrastructure/disabled-profile gaps explicit.

Prior implementation records (historical selection, not a second active queue):

Selected adoption batch: switch TextField PRIMARY/CLIPBOARD and exact private
message reads to the typed transport; preserve NUL-inclusive private messages,
text normalization/refusal, one absolute second and one active Script reader.
Add bounded safe non-input X servicing with operation-initial widget mutation
checks and existing module/runtime/lifetime guards. Transfer protocol events
must remain with FSelection; unrelated input stays queued in order. No new
interpreter/packet reader or core-loop blocking work. Init-time reads have no
MainLoop runtime and may service safe X work only. Preserve configurations.
Author meaningful affected consumer coverage and update the manual; run runtime
policy/native-X/scoped sanitizer/theme checks once after this major feature is
assembled, plus the queued Q67 two checks and due performance observation.
Full platform/install/server matrices remain milestone/release work.

The lead owns this bounded implementation under the recorded adequate-lead
fallback after the implementation agents reached their usage limit. The
selected analyst supplies a finite servicing/lifetime integration plan;
separate reviewer remains the merge gate. Do not retry the limited agents or
silently change models. Actual backend metadata remains unverified.

Adoption source checkpoint: all three callers use typed transport. Exact private
reads require their terminal wire NUL and reject earlier NULs; TextField reads
negotiate under one deadline. One reader captures the initial base/widget
revision and preserves transfer/input ownership while servicing at most 32 safe
X records with coalescing disabled. Entry/final read-free fd checks also cancel
fast transfers that never call service. The new linked-production shim probe
authors Init servicing, event count/input/packet-byte retention, recursive-read
refusal, mutation/fast-HUP cancellation, exact byte validation and recovery.

Separate source review is clear after two corrections: fence fast-path fd
health independently of callbacks, and discover the actual hidden private
owner in the existing live fixture. Both reviewed corrections and authored
assertions are retained. The initial affected Script/new-probe build passes 23
commands; the narrow correction builds only the two objects and their links.
No runtime suite has run. Receipts: `builddir/codex-2026-10-31/`
`r1-script-selection-adoption/compile01` and `compile02`.

After implementation integration, select one shared Linux runtime checkpoint
for the accumulated transport/owner/adoption PRs: affected policies and linked
adapter probe, independent native-X transport/owner and actual Script consumers,
scoped sanitizers and representative UI themes/captures; include the due
performance observation and Q67's two queued OpenBSD checks. Author missing
server-acquisition/PRIMARY-boundary/vanished-peer controls before that run.
Do not repeat unaffected installed-service/default-X or six-target matrices.
#22's broader core/manager rows remain separate; no whole-issue closure yet.

Selected owner batch: implement S07/S08/S11/S14 owner-side behavior together:
immutable confirmed PRIMARY snapshots separated from cut-buffer/widget state;
truthful bounded TARGETS/TIMESTAMP/MULTIPLE; private message metadata preserving
FIFO and queued bytes; matching loss/epoch handling and shutdown that preserves
newer owners. Reuse existing Script lifetime/X-error/FProperty policy and the
40-message limit. Reader API adoption, INCR paste and selection-wait servicing
remain the next related batch; do not advertise them as active yet. The
[Script selection decision](../decisions/SCRIPT-SELECTION-2026-10-31.md) supplies
roles and numerical bounds. Implementer owns Script owner/queue/TextField
integration and authored policy coverage; lead owns manuals/tracker/build
execution/integration. Separate review and an affected incremental compile
precede merge; native policy/X/sanitizer/theme qualification joins the major
Script checkpoint after requestor/event-servicing adoption. No new dependencies,
configuration migration, core-loop work or whole-issue closure is selected.

Owner source checkpoint: the coherent snapshot/metadata/private-queue/lifecycle
implementation and authored pure/independent-X coverage are complete. Separate
review of the frozen 20-file candidate found two owner/test-consumer issues:
validate nonzero property atoms before any queue take/write, and adapt the old
base fixtures to confirmed hidden-window ownership. Both are corrected and
source-reviewed. Initial queue admission now waits for confirmed private
acquisition. The independent fixture also corrects its typed XFlush declaration
and guarantees pointer release on a failed grab. No runtime reproduction or
passing runtime result is claimed for these source findings.

One affected Linux ARM64 GCC build passes Script and four probes (selection
policy, message queue, base owner and base lifecycle): 35 compile/link commands,
unchanged profile options, no runtime suite. Repository/AST/diff checks pass.
Receipts: `builddir/codex-2026-10-31/r1-script-selection-owner/compile01`.
Runtime policy/X/scoped sanitizers, actual acquisition/UI boundary/vanished-peer
coverage and theme captures remain queued. The existing direct requestors and
wait servicing are unchanged; adopt the new transport and safe servicing next.
The owner PR advances performance to 5/5 when merged; that due observation joins
the same later shared session and does not force another lab boot.

Both implementation agents reached their account usage limit during final
corrections. The lead completed the finite correction/mock/fixture work under
the recorded fallback; the separate reviewer remained available and reviewed it.
Requested Temper routes are recorded; actual backend model/effort metadata
remains unavailable. No model override, permission or trust change was made.

Owner direction, 2026-10-31: develop across several related PRs before runtime
qualification. Use separate review/static checks and necessary affected
incremental compilation per PR. Run accumulated policy/native-X/scoped
sanitizer/race/theme coverage once at the selected major-feature/shared
checkpoint, normally after four to six related PRs. Full platform/install/default
server matrices wait for milestone/release or a specifically justified changed
contract. A due performance observation joins the same shared session. Keep
qualification queued distinct from passed; owner closure still needs acceptance.
See [WORKFLOW.md](../WORKFLOW.md#implementation-batches-and-test-cadence).

Selected next major-feature group: the finite Script owner/requestor slice
S07–S11/S13/S14 under #22. The [Script selection decision](../decisions/SCRIPT-SELECTION-2026-10-31.md)
records the role/limits and implementation sequence. The first implementation PR
adds typed, bounded exact/negotiated direct/INCR request primitives in FSelection,
with authored coverage and existing callers/wrappers unchanged. It does not
adopt the API into Script or claim new user-visible behavior yet. Later related
PRs add immutable owner/metadata state, private-message and TextField adoption,
and safe event/modal servicing. Then execute one combined runtime checkpoint,
including Q67's two queued checks; do not repeat the six-target service sweep.
Lead owns docs/tracker/integration/execution; implementer owns the bounded
FSelection implementation/tests; separate review precedes each merge.

Transport source review is clear at C `251062fa60d0` / header `ad2a78c0128d`
and probe `e49d91eb9938` (SHA-256 prefixes). Repository/static checks and the
Linux ARM64 GCC incremental Script/probe build pass. The first dry-plan guard
stopped before compilation; the next build compiled production objects but
caught a prohibited raw `XPending` call in the probe. Using the project
`FPending` wrapper completes the remaining three compile/link commands.
No runtime test was executed. The 51 authored owner/protocol cases, scoped
sanitizers and Script/theme adoption coverage remain queued for the combined
checkpoint. Private command/output receipts: `builddir/codex-2026-10-31/`
`r1-script-selection-transport/compile01` through `compile03`. This additive API
has no production caller yet and changes no visible UI or configuration syntax.
