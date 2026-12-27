# Earlier decisions and progress

These records carry the dates, decisions, failures and pending checks
of the original work. Read “current” as of each entry. Follow the
[tracker](../PROJECT-TRACKER.md#execution-order) for priorities and
[current platform scope](../decisions/AETHER-DESKTOP-2026-12-18.md)
for qualification. Moving a record does not close its issue.

## Decisions and progress

- 2026-10-23: accepted [dependency simplification](../decisions/DEPENDENCY-SIMPLIFICATION-2026-10-23.md); updated ten existing issue owners and created #179–184 with native parents, dependencies and Later/P2/Backlog Project fields. FVWM 3.x is the compatibility baseline; mandatory Go, full Perl/Python removal and bounded build/library evaluations are queued. Current feature handoff and completed evidence remain unchanged; no runtime improvement is claimed.

- 2026-10-08: user requested complete language support, translated man pages and
  configuration comments as polish after everything else. Added I18N-02 and
  [scope](../decisions/LOCALIZATION-POLISH-2026-10-08.md): eleven current locales,
  shared reviewed catalogs/glossary, proposed Weblate/AI-assisted workflow,
  AsciiDoc-to-man/HTML translation and generated config-comment views with
  command parity. Earlier catalog/text/manual foundations retain their owners;
  no translations, tooling dependencies, services or release gates adopted.

- 2026-10-06: user requested runtime-first language standardization: Perl out,
  Python runtime helpers replaced by Go, Lua/go-lua where useful. Added
  RUNTIME-GO-01/LUA-01 and later TOOLING-GO-01; changed UTIL-01's target from
  Python to Go and COMPAT-02 from optional Perl preservation to explicitly
  approved retirement of Perl-specific interfaces. C core/native modules and
  unrelated FVWM/Script compatibility remain. Scoped Go helper parity, native
  screenshot/protected-content boundaries and isolated generation-aware Lua
  bindings into current primitives; no runtime port/dependency/removal performed.
  Audited current install/source references and upstream go-lua limitations;
  local Go lists all six target combinations, which is not native qualification.
  Documentation references/anchors/owner IDs checked locally. See
  [runtime scope](../decisions/RUNTIME-GO-LUA-2026-10-06.md).

- 2026-10-06: user requested that additional desktop features be recorded for
  exploration after all existing work, with primitives useful across features
  scoped into current development. Added deferred DESKTOP-EXPLORE-01 and scoped
  capability/state reporting, typed action identities, asynchronous operation
  feedback/cancellation, collection filtering and owned-setting preview/revert
  under existing CFG/IPC/SESSION/FILE owners. Current order, release scope and
  FILE-ADVANCED/native-locker deferrals remain intact; no runtime, backend,
  dependency or default change and no qualification claim. Documentation links,
  tracker IDs and formatting checked locally. See
  [shared scope and inventory](../decisions/DESKTOP-EXPLORATION-2026-10-06.md).

- 2026-10-06: user approved documenting and adding reusable text/image clipboard
  primitives to the backlog, then consuming qualified contracts in a separate
  configuration thread while further runtime work continues. Added CONTENT-01,
  RETENTION-01, STORE-01 and CLIPBOARD-01 as P2 stage 6 work, reusing SELECTION-01,
  FILE-VIEW-01 and shared settings/actions. Memory-protected text/image handoff
  precedes encrypted persistence; password retention/defaults/backend choices
  remain open. Preserve current hardening and file-manager/service owners; no
  runtime/configuration changes or passing security claims. See
  [clipboard scope](../decisions/CLIPBOARD-PRIMITIVES-2026-10-06.md).

- 2026-10-06: user approved documenting and ranking reusable file-manager and
  desktop-icon primitives, with a separate config/theme build thread consuming
  qualified primitives while core work continues. Added FILE-VIEW/DATA/ACTION,
  FILE-JOBS, DESKTOP-ICONS and FILE-INTEGRATION owners as P2 stages 6/7;
  FILE-ADVANCED holds deferred candidates. The browser contract/manual/example
  is the first consumer handoff. Preserve existing security/responsiveness,
  session/bus and release order; no runtime/config/theme changes or implemented
  capability claims. See the
  [file-manager scope](../decisions/FILE-MANAGER-PRIMITIVES-2026-10-06.md).

- 2026-10-06: after the standards documentation checkpoint, focused THEME-01
  review found light Dune/Grove/Ink disabled Session text below the stricter
  project readability policy, and modeled translucent muted text gaps in Grove/
  Ink. Adjusted only those muted palette tokens, regenerated matching disabled
  icons with the existing tool, and documented contrast/motion limits. Native
  rendering/keyboard/layout qualification remains open; runtime/generator source
  is unchanged. See [review](../verification/VERIFICATION-2026-10-06-STANDARDS-THEME.md).

- 2026-10-06: user approved repository-wide standards guidance and properly
  ranked conformance stories, followed by configuration/theme work in this
  thread. Added STANDARDS/EWMH/SELECTION/XDG/TEXT/SETTINGS/A11Y/THEME owners with
  bounded acceptance and shared dependencies. Native UI uses WCAG2ICT-adapted
  policy; web exports target WCAG 2.2 AA. Neither guide asserts current complete
  conformance. Runtime changes remain in the build thread; GTK/Qt theme creation
  and native Wayland remain outside this approval. See [standards](../STANDARDS.md)
  and [theme guidance](../THEME-STANDARDS.md).

- 2026-10-06: user reaffirmed the full currently approved work for the first
  release; the suggested smaller first-release milestone was not adopted.
  Refine, modernize, secure and improve performance before adding the queued
  desktop features, following the existing execution order. The concern is
  drift/repetitive work, not reducing scope. Use bounded owning checkpoints and
  the existing batched verification cadence; repeat accepted checks only for
  relevant changes, failures or unresolved concerns. Further concrete requests
  may extend scope, but this does not authorize speculative rewrites or revive
  declined/deferred work. RELEASE-01 remains last, with publishing separately
  authorized.
- 2026-10-06: user approved a capable portable session manager as part of the
  default install, with comprehensive D-Bus-specific contrib extending the same
  configuration, settings, session actions and UI. Added SESSION-01/SESSION-02:
  foundation after shared desktop primitives, common optional bus contract
  before notification/modern-tray adoption, combined extension qualification
  afterwards. Missing optional services must not block login; enablement should
  be one documented opt-in rather than replacement startup functions. Scope is
  approved; exact APIs, library selection and runtime/build/install adoption
  remain with the build thread. No runtime/default changes in this checkpoint;
  native locker deferred and release gate still last. See the
  [session contract](../decisions/SESSION-INTEGRATION-2026-10-06.md).
- 2026-10-06: user approved opt-in existing-locker and Autorandr contributions.
  Added commented/manual recipes and documentation under
  [contrib](../../contrib/README.md): xlock/xlockmore resources, optional OpenBSD
  xidle startup, actual user-captured display profiles and initial-login detection.
  No runtime, baseline startup, dependency or install-target change; no service
  was started. Source checks are separate from unrun hardware/authentication,
  hotplug and suspend/resume acceptance. See the
  [recipe review](../verification/VERIFICATION-2026-10-06-CONTRIB-RECIPES.md).
  Deeper session ownership, login1/elogind and lock/sleep coordination remain
  discussion, not newly approved runtime implementation. The native locker
  remains deferred and existing execution order is unchanged.
- 2026-10-06: user approved adding NOTIFY-01 and TRAY-01 to the roadmap;
  the locker remains deferred. Native notifications precede XEmbed then
  StatusNotifier tray work after existing hardening/responsiveness and desktop
  primitives. The optional D-Bus dependency/default policy remains to be selected;
  no new mandatory package or runtime implementation in this configuration thread
  is approved. RELEASE-01 remains the last stage. See the
  [service scope](../decisions/NATIVE-DESKTOP-SERVICES-2026-10-06.md).
- 2026-10-05: user declined removing image titlebar/button styles, multipart
  decorations, optional SVG support, or restricting images to wallpapers.
  These exploratory simplifications are **not going to do**, not queued work;
  retain existing FVWM rendering/theme/configuration compatibility and the current
  default. Previously approved image hardening remains in scope. See the
  [rendering decision](../decisions/RENDERING-COMPATIBILITY-2026-10-05.md).
- 2026-10-05: user authorized cleanup prioritization and additive developer
  tooling alongside the current tools. Runtime/installed-component items are
  queued above for the next build thread, with library review and migration
  gates in the cleanup roadmap. Safe documentation/housekeeping changes and
  parallel tools are implemented; live build, Meson, CI/release and runtime
  entry points remain unchanged by this maintenance batch.
- 2026-10-05: user requested all five configuration/module primitive proposals
  be added to the main backlog for the build thread: BUTTON-01, BUTTON-02,
  CFG-01, CFG-02 and IPC-02. Scope, security constraints, compatibility and
  acceptance criteria are recorded above. This is documentation-only work;
  this thread does not authorize code implementation or further theme changes.
- 2026-10-04: user confirmed simple internals, FVWM theme/config compatibility,
  responsiveness and security; requested all review items be tracked and begun.
- 2026-10-04: IPC-01 and GEO-01 complete with native and real-X regression
  coverage. Pre-fix binaries fail both new real-X regressions. A follow-up fix
  preserves other subscriptions when an extended event is removed.
- 2026-10-04: CLEAN-01 has protocol and configure-policy extractions with native
  unit tests. Remaining cleanup is still open.
- 2026-10-04: bounded EWMH reads fix the short-strut indexing hazard; legacy
  decoration and MULTIPLE validation fixes additional malformed-record paths.
  Valid four-field Motif and three/five-field Open Look records remain supported.
- 2026-10-04: MFL lock lifetime and direct-signal exit bugs reproduced and fixed;
  duplicate-instance, KillModule restart and direct SIGTERM restart checks pass.
  Pre-fix negative controls fail the new legacy-property and signal regressions.
- 2026-10-04: INPUT-01 has an executable held-pointer baseline and a deliberately
  failing --require-responsive mode. It is diagnostic work, not a passing CI gate.
- 2026-10-04: shared ICCCM/session getters remove duplicate parsing and rejected
  reply leaks. Startup scalar checks, legacy protocol compatibility and ICE
  callback lifetime fixes pass Linux and all BSD default-server regressions.
  Restoring pre-fix ICE lifetimes makes the new disconnect regression fail.
- 2026-10-04: native Linux sanitizer CI now enables the live-X tests as well as
  native tests; it remains configured but unrun. FreeBSD harness dependencies
  explicitly include iceauth. Optional session-disabled build checked separately.
- 2026-10-04: INPUT-01 cancellation foundation implemented. Held-button client
  destruction/withdrawal no longer traps the WM, including titlebar and focus
  cleanup. Termination releases opaque and wireframe grabs. A pre-fix binary
  fails the new cancellation regression. Motion coalescing is shared and bounded;
  release and key barriers remain intact. Default-server checks include OpenBSD
  ARM64 wsfb with the root-sized fallback. No compatibility decision required.
- 2026-10-04: DESKTOP-01 baseline complete: one commented Slate layout with
  four light/dark palettes, a centered launcher, primary top bar, persisted
  appearance/schedule/opacity controls, and stdlib/base-tool desktop services.
  Old shipped default assets and scripts were removed; personal configs and
  module fallback compatibility remain. Native graphics error-handler and
  root-pixmap cleanup bugs discovered by palette switching are fixed with a
  deterministic real-X regression and a failing pre-fix control. Linux AMD64
  build/install, 25 native tests and desktop/compatibility checks pass; native
  desktop and graphics checks pass on both BSD architectures. GTK/Qt, a full
  notification server, bundled authentication locker, and graphical monitor
  editor remain separate work. See [desktop verification](../verification/DESKTOP-VERIFICATION-2026-10-04.md).
- 2026-10-04: DESKTOP-01 appearance review: optional Picom shadow/fade profile,
  menu keylines, slimmer focus borders, taller titles, 14-pixel terminal padding
  and configurable 16-pixel desktop insets. Composited screenshots include the
  Composite overlay. Ten policy checks and actual Linux AMD64/Xvfb capture,
  shadow-pixel and maximize/restore checks pass. Review uses Picom 12.5's
  compatibility XRender path; the compositor remains optional. Evidence and
  all palette captures are in `builddir/slate-verification/shadows/`.
- 2026-10-04: PERF-01 scheduler prerequisite complete. A pre-fix Linux ARM64
  binary exits with SIGSEGV when a scheduled function enters Wait; dequeue
  before dispatch fixes it. A stopped-inside-Read fixture establishes an overdue
  256-command backlog and observes independent module input after 64 timers on
  all four BSD default servers. Integrated Linux/BSD gates include the desktop
  work. The configure harness now owns the server before stopping the WM,
  avoiding freezing FVWM while it owns the grab. Initial FreeBSD ARM64 timeout
  evidence and the passing full rerun are retained.
- 2026-10-04: INPUT-01 ownership/backpressure prerequisites implemented. Context
  clones own their triggering event; a failing old-code control confirms the
  previous parent alias. Core polling admits at most 256 queued inputs per
  producer and resumes reads as commands start, retaining pipe bytes and module
  lifetime pins. Seventeen real modules pass an 8,704-command stress fixture
  with ordered markers, independent input and synchronous startup/unlock;
  that fixture uses documented verification-only 16/8 limits. Restoring the old
  event-reading path fails its saturation assertion. The shared FIFO and held
  drag behavior remain unchanged. Window/resource lifetime is still open.
- 2026-10-04: user approved safe independent module commands passing another
  module's deferred command during a held drag. Preserve each module's order,
  including the continuation of its active command; retain the shared FIFO
  outside interactions. This is the specific cross-module ordering exception.
- 2026-10-04: INPUT-01 safe servicing implemented under the approved ordering
  exception. Move/Resize admit eight audited commands per pass with 64-record
  bounded scans, transport polling and safe timer heads. Producer heads and
  active command leases preserve each producer's continuation order. Native
  queue tests, real opaque/wireframe interactions and all platform gates pass.
  Restoring the old drag code fails independent-input servicing; restoring old
  FEvent code fails the previous-event put-back assertion. Full/cache/default-X
  evidence and the corrected startup-binding fixture are saved in the report.
- 2026-10-04: a controlled synchronous frame subscriber reproduces a legacy
  stall: independent input and processing physical release wait for its unlock.
  The user subsequently approved delivering final geometry after the drag,
  subject to secure processing.
- 2026-10-04: user approved deferred synchronous frame notifications subject
  to secure processing. Implementation copies and bounds packet snapshots,
  coalesces by window ID, retains the shared output cap, and waits until the
  outer command stack/grabs unwind before the existing synchronous handshake.
  Final geometry refresh covers no-op rollback. Linux 52-test and BSD 42-test
  gates pass, with final fixture checks on all six targets and four default BSD
  servers. The pre-deferral control delivers an intermediate packet and stalls
  its timer. The corrected content-based fixture barrier, initial failures and
  independent 34-file source fingerprints are retained in the frame report.
- Next: continue widget geometry/value and remaining module FIFO arithmetic
  checks. Continue INPUT-01's target/resource lifetime model
  and FD-01's helper/Perl ownership audit. Arbitrary mutators remain deferred;
  the current pump retains
  lifecycle events and does not run the normal dispatcher inside a drag.
  Other review items retain their acceptance criteria above.
- 2026-10-04: DESKTOP-01 native bar follow-up complete. Separate live metrics,
  anchored quick settings with a native mixer slider, optional embedded
  FvwmIconMan tasks, focused-title support, and persisted widget placement use
  bundled modules and base tools. Fifteen policy tests and actual X interactions
  pass on Linux AMD64 and both FreeBSD/OpenBSD architectures. Tests exercise
  selected appearance repaint, Escape, task restore and narrow/custom layouts;
  Linux additionally exercises slider/mute with a private backend fixture and
  optional Picom shadow captures. Existing transparency fixes were relinked in
  snapshot BSD guests. GTK/Qt, tray and full notifications remain separate work.
  Evidence: `builddir/slate-verification/bar/`.
- 2026-10-04: DESKTOP-01 live launcher complete. Super+Space searches apps,
  windows and desktop actions through native FvwmScript widgets and stdlib
  policy. Favorites, optional recents, desktop-entry actions, fuzzy matching,
  compact layouts and full keyboard navigation are documented in the default.
  Private query records never enter the FVWM command channel; nonblocking
  SendMsgAndGet mode 2 and named-script KeyboardFocus preserve existing modes
  and legacy input routing. Eleven launcher and fifteen desktop policies plus
  actual XTest/clipboard/click gates pass on Linux, FreeBSD and OpenBSD, both
  AMD64 and ARM64. All eight palettes have actual native launcher captures.
  See [launcher verification](../verification/LAUNCHER-VERIFICATION-2026-10-04.md).

- 2026-10-04: module-input/descriptor batch verified: Linux 55/55 on all three
  compiler/platform legs, BSD 44/44 on all four targets, plus each default X
  server. Real widgets retain text after invalid replies and recover afterward.
  Linux executable checks verify PIE, RELRO, immediate binding and stack flags;
  source fingerprints and initial failing controls are retained in the report.
- 2026-10-04: SCRIPT-01 file/message maintenance implemented; focused native and
  actual-module checks pass on all four BSD targets and all Linux compiler
  legs, with matching final source fingerprints. The strict output-file rule
  was subsequently approved by the user. No full audit
  or native Linux sanitizer result is claimed.

- 2026-10-04: user chose secure defaults and approved WriteToFile's strict
  output-file checks. Owned, single-link regular files remain supported; scripts
  writing through symlinks/hard links must use an appropriate ordinary file.
  The tested implementation is finalized without changing its runtime code.
  In-place updates are not crash-atomic; storage failures can leave partial
  content. Launch/output/evaluation repairs are recorded in the subsequent entry.

- 2026-10-04: Slate native window controls complete. Commented configuration
  adds reversible halves/quarters, directional focus, monitor transfer,
  center/grow, on-demand tiling/cascading, overview and inspection. Optional
  application rules and a State-31 scratchpad recipe are installed as examples.
  Twenty-six policy checks and native controls pass on all six platform targets;
  both Linux architectures also pass the full desktop regression and two-output
  Xorg controls. The new data files pass staged installation. See
  [window controls verification](../verification/WINDOW-CONTROLS-VERIFICATION-2026-10-04.md)
  for the exact snapshots, scope and evidence.

- 2026-10-04: SCRIPT-01 command/startup/output batch verified. Do evaluates each
  argument once; bounded launch assembly supports long filenames and reserves
  child identifiers before ownership appears. Init can launch communicating
  children; startup argument storage retains module name plus 19 user arguments.
  GetOutput uses terminated bounded reads, dynamic extraction and an owned cache
  key, preserving existing `0 0` usage. Linux full gates pass 58/58; four BSD gates
  pass 47/47, plus 18 widget checks on each default server. Final whitespace-only
  formatting has focused follow-up coverage on all targets; 61 fingerprints
  match. Remaining interpreter work and unrun native sanitizer CI are explicit
  in [the report](../verification/VERIFICATION-2026-10-04-SCRIPT-INTERPRETER.md).

- 2026-10-04: Slate typography, density and secondary-surface polish complete.
  Comfortable remains default; persistent Compact spacing is selectable through
  Appearance and launcher actions. Commented shared tokens, bold headings,
  pressed/restore states, readable semantic feedback colors and a two-by-two
  pager are installed and documented. Twenty-eight policy checks and native
  window/density checks pass on all six targets. Both Linux architectures pass
  the full desktop and two-output Xorg regression. The optional AMD64 Picom
  preview was subsequently found unstable: XRender artifacts and a late abort
  were missed by the initial probe. Compositor liveness is now checked. See
  [theme polish verification](../verification/THEME-POLISH-VERIFICATION-2026-10-04.md).

- 2026-10-04: user chose a five-second default GetOutput deadline, with a
  configurable explicit override for slow theme commands. The deadline covers
  output collection and command completion; timeout output is discarded.
- 2026-10-04: native module startup, widget lookup and parser boundary checks
  implemented, with the approved GetOutput deadline and isolated process-group
  cleanup. Exact boundaries, injected descriptor failures, actual module exec
  closure and timeout recovery pass Linux 62/62 and BSD 51/51 full gates,
  staged installs and 22 actual-widget checks on each BSD default server.
  Seventy-nine source fingerprints match every final target. Results and
  retained initial fixture failures are recorded in
  [the follow-up report](../verification/VERIFICATION-2026-10-04-SCRIPT-BOUNDS.md). No native
  sanitizer result or whole-interpreter safety claim is made.

- 2026-10-04: SCRIPT-01 numeric/string repairs implemented: checked arithmetic,
  compatibility-preserving prefix conversion, owned hexadecimal padding,
  full length-framed Parse validation and safe substring extraction. For
  excludes its body pointer from numeric decoding, completes extreme inclusive
  bounds, and tolerates replacement of its variable by the body. Set/Key use
  checked byte append storage without a new ordinary-string cap.
- 2026-10-04: verification exposed frozen-overlay timestamp and executable-mode
  defects, plus Form's stale-output completion assertion. Final runners
  reconfigure, rebuild all overlaid sources, preserve source modes, and wait
  for fresh exact Form output. Historical Form assertions are superseded by
  [the numeric follow-up](../verification/VERIFICATION-2026-10-04-SCRIPT-VALUES.md).
- 2026-10-04: user approved ExecutionLimit 10000 work steps per top-level
  handler after discussion of the unmeasured 100000-step proposal, with a
  separate default RecursionLimit of 64. Configurable overrides, shared nested
  budgets, handler-only stop/recovery and retained completed side effects are
  implemented and verified. No wall-time or allocation bound is implied.


- 2026-10-04: final numeric/string gates pass Linux 63/63 (ARM64 GCC/Clang,
  AMD64 GCC), BSD 52/52 on four targets, staged installs, and 24 widget checks
  on every default BSD X server. All final archives match 82 source fingerprints
  and 1134 permission entries; complete overlay rebuild and corrected Form
  completion checks supersede earlier stale-object/output assertions. Native
  Linux sanitizer CI remains unrun. See the numeric follow-up report.

- 2026-10-04: Slate Appearance and live desktop review complete. Four native
  palette cards, saved first-frame selection, day/night and spacing/effect
  controls use FvwmButtons and the existing helper. Twelve original symbols
  yield 200 bundled PNG assets with text fallback and no new runtime library.
  Thirty-one policy checks and actual Appearance/density/window controls pass
  Linux, FreeBSD and OpenBSD on both architectures; both Linux full desktop and
  two-output gates also pass. Final source/asset fingerprints agree and staged
  installs contain the panel and all assets. Picom 12.5 legacy XRender aborts
  on native ARM64 as well as emulated AMD64. Modern XRender passes final
  liveness and supplies current pixels to the user-controlled noVNC review;
  headless GLX overlay capture can retain stale pixels. The optional profile
  uses modern XRender; no compositor is added to the default. The review remains
  live on host localhost:6080. See [the Appearance report](../verification/SLATE-APPEARANCE-VERIFICATION-2026-10-04.md)
  for initial input-test failures, component readiness, capture limits and scope.

- 2026-10-04: execution/nesting follow-up passes full Linux 65/65 and BSD 54/54
  gates, fresh installs, seven real-handler outcomes and 24 existing widget
  outcomes on every default BSD server. All seven final archives match 86
  source fingerprints and 1138 permission entries. The
  [execution report](../verification/VERIFICATION-2026-10-04-SCRIPT-EXECUTION.md) retains initial
  fixture failures and explains installation metadata comparison.
- 2026-10-05: user approved the [value storage defaults](../decisions/SCRIPT-VALUE-LIMITS-PROPOSAL.md):
  1 MiB per interpreted string and 32 MiB of stored constant/variable text,
  including names and terminators, with documented overrides. Implementation
  and final gates pass Linux 67/67 and BSD 56/56. Six storage, seven execution
  and 24 widget outcomes pass on every default BSD X server. All seven archives
  match 92 source fingerprints and 1142 permission entries; fresh installs pass.
  Refusal preserves prior values/accounting and later events can recover. This
  is not a whole-process cap. See the [storage report](../verification/VERIFICATION-2026-10-05-SCRIPT-STORAGE.md).
- Next SCRIPT-01 target: widget calculations. Source review finds unchecked
  endpoint subtraction/multiplication, equal-endpoint division in progress
  widgets, unchecked fallback endpoint addition and remaining atoi mutations.
  Reuse checked prefix-compatible parsing and explicit arithmetic policy; retain
  normal theme results. Legacy FIFO and large colorset policies remain open.

- 2026-10-04: expanded Slate's native Session menu with capability-aware
  sleep/hibernate/power controls, desktop maintenance, session information and
  shortcut help. Added action-specific confirmations with Return/Escape/pointer
  cancellation, bounded read-only service discovery and activation rechecks.
  No new desktop dependencies or core C changes. All six target platforms pass
  45 policy checks and the targeted real-X menu/forms gate; power cycles and
  authentication are explicitly outside the exercised scope. The existing live
  desktop has the new menu. See
  [session menu verification](../verification/SLATE-SESSION-MENU-VERIFICATION-2026-10-04.md).

- 2026-10-05: replaced Slate Session's cramped rows with a commented native
  FvwmButtons panel: generous margins/gutters, large original icon buttons,
  separate capability captions, live palette/availability updates, guarded
  Alt-letter input and a padded small-screen menu fallback. Existing safe
  confirmations and desktop tools remain available. No new dependency or core
  C change. All six targets pass 48 policy checks and targeted native-X Session
  coverage; the full ARM64 Linux desktop gate passes. AMD64 full retries failed
  in existing Appearance pointer checks; broader AMD64 status remains unverified.
  Actual power/authentication requests were not accepted. Native light/dark
  captures and live desktop review are ready. See
  [Session panel verification](../verification/SLATE-SESSION-PANEL-VERIFICATION-2026-10-05.md).

- 2026-10-05: user approved clamping indicator/thumb rendering while retaining
  exact stored values. Equal/inverted runtime ranges render empty/stationary;
  representable legacy startup corrections remain. Widget arithmetic follow-up
  is in progress, including signed-literal tag separation, checked mutations,
  MiniScroll wrap and scrollbar Return/release descriptor waits. Source review
  also finds MiniScroll busy-wait repeat delays and broader geometry/font
  arithmetic; those are not resolved by this batch.

- 2026-10-05: approved progress/scrollbar rendering and arithmetic follow-up is
  verified. Shared math preserves ordinary pointer rounding and stored values;
  private numeric tags carry the full signed range without overlapping function
  IDs. Checked mutation parsing, safe MiniScroll wrap, tiny fills and scrollbar
  Return/release waits are implemented. Full Linux 69/69 and BSD 58/58 gates pass,
  with eleven final widget outcomes on every default BSD X server. The final
  fixture-only assertions are repeated with verified unchanged production code
  and binary hashes; full-suite logs and original fixture artifacts are retained.
  All seven archives match 101 fingerprints and 1146 modes; fresh installs pass.
  Previous-widget controls distinguish the AMD64 equal-range exit from ARM64's
  continued instruction and failing endpoint pixels. See the
  [widget report](../verification/VERIFICATION-2026-10-05-SCRIPT-WIDGETS.md).
- Next SCRIPT-01 targets: remaining text/list widget indices and geometry/font
  arithmetic, MiniScroll busy-wait repeat delays and modal module servicing;
  then legacy FIFO processing and explicit large-colorset policy. Existing
  target/resource/FD/subprocess lifetime and native sanitizer items remain open.

- 2026-10-05: replaced MiniScroll and shared List/double-click busy waits with
  sleeping delays, preserving existing timing and callback order. Whole-delay
  monotonic accounting fixes the interruption assertion exposed on both FreeBSD
  architectures. Full final Linux 70/70 and BSD 59/59 gates pass; twelve widget
  outcomes pass on every default BSD X server. All seven archives match 105
  fingerprints/1149 modes and fresh staged code. The isolated prior-delay
  comparison records 0.26 CPU seconds for a short hold; final Linux ARM64 records
  zero scheduler CPU ticks. Failed initial checks/control construction and final
  correction provenance are retained. See the
  [delay report](../verification/VERIFICATION-2026-10-05-SCRIPT-DELAYS.md).
- Next compatibility decision: cancel MiniScroll's pending repeat immediately
  on release, potentially removing one SingleClic callback. Keep the first
  action and held-repeat cadence. Remaining widget and modal-service work stays
  open; ordinary event processing during holds is not implemented by this pass.

- 2026-10-05: user approved immediate MiniScroll release cancellation while
  retaining the first action and held-repeat cadence. Implementing shared
  cancellation-aware deadline waits, queued-release checks and held termination
  coverage. Focused delay policy checks pass; the first actual-X termination
  observer queried a disappearing window and is corrected to DestroyNotify.
  Initial failed artifacts are retained; final matrix verification is in progress.
- 2026-10-05: approved MiniScroll release cancellation completed and verified.
  All final Linux 70/70 and BSD 59/59 gates pass; sixteen widget outcomes pass
  under nested X and every default BSD X server. Fresh stages/source modes and
  current binary hashes match the final frozen source. A separate previous
  handler produces the fourth callback after release at three; production
  hashes remain unchanged. Initial BadWindow termination-observer failure is
  retained and corrected to DestroyNotify. See the
  [release report](../verification/VERIFICATION-2026-10-05-SCRIPT-RELEASE.md).
- Next compatibility decision: use sparse colorset storage to preserve large
  theme IDs, with a finite count of distinct sets. Recommend 4096 per process,
  including default zero, and a shared build-time override up to 65536. Source
  review confirms dense growth and core X/resource initialization through every
  preceding index. The manual explicitly permits large IDs. The
  [proposal](../decisions/COLORSET-STORAGE-PROPOSAL.md) bounds actual count instead of IDs;
  user approved 4096 distinct sets and the proposed override. Migration is
  starting after the release pass closes.
- 2026-10-05: sparse colorset/count candidate implemented after the approved
  4096 decision. Core and bundled modules use checked sparse storage, stable
  record addresses and ordered allocated-ID broadcasts. Native Linux ARM64 GCC
  focused checks pass 7/7, including six actual-X palette/capacity/theme cases.
  Pure storage policy passes Linux GCC/Clang and all four BSD architecture
  targets. Missing declarations and observer/saturation/source-isolation
  fixture errors are corrected; failed evidence is retained. Full candidate
  matrix and native Linux sanitizers remain unrun. See the
  [candidate report](../verification/VERIFICATION-2026-10-05-COLORSET-CANDIDATE.md).
- Compatibility decision approved (2026-10-05): a real-X previous-versus-sparse comparison
  demonstrates that an undefined module ID below a higher defined ID changes
  from implicit gray to a copy of set zero. User approved the consistent zero
  fallback for simplicity; themes depending on an implicit gap would define
  that set explicitly. This appearance change is separate from the approved
  count limit; both decisions are now approved. Final full gates are in progress.

- 2026-10-05: follow-up legacy FIFO source review identifies blocking operations
  outside the existing counted waits, incorrect descriptor/error progress and
  missing reply termination at the 32000-byte boundary. The concrete
  [FIFO proposal](../decisions/SCRIPT-FIFO-PROPOSAL.md) retains the helper protocol with
  validated endpoints, bounded transport and a configurable overall deadline.
  Default deadline decision is requested before implementation; colorset gates
  continue independently.

- 2026-10-05: sparse colorset migration completed with all seven final local
  Linux/BSD test/install gates (73 Linux / 62 BSD) and four default BSD servers.
  Seven palette outcomes include the user-approved zero clone; prior module
  outcomes remain passing. Actual configured limits 1/65536 pass policy/API
  tests and out-of-range settings are rejected. All final archives match the
  frozen source/mode manifests and fresh installations. Initial observer
  failure and corrected source delta are retained. Isolated snapshot guests
  are stopped; concurrent desktop guests and Linux containers are preserved.
  [Final report](../verification/VERIFICATION-2026-10-05-COLORSETS.md). Next implementation is
  legacy FIFO processing, pending its explicit default-deadline decision.

- 2026-10-05: user approved the five-second SendMsgAndGet overall deadline with
  a finite configurable override. Checked nonblocking FIFO transport, owned
  endpoint admission, atomic mode-2 sends and terminated bounded replies are
  implemented. All seven final local gates pass (75 Linux / 64 BSD), including
  ten FIFO outcomes and prior module regressions on every default BSD X server.
  Source/mode manifests and fresh installations match the tested binaries.
  Initial helper-barrier, stale-binary and platform-specific signal-fixture
  failures are preserved and explained in the [FIFO report](../verification/VERIFICATION-2026-10-05-SCRIPT-FIFO.md).
- Next SCRIPT-01 focus: TextField/List edits and indices, repeated text scans,
  allocation ownership and geometry/font arithmetic, before broader modal and
  resource lifetime work. Source review identifies direct title reallocations
  in TextField/InsertText and unchecked list geometry calculations; these have
  not been fixed or claimed safe by the FIFO pass. Native Linux sanitizer CI
  remains configured but unrun.

- 2026-10-05: backlog ordering reviewed against security, responsiveness,
  simplicity and FVWM compatibility. Completed checkpoints are separated;
  verification/image/lifetime work is explicit in the active queue. The FIFO
  checkpoint supersedes its stale pending handoff. Maintenance migration is
  P2; CI verification remains P1 with publishing ownership separate. The
  execution table governs the detailed roadmap; no runtime status changed.

- 2026-10-05: user questioned placement of the other thread's tool ports and
  cleanup. The prior blanket MAINT-02 downgrade is corrected: incremental
  candidate verification/adoption is P1 and starts after the next runtime
  checkpoint. Safe cleanup and utility fixtures can start early; parser/public
  API changes and predecessor removal retain their specific gates. No tool
  entry point or runtime code is changed by this scheduling correction.

- 2026-10-05: MAINT-02 adopts the documented build interface and shared manual
  list/extractor after real FVWM and Asciidoctor comparisons. The feature
  matrix repaired BSD ports gettext discovery and made minimal-profile checks
  reflect available features while retaining bounded ICCCM-name coverage.
  The tooling report owns final target evidence and qualification gaps. The
  flat website candidate is implemented/rendered; changing the public
  helper's overwrite contract requires the explicit compatibility decision.
  Other tool ports, metadata/protocol fixes and runtime cleanup remain open.

- 2026-10-05: build/manual adoption checkpoint finalized: all six recorded
  Linux/BSD profile matrices have identical old/new options and installed
  files; 25 tooling checks pass per target, with real manual comparisons and
  automatic manifest reconfiguration. Default BSD X passes 40 FIFO outcomes.
  Six evidence archives match 1,169 source hashes/modes; isolated snapshots
  are released. Linux AMD64 Go emulation/native CI/release limitations remain
  explicit. MAINT-02 stays partial pending the public website decision and
  remaining separately gated migrations.

- 2026-10-05: user deferred public website migration in favor of a complete
  static HTML5/CSS-only redesign and new AI-assisted distribution manuals
  using ASD-STE100. DOCS-01 records the brief for later requests. The old
  output proposal is retained without approval; its decision no longer blocks
  hardening, responsiveness or remaining tool adoption.

- 2026-10-05: TextField/List repairs are verified. Checked bounded locale
  walks and atomic title replacement remove unchecked text movement; selection
  ownership is explicit. Lists use wide viewport/thumb arithmetic, one initial
  option scan followed by sequential rows, omit invalid narrow geometry,
  allocate only exposed rows and release loaded fonts. Previous and candidate
  Linux ARM64 modules pass five ordinary behavior outcomes each. Full gates
  pass Linux ARM64 GCC/Clang and AMD64 GCC 77/77, and all four BSD targets
  66/66. Each staged default BSD server passes eight text/list and sixteen prior
  widget outcomes. Six archives match all 1173 source hashes/modes, and staged
  binaries match the exact expected Meson install transformation. Isolated
  snapshot guests are released. See the
  [text/list report](../verification/VERIFICATION-2026-10-05-SCRIPT-TEXT.md).
- Next compatibility choice: extend the existing configurable ValueLimit
  (1 MiB default) to interactive TextField titles. The approved interpreted
  storage scope excludes widgets; this new bound is not enabled. A specific
  user decision has been requested. The
  [proposal](../decisions/SCRIPT-TEXT-LIMIT-PROPOSAL.md) specifies whole-edit refusal with
  unchanged text/selection and continued shrinking. Broader widget memory,
  font-width complexity, Unicode and modal/descriptor work remain open.

- 2026-10-05: user approved the interactive ValueLimit extension. Shared checked
  editing now covers typing and both paste paths; refusal retains text, cursor,
  selection and viewport and sends no successful callback. Legacy ordinary
  typing callback order remains unchanged. Native default/override boundary
  checks and Linux real-module checks pass; full gates are running. Actual
  six-target package inventories have also been captured for LIB-02/LIB-07.

- 2026-10-05: interactive ValueLimit final gates pass 495 suite executions and
  128 installed default-BSD-X outcomes. Six archives match all 1173 hashes/modes
  and exact Meson-transformed install bytes. See the
  [limit report](../verification/VERIFICATION-2026-10-05-SCRIPT-TEXT-LIMIT.md). Next short package
  review has captured actual packages and available vendor fixes; an ordinary
  truncated PNG reproduces an abort in the unmodified shared loader. A scoped
  error-recovery/output-reset fix passes its Linux real-loader checks and is
  undergoing full gates under IMAGE-01/DATA-01. Snapshot guests remain owned by
  this continuation; no original guest or host package was modified.

- 2026-10-05: PNG error recovery and output reset are verified: seven full
  legs pass 495 executions; default BSD servers pass 188 installed outcomes,
  and three staged Linux cores pass 45 image checks. PNG-disabled Linux ARM64
  passes 45/45. Six archives match 1173 hashes/modes and expected install bytes.
  See the [PNG report](../verification/VERIFICATION-2026-10-05-PNG-RECOVERY.md). Signed OpenBSD
  snapshot updates and post-reboot qualification are underway; PNG package
  security qualification is separate from this recovery repair.

- 2026-10-05: dependency triage records exact six-target packages and vendor
  backports. All 30 signed OpenBSD snapshot updates were applied and both
  guests rebooted; ARM64 full/default-X revalidation passes, AMD64 runs next.
  The unapplied PNG security guard passes six isolated Meson cases and awaits
  explicit approval because it would refuse older unverified default packages.
  See the [audit](../DEPENDENCY-AUDIT-2026-10-05.md) and
  [proposal](../decisions/PNG-SECURITY-BASELINE-PROPOSAL.md).

- PNG follow-up source review identified callback registration before the
  application's jump destination was armed during construction. Registration
  now follows initialization, and native injected read/info allocation failures
  plus an error at callback installation pass on Linux ARM64. The new frozen
  source adds only this setup repair and native regression, excluding concurrent
  Meson/desktop work. Final follow-up gates are running before closure.

- 2026-10-05: the user approved requiring libpng 1.6.59 by default with an explicit verified-vendor-backport assertion. Production Meson and installation documentation apply that decision. Hash-verified private dependency profiles are being prepared; old unverified packages will not receive the assertion.

- 2026-10-05: PNG initialization follow-up is accepted: 502 full-suite executions, 188 BSD default-X outcomes and 45 staged Linux core checks; six archives match all 1174 source hashes/modes and staged install bytes. Both signed OpenBSD refresh profiles also pass (132 full tests, 94 default-X outcomes). Patched PNG policy qualification now runs as a separate frozen checkpoint.

- 2026-10-05: the approved patched PNG default is accepted on six platforms and the Linux Clang leg: 502 full tests, 188 BSD default-X outcomes and 45 staged Linux core checks. Four private upstream builds pass 36/36 each; Debian uses authenticated fixed PNG/XPM backports and OpenBSD AMD64 its existing 1.6.59 package. Exact loaded paths and all 1174 source hashes/modes are checked. See [baseline report](../verification/VERIFICATION-2026-10-05-PNG-BASELINE.md). Wrapper/profile cleanup is under separate focused qualification.

- 2026-10-05: PNG wrapper/profile cleanup accepted: 499-line header reduced to 71 lines; all modules compile on seven legs, four focused entries pass per leg, installed default/nested X checks pass and PNG-disabled tests pass 46/46. Six archives match 1175 source hashes/modes. [Cleanup report](../verification/VERIFICATION-2026-10-05-PNG-CLEANUP.md). Signed OpenBSD XPM source/release-set comparisons confirm its vendor fix on both architectures without a version-string assumption.

- 2026-10-05: subsequent IMAGE-01 acquisition review reproduces blocking image opening with an ordinary task-owned empty FIFO on the patched staged Linux ARM64 core. A two-second command-barrier timeout and `wait_for_partner` confirm the blocked open; bounded fixture cleanup completed. The [image input proposal](../decisions/IMAGE-INPUT-PROPOSAL.md) records the regular-file / 128 MiB source-limit compatibility decision, subsequently approved by the user. Earlier PNG baseline/cleanup gates remain accepted.

- Checkpoint cleanup: all four owned snapshot guests were shut down, only QEMU processes matching their saved exact argv were released, and exit was verified. Accepted source/dependency/runtime evidence is archived. Original guests and concurrent desktop work remain outside this task. The image-source contract is now approved; fresh decoder verification must restore the signed update/private dependency profiles.

- 2026-10-05: the user approved regular-file image inputs, the default 128 MiB
  source cap and a build-time override. The shared immutable reader is implemented
  and passes seven Meson compiler legs on all six targets, plus scoped local
  Linux ARM64 ASan/UBSan. All 1178 frozen source fingerprints match. It is not
  connected to production decoders yet; the original FIFO finding remains open.
  BSD socket errno fixture failures were corrected and retained. Adoption needs
  checked decoder/fallback handoffs and real-X/default-server gates. The separate
  [expanded-XPM/decompression defaults](../decisions/IMAGE-COMPRESSED-INPUT-PROPOSAL.md)
  were also approved: 128 MiB expanded XPM, five seconds and finite overrides. Decoder integration is proceeding. [Reader evidence](../verification/VERIFICATION-2026-10-05-IMAGE-INPUT-READER.md).

- 2026-10-05: checked primary-input integration now covers PNG, XPM, SVG,
  XBM and native/image cursors. Approved expanded-XPM/decompression defaults
  are 128 MiB and five seconds with finite Meson overrides. Initial gates found
  a BSD SIGCHLD notification issue (fixed) and an existing Xcursor-disabled
  mask cleanup error (fixed). Wide XBM file parsing remains compatible with
  Xlib; server pixmap limits are independent. Final source, full-suite,
  installed default-X and scoped local sanitizer qualification is in progress.

- 2026-10-05: primary-image/compressed-XPM production integration accepted:
  seven full compiler legs pass 537 executions, staged installed Linux passes
  192 image outcomes, and all four default BSD X servers pass 232 image plus
  40 FIFO outcomes. Optional profiles pass 12 focused entries; scoped local
  Clang ASan/UBSan with leak detection passes 4/4. All six archives match 1186
  source hashes/modes and all 98 installed native binaries match expected Meson
  output. Existing cursor ownership, opaque-mask cleanup, XPM storage and
  unsigned color packing are repaired. The final staged SVG secondary-FIFO wait
  remains reproduced and has a separately approved policy proposal. Native release
  CI and the unexplained intermediate FreeBSD interaction timing observation
  remain under VERIFY-01. [Image checkpoint](../verification/VERIFICATION-2026-10-05-IMAGE-INPUT.md).

- 2026-10-05: the user approved the SVG worker policy: five-second whole-operation deadline, 1024 MiB worker memory limit and finite overrides. Begin its bounded implementation/qualification batch; primary-image/XPM acceptance remains archived. All four prior task-owned snapshots have exited after evidence archival; original guests were preserved.

- 2026-10-06: user approved the [Script geometry policy](../decisions/SCRIPT-GEOMETRY-PROPOSAL.md): reject unrepresentable X11 sizes/coordinates, preserve previous runtime state, retain existing zero/omitted widget startup sizing. Implement after the current SVG qualification checkpoint.

- 2026-10-06: SVG isolation accepted with final 572 full-suite executions, 1199 hashes/modes, 105 installed C identities and all staged Linux/default-BSD-X outcomes. A new full-system Linux AMD64 QEMU profile verifies actual finite memory enforcement; a private init-backed ARM64 container avoids shared-fixture zombie exhaustion. PNG-signature fallback avoids useless worker starts, and the inherited Style * token leak is fixed. Parent synchronous waiting remains P1 responsiveness work. Continue the approved Script geometry contract.

- 2026-10-06: Script geometry and shared font/layout preparation are accepted: 586 full-suite executions, 1205 source hashes/modes, 105 staged C identities, 63 installed geometry outcomes, 224 prior widget/text-list outcomes, seven font pixel comparisons and three scoped local sanitizer checks. All four default BSD X drivers pass. Native Linux release sanitizer CI remains unrun. The next proposed font-shadow work default requires a compatibility decision; its bounded review and consumer ownership gates are recorded separately.

- 2026-10-06: shared font-shadow work accepted after the user approved 4096 positions with adjustability to 65536. Seven compiler legs pass 600 suite executions; 1209 hashes/modes and 105 staged identities match. Installed Linux/default BSD X passes 77 shared consumer, 63 geometry, 224 previous widget/text-list and 21 core font state outcomes. Five scoped local sanitizer and six limit-override checks pass. The next concrete decision is asynchronous core SVG completion; prior/absent-image behavior and owner-safe single-threaded commits are specified in its proposal. Native Linux release CI remains unrun.

- 2026-10-06: the user approved asynchronous core SVG completion, preserving previous usable images and existing absent-image first-load rendering. Start the owned nonblocking transport and audit colorset, decor, menu, icon and cursor owners before adoption. Decoder deadlines/memory bounds remain; no recursive command dispatch or new mandatory libraries.

- 2026-10-06: implemented dormant core image readiness/deadlines, nested and
  interactive transport-only servicing, owned X filters and parent-only shutdown.
  Added absent-picture rendering guards and immutable WindowList mini-icon
  snapshots. An ordinary opaque image confirmed a colorset shape duplicate
  release under ASan; cleanup now releases exactly one acquired reference.
  Eight distinct focused Linux entries, four scoped sanitizer entries and an
  early OpenBSD ARM64 readiness unit pass. Related owner adoption continues;
  production SVG is still synchronous and the extensive matrix stays deferred
  to combined activation. [Focused report](../verification/VERIFICATION-2026-10-06-SVG-CORE-ADAPTER.md).

- 2026-10-06: continued the same focused batch with mini-icon preparation before
  old-reference release. Pending replacements retain an immutable backing and
  are not broadcast early. Real module packets confirm three unchanged-style
  reloads keep the same pixmap; normal and scoped sanitizer owner fixtures pass.
  This does not activate asynchronous loading or complete icon callback routing.

- 2026-10-06: the user approved the simpler deferred cursor bitmap fallback. Colorset shape copies were replaced with retained immutable backing; shared masks and delayed cleanup pass 5 focused normal and 5 scoped sanitizer checks. The mixed Xcursor-enabled/XRender-disabled profile passes 2 cursor entries. Actual 24/8-bit Average controls show white for opaque red PNG/blue deferred images and blue for a masked blue image; the [bounded source-RGB proposal](../decisions/COLORSET-AVERAGE-PROPOSAL.md) was approved by the user; implementation is in progress. Production activation and the combined matrix remain pending.

- 2026-10-06: approved decoded-RGB image averages are implemented for ordinary and deferred file-backed color pictures. Shared immutable summaries remove file-image Average readback/color-query loops and pass 16 focused normal and 16 scoped local sanitizer checks; [exact checkpoint](../verification/VERIFICATION-2026-10-06-COLORSET-AVERAGE.md). Derived tint/background acknowledgement and combined qualification remain pending.

- 2026-10-06: colorset extent storage was corrected after a valid 4096×2 image reproduced a zero-width packet. The [geometry/effect checkpoint](../verification/VERIFICATION-2026-10-06-COLORSET-GEOMETRY.md) passes 5 normal/5 scoped sanitizer/5 software-profile checks. A subsequent numeric-wrap regression is fixed by checked parsing before allocation/mutation; [packet checkpoint](../verification/VERIFICATION-2026-10-06-COLORSET-PACKET.md) passes 3/3/3 focused checks. Independent tint/alpha controls show backend/palette differences; the [bounded effect preparation proposal](../decisions/COLORSET-EFFECTS-PROPOSAL.md) preserves them and is implemented with 62 focused Linux/BSD/optional/sanitizer executions passing. [Effects report](../verification/VERIFICATION-2026-10-06-COLORSET-EFFECTS.md). Combined qualification and activation remain pending.

- 2026-10-06: approved colorset effect preparation is implemented in the dormant
  core adapter. The one active worker supports bounded server-RGB16 software
  effects even without SVG; hardware and simple copies use private acknowledged
  resources. Exact source/color references and cancelled-batch revision contexts
  remain valid through actual child/binding retirement. Atomic publication,
  refusal/recovery, first-load absence, cached/shared sources, input/timers and
  Quit pass 62 focused executions across normal/software/SVG-disabled/scoped
  sanitizer Linux and early native FreeBSD/OpenBSD ARM64. [Exact checkpoint](../verification/VERIFICATION-2026-10-06-COLORSET-EFFECTS.md).
  Production activation and the combined six-target/install/default-X gates
  remain pending; the extensive matrix was not repeated per story.

- 2026-10-06: normal core startup now enables the image scheduler before defaults and user configuration; unbound owners refuse publication with a diagnostic. A shared colorset predicate preserves depth-one bitmap rendering. Eleven focused Linux checks pass, including normal startup/restart at 24/8 bits and all affected file/menu/decor/colorset owner regressions. The combined 1261-file image activation matrix is running; qualification remains pending. [Activation report](../verification/VERIFICATION-2026-10-06-IMAGE-ACTIVATION.md).

- 2026-10-06: the next INPUT-01 baseline confirms that Escape with Mouse 1 still held stalls scheduled safe timer/module Echo until release, while the enclosing function correctly remains gated. A 0.603-second local observation consumed 0.08 WM CPU seconds. The [button-release proposal](../decisions/BUTTON-RELEASE-SERVICE-PROPOSAL.md) reuses the existing audited pump and defines 20-ms pointer fallback/wait-cursor timing; the user approved bounded servicing and 20-ms timing. Implementation follows the image checkpoint. No production change is included in the separately frozen image checkpoint.

- 2026-10-06: combined asynchronous image activation is accepted locally: eight compiler legs / 908 qualified entries, 120 staged identities, 52 default-BSD-X driver invocations, 118/101 optional entries and 30 unique scoped sanitizer checks. All 1261 source hashes/modes match. Fixture-only repairs retain failed-run provenance and unchanged production sources. Native release CI and physical coverage remain separate. Approved INPUT-01 common release servicing is implemented and entering focused checks. [Activation evidence](../verification/VERIFICATION-2026-10-06-IMAGE-ACTIVATION.md).

- 2026-10-06: approved common button-release batch implemented: checked physical masks, 20-ms monotonic timing, finite shared readiness and bounded event servicing. Focused policy/original interaction/Escape-to-release/common-caller checks pass, including deferred image ownership and shutdown. The 1262-file combined checkpoint is running; qualification remains pending. [Report](../verification/VERIFICATION-2026-10-06-BUTTON-RELEASE.md).

- 2026-10-06: a separate read-only INPUT-01 baseline confirms active interactive Scroll stalls a scheduled safe timer and independent module Echo until Escape, while the newly implemented common final release wait services them and retains physical-release continuation order. Bounded active viewport service is proposed in the [viewport decision](../decisions/VIEWPORT-INTERACTION-SERVICE-PROPOSAL.md); no production change is included in current qualification.

- 2026-10-06: the user approved bounded audited service during active interactive Scroll, 100-ms finite readiness, 32-event motion coalescing and termination cancellation. This subsequent INPUT-01 batch is separate from the frozen common-release qualification. [Viewport contract](../decisions/VIEWPORT-INTERACTION-SERVICE-PROPOSAL.md).

- 2026-10-06: approved active viewport batch implemented: finite shared readiness/cancellation, bounded motion coalescing, audited service and checked button masks shared with Move/Resize. Eight focused Linux entries pass, including real viewport coordinates, keyboard/physical release, deferred actual RandR topology and client mapping, producer/timer barriers and image transport/deadline/shutdown. The separate 1263-file checkpoint is frozen; full qualification pending. [Report](../verification/VERIFICATION-2026-10-06-VIEWPORT-SERVICE.md).

- 2026-10-06: read-only STACK-02 reproduction now verifies parent/child/grandchild actual layer values through command expansion and real root stack order. All three change to 6/2/4 with stable relative order; children retain stale ABOVE/BELOW properties because the affected-window loop updates only the outer parent. Baseline source/evidence is under `builddir/codex-2026-10-06/viewport-service/`; production stacking remains unchanged and outside the frozen INPUT-01 checkpoint.

- 2026-10-06: common button-release checkpoint locally accepted: 924 entries across eight compiler profiles, 120 staged code identities, 20 installed default-BSD-X driver invocations, optional 120/102 entries and five scoped Clang ASan/UBSan entries. Seven evidence archives validate exact 1262 source hashes/modes and archive integrity. The OpenBSD ARM64 missing private-runtime-path attempt is preserved and its unchanged-source rerun passes. [Report](../verification/VERIFICATION-2026-10-06-BUTTON-RELEASE.md).

- 2026-10-06: the next read-only INPUT-01 baseline confirms active Popup stalls safe timers and independent module commands until Escape; common final release servicing then works. A bounded active-menu proposal includes finite readiness, 32-event motion fairness and monotonic submenu ticks so descriptor wakeups cannot accelerate configured delays. Explicit timing/active-owner decision pending; no menu production change is in the frozen viewport checkpoint. [Proposal](../decisions/MENU-INTERACTION-SERVICE-PROPOSAL.md).

- 2026-10-06: the user approved bounded active menu servicing, finite 100-ms readiness, 32-event motion batches and monotonic submenu timing preserving configured delays and physical-release continuation. Implementation belongs to the next INPUT-01 batch, separate from frozen viewport qualification. [Contract](../decisions/MENU-INTERACTION-SERVICE-PROPOSAL.md).

- 2026-10-06: active viewport checkpoint locally accepted with exact frozen source and retained OpenBSD affected-rerun provenance. Approved active-menu contract now has eight focused policy/actual-X passes; independent frozen qualification is running. See the viewport report and menu decision.

- 2026-10-06: STACK-02 per-window publication and QUEUE-01 explicit FIFO transfer have focused actual-core/native passes. OUTPUT-01 finite asynchronous bounds were approved and implemented; controlled/real-pipe framing, continuation and death-row checks pass. One combined checkpoint remains pending; see [development report](../verification/VERIFICATION-2026-10-06-FIFO-STACK-OUTPUT.md).

- 2026-10-06: independent DATA-01 child-list ownership repair passes focused Linux/FreeBSD/OpenBSD ARM64 and leak-enabled scoped sanitizers; next-batch qualification pending. A bounded actual-core baseline reproduces synchronous ModuleTimeout extension by harmless command activity; OUTPUT-02 proposes one monotonic total handshake deadline with the existing default/override and requires a compatibility decision. Current frozen FIFO/stack/output production scope is unchanged.

- 2026-10-06: QUEUE-01 / STACK-02 / OUTPUT-01 combined checkpoint locally accepted: 1008 entries across eight Linux/BSD compiler profiles, 120 staged binary identities, 24 default-BSD-X drivers, optional 131/111 entries and ten scoped sanitizer checks. All seven archives validate exact 1271 source hashes/modes and integrity. Initial BSD fixture-only SIGCHLD failures and all affected reruns are retained; production code is unchanged between initial/final snapshots. Native release CI remains unrun. Independent tree-query repair has focused coverage; OUTPUT-02’s total synchronous deadline requires the pending compatibility decision. [Report](../verification/VERIFICATION-2026-10-06-FIFO-STACK-OUTPUT.md).

- 2026-10-07: OUTPUT-02 total synchronous deadline approved with the existing 30-second default and positive override. Implementation/focused qualification underway; the accepted FIFO/stack/asynchronous-output checkpoint remains historical evidence.

- 2026-10-07: OUTPUT-02/DATA-01 combined checkpoint accepted locally: 1024 entries/eight compiler profiles, 120 staged identities, 28 default-BSD-X driver invocations, optional 133/113 and twelve scoped sanitizer checks. Seven evidence archives validate exact 1274 source hashes/modes and complete payloads. Native release CI remains open. STACK-01 indexed lookup has separate focused coverage; OUTPUT-03 startup default awaits the explicit decision. [Report](../verification/VERIFICATION-2026-10-07-MODULE-SYNC-TREE.md).

- 2026-10-07: user approved OUTPUT-03’s finite ModuleSynchronous startup default and asynchronous continuation contract. Implementation and focused verification are in progress for the combined STACK-01 checkpoint.

- 2026-10-07: user approved U+FFFD replacement of invalid UTF-8 bytes at JSON output, preserving valid UTF-8 and original FVWM/native bytes. LIB-01 implementation and combined qualification follow the startup/identity checkpoint.

- 2026-10-07: OUTPUT-03/STACK-01 indexed identity checkpoint accepted locally from the exact 1279-file snapshot: 1040 standard entries, 120 installed identities, 36 default BSD X invocations, optional 135/115 and fourteen scoped sanitizers. OpenBSD server/disk failure retained; affected rerun passed without a WM change. Native release CI remains open. [Report](../verification/VERIFICATION-2026-10-07-STARTUP-IDENTITY.md).

- 2026-10-07: LIB-01 vendor/numeric/UTF-8/checked-print checkpoint accepted locally from the exact 1282-file snapshot: 1056 standard entries/eight profiles, 120 installed identities, 40 default BSD X invocations, optional 137/117 and sixteen scoped sanitizers. Original/native text stays unchanged; native release CI remains open. [Report](../verification/VERIFICATION-2026-10-07-JSON-BOUNDARY.md).

- 2026-10-07: the user approved bounded synchronous expose delivery and 32-record queued snapshots. The corrected routing/merging and related first-icon WM_STATE publication have focused Linux pixel/core coverage and 21 scoped sanitizer passes. The exact 1291-file combined atom/expose/icon checkpoint is running; qualification remains pending. [Report](../verification/VERIFICATION-2026-10-07-ATOM-EXPOSE.md).

- 2026-10-07: a separate finite STACK-01 control confirms Layer parent traversal repeats a two-window cycle until the fixture resets its own hints. A private constant-space detector preserves acyclic lookup counts and passes pure/actual-core checks. Production stacking is unchanged; [fallback proposal](../decisions/TRANSIENT-PARENT-CYCLE-PROPOSAL.md) awaits the compatibility choice. Current atom/expose qualification remains independent.

- 2026-10-07: the atom/expose/icon checkpoint is locally accepted: eight compiler profiles/1096 standard entries, 120 installed identities, 52 default BSD X invocations, optional 142/122 and 21 scoped sanitizers. All seven evidence archives validate complete payloads and exact 1291 source hashes/modes. Native release CI remains separate. The subsequent Layer cycle fallback is a private candidate awaiting its decision, outside this qualified source. [Report](../verification/VERIFICATION-2026-10-07-ATOM-EXPOSE.md).

- 2026-10-07: user approved STACK-01’s originally invoked window fallback for cyclic Layer parent chains. The reviewed operation-local guard is activated; focused acceptance is in progress, with full qualification deferred to the next coherent stacking/query batch.

- 2026-10-07: user approved invoked-window fallback for cyclic Raise/Lower/RestackTransients redirection. Four related stories are activated: Layer guard, finite hint-cycle rejection, highest-override query reduction and other redirection guards. Eight focused Linux checks pass. The 1301-file combined checkpoint is frozen and running; full qualification remains pending until evidence validation.

- 2026-10-07: STACK-01/XIO-01 parent/query checkpoint is locally qualified: eight profiles/1144 entries, 120 installed identities, 72 default BSD X invocations, optional 148/128 and 27 scoped sanitizers. Seven complete archives match 1301 hashes/modes. OpenBSD AMD64 endpoint-readiness failure and one affected unchanged rerun are retained; native release CI remains separate. [Report](../verification/VERIFICATION-2026-10-07-STACK-PARENT-QUERY.md). Subsequent transient rank/layer arithmetic work is outside this snapshot.

- 2026-10-07: next STACK-01/DATA-01 arithmetic pass confirms signed transient-rank overflow in a finite 10,739-record actual-core control and absolute/relative Layer overflow in two real-window controls. Wider internal rank storage passes five focused Linux checks; valid maximum-layer placement is being repaired independently. Relative positive overflow needs an explicit retain-previous-state versus clamp choice. [Proposal](../decisions/LAYER-ARITHMETIC-PROPOSAL.md). No next-batch code is covered by the 1301-file qualification.

- 2026-10-07: STACK-01/DATA-01 wider rank and valid maximum-layer insertion pass six focused Linux checks plus the same six scoped Clang ASan/UBSan checks from the exact 1304-file source. Complete archive fingerprints/compiled identities validate. Relative-overflow refusal has passing private real-window checks; production activation awaits the user choice. Full next-batch Linux/BSD/default-server qualification and accumulated rank/reset/traversal work remain open. [Focused report](../verification/VERIFICATION-2026-10-07-STACK-ARITHMETIC.md).

- 2026-10-07: user approved relative Layer overflow refusal with previous layer and stack order retained. The private checked-addition candidate and its real-window regression are activated; maximum absolute layer and negative-to-zero behavior stay supported. Production focused checks and combined arithmetic qualification follow.

- 2026-10-07: four-story STACK-01/DATA-01 arithmetic batch is frozen at 1306 files after focused acceptance: wider rank, valid maximum-layer insertion, approved relative-overflow refusal and checked retained-rank sums. The repeated-rank control confirms widening alone was insufficient; shared arithmetic preserves representable values and stable endpoint ties. Combined eight-profile/default-BSD-X/install/optional/scoped-sanitizer qualification is running. Private stable-sort measurements are separate from the frozen source.

- 2026-10-07: STACK-01 stable ring sorting is implemented outside the frozen arithmetic checkpoint. Iterative stable merging preserves exact ties/links with no allocation or recursion and a linear sorted fast path. The 2048-record ascending comparison control falls from 4,190,209 to 11,265. Seven focused normal and seven scoped sanitizer checks, both private old/new 70-ring controls and early FreeBSD/OpenBSD ARM64 policy checks pass. Exact 1309-file/compiled/native evidence is retained; full qualification waits for the coherent traversal batch. [Report](../verification/VERIFICATION-2026-10-07-STACK-SORT.md).

- 2026-10-07: STACK-01/DATA-01 arithmetic checkpoint is locally qualified: 1168 entries/eight profiles, 120 installed identities, 80 BSD default-X driver invocations, optional 151/131 and 30 scoped sanitizers. Seven complete evidence archives match 1306 source hashes/modes and payload EOF. No production change or affected rerun was needed in the combined gates. Native release CI remains separate. [Report](../verification/VERIFICATION-2026-10-07-STACK-ARITHMETIC.md).

- 2026-10-07: three-story STACK-01/DEAD-01 batch is frozen at 1314 files: stable sort, parent-only worklist closure and seven proven inactive functions. Nine focused normal and nine scoped sanitizer checks pass; early BSD ARM64 pure checks pass. Reverse 2048 closure changes from 2048 full scans to two scans plus measured worklist operations; cached layer/group/failure behavior is covered. The native runner label overstated graph combinations as 640; actual unit loops cover 320 plus allocation refusal/retry. Full combined qualification is running. [Report](../verification/VERIFICATION-2026-10-07-STACK-TRAVERSAL.md).

- 2026-10-07: a finite actual-core 4096-parent Raise passes at the default stack but fails at a deliberately constrained 128 KiB; ASan confirms parent-recursion stack overflow. A private constant-stack candidate passes default/constrained Linux normal/scoped sanitizer and native FreeBSD/OpenBSD ARM64 controls, deep cycle/style/ring checks and forced storage refusal for all three operations. Production remains the independently qualified traversal source. The new deeper-storage allocation-failure target needs its separate explicit decision; [proposal](../decisions/PARENT-WALK-STORAGE-PROPOSAL.md) and [review](../verification/VERIFICATION-2026-10-07-PARENT-DEPTH.md).

- 2026-10-07: three-story STACK-01/DEAD-01 traversal checkpoint is locally qualified: 1192 entries/eight profiles, 120 installed identities, 84 default BSD X driver invocations, optional 154/134 and 33 scoped sanitizers. Seven complete archives match exact 1314 source hashes/modes, registered tests, installed bytes and payload EOF. No production change or affected rerun was needed. Native release CI remains open. The separate private iterative parent candidate awaits its storage-failure decision. [Report](../verification/VERIFICATION-2026-10-07-STACK-TRAVERSAL.md).

- 2026-10-07: user approved the invoked-window fallback when deep parent-walk storage cannot be allocated. STACK-01 production adoption now separates operation-local parent preparation from X work, removes recursive ancestry descent, and adds pure ownership/failure coverage. Full qualification remains pending for this source.

- 2026-10-07: user clarified that the intended compatibility requirement is existing FVWM configuration files only. The active contract and COMPAT-01 now preserve syntax and useful configured command/binding/function/theme behavior, without blanket internal API, module ABI, exact rendering or incidental legacy-behavior preservation. Shipped consumers still change together; safety, platform qualification, product scope and the approved Perl exception remain separate. Open compatibility-only work needs bounded owner review before any schedule reduction is claimed. [Decision](../decisions/CONFIG-COMPATIBILITY-SCOPE-2026-10-07.md).

- 2026-10-07: the next STACK-01 actual-core count control finds iconified-parent Layer overcount: three moved records with one/two parent icon windows submit six/nine slots although only four/five are populated. A deterministic zero-filled allocation control suppresses invalid baseline X requests; no desktop compromise is claimed. Correction and initialized-list ownership checks are the next coherent batch, separate from the frozen parent-continuation gates.

- 2026-10-07: next three-story STACK-01 initialized-list batch is implemented: selected-record icon counts, populated-prefix XRestack submission, authoritative ring resynchronization and shared checked packing. Ten focused normal/scoped sanitizer checks and both native BSD ARM64 pure/36-case actual-core groups pass. The separate 1323-file source awaits combined qualification. [Report](../verification/VERIFICATION-2026-10-07-STACK-WINDOW-LIST.md).

- 2026-10-07: approved parent continuation is locally qualified from exact 1319 files: 1208 entries/eight profiles, 120 staged identities, 88 default BSD X invocations, optional 156/136 and 35 scoped sanitizers. Seven complete archives validate hashes/modes, registered tests, installed bytes and EOF. OpenBSD AMD64 fake-command harness passed with a finite 60-second outer allowance after two retained 30-second timeouts; internal deadlines/source stayed unchanged. Native release CI remains open. [Report](../verification/VERIFICATION-2026-10-07-PARENT-CONTINUATION.md).

- 2026-10-07: finite Layer restack-storage refusal currently exits the core via its fatal allocator. A private preflight candidate preserves public and scratch state, real-server order and successful retry, while retaining all 36 ordinary stacking controls in normal/scoped sanitizers. Its separate failure contract needs an explicit decision; production stays unchanged. [Proposal](../decisions/LAYER-RESTACK-STORAGE-PROPOSAL.md).

- 2026-10-07: user approved Layer restack-storage refusal with existing state preserved and the WM kept running. Explicit operation-local prepare/finish ownership is activated before scratch planning/publication. Seven pure and twelve actual-core tests pass in normal/scoped sanitizers, plus native BSD ARM64 buffer/twelve-case groups. The separate 1328-file production snapshot awaits combined qualification. [Report](../verification/VERIFICATION-2026-10-07-LAYER-STORAGE.md).

- 2026-10-07: the initialized-list checkpoint is locally qualified from exactly 1323 files: 1224 entries/eight compiler profiles, 120 staged identities, 92 default BSD X invocations, optional 158/138 and 37 scoped sanitizers. Seven final archives validate hashes/modes, complete payloads and registered tests. The parent man paragraph reflow restores the 101 baseline mandoc diagnostics. Native release CI remains separate; approved Layer storage qualification uses a distinct snapshot. [Report](../verification/VERIFICATION-2026-10-07-STACK-WINDOW-LIST.md).

- 2026-10-07: the next STACK-01 storage owner is optional RaiseOverUnmanaged correction. A finite actual-core eight-byte refusal exits the baseline; a private candidate skips only the extra correction, preserves completed managed work/server order and permits retry. Normal/scoped sanitizer and ordinary real-client popup/focus checks pass. Production is unchanged; a separate failure decision is proposed after current Layer qualification. [Proposal](../decisions/OVERRIDE-RESTACK-STORAGE-PROPOSAL.md).

- 2026-10-07: Layer qualification’s OpenBSD AMD64 ordinary gate records one existing menu-image release failure (147/148 passed). Original logs/artifacts are retained; three affected-only reruns pass with exact source and original five-second inner deadline unchanged. No production/fixture repair or UI timeout extension is made. Interaction/harness cause remains unestablished and queued for INPUT-01 follow-up; accepted entries must validate the raw replacement. [Layer report](../verification/VERIFICATION-2026-10-07-LAYER-STORAGE.md).

- 2026-10-07: Linux AMD64 Clang Layer profile records one harness self-test fake-X display readiness failure (160/161 passed; all WM integration cases passed). Three unchanged affected reruns and staged install identities pass; the initial two-second-deadline failure remains archived. Final validation must check the exact raw replacement. RaiseOverUnmanaged’s separate reviewed failure decision is now pending while Layer evidence validation finishes.

- 2026-10-07: approved Layer storage ownership/refusal is locally qualified from 1328 files: 1240 accepted standard entries/eight profiles, 120 staged identities, 96 default BSD X invocations, optional 160/140 and 39 scoped sanitizers. Seven archives validate compressed EOF/CRC, full payloads, exact hashes/modes, registered tests, installed bytes and two exact affected replacements. The OpenBSD menu-release and Linux fake-X readiness initial failures each have three unchanged affected passes; cause remains unestablished, source/deadlines unchanged. Native release CI/physical checks remain separate. Next concrete decision: optional RaiseOverUnmanaged storage refusal. [Layer report](../verification/VERIFICATION-2026-10-07-LAYER-STORAGE.md).

- 2026-10-07: user reiterated that compatibility stops apply only to existing configuration files/format, not internal/runtime behavior. The prior RaiseOverUnmanaged allocation-failure approval hold was overbroad and is withdrawn. Main guides/workflow now make the boundary explicit; the reviewed correction proceeds with affected tests because no configuration edit/migration is required. Historical approvals/reports remain evidence of their original scope.

- 2026-10-07: configuration-only compatibility is applied to RaiseOverUnmanaged storage handling: no configuration names, syntax or arguments change, so no approval hold applies. Shared checked prefix construction and explicit correction-array ownership are implemented. Seven pure/thirteen actual-core tests pass in normal/scoped sanitizers, plus native BSD ARM64 unit/four-case controls; exact 1330-file source awaits the next combined storage checkpoint. [Report](../verification/VERIFICATION-2026-10-07-OVERRIDE-STORAGE.md).

- 2026-10-07: STACK-01 storage batch extends qualified Layer through twelve owned paths: checked unmanaged buffer, allocation-free 64-XID ordinary/full-resync batches and shared bottom-sibling selection. A 22-record Lower control reproduces suppressed-icon anchoring above unrelated frames in both old/new pre-fix cores; repaired controls pass. Seven pure/fourteen actual-core checks pass normal/scoped sanitizers, plus both native BSD ARM64 policy/twenty-case controls. Frozen 1332-file combined gates are running; no configuration edit/migration or approval hold applies. [Report](../verification/VERIFICATION-2026-10-07-STACK-BATCH.md).

- 2026-10-07: the next STACK-01/DEAD-01 source is separate from frozen storage qualification. Group-aware Iconify/Deiconify without usable hints now shares the existing parent worklist: private reverse-2048 control falls from 4,194,304 to 4096 membership tests, preserving marks/ranks and ordered real-group behavior. Normal/scoped focused 7+14 checks and both native BSD ARM64 policy/core controls pass. Eighteen pure eligibility cases and twenty extra group-aware closure/refusal cases are permanent. Six-target compile/link review establishes the empty template and legacy formatting source are unbuilt and system formatters supply active calls; both sources are removed, with config declarations retained. Exact 1330-file source awaits the next coherent combined checkpoint. [Report](../verification/VERIFICATION-2026-10-07-STACK-GROUP-CLEANUP.md).

- 2026-10-07: STACK-01 storage checkpoint is locally qualified from the exact 1332-file source: 1256 standard entries/eight compiler profiles, 120 installed identities, 104 default BSD X driver invocations, optional 162/142 and 41 scoped sanitizers. Seven complete archives validate source hashes/modes, registered tests, installed bytes and payload EOF. No combined-gate production change or affected rerun was needed. Manual rendering retains the preceding 101 baseline diagnostics. Group cleanup and callback ownership remain outside this checkpoint. [Report](../verification/VERIFICATION-2026-10-07-STACK-BATCH.md).

- 2026-10-07: STACK-01 callback control reproduces root/wrong records when synchronous delivery runs Lower during a multi-part live-ring broadcast. Owned numeric snapshots preserve original packet records; a final outer-boundary current-ring repair prevents stale tail ordering. Eight pure/eighteen actual-core checks pass normal/scoped sanitizers, plus native BSD ARM64 unit/21-case controls. Frozen 1335-file group/cleanup/publication gates are running, separate from qualified 1332-file storage. No configuration migration or approval hold applies. [Report](../verification/VERIFICATION-2026-10-07-RESTACK-PUBLICATION.md).

- 2026-10-07: STACK-01 actual-window lifecycle control confirms a stale target reference after callback retirement. Captured client/record identity guards use the existing authoritative lookup; parent continuations return captured IDs and skip retired frames while allowing survivors to finish. Final normal 8+19 checks and native BSD ARM64 unit/seven-case controls pass; private candidate sanitizer cases pass. Final permanent sanitizer and next coherent combined qualification remain pending. Exact 1337-file source is outside frozen 1335-file publication gates. [Report](../verification/VERIFICATION-2026-10-07-STACK-RETIREMENT.md).

- 2026-10-07: the final 1337-file retirement source passes eight pure and nineteen actual-core checks in both normal/scoped sanitizer profiles, plus native BSD ARM64 unit/seven-case controls. Four complete focused/private archives validate hashes/modes/EOF. Full qualification remains deferred to the next related ownership batch.

- 2026-10-07: module output admission now refuses unavailable packet, queue-node or deferred configure storage without exiting the core. Only that producer is retired; unowned reservations are released and pinned prior records survive until cleanup. Final normal/scoped sanitizer profiles each pass 11 pure + 20 actual-core tests; both native BSD ARM64 overlays pass queue units and six empty/populated-owner cases. Exact 1339-file source remains outside the preceding 1335-file qualification. Initial overlay unit linker errors are preserved. [Report](../verification/VERIFICATION-2026-10-07-MODULE-ALLOCATION.md).

- 2026-10-07: group/cleanup/callback publication is locally qualified from the exact 1335-file source: 1272 accepted entries/eight profiles, 120 installed identities, 108 default BSD X drivers, optional 164/144 and 43 scoped sanitizers. Seven archives validate hashes/modes, registered identities, installed bytes and complete EOF. OpenBSD AMD64 initial spawn-stall/image results and three unchanged affected reruns are retained and exactly validated; cause remains unestablished. Retirement/module allocation work remains a separate next batch. [Report](../verification/VERIFICATION-2026-10-07-RESTACK-PUBLICATION.md).

- 2026-10-07: module retirement now relinks its existing list record with zero allocation, and incoming command storage refusal returns the existing producer error without dropping prior input ownership. Prior-source normal/scoped controls reproduce both exits; repaired 11+20 focused profiles and native BSD ARM64 queue/runtime units plus six core cases pass. The related stacking/module lifecycle batch is frozen from 1339 files through fifteen owned paths from qualified publication; one combined matrix is running. [Report](../verification/VERIFICATION-2026-10-07-MODULE-LIFECYCLE.md).

- 2026-10-07: bounded pinned-producer control confirms an iterator can visit a retired future producer and skip a survivor. Cleanup holds and separate death-row links preserve continuation, skip retired members and keep new registrations outside the current traversal; all five early-exit owners finish explicitly. Final normal/scoped 11+21 checks pass, with pure/nested and actual BroadcastPacket/real-pipe controls. Native complete-header overlays are running; initial header-selection compile errors are retained. Exact 1341-file source is outside frozen 1339-file lifecycle gates. [Report](../verification/VERIFICATION-2026-10-07-MODULE-ITERATION.md).

- 2026-10-07: final 1341-file module iterator source passes 11 pure + 21 actual-core tests in normal/scoped profiles and native BSD ARM64 runtime/two-case broadcast controls. Four complete archives validate hashes/modes/EOF. All iterator-allocating core owners compile against the new complete header; initial overlay header-selection errors remain archived. This source is still outside the frozen lifecycle matrix.

- 2026-10-07: packet construction now accounts for the existing header/capacity and uses the builder’s actual delivery length. Named notification construction removes four temporary allocation/free pairs per four-sender group and bounds name scanning/copying, retaining fields, padding and truncation. Final normal/scoped 11+22 profiles and native BSD ARM64 runtime/packet controls pass; ordinary-name baseline matches payloads with four allocations instead of zero. Exact 1343-file source is outside frozen lifecycle qualification. Structured configure packet packing remains a separate audit item. [Report](../verification/VERIFICATION-2026-10-07-MODULE-PACKETS.md).

- 2026-10-07: structured configure fields now share a pure bounded packer with aligned native-word storage, explicit variadic pointer types and byte-copy scalar/raw handling. Incomplete fields refuse the whole message. Final normal/scoped 12+22 profiles and native BSD ARM64 field/runtime/packet controls pass; three complete archives validate hashes/modes/EOF. Exact 1346-file source remains outside frozen lifecycle gates. Exact consumer-layout review found a separate incorrect configure window identifier; its correction and bounded regression are underway. [Field report](../verification/VERIFICATION-2026-10-07-MODULE-FIELDS.md).

- 2026-10-07: configure packet identity now carries the managed record rather than a temporary local address. Direct/broadcast payloads match the shipped consumer structure, including signed geometry, native endpoints, shorts, flags/actions and initialized padding. Prior-source normal/scoped controls isolate the identity difference while all other fields match. Final 12+22 normal/scoped profiles and both native BSD ARM64 field/runtime/expanded-packet overlays pass; four complete archives validate hashes/modes/EOF. Exact 1346-file source will join iterator and packet construction in one combined checkpoint. [Configure report](../verification/VERIFICATION-2026-10-07-MODULE-CONFIGURE.md).

- 2026-10-07: combined stacking/module lifecycle is locally qualified from exact 1339 files: 1288 standard entries/eight profiles, 120 installed identities, 116 default BSD X drivers, optional 166/146 and 45 scoped sanitizer checks. Seven complete archives validate hashes/modes, registered identities, installed bytes and EOF; no combined source change or affected rerun was needed. Native release CI/physical checks remain separate. Iterator and packet/structured configure work is a separate next source. [Lifecycle report](../verification/VERIFICATION-2026-10-07-MODULE-LIFECYCLE.md).

- 2026-10-07: one combined iterator/packet/configure checkpoint is frozen at 1346 files through fifteen owned paths from qualified lifecycle. Final affected Linux normal/scoped 12+22 and native BSD ARM64 controls pass; combined six-target/compiler/install/default-X gates are running. Expected counts are not pass claims. Separate local preflight runner quote correction is retained; no production edit. Native release CI and physical evidence remain separate. [Combined transport report](../verification/VERIFICATION-2026-10-07-MODULE-TRANSPORT.md).

- 2026-10-07: fixed configure records now use the existing consumer structure directly with initialized padding, compile-time capacity and local allowed-action state. The sender drops 122 lines and retires three general packer/header/unit files (202 lines); exact consumer controls remain. Both picture senders share one constructor and now cover nonempty metadata at seven name lengths. Final normal/scoped 11+22 profiles and native BSD ARM64 runtime/expanded-packet overlays pass, as do preceding corrected-builder payload comparisons; four archives validate hashes/modes/EOF. Exact 1343-file/nine-path source stays outside frozen transport qualification. Final unsigned monitor-ID review is the next related focused story. [Typed report](../verification/VERIFICATION-2026-10-07-MODULE-TYPED.md).

- 2026-10-07: configure monitor IDs now preserve native unsigned RROutput values rather than widening through signed int. Bounded synthetic upper-ID samples verify exact direct/broadcast consumer bytes; prior-source normal/scoped controls confirm the four differing upper-ID results while other fields match. Final normal/scoped 11+22 profiles and native BSD ARM64 runtime/expanded-packet overlays pass; four complete archives validate hashes/modes/EOF. Exact 1343-file source will join typed configure and shared picture cleanup in one combined batch after frozen transport qualification. [Monitor-ID report](../verification/VERIFICATION-2026-10-07-MODULE-MONITOR-ID.md).

- 2026-10-07: failed module forks now close constructor-owned pipes through shared pre-start cleanup. Actual Module/ModuleListenOnly prior-source normal/scoped controls confirm four/two retained descriptors over three refusals each; successful retry restores ownership. Final normal/scoped 11+23 profiles and both native BSD ARM64 runtime/constructor overlays pass; four archives validate hashes/modes/EOF. Exact 1345-file source joins typed configure/picture and unsigned monitor identity in the next combined batch. Initial fixture/runner diagnostics remain recorded; other constructor allocation/process paths remain open. [Constructor report](../verification/VERIFICATION-2026-10-07-MODULE-CONSTRUCTOR.md).

- 2026-10-07: combined module iteration and packet construction is locally qualified from exact 1346 files: 1312 standard entries/eight profiles, 120 staged identities, 124 default BSD X drivers, optional 169/149 and 48 scoped sanitizer checks (17 pure/31 core). Seven complete archives validate hashes/modes, registered tests, installed bytes and EOF. No combined source change or affected rerun was needed; established OpenBSD AMD64 verification-profile-only TCG allowance remains. Typed configure/picture, unsigned monitor identity and constructor pipe ownership form the separate next 1345-file/twelve-path batch, including three packer deletions. [Transport report](../verification/VERIFICATION-2026-10-07-MODULE-TRANSPORT.md).

- 2026-10-07: module argument vectors now grow geometrically with checked size_t capacity; actual Module/ModuleListenOnly controls preserve eighteen token/order/terminator/refusal cases and real retry. At 256 tokens growth drops from 256 to six calls in both modes; no physical latency claim. Two legacy .c inclusions use existing library headers. Final normal/scoped 11+24 profiles and both native BSD ARM64 runtime/constructor overlays pass; four complete archives validate hashes/modes/EOF. Exact 1345-file/four-path source stays outside frozen schema qualification and joins descriptor-width work next. [Argument report](../verification/VERIFICATION-2026-10-07-MODULE-ARGUMENTS.md).

- 2026-10-07: descriptor width now reads one system query and clamps unavailable/nonpositive results to FD_SETSIZE. Prior-source normal/leak-enabled sanitizer units confirm -1/zero propagation and duplicate small-limit queries; no invalid select call is exercised. Final normal/scoped 12+24 profiles and both native BSD ARM64 deterministic/native units pass; four complete archives validate hashes/modes/EOF. Exact 1346-file/three-path source joins argument growth/shared-library cleanup after frozen schema qualification. High-descriptor ownership/readiness remains open. [Width report](../verification/VERIFICATION-2026-10-07-FD-WIDTH.md).

- 2026-10-07: ICE listeners/accepted connections and core sessions now validate fd_set range before inheritance protection through shared preparation; ordinary cleanup retains ownership. Borrowed watch readiness/dispatch skips unrepresentable metadata, retaining close-callback cleanup. Native policy and bounded actual watch controls plus ordinary XSMP registration/disconnect/authentication pass final normal/scoped 16+25 and both native BSD ARM64 overlays. Three complete archives validate hashes/modes/EOF; object replacement audit and initial policy-only evidence are retained. Exact 1347-file/eight-path source completes the next four-story descriptor batch, separately frozen as thirteen paths from schema1345. Forced high live admission and broader readiness remain open. [Admission report](../verification/VERIFICATION-2026-10-07-FD-SELECT.md).

- 2026-10-07: next descriptor checkpoint is prepared from exact 1347 files/thirteen owned paths across four related stories; no new library/configuration migration. Required totals are 1328 standard entries, 120 staged identities, 132 default BSD X drivers, optional 171/151 and 54 scoped checks (21 pure/33 core). Dispatch waits for preceding schema qualification, preserving build/source serialization and its original failure/rerun evidence. [Descriptor checkpoint](../verification/VERIFICATION-2026-10-07-MODULE-DESCRIPTORS.md).

- 2026-10-07: typed module schemas/startup ownership is locally qualified from exact schema1345: 1312 standard entries/eight profiles, 120 staged identities, 128 default BSD X drivers, optional 169/149 and 48 scoped checks (16 pure/32 core). Seven archives pass strict source/mode/identity/install/EOF checks. Initial OpenBSD ARM64 display refusal remains retained with its unestablished cause and three affected-only unchanged passes at original deadlines; the other 157 rows stay intact. [Schema report](../verification/VERIFICATION-2026-10-07-MODULE-SCHEMA.md).

- 2026-10-07: repeated ICE handler installation now retains the earlier callback rather than saving itself. Bounded prior-source controls observe callback identity without invoking the old self-reference. Final normal/scoped 17+25 and both native BSD ARM64 unit/library/core/session overlays pass; four archives validate hashes/modes/EOF. Header-search and artifact-path runner errors remain retained and required no production repair/deadline extension. Five-story descriptor1349 is frozen as fifteen paths from qualified schema1345; required totals are 1336 standard entries, 120 staged identities, 132 default BSD X drivers, optional 172/152 and 55 scoped checks (22 pure/33 core). [Retry report](../verification/VERIFICATION-2026-10-07-ICE-RETRY.md), [combined checkpoint](../verification/VERIFICATION-2026-10-07-MODULE-DESCRIPTORS.md).

- 2026-10-07: five-story descriptor1349 is locally qualified: 1336 standard entries/eight profiles, 120 staged identities, 132 default BSD X drivers, optional 172/152 and 55 scoped checks (22 pure/33 core). Seven final archives validate. Original OpenBSD display and Linux AMD64 Xorg teardown failures remain retained with three affected-only unchanged passes each at original deadlines, preserving 160/172 other rows. No first-pass or source/deadline repair claim. [Descriptor report](../verification/VERIFICATION-2026-10-07-MODULE-DESCRIPTORS.md).
- 2026-10-07: next four-story client1351 batch is focused-qualified: repeated terminal authentication cleanup, owned OpenBSD nested displays, interruption/termination-aware module reads and checked declared word counts. Original two-server control reproduces duplicate :0 allocation; explicit server locks and an owned-slot race preserve the other owner. Header-only prior-reader controls avoid body/consumer access. Final normal/scoped 3+3, six-target display checks and five QEMU read-unit overlays pass; complete focused archives validate. Exact 1351-file/ten-path source is prepared for one combined gate after descriptor qualification. [Client checkpoint](../verification/VERIFICATION-2026-10-07-MODULE-CLIENTS.md).

- 2026-10-07: native module command construction removes per-command heap storage, validates against the core's existing 1000-byte limit and preserves typed wire order. Normal/scoped 3+3 and both native BSD ARM64 units pass; three archives validate complete hashes/modes/EOF. Exact command1352 is focused-qualified; partial writes remain a separate follow-up. FvwmRearrange cleanup and termination-aware write progress form the next coherent batch while client1351 qualification continues. [Command report](../verification/VERIFICATION-2026-10-07-MODULE-COMMAND.md).

- 2026-10-07: three-story command/write/cleanup batch1354 passes final normal/scoped 3+3 and both native BSD ARM64 command-unit/ten-case actual FvwmRearrange controls. Partial progress and nonterminal EINTR preserve frames; incomplete output stops subsequent frames, with borrowed descriptors retained. Common termination cancels full-pipe writes; Rearrange cleanup moves to normal flow, retaining its ten-second alarm. Three complete archives validate hashes/modes/EOF. Combined qualification waits for client1351; ordinary blocking-write backpressure and other module handlers remain open. [Write/cleanup report](../verification/VERIFICATION-2026-10-07-MODULE-WRITES.md).

- 2026-10-07: final write/cleanup batch adds removal of Rearrange's unused descriptor query/global/includes, with normal/scoped and both native BSD ARM64 compile/link checks; unchanged functional controls are not repeated. Four-story source1354/eight paths is frozen at 2bbe7ddc; ten combined runners preflight. Required future totals: 1368 standard entries, 120 staged identities, 136 BSD default-X drivers, optional 176/156, 59 scoped (24 pure/35 actual process/core). These are pending requirements. [Batch evidence](../verification/VERIFICATION-2026-10-07-MODULE-WRITES.md).

- 2026-10-07: Backer returns from common termination/EOF to normal control flow instead of exiting inside SIGPIPE handling. Normal/scoped actual-module and both native BSD ARM64 eight-case controls pass; probe link-source correction retained, three archives validate. It joins the producer checkpoint before matrix dispatch: five-story producer1356/twelve paths, five new tests/helpers, SHA 7af0f639. Ten runners preflight; required future totals 1376 standard entries, 120 identities, 140 BSD X drivers, optional 177/157 and 60 scoped (24 pure/36 actual process/core). [Producer checkpoint](../verification/VERIFICATION-2026-10-07-MODULE-PRODUCERS.md).

- 2026-10-07: client1351 locally qualified: 1352 standard entries/eight profiles, 120 staged identities, 132 BSD default-X drivers, optional 174/154, 57 scoped (23 pure/34 actual process/core). Seven archives pass strict validation. Original GCC topology failure/first affected set and the later three unchanged isolated passes remain retained; cause is unestablished, deadlines/source unchanged. Sanitizer selection preserves 55 original rows plus two omitted checks passing separately. Native release CI/physical checks remain unrun. [Client report](../verification/VERIFICATION-2026-10-07-MODULE-CLIENTS.md).

- 2026-10-07: producer1356 is locally qualified: 1376 standard entries/eight profiles, 120 staged identities, 140 BSD default-X drivers, optional 177/157 and 60 scoped checks. Seven archives strictly validate without affected reruns. The next five-story shared text/action1358 batch bounds configuration views/requests, removes comma-segment allocations, checks expanded output and widens geometry arithmetic. Normal/scoped 4+3 and both native BSD ARM64 three-unit overlays pass; one combined matrix is running. Other-chat build targets remain excluded from the frozen checkpoint. [Producer report](../verification/VERIFICATION-2026-10-07-MODULE-PRODUCERS.md), [text/action report](../verification/VERIFICATION-2026-10-07-MODULE-ACTIONS.md).

- 2026-10-08: the initial text/action checkpoint is not qualified: all six initial suites fail the shipped colorset consumer after mistaken NULL-match refusal. Additional Linux AMD64 colorset/image timeouts and OpenBSD AMD64 image/paint deadline failures remain retained with causes unestablished. Null matches now request common/all configuration; the affected consumer and final focused normal/scoped/native units pass. Corrected source29cc90e5/1358 files is in combined qualification. A separate five-story Event/configuration1360 batch reuses the shared reader/termination state, bounds action payloads, advances short configuration and removes unused quit functions; focused normal/scoped 4+4 and BSD ARM64 ten/five controls pass. No configuration migration or decision is needed. [Action report](../verification/VERIFICATION-2026-10-07-MODULE-ACTIONS.md), [Event report](../verification/VERIFICATION-2026-10-07-MODULE-EVENTS.md).

- 2026-10-08: corrected action1358 passes both Linux AMD64 compilers and all ARM64 full/install/default-X gates, plus optional 179/159 and 62 scoped checks. Remaining BSD AMD64 gates are in progress; initial failures remain retained and final qualification is pending. Event1360 adds upper-window-ID wire coverage and ten preflighted combined runners, waiting for the corrected predecessor. Auto1361 is a separate three-story focused checkpoint: existing poll cancellation replaces fd_set, checked millisecond conversion preserves decimal-prefix/zero behavior, and short packets are unlocked before body access. Normal/scoped 4+5 and native BSD ARM64 controls pass; descriptor 4096 is exercised on Linux/FreeBSD, while OpenBSD hard-limit coverage is explicitly unavailable. [Auto report](../verification/VERIFICATION-2026-10-08-AUTO-READINESS.md).

- 2026-10-08: corrected action1358 now passes both Linux compiler pairs, FreeBSD ARM64/AMD64, OpenBSD ARM64, optional 179/159 and 62 scoped checks. OpenBSD AMD64 remains in progress. Event/configuration and Auto readiness are combined before either separate full matrix dispatch: consumer1361/seven owned paths, eight related module wait/dispatch stories, SHA4ae424a9. Final focused normal/scoped 4+5 and native BSD ARM64 controls pass; ten runners preflight required future 1416 standard entries, 120 identities, 152 BSD installed/default-X drivers, optional 182/162 and 65 scoped checks. The single consumer matrix waits for corrected predecessor qualification. [Combined report](../verification/VERIFICATION-2026-10-08-MODULE-CONSUMERS.md).

- 2026-10-08: corrected text/action1358 is locally qualified from source29cc90e5: 1392 standard entries/eight profiles, 120 staged identities, 140 BSD default-X drivers, optional 179/159 and 62 scoped checks (26 pure/36 process/core). Seven final archives strictly validate; no corrected-matrix affected rerun or further source change was required. The failed initial matrix and unestablished additional AMD64 deadline causes remain retained. The combined eight-story consumer1361 matrix can proceed without a configuration decision. [Action qualification](../verification/VERIFICATION-2026-10-07-MODULE-ACTIONS.md).

- 2026-10-08: combined consumer1361 standard ARM64 and scoped sanitizer gates are dispatched after corrected action qualification. AMD64 and optional profiles remain scheduled; required totals remain requirements until final archived validation. Ident readiness review proceeds outside the frozen combined source. [Consumer checkpoint](../verification/VERIFICATION-2026-10-08-MODULE-CONSUMERS.md).

- 2026-10-08: next three-story Ident1363 checkpoint is focused-qualified outside running consumer1361: common two-descriptor poll/termination, declared native payload admission in both owners, and obsolete declaration removal. Normal/scoped 4 pure + 6 actual-module checks and native BSD ARM64 configuration/popup controls pass. Input descriptor 4096 passes Linux/FreeBSD; OpenBSD inherited-hard-limit exclusion remains explicit. Three complete archives validate; preflight/collection mistakes are retained and no configuration decision applies. Full qualification remains pending. [Ident report](../verification/VERIFICATION-2026-10-08-IDENT-TRANSPORT.md).

- 2026-10-08: Ident1363 has ten preflighted combined runners, held for consumer1361 qualification. Required future totals: 1424 standard entries, 120 identities, 156 BSD installed/default-X drivers, optional 183/163 and 66 scoped checks (26 pure/40 process/core). These are requirements, not completed matrix evidence.

- 2026-10-08: consumer1361 passes both Linux ARM64 compilers, FreeBSD/OpenBSD ARM64, FreeBSD AMD64, optional 182/162 and 65 scoped checks. Completed roots are archived with matching source/modes. Linux AMD64 Clang and OpenBSD AMD64 are in progress; combined qualification remains pending. Ident1363 stays separate and ready for its later gate.

- 2026-10-08: consumer1361 is strictly locally qualified from SHA4ae424a9: 1416 standard entries/eight profiles, 120 identities, 152 BSD drivers, optional 182/162 and 65 scoped checks (26 pure/39 process-core). Seven archives validate; no full-matrix failure or affected rerun. Ident-only qualification was not dispatched; Pager poll/configuration/disabled-code cleanup joins it in a six-story popup1363 batch. Final source03f000b9 passes normal/scoped 4+7 and native BSD ARM64 controls. The initial incomplete Pager startup fixture and scoped failure remain retained. One combined popup gate is next. [Consumer](../verification/VERIFICATION-2026-10-08-MODULE-CONSUMERS.md), [popup](../verification/VERIFICATION-2026-10-08-POPUP-READINESS.md).

- 2026-10-08: popup1363 ARM64 standard and scoped gates are dispatched, followed by Linux/FreeBSD AMD64 (at most two simultaneous AMD64 profiles). Optional Linux ARM64 follows its standard compiler pair; OpenBSD AMD64 remains scheduled. Counts stay requirements until strict final archive validation.

- 2026-10-08: popup1363 passes Linux ARM64 GCC/Clang, both BSD ARM64 targets, FreeBSD AMD64 and 67 scoped checks; Linux AMD64, OpenBSD AMD64 and optional gates remain in progress. IconMan1364 passes normal/scoped 4+8 and native BSD ARM64 actual mapped popup/tooltip controls. Buttons/session1365 passes normal 4+11, including borrowed snapshot/range/capacity checks, pending ICE disconnects and real XSMP registration; scoped/native controls run next. Component fixture/preflight failures remain retained. These coherent successors stay outside frozen popup source and will share one later full matrix. [IconMan](../verification/VERIFICATION-2026-10-08-ICONMAN-READINESS.md), [Buttons](../verification/VERIFICATION-2026-10-08-BUTTONS-READINESS.md).

- 2026-10-08: Buttons/session1365 now passes final normal/scoped 4+11 and native BSD ARM64 mapped popup/pending ICE/real XSMP controls. Three complete archives validate 65/33/34 payloads; exact sourcecf325049 stays outside frozen popup gates. IconMan and Buttons form one six-story successor before any separate full matrix dispatch. Existing session descriptor admission and Script’s select owner remain explicit boundaries. No configuration migration applies. [Buttons](../verification/VERIFICATION-2026-10-08-BUTTONS-READINESS.md).

- 2026-10-08: final Buttons source25 adds an inactive-session fast path; refreshed normal/scoped 4+11 and native BSD ARM64 controls pass with all frozen developer source hashes matching. IconMan and Buttons now share one prepared six-story readiness1365 matrix through ten owned paths. Required future totals are 1456 standard entries, 120 identities, 172 BSD drivers, optional 187/167 and 70 scoped checks (26 pure/44 process-core). No separate component full matrix was dispatched. Dispatch waits for strict popup1363 qualification. [Combined report](../verification/VERIFICATION-2026-10-08-MODULE-READINESS.md).

- 2026-10-08: popup1363 is strictly locally qualified from SHA03f000b9: 1432 standard entries/eight profiles, 120 installed identities, 160 BSD default-X drivers, optional 184/164 and 67 scoped checks (26 pure/41 process-core). All seven final archives validate; no full-matrix failure, affected rerun or source change. The prepared six-story IconMan/Buttons gate has not dispatched; Script poll/periodic/selection readiness is being added to save a separate matrix. Its new normal 5+15 controls pass; scoped/native evidence remains pending. No configuration migration is needed. [Popup qualification](../verification/VERIFICATION-2026-10-08-POPUP-READINESS.md).

- 2026-10-08: Script readiness plus Swallow placeholder ownership is focused-qualified (final normal/scoped 5+16, native BSD ARM64 actual overlays). Complete 98/75/74-file archives validate final source/runners/records and retain initial failures. It joins IconMan/Buttons as ten related stories, readiness1366/seventeen paths/SHA6439c478. Ten runners preflight future 1472 standard entries, 120 identities, 180 BSD drivers, optional 189/169 and 76 scoped checks; no component-only full gates were dispatched. [Script report](../verification/VERIFICATION-2026-10-08-SCRIPT-READINESS.md), [combined checkpoint](../verification/VERIFICATION-2026-10-08-MODULE-READINESS.md).

- 2026-10-08: combined readiness1366 ARM64 and Linux/FreeBSD AMD64 standard gates are dispatched; 76 scoped entries pass (27 pure leak checks enabled, 49 actual process/core leak checks disabled). Wider counts remain required until archive validation. Subsequent Script packet-shape and empty-callback cleanup work is isolated outside this frozen source.

- 2026-10-08: next Script batch adds declared-body admission, removes fourteen empty widget packet callbacks, borrows validated Swallow names and refuses missing command/title tokens. Source1369/twenty-three paths/SHAcd6b8e8d stays outside running readiness1366. Earlier normal/scoped 6+17 and native BSD ARM64 controls pass; the final assertion-build flag is being confirmed. Ten wider runners are prepared but not dispatched; initial native compile-template failure is retained. [Report](../verification/VERIFICATION-2026-10-08-SCRIPT-PACKET.md).

- 2026-10-08: final Script packet1369/SHAcd6b8e8d focus is qualified: normal/scoped 6+17, native BSD ARM64 policy and real packet/session/Swallow controls. All 1369 developer and 37 native overlay hashes, exact runners and recovery records validate; compiled-symbol checks confirm fourteen empty callbacks are removed. Complete 92/142/142-file archives retain final evidence; prior source and native compile-template failures remain separate. Full gate is prepared but awaits readiness1366 qualification.

- 2026-10-08: readiness1366/SHA6439c478 is strictly locally qualified: 1472 standard entries/eight profiles, 120 staged identities, 180 BSD installed/default-X drivers, optional 189/169 and 76 scoped checks (27 pure/49 process-core). Seven complete archives validate; no combined-gate failure, affected rerun or source change. Native release CI and physical checks remain separate. Script packet cleanup will join Form input/timer work before one successor matrix. [Qualification](../verification/VERIFICATION-2026-10-08-MODULE-READINESS.md).

- 2026-10-08: Form ordinary timer baseline confirms input stalls until configured timeout. Common poll and nonblocking libevent servicing now allow commands while counting down. Linux normal 6+18 and FreeBSD ARM64 controls pass the initial source; OpenBSD ARM64 exposes a shared draw-string double free. Exact failing source/log/archive is retained before the explicit borrowed timeout-buffer correction. Focused final checks run before successor qualification; no configuration migration or decision is needed.

- 2026-10-08: final Form1370/SHA9216120d passes normal/scoped 6+18 and native BSD ARM64 controls; complete 127/27/26-file archives strictly validate exact sources/runners and timer/input/EOF/termination records. The initial OpenBSD timeout drawing double free remains retained; explicit borrowed-buffer drawing removes the shared-string free and duplicate allocation. Four Script stories and three Form stories join one twenty-five-path module-ui checkpoint; required future 1496/120/188, optional192/172 and scoped79. ARM64/scoped and Linux/FreeBSD AMD64 full gates are dispatched. [Form report](../verification/VERIFICATION-2026-10-08-FORM-READINESS.md), [combined report](../verification/VERIFICATION-2026-10-08-MODULE-UI.md).

- 2026-10-08: module-ui1370 qualification retains an OpenBSD ARM64 root-capacity failure after all 181 tests passed. The current evidence tree is hash-verified on /home with the original path retained; only unfinished install/default-X checks resume and pass. FreeBSD AMD64 initial default-X startup assertion is retained; three unchanged affected controls and remaining default-X drivers pass. Linux AMD64 GCC retains five image/interaction failures and 25 orphan test children; generated runtime files/process identities are saved and owned children retired before isolated affected controls. No deadlines or production source change; causes of the runtime failures remain unestablished. Final qualification remains pending.

- 2026-10-08: next four-story Form input1373/SHAa6aa669c is focused-qualified: declared packet admission, shared empty-line trimming, bounded owned string copies and prepare-before-publish timeout arguments. Final normal/scoped 7+19 and native BSD ARM64 pure/actual controls pass; complete 137/45/45-file archives strictly validate exact sources/runners/records. The intermediate legacy translation-pointer compile failures remain retained; the wrapper boundary is corrected without changing shared APIs or suppressing warnings. This source stays outside frozen module-ui1370. [Report](../verification/VERIFICATION-2026-10-08-FORM-INPUT.md).


- 2026-10-08: five-story Form/harness successor1374/SHA48ec0ae3 is focused-qualified outside frozen module-ui1370. Linux normal/scoped seven C + two Python + nineteen actual entries and native BSD ARM64 controls pass. Complete 143/55/54-file archives strictly validate; original OpenBSD observer/session-query failure remains retained. Form manual renders with unchanged existing mandoc diagnostics. Ten owned paths await one combined matrix; no configuration migration. [Report](../verification/VERIFICATION-2026-10-08-HARNESS-TEARDOWN.md).


- 2026-10-08: module-ui1370/SHA9216120d is strictly locally qualified: 1496 standard entries/eight profiles, 120 identities, 188 BSD default-X driver runs, optional192/172 and scoped79 (28 C/51 process-core). Seven final archives validate; all initial storage/runtime failures and exact unchanged recoveries remain retained. The five-story Form/harness successor1374 begins one combined gate; button argument preparation proceeds separately. [Qualified report](../verification/VERIFICATION-2026-10-08-MODULE-UI.md).


- 2026-10-08: three-story Form argument/copy component1374/SHA6a57aca4 is focused-qualified outside running five-story Form/harness1374/SHA48ec0ae3: source-bound button keys, shared terminal-field cursor and field-sized owned copies. Final normal/scoped seven C + two Python + twenty-one actual entries and both native BSD ARM64 overlays pass; complete 167/65/67 payloads strictly validate. Ordinary escaped-label/F12 baseline and intermediate component results remain retained. No component-only matrix; geometry/expansion/growth owners remain open. [Report](../verification/VERIFICATION-2026-10-08-FORM-ARGUMENTS.md).


- 2026-10-08: Form data source1374/SHA0792ddae is focused-qualified: prepare/replace UseData owners and preserve full native read requests, with empty data-name cleanup. Final normal/scoped seven C + two Python + twenty-two actual entries and native BSD ARM64 controls pass; complete 173/71/74 payloads validate. It joins the preceding three argument/copy stories for one five-story successor; the prepared three-story matrix was never dispatched. Earlier wider Form/harness qualification is completing final archives. [Data report](../verification/VERIFICATION-2026-10-08-FORM-DATA.md).


- 2026-10-08: Form/harness1374/SHA48ec0ae3 is strictly locally qualified: 1520 standard entries/eight profiles, 120 installed identities, 192 BSD default-X runs, optional195/175 and scoped81 (29 C/52 actual). Seven final archives validate; initial OpenBSD capacity and optional menu-release timeout plus exact unchanged recoveries remain retained. Menu-release cause remains unestablished and requires fixture/runtime follow-up. The five argument/data stories now share one frozen1374/seven-path/SHA0375b2fe matrix; required1544/120/204, optional198/178 and scoped84. No component-only matrix. [Qualified predecessor](../verification/VERIFICATION-2026-10-08-HARNESS-TEARDOWN.md), [new checkpoint](../verification/VERIFICATION-2026-10-08-FORM-CHECKPOINT.md).


- 2026-10-08: three subsequent Form array owners are implemented outside frozen0375: line items, selection choices and button commands share checked geometric capacity, preserve line spare capacity and publish after allocation. Each now passes element count and element size once to fxrealloc, removing the previous extra pointer-size multiplier. Pure boundary/growth and actual multi-line/18-choice/21-command controls are prepared in source1374/SHA32ef2e41; focused validation is running, wider qualification remains pending. Geometry/text/expansion/partial reads remain open.

- 2026-10-08: Form array source1374/SHAd7c55798 is focused-qualified: three owners use checked geometric capacity and pass element count/size once. Final normal/scoped seven C + two Python + twenty-three actual checks and native BSD ARM64 controls pass; complete183/77/81 archives strictly validate. The initial created-before-mapped fixture observation and source32ef are retained before same-deadline mapped-state waiting. Input width/pixel preparation joins this batch; no array-only matrix. [Report](../verification/VERIFICATION-2026-10-08-FORM-ARRAYS.md).


2026-10-08: Form width/pixel source1374/SHA140fd7a7 is focused-qualified and joins three counted-array owners. Final normal/scoped seven C + two Python + twenty-four actual and native BSD ARM64 controls pass; complete193/83/88 archives strictly validate. The manual-only combined sourcea1282410/seven paths has ten preflighted runners for required1560/120/212, optional200/180 and scoped86. Dispatch awaits strict argument/data0375 qualification; no component-only matrix. Full layout/expansion/editing/partial reads remain open. [Evidence](../verification/VERIFICATION-2026-10-08-FORM-GEOMETRY.md).


- 2026-10-08: argument/data0375 is strictly locally qualified at1544/120/204, optional198/178 and scoped84; seven final archives validate, with no combined failure/rerun. Four command stories are focused-qualified at finalsource3567: affected normal/scoped two C + eight actual and complete native BSD ARM64 overlays; initial broader3814 and bounded prior byte results are retained. These join array/Input preparation as one nine-story1375/nine-path/SHAba7bc249 checkpoint, now dispatched. Required1576/120/216, optional202/182 and scoped88 stay requirements. [Qualified predecessor](../verification/VERIFICATION-2026-10-08-FORM-CHECKPOINT.md), [command](../verification/VERIFICATION-2026-10-08-FORM-COMMAND.md), [combined](../verification/VERIFICATION-2026-10-08-FORM-PROCESSING.md).

- 2026-10-08: four Form history/editing stories are focused-qualified at d93a: bounded per-field ring navigation, shared value storage/counts, clear/truncate bookkeeping and checked insertion growth. Normal/scoped two C + nine actual checks and native BSD ARM64 owners pass; strict 131/110/117-file archives validate. Corrected generated history keys and development attempts remain retained. A fifth related story bounds X dispatch/coalescing and continues buffered queues while servicing commands/timers. The count-only control exposed timer lag; a monotonic five-millisecond limit now joins the 32-event budget. The five-story batch stays outside processingba7b and will use one combined gate. [History](../verification/VERIFICATION-2026-10-08-FORM-HISTORY.md), [service](../verification/VERIFICATION-2026-10-08-FORM-SERVICE.md).

- 2026-10-08: nine-story processing1375/SHAba7bc249 is strictly locally qualified: 1576 standard entries/eight profiles, 120 installed identities, 216 BSD default-X drivers, optional202/182 and scoped88. All seven final archives validate; no combined failure/rerun/source change. Five related recall/editing/X-service stories are focused-qualified at source3159, normal/scoped two C + ten actual and native BSD ARM64; strict149/120/129 payloads validate. One combined editing gate is prepared at required1592/120/224, optional204/184 and scoped90; required counts are not passing evidence. [Qualified processing](../verification/VERIFICATION-2026-10-08-FORM-PROCESSING.md), [service focus](../verification/VERIFICATION-2026-10-08-FORM-SERVICE.md).

- 2026-10-08: the five-story Form editing1375/nine-path/source3159 checkpoint is dispatched after strict processing qualification. ARM64 standard/default-X/scoped and Linux/FreeBSD AMD64 gates run; OpenBSD AMD64 follows a slot and optional Linux follows its pair. Required1592/120/224, optional204/184 and scoped90 are still requirements. Source matches the strict focused controls and verified manual. [Current checkpoint](../verification/VERIFICATION-2026-10-08-FORM-EDITING.md).

- 2026-10-08: the shared caller-owned runtime packet reader and Form/Script adoption are focused-qualified at1378/nine-path/source49a5. Normal/scoped seven C + eighteen actual checks per profile and native BSD ARM64 controls pass; strict333/206/218-file archives validate sixteen consumed native sources. Partial headers/bodies preserve UI/timer/periodic/session servicing, with native framing and configuration syntax unchanged. This candidate stays outside editing3159. Other consumers are the next related ownership pass; one combined reader gate follows the batch. [Report](../verification/VERIFICATION-2026-10-08-MODULE-READER.md).

- 2026-10-08: reader ownership reaches five related stories at1379/sourcec249: Buttons/Pager initialize the shared reader after configuration acquisition; incomplete input permits X and Buttons session service. Linux ordinary-action/partial/session controls pass after retained fixture delivery/geometry/configuration corrections. Normal/scoped seven C + twenty-three actual and native BSD ARM64 twenty-file overlay validation finish before one required1632/120/240 optional209/189 scoped95 checkpoint. Editing3159 is unchanged. Startup, other consumers and X fairness remain open; no configuration migration. [Current reader batch](../verification/VERIFICATION-2026-10-08-RUNTIME-READER.md).

- 2026-10-08: five-story runtime-reader1379/sourcec249 focus is strictly qualified: Linux normal/scoped seven C + twenty-three actual per profile and native BSD ARM64 controls pass. Complete389/253/268-file payloads validate twenty consumed native files, exact runners and UI/session/partial completion/EOF/termination outcomes. Initial fixture attempts remain distinct; production/deadlines did not change between them. One combined1632/120/240 optional209/189 scoped95 gate follows strict editing qualification. [Report](../verification/VERIFICATION-2026-10-08-RUNTIME-READER.md).

- 2026-10-08: five-story editing1375/source3159 is strictly locally qualified:1592 standard/eight profiles,120 installed identities,224 BSD default-X drivers,optional204/184 and scoped90. All seven complete archives validate; no combined failure, rerun or source change. The next five-story reader sourcec249 is separately focused-qualified and preflighted for one combined1632/120/240 optional209/189 scoped95 gate. [Editing qualification](../verification/VERIFICATION-2026-10-08-FORM-EDITING.md), [reader batch](../verification/VERIFICATION-2026-10-08-RUNTIME-READER.md).

- 2026-10-08: reader1379/sourcec249 combined checkpoint is dispatched after strict editing3159 qualification. ARM64 standard/compiler/install/default-X, Linux/FreeBSD AMD64 and separate scoped sanitizer gates run; OpenBSD AMD64 follows a slot and optional Linux follows the standard pair. Required1632/120/240 optional209/189 scoped95 are not yet passing full evidence. IconMan/Ident are the next remaining live-UI reader owners, outside this frozen source. [Checkpoint](../verification/VERIFICATION-2026-10-08-RUNTIME-READER.md).

- 2026-10-08: remaining live-UI readers form a separate three-story1379/eight-path/sourced21f batch: IconMan operation-local reader, Ident window-list/popup state and owned blank-label rendering while display text is absent. Normal/scoped two C + eight actual and native BSD ARM64 pass; strict108/93/98 payloads validate ten consumed files and the frozen donor. Initial compile and pre-fragment drawing assertion remain retained. Current c249 combined gate is unchanged; next1648/120/248 optional211/191 scoped97 is only a requirement. Target reselection, startup and X fairness remain open; no configuration decision. [Report](../verification/VERIFICATION-2026-10-08-REMAINING-UI-READER.md).

- 2026-10-08: runtime-reader1379/sourcec249 is strictly locally qualified:1632 standard entries/eight profiles,120 installed identities,240 BSD default-X drivers,optional209/189 and scoped95. Seven complete archives validate exact scope and identities; no combined failure/rerun/source change. Early Linux ARM64 collection is retained and replaced after optional completion. The remaining UI reader sourced21f three-story gate is dispatched separately. [Qualified checkpoint](../verification/VERIFICATION-2026-10-08-RUNTIME-READER.md).

- 2026-10-08: the canonical X-service foundation sourcee968/1382/eight paths is focused-qualified: exact Form32-event/5-ms policy and twelve boundary assertions move to one library helper; Form wrappers retain behavior. Linux normal/scoped two C + one actual and native BSD ARM64 two pure units pass. Strict32/25/25 payloads validate six native consumed files. Initial compile failure retained; four UI adopters remain pending before one combined checkpoint. [Report](../verification/VERIFICATION-2026-10-08-MODULE-X-SERVICE.md).

- 2026-10-08: IconMan and Ident adopt canonical32-event/5-ms X service with bounded adjacent coalescing. Reproduced baselines drain257 events before ready pipe work; IconMan now continues all queued keys after earlier command service, Ident handles EOF within budget. Focused Linux normal/scoped2 C +4/8 actual entries pass; strict68/110 payloads validate. Baselines retained; native adopters and combined checkpoint pending. Buttons/Pager are next in the natural five-story batch. [Scope](../verification/VERIFICATION-2026-10-08-MODULE-X-SERVICE.md).

- 2026-10-08: the remaining live-UI reader sourced21f gate is running after strict c249 qualification. Linux ARM64/AMD64 GCC/Clang, FreeBSD ARM64/AMD64, OpenBSD ARM64, installed/default-server and scoped gates finish; OpenBSD AMD64 and optional Linux remain in progress. Counts1648/120/248 optional211/191 scoped97 are not yet full passing evidence. The separate five-story UI X-service candidate now includes Pager's bounded adjacent purge and expose-load controls; acceptance roots remain frozen.

- 2026-10-08: canonical X service reaches five focused-qualified stories at1382/sixteen paths/sourcecf44: shared32-event/5-ms policy, IconMan/Ident/Buttons/Pager adoption, bounded adjacent coalescing and Pager purge cleanup. Reproduced257-input starvation baselines are retained; final expose-load controls pass. Normal/scoped Linux2 C +15 actual per profile and native BSD ARM642 C +15 actual pass; strict174/153/165 payloads validate fourteen consumed native files and the exact1379-file donor. Intermediate native runner argument/core-path failures and proven reused outcomes remain retained. One1688/120/264 optional216/196 scoped102 checkpoint follows strict readerd21f qualification. Nested drag/lifecycle waits remain open; no configuration decision. [Report](../verification/VERIFICATION-2026-10-08-MODULE-X-SERVICE.md).

- 2026-10-08: a separate four-story Pager packet sourceea35/1385/eight paths is strictly focused-qualified: declared native-body admission, bounded84-entry restack storage, command token ownership and unused monitor-focus subscription/callback removal. Normal/scoped Linux3 C +8 actual and native BSD ARM643 C +8 actual pass; strict80/80/87 payloads validate ten consumed files, exact donor and predecessor binaries. Fifth DesktopSize prepare-before-publish work is implemented at1388/source0e500735, with focused checks running. It retains decimal-prefix and non-positive one-page behavior, refusing incomplete/overflowing dimensions without mutation. One combined batch follows qualified UI service; no configuration migration. [Scope](../verification/VERIFICATION-2026-10-08-PAGER-PACKET.md).

- 2026-10-08: final five-story Pager cleanup sourcef641/1388/eleven paths is strictly focused-qualified: native-body admission, bounded restack vectors, token ownership, empty subscription/callback removal and checked DesktopSize preparation. Normal/scoped Linux4 C +8 actual and BSD ARM644 C +8 actual pass; strict80/92/99 payloads validate thirteen consumed native files and predecessor identities. Initial declaration-edit compile failure is retained without test/scoped/native claims; corrected source restores exact preceding definitions and passes all affected checks. One1712/120/268 optional219/199 scoped105 checkpoint will follow qualified UI servicecf44. Monitor-line/DesktopConfiguration numeric parsing and nested drag/lifetime work remain open; configuration files need no migration. [Report](../verification/VERIFICATION-2026-10-08-PAGER-PACKET.md).

- 2026-10-08: remaining live-UI reader1379/eight-path/sourced21f is strictly locally qualified:1648 standard entries/eight profiles,120 installed identities,248 BSD default-X drivers,optional211/191 and scoped97. Seven final archives validate; no combined failure/rerun/source change. The separate five-story1382/sourcecf44 X-service checkpoint is dispatched at required1688/120/264 optional216/196 scoped102. Pager monitor parsing, ownership and missing-monitor handling continue outside both frozen archives. [Reader qualification](../verification/VERIFICATION-2026-10-08-REMAINING-UI-READER.md), [service checkpoint](../verification/VERIFICATION-2026-10-08-MODULE-X-SERVICE.md).

- 2026-10-08: three Pager monitor-owner stories are strictly focused-qualified at1388/source7284: checked DesktopConfiguration/Monitor preparation, token cleanup and absent-monitor/highlight guards. Normal/scoped Linux4 C +8 actual and BSD ARM644 C +8 actual pass; complete80/96/105 payloads validate fourteen native sources, exact1382-file cf44 donor and prior binary identities. The initial root-fallback fixture limitation is retained; no production/deadline change. Fold these into the undispatched five-story Pager candidate for one eight-story owner checkpoint at required1712/120/268 optional219/199 scoped105. No extra extensive f641 matrix. The separate cf44 matrix continues; its scoped startup timing failure has three unchanged affected passes, with original evidence retained and final validation pending. [Pager owner batch](../verification/VERIFICATION-2026-10-08-PAGER-MONITOR.md).

- 2026-10-08: three declared UI-packet stories are strictly focused-qualified at1393/fourteen paths/sourcee717: shared bounded-text predicate plus Buttons/IconMan owner admission. IconMan refusal retains two synchronous unlock acknowledgements. Normal/scoped Linux5 C +10 actual and native BSD ARM645 C +10 actual pass; complete92/98/107 payloads validate eleven sources, exact1382-file donor and four prior binaries. Initial ignored-type fixture cases are retained; corrected consumed-type coverage passes unchanged production/deadlines. Required successor1736/120/276 optional222/202 scoped108 follows the pending Pager owner checkpoint. Numeric geometry and nested waits remain open. [UI packet scope](../verification/VERIFICATION-2026-10-08-UI-PACKET.md).

- 2026-10-08: canonical text adds Pager/Script/Ident adoption to the undispatched three-story UI packet candidate, sharing one six-story1393/source3c37/seventeen-path checkpoint. Normal/scoped Linux6 C +14 actual and native BSD ARM646 C +14 actual pass; complete152/123/135 payloads validate eight overlay source files, fourteen reused object/executable identities and the frozen1382-file donor. No new failure/correction. Required1736/120/276 optional222/202 scoped108 is prepared behind Pager7284 qualification; no extra full e717 matrix. Module schemas remain owner-specific. [Final text scope](../verification/VERIFICATION-2026-10-08-UI-TEXT.md).

- 2026-10-08: shared five-story X-service sourcecf44 is strictly locally qualified:1688 standard entries/eight profiles,120 installed identities,264 BSD default-X invocations,optional216/196 and scoped102. Seven final archives validate, including the original startup timing failure and three unchanged passing replacements; cause remains unestablished. The frozen eight-story Pager7284 checkpoint is dispatched at required1712/120/268 optional219/199 scoped105. Canonical UI text3c37 remains queued. Next monitor work covers bounded quoted producer records, checked Rearrange work areas/token ownership and disabled Pager tracking; no configuration migration is proposed. [Qualified service](../verification/VERIFICATION-2026-10-08-MODULE-X-SERVICE.md).

- 2026-10-08: four related monitor stories are implemented at1398/eighteen paths/sourcee761: shared checked numeric/record/area preparation, bounded core quoting, Rearrange token cleanup/atomic work-area publication and disabled Pager tracking. Normal/scoped Linux8 C +17 actual per profile pass;192-file Linux focused archive validates. Native BSD ARM64 uses independent full-source focused builds, still running; combined qualification remains pending. Initial link/header build failures are retained; no configuration migration or deadline change. Pager7284 acceptance and canonical-text3c37 remain separately frozen. [Monitor development](../verification/VERIFICATION-2026-10-08-MODULE-MONITOR.md).

- 2026-10-08: monitor sourcee761 is strictly focused-qualified: Linux normal/scoped8 C +17 actual per profile and both native BSD ARM648 C +17 actual pass. Complete192/133/148 payloads validate full1398-file source hashes/modes, exact runners and eleven native compiled binary identities. No native overlay/donor reuse. The four-story checkpoint queues behind canonical text3c37; no configuration migration. [Monitor qualification scope](../verification/VERIFICATION-2026-10-08-MODULE-MONITOR.md).

- 2026-10-08: numeric/lookup source30be is strictly focused-qualified at normal/scoped Linux and native BSD ARM648 C +17 actual per profile. Complete193/99/114 payloads validate full1398 source hashes/modes and exact outcomes. A reproduced Pager null-member style-offset UBSan failure is repaired with size_t/offsetof; original failed source and outcomes remain retained. Four new stories join the four undispatched monitor stories for one eight-story1398/twenty-four-path checkpoint at required1760/120/280 optional225/205 scoped111, following text3c37. No separate e761 full matrix. [Final owner scope](../verification/VERIFICATION-2026-10-08-UI-NUMERIC.md).

- 2026-10-08: a private bounded Pager desk-range candidate passes normal/scoped pure and ten actual controls; production is unchanged. A default4096 displayed desks, finite build override through65536, would refuse valid existing larger ranges and therefore needs the configuration decision. Initial incomplete fixture evidence is retained; reliable startup geometry remains separate authorized follow-up. [Concrete proposal](../decisions/PAGER-DESK-RANGE-LIMIT-PROPOSAL.md).

- 2026-10-08: user approved Pager default4096 displayed desks and finite build override through65536. Four related startup stories are implemented: checked range/configuration allowance, safe initial page geometry, checked extreme desk-index arithmetic and absolute high-ID startup style lookup. The new actual check reproduced the style lookup bug on Linux/BSD ARM64; failed scope is retained before repair. Focused five C +five actual checks are running; full qualification remains pending behind text3c37/numeric30be. [Pager startup](../verification/VERIFICATION-2026-10-08-PAGER-STARTUP.md).

- 2026-10-08: four-story Pager startup sourcea653 is strictly focused-qualified: normal/scoped Linux and native BSD ARM64 five C +five actual entries per profile, complete693/65/73 payloads with exact source/modes/runners/outcomes. The65536 build override and restoration pass with identical default Pager bytes. Original high-ID startup style failures remain retained. One1776/120/284 optional227/207 scoped113 checkpoint is prepared behind numeric30be; no extensive per-story runs or new configuration decision. [Startup evidence](../verification/VERIFICATION-2026-10-08-PAGER-STARTUP.md).

- 2026-10-08: undispatched monitor/numeric30be and Pager-startupa653 qualification are consolidated into one twelve-story shared construction/lookup checkpoint. Final1402-file/34-owning-path sourcea653 is strictly focused-qualified at normal/scoped Linux and native BSD ARM64 nine C +eighteen actual per profile, complete837/137/157 payloads. Earlier individual focused evidence is retained. One1776/120/284 optional227/207 scoped113 matrix follows canonical text3c37; no separate30be or startup-only matrix. [Combined owner checkpoint](../verification/VERIFICATION-2026-10-08-PAGER-STARTUP.md).

- 2026-10-08: a separate three-story shared numeric parsing batch is implemented after the actual old library accepted above-INT_MAX values through four APIs. Integer/suffix/base, rectangle preparation and percent/unit ownership now use checked conversions, preserving representable configuration grammar. Baseline identities/outcomes are retained. Linux normal/scoped10 C +22 actual and native BSD ARM6410 C +20 actual focus is running; full qualification is pending. [Parser scope](../verification/VERIFICATION-2026-10-08-PARSE-INTEGER.md).

- 2026-10-08: shared numeric parsing source9f17 is strictly focused-qualified at normal/scoped Linux10 C +22 actual and native BSD ARM6410 C +20 actual per profile. Complete259/119/137 payloads validate1403 source hashes/modes and exact runners/outcomes, with the real old-library baseline retained. The three owning paths preserve representable configuration grammar and add checked integer/suffix/base, rectangle and percentage preparation. Extensive qualification remains pending behind earlier module owner checkpoints. [Parser verification](../verification/VERIFICATION-2026-10-08-PARSE-INTEGER.md).

- 2026-10-08: Pager7284 Linux AMD64 GCC/Clang full220-entry suites each have one retained100-ms external-xrandr topology timing failure and three unchanged affected passing runs. Both installed-code finishes pass. Cause remains unestablished; source/deadlines are unchanged. Full combined qualification waits for OpenBSD AMD64 standard/default-X and final archives. Shared parser9f17 is separately prepared at1784/120/284 optional228/208 scoped114 behind combineda653.

- 2026-10-08: Pager source7284 is strictly locally qualified at1712 standard entries/eight profiles,120 installed identities,268 BSD default-X invocations,optional219/199 and scoped105. Both retained AMD64 topology timing failures have three unchanged affected passes; cause is unestablished. Seven complete final archives validate. Canonical text3c37 combined qualification is dispatched at required1736/120/276 optional222/202 scoped108. [Pager evidence](../verification/VERIFICATION-2026-10-08-PAGER-MONITOR.md).

- 2026-10-08: Pager grid/scale source6e01 is strictly focused-qualified: normal/scoped Linux11 C +23 actual and native BSD ARM6411 C +21 actual per profile. Complete279/124/143 payloads validate1407 source hashes/modes and exact runners/outcomes. Checked Rows/Columns preparation, displayed-desk shape/reconfigure traversal and positive DesktopScale preparation join the three parser9f17 stories in one six-story/fourteen-path checkpoint at required1800/120/288 optional230/210 scoped116 behind sourcea653. No separate parser matrix. Initial missing-header build failure is retained; remaining derived geometry is next. [Grid evidence](../verification/VERIFICATION-2026-10-08-PAGER-GRID.md).

- 2026-10-08: four Pager dimension stories are strictly focused-qualified at sourcece40: normal/scoped Linux11 C +23 actual and BSD ARM6411 C +21 actual per profile. Complete291/125/144 payloads validate1407 source hashes/modes and exact runners/outcomes. A real previous-source label×INT_MAX-row overflow is retained and repaired. Checked window/cell/icon/viewport arithmetic and X request bounds fold into the undispatched parser/grid batch: one ten-story/fourteen-path checkpoint at required1800/120/288 optional230/210 scoped116 behind sourcea653. Window projection, minimum-size inputs, drag waits and resource-area bounds remain open. [Dimensions evidence](../verification/VERIFICATION-2026-10-08-PAGER-DIMENSIONS.md).

- 2026-10-08: Pager projection/metric source3074 is strictly focused-qualified at normal/scoped Linux11 C +23 actual and native BSD ARM6411 C +21 actual per profile. Complete305/127/146 payloads validate1407 source hashes/modes and exact runners/outcomes. Wide forward/inverse window projection, typed border/minimum parsing and unused percentage-helper removal join the undispatched numeric/rendering checkpoint:14 related stories/fifteen owning paths, required1800/120/288 optional230/210 scoped116 behind sourcea653. A real preceding-source endpoint arithmetic regression and initial client lookup failure remain retained; no final-source focused failure. Drag lifetime and remaining pointer/resource-area work stay open. [Projection evidence](../verification/VERIFICATION-2026-10-08-PAGER-PROJECTION.md).

- 2026-10-08: canonical-text source3c37 is strictly locally qualified:1736 standard entries/eight compiler profiles,120 installed identities,276 default-BSD-X drivers,optional222/202 and scoped108. Seven complete final archives validate1393 hashes/modes and exact runners/outcomes; no combined correction or affected rerun. Successors a653/3074 remain undispatched. [Report](../verification/VERIFICATION-2026-10-08-UI-TEXT.md).

- 2026-10-08: MAINT-02/I18N-01 candidate language discovery and complete all-language publication reach the focused maintenance checkpoint. All30 macOS maintenance tests pass; normal Linux/BSD ARM64 gettext matches138 legacy message entries and all11 catalogs in both modes. Three clean catalog-only Meson fixtures regenerate/install33 exact identities without committed GMO inputs. Guest tool/clock/package-manager changes are recorded. Whole-source/AMD64 adoption gates remain; no predecessor or committed translation was removed. [Report](../verification/VERIFICATION-2026-10-08-I18N-MAINTENANCE.md).

- 2026-10-08: GEN-01 modern generation is focused-qualified for ordinary shipped configurations on all six native targets. Two generations produce identical3 C/header files plus generator metadata. All13 scripts parse with identical window/widget/variable/case/instruction/block structures against verified native3c37 objects;78 comparisons/156 successful parses and exact source/object identities validate. Runtime parser and legacy helper remain unchanged; diagnostics/execution/adoption gates remain. [Report](../verification/VERIFICATION-2026-10-08-PARSER-GENERATION.md).

- 2026-10-08: I18N-01 corrects four empty Language metadata fields only. Linux/BSD ARM64 all24 default/fuzzy comparisons preserve translated messages and clear old header warnings; macOS all11 default catalogs compile without those warnings. Separate six-file metadata snapshot/evidence preserves exact updated source; old34-file checkpoint remains historical. No committed GMO is replaced. [Report](../verification/VERIFICATION-2026-10-08-I18N-MAINTENANCE.md).

- 2026-10-08: the four-story core performance batch is focused-qualified. Ordered/equal scheduler insertion becomes linear; profiler workload/identity selection and final child-log collection pass; AutoDetect combines only adjacent size requests from a bounded queued snapshot. Final normal Linux AMD64/ARM64, default BSD ARM64 and scoped core controls pass; regular/scoped Linux also pass seven scale/interaction cases. Source005f freezes1409 files/twelve owning paths after retained3074. Full-source/BSD AMD64/install/optional gates and extensive runner preparation remain; paused matrices stay undispatched. [Report](../verification/VERIFICATION-2026-10-08-CORE-PERFORMANCE.md).

- 2026-10-11: the current core responsiveness milestone is strictly locally qualified. Final test-only source01c2 retains unchanged production005f and includes inherited a653/3074: 1816 entries/eight compiler profiles, 120 installed identities, 300 default-BSD-X drivers, optional232/212 and scoped118. Seven archives validate1409 hashes/modes, copied runners, installed bytes and exact affected-test derivations. Original monitor/Pager/desktop fixture failures and preparation recoveries remain retained; no configuration migration. All26 man pages and 27 HTML outputs render. Separate predecessor matrices are superseded. Native Linux release sanitizer CI, physical desktop checks and broader backlog remain open. [Combined report](../verification/VERIFICATION-2026-10-11-CORE-PERFORMANCE.md).

- 2026-10-11: GEN-01 / MAINT-02 follows the accepted core milestone as one coherent maintenance batch. Modern generated runtime, scanner header ordering, generation provenance and the portable developer wrapper are implemented after strict eight-profile candidate checks. The original TCG colorset timeout remains unexplained; baseline and unchanged affected retry pass. Combined production qualification remains pending. [Adoption report](../verification/VERIFICATION-2026-10-11-PARSER-ADOPTION.md).

- 2026-10-11: I18N-01 separately extends focused evidence to AMD64 while parser qualification runs: all15 unit checks pass; Linux real gettext preserves138 message keys, passes22 direct catalog comparisons and11 updates, and stages11 regenerated catalogs without committed GMO inputs. Both BSD AMD64 attempts stop after passing units because gettext developer programs are absent; no package/runtime change or predecessor removal is made. [Report](../verification/VERIFICATION-2026-10-11-I18N-AMD64.md).

- 2026-10-11: GEN-01 / MAINT-02 modern parser/runtime and developer-wrapper batch reaches the locally qualified2514 checkpoint:1816 full standard entries across eight compiler profiles,120 verified staged code identities,48 installed-module fixtures on four default BSD servers, optional232/212 suites,15 scoped sanitizers and24 affected tooling passes. Seven production and six tooling archives validate exact source/runner scopes. Wider Git-inventory failures and the original candidate timeout remain retained; no FVWM configuration migration or release/native-CI claim. [Report](../verification/VERIFICATION-2026-10-11-PARSER-ADOPTION.md).

- 2026-10-11: I18N-01 AMD64 focused generation/catalog-only checkpoint completes on all three targets:15 units, native138-key parity each,66 direct catalog comparisons,33 updates and33 exact staged catalog identities. Missing developer-tool attempts, subsequent package preparation (including FreeBSD pkg self-update) and affected-only recovery are retained. Whole-source/release/distribution/reference adoption gates remain; no legacy helper/GMO removal or configuration migration. [Report](../verification/VERIFICATION-2026-10-11-I18N-AMD64.md).

- 2026-10-11: I18N-01/MAINT-02 translation maintenance is locally adopted after one combined whole-source2663 checkpoint:1743 entries/eight profiles,120 staged code identities,77 catalogs,30 native NLS fixtures and30 retained translation units. All six whole-source extractions match138 keys. Deterministic clean-fixture exports and twelve final archives validate source/modes, runners, registration, complete logs and install bytes. Initial fixture/metadata/upload failures and signed ARM64 package preparation remain retained. Ten unused GMO files and the old helper are retired only after live-owner guards and exact backup. No FVWM configuration migration or public-release/native-CI claim. [Report](../verification/VERIFICATION-2026-10-11-I18N-ADOPTION.md).

- 2026-10-11: the user selects remaining font/modal service work. The coherent 3bb3 batch implements shared bounded readiness, active-widget mutation cancellation, optional selection servicing and checked Unicode/font-set conversion. Focused Linux/default nested-X and native BSD ARM64 controls pass; combined qualification is running. Prior harness failures remain retained. [Report](../verification/VERIFICATION-2026-10-11-FONT-MODAL.md).

- 2026-10-11: the font/modal checkpoint is strictly locally qualified at final69af, with full baseline3bb3 retained:2229 full/optional entries,150 staged code identities,99 catalogs,52 default-BSD-X and8 scoped checks. The four-path resource-revision correction passes104 standard,23 optional,13 scoped and52 default-BSD-X drivers with11 exact module stages. Six baseline/five companion/six correction archives validate1403 source hashes/modes, executed runner versions, consumer identity, registrations/deadlines and stage transforms. Man/HTML render and owning source/whitespace/reference checks pass. Failed preparation and non-reproducing address-reuse controls remain retained. Configuration migration and new dependencies are unnecessary; TEXT-01, broader resource budgets and native release CI/physical checks remain separate. [Report](../verification/VERIFICATION-2026-10-11-FONT-MODAL.md).

- 2026-10-11: the four-story Prompt/protocol/utility-foundation batch is strictly locally qualified at final397c with baselineadc5 retained:2276 full/optional entries,159 staged code identities,99 catalogs,27 final affected entries,four Go race/vet controls,nine Go stages,eight default-BSD-X fixtures and three scoped C sanitizer checks. Twelve acceptance archives validate1414 baseline/1415 final source hashes/modes, executed runners, registered commands/deadlines, installed consumers and complete gzip streams. Fifteen utility parity fixtures and checked metadata generation are adopted; no utility/FvwmCommand port or Perl retirement is claimed. Native Go1.22.2/isolated1.27.0 evidence, initial SDK/cache/fixture/runner failures and affected recoveries remain retained. Prompt man/HTML rendering and owning source/reference checks pass. No configuration migration or new mandatory dependency; native release CI and physical checks remain separate. [Report](../verification/VERIFICATION-2026-10-11-PROMPT-METADATA.md).

- 2026-10-12: CI-01/monitor/protocol audit checkpoint `ebd1` qualifies affected
  local checks across Linux/FreeBSD/OpenBSD AMD64/ARM64:30 X invocations and30
  native gate contract cases, with unchanged accepted core/module identities.
  Script snapshots now wait for application-level input acknowledgement; portable
  setup has one owner. OpenBSD AMD64's30-second infrastructure timeout and its
  deadline-only180-second follow-up are retained. A fixed32-row reconciliation
  identifies current required gaps without resetting accepted geometry/transfer
  work. Workflow pins are candidates outside live workflows; asset/native-CI
  and release ownership remain open. See the current checkpoint report/coverage.

- 2026-10-12: the FvwmCommand client batch is locally qualified at composed295e / runtime-controls f274. Six targets pass162 final peers,60 Prompt regressions,18 Go package results,14 real-X invocations/84 cases,12 tagged stages and12 exact legacy help/version comparisons. Linux race/vet and actual race-instrumented clients pass; unchanged C/core/MFL identities reuse accepted coverage. Manual rendering/CLI startup samples and retained fixture/cold-cache/harness failures are recorded. Go-enabled builds adopt the client; disabled-Go Python/default-profile migration, Perl utilities/retirement and native release CI remain separate. No configuration migration or new dependency. [Report](../verification/VERIFICATION-2026-10-12-COMMAND-PORT.md).

- 2026-10-12: CI-01 local client-profile/default-X batch is qualified at finald751 with unchanged C/header/Go sources. Six targets pass444 ordinary peers,78 final pure contracts,12 nested-X and8 authenticated default-BSD-X fixtures with4 unauthenticated-client refusals; installed native identities and Linux actual race clients pass. A fresh Linux ARM64 Go gate and13 verified asset downloads supplement candidate structure checks. Socket readiness, Xenocara authority reread and Meson target-selector failures are retained with precise repairs. Candidates stay inactive; provider hash/default-X enforcement, container contents and actual native release CI remain open. Installed utility ports are next. [Report](../verification/VERIFICATION-2026-10-12-CI-PROFILES.md).

- 2026-10-12: UTIL-01 first standalone utility port is locally qualified at final9ab4/runtimec019. Go-enabled fvwm-menu-xlock preserves recorded CLI/menu behavior with direct five-second/1 MiB help probing and streaming formatting. Six target/profile/install/X checks, Linux actual race utilities and a fresh Go gate pass; source/identity/driver composition validates. Initial buffer-copy, fixture-cleanup, emulated-suite deadline and default-X readiness failures remain in evidence. Perl fallback remains; fvwm-menu-directory and fvwm-convert-2.6 proceed at separate checkpoints. No configuration migration or new dependency. [Report](../verification/VERIFICATION-2026-10-12-XLOCK-PORT.md).

- 2026-10-12: UTIL-01 directory utility port is locally qualified at a7e6. Six target/profile/install/X checks and Linux race utilities pass; exact source, installed identities and unchanged core/MFL identities validate. Go-enabled builds cache metadata/format plans and replace reuse-mode shell state writes with an owned atomic helper. Existing configuration options and plain-text state remain usable; disabled-Go retains Perl. Documentation records limits and the synchronous-filesystem gap. Converter is the next separate checkpoint. [Report](../verification/VERIFICATION-2026-10-12-DIRECTORY-PORT.md).

- 2026-10-12: UTIL-01 converter port is locally qualified at finalb6ca. Six targets pass966 ordinary/race conversion/file cases,270 recorded observations,36 native gate controls,36 ordinary/twelve race Go package results and twelve tagged stages. Exact source, runner/log and installed/tested ELF/fallback identities validate. Initial63c9 passes are retained; final review corrected total missing-Read accounting with a ninth unit and affected rerun using owned caches. Private complete outputs refuse replacement; heuristic bytes and runtime configuration syntax stay unchanged. Manual renders and installed/example/contrib classification pass; no new dependency or configuration migration. The installed Script communication example is the next separate fixture/port checkpoint. Full XDG/runtime and Perl retirement remain separate. [Report](../verification/VERIFICATION-2026-10-12-CONVERTER-PORT.md), [ownership](../verification/RECONCILIATION-2026-10-12-UTILITY-CONSUMERS.md).

- 2026-10-12: UTIL-01 installed Script communication example is locally qualified at final `6fcc`. The stdlib Go helper pins its directory, owns private FIFO entries, bounds connected reads/replies and preserves the borrowed Script process. Paired Go/Perl consumers, 546 normal/race transport controls, thirty selected registered entries, twelve tagged stages and eighteen native-X invocations/90 button requests pass across six targets; four default BSD servers use private authority. Final fixture retries retain 24 unchanged entries and fourteen Linux race package results after explicit source/binary checks. Initial Meson quoting, Script diagnostic syntax, emulated-transfer budgeting and FIFO-probe/status races remain in evidence. Source/install/runner composition and manual renders validate. The Perl file remains installed; no configuration migration or new dependency. Small utility/example checkpoints are complete; full XDG provider/frontend fixtures and later runtime/retirement gates remain separate. [Report](../verification/VERIFICATION-2026-10-12-SCRIPT-COM-PORT.md).

- 2026-10-12: Full XDG menu provider/frontend fixture checkpoint is locally qualified at `efe8`. Six targets pass 52 distinct observations each (thirteen CLI/paired Form and thirty-nine real PyXDG/XML), plus six exact Meson registration repeats: 390 observation executions. Source/runner/oracle/log identities validate; existing producers match the preceding Script checkpoint. An isolated checksum-pinned PyXDG 0.28 oracle introduces no installed dependency. Recorded discovery/preference/field-code/visibility/icon defects are not future parity requirements. Local Python 3.14 oracle failure and host Meson-name validation correction are documented. No production code, core/X/install qualification or interpreter retirement is claimed. Next is the coordinated full Go provider/frontend implementation with remaining normative, ownership and installed/native-X gates, separate from the other chat's desktop/runtime work. [Report](../verification/VERIFICATION-2026-10-12-XDG-FIXTURES.md).

- 2026-10-12: RUNTIME-GO-01 full XDG provider port input-policy foundation is locally qualified at `d33f`. Three stories provide bounded desktop/localized/list/visibility policy, literal Exec expansion and ordered XML/rule policy. Six targets pass eight Go packages, vet and stdlib dependency checks; both Linux race packages pass. Eleven top-level tests/121 named subtests yield 968 subtest executions across ordinary/race runs. All 480 predecessor Go files are unchanged; no runtime/install/X activation or new dependency. Initial quote-fixture and host dispatch-spacing failures are retained. Full provider discovery/resolution/rendering, paired native settings, installed/native-X gates and Perl retirement remain open. [Report](../verification/VERIFICATION-2026-10-12-XDG-POLICY.md).

- 2026-10-12: RUNTIME-GO-01 full XDG port advances through four discovery/preference stories, qualified at `9337`. Explicit XDG paths, deterministic menu precedence, recursive desktop IDs/last-AppDir pools with hidden overrides and legacy whole-tail preference parsing/encoding pass. Six targets qualify eight Go packages, vet/stdlib checks and 20 top-level tests/230 named subtests; both Linux race runs pass, yielding 48 ordinary/two race package outcomes and 1840 subtest executions. All 486 predecessor files and installed Python/Perl producers are unchanged. No new dependency, configuration migration, file writer or runtime/X activation is claimed. Full XML merging/allocation/rendering, direct paired Form save/export, installed/native-X gates and retirement remain open. [Report](../verification/VERIFICATION-2026-10-12-XDG-DISCOVERY.md).

- 2026-10-12: RUNTIME-GO-01 full XDG port adds three ordered-allocation stories, qualified at `be8e`. Ordered Include/Exclude, excluded-but-allocated source tracking, child-first two-pass OnlyUnallocated, stable output, immutable inputs, shared category caching and aggregate item/storage/work bounds pass. Six targets qualify eight Go packages and 24 top tests/265 named subtests, plus vet/stdlib checks; both Linux policy race runs pass. Strict source/proof/runner/test-set validation yields 48 ordinary/two race package outcomes and 2120 subtest executions. All 492 predecessor Go files are unchanged. Full merging/plan construction, layout/rendering, direct paired Form save/export, install/native-X and retirement remain open. No production caller, dependency or configuration migration is introduced. [Report](../verification/VERIFICATION-2026-10-12-XDG-ALLOCATION.md).

- 2026-10-12: The utility-family/XDG port milestone is locally qualified and adopted at `04c1`, with unchanged runtime `cb13`. Six targets/eight compiler profiles compose 1982 full-suite entries and 134 affected callback checks; 25 archives validate source/modes, actual executed runners, registrations, logs and stage identities. Final audits validate 90 installed native identities and independently captured provider/shim bytes; six actual staged core/Form/provider checks and six installed legacy entry consumers pass. Four authenticated default BSD servers, 60 ordinary/twenty race Go package results (98/421 tests/subtests per run), 36 final gate units, minimal CLI30, scoped17 and six manual profiles pass. Initial harness errors, image/topology timing failures, unchanged retries and the older-stage capture error remain in evidence; causes are not invented. Shared callback type/ctype correction is qualified; disabled-Go predecessors and stage5 Perl retirement remain separate. No configuration migration or new mandatory library. Native release CI, CI asset-provider/workflow adoption, physical support and the other chat's desktop runtime remain separate. [Report](../verification/VERIFICATION-2026-10-12-XDG-PORT.md).

- 2026-10-13: CI-01's three-story asset preflight is locally qualified at `4bd0`: strict existing lock selection, verified independent private cache/output and finite subprocess acquisition. Six targets pass23 tests each;13 actual release downloads and13 offline cache hits independently verify3,832,706,906 bytes per set. Native failure logs retain stopped transports, OpenBSD gzip collector refusal and ordinary-worker fixture timeouts; final success-case startup allowances retain the separate one-second stall control. No C/runtime/config/dependency changes; no downloaded inputs execute, decompress or boot. The action downloads another runtime and uses mutable boot caches, so an unconsumed preflight is not execution protection. An external CI-provider choice is proposed before replacement, under AGENTS.md's dependency constraint. Actual native CI/default-X/provider execution and publication remain separate. [Report](../verification/VERIFICATION-2026-10-13-CI-ASSETS.md), [provider proposal](../decisions/CI-VM-PROVIDER-PROPOSAL-2026-10-13.md).

- 2026-10-13: The user approved CI-01's bounded repository-owned QEMU gate, replacing the inactive vmactions/AnyVM wrapper. Implement checked acquisition, fresh-image extraction, private job authentication, scoped process/SSH ownership and four actual provider/default-X qualification profiles before workflow adoption. Publishing and actual remote CI remain separate. [Approved contract](../decisions/CI-VM-PROVIDER-PROPOSAL-2026-10-13.md).


- 2026-10-13: CI-01's approved owned QEMU runner is affected-qualified at source `5200` / policy `9c50`. Six targets pass 294 native units; final same-size cache/extraction/boot/gate/deadline/cancellation controls and a long-script EOF fixture pass. Four actual pinned images boot with owned authentication, and all four authenticated default-X startup setups pass. OpenBSD AMD64's unsupported native GPU trial is retained; its VESA fixture explicitly opts into guest aperture 2 and clean reboot. All 36 owned job records finish with keys removed; previous guests/disks and the 1502-file accepted donor are preserved. Failed geometry/output/transport/package/hardware/fixture attempts remain. Distinct core/Go preparation avoids imposing the SDK/default-server packages on the core recipe. No C/runtime/configuration migration or new mandatory library. Candidates remain inactive pending the external patched-PNG delivery decision and fresh provider build/install/default-X consumers; native remote release CI remains separate. [Report](../verification/VERIFICATION-2026-10-13-QEMU-PROVIDER.md), [concrete input proposal](../decisions/CI-PNG-INPUT-PROPOSAL-2026-10-13.md).

- 2026-10-13: The user approved the fixed upstream libpng 1.6.59 CI source
  bootstrap. Implement verified finite acquisition, owned builds and actual
  core/SVG transitive-loader qualification on fresh provider images. No
  unverified vendor backport assertion or configuration migration.

- 2026-10-13: The approved CI PNG bootstrap is implemented. A real fixed
  upstream download and 336 final applicable native helper checks pass; private
  builds retain upstream tests and transitive loader identities. Fresh provider
  core/Go/staged/default-X qualification is running. OpenBSD package streaming,
  canonical filenames, IPv4 resolution and arm64/aarch64 mapping corrections
  retain separate failures. Application C/header/Go source is unchanged. See
  the [in-progress bootstrap report](../verification/VERIFICATION-2026-10-13-CI-PNG-BOOTSTRAP.md).

- 2026-10-13: Approved CI-01 PNG bootstrap now passes final helper source027890: 336 checks across six native targets. Both Linux architectures pass GCC/Clang upstream36/probe/loader builds; both fresh FreeBSD standard profiles pass233/staged core+worker and four patched PNG consumers. Streamed OpenBSD Meson/Go failures retain logs; complete signed ordinary packages resolve preparation without trust overrides. A Go cache mismatch is repaired in the owning Meson block; affected Go/install/race/default-X checks at source127339 run separately from accepted C matrices. Fresh OpenBSD standard qualification and full provider acceptance remain in progress. [Report](../verification/VERIFICATION-2026-10-13-CI-PNG-BOOTSTRAP.md).

- 2026-10-13: CI-01 source d243a918 compiles all ten Go test binaries in the owning build before the unchanged180-second runtime gate. Six native component checks pass with60 binary identities and actual uncached runtime results; all1082 C/header/Go sources remain identical to the accepted donor. Linux both architectures pass Go17/staging/race and two actual PNG consumers each; FreeBSD AMD64 passes its fresh Go17/default-X family and clean runner teardown. FreeBSD ARM64 v11 retains an unresolved xlock I/O-wait failure and test-only SDK compilation timeout; its exact xlock binary passes three unchanged27-case controls on the existing p4 guest, and final fresh v12 qualification runs. OpenBSD standard suites and Go provider jobs continue. [Report](../verification/VERIFICATION-2026-10-13-CI-PNG-BOOTSTRAP.md).

- 2026-10-13: CI-01 final focused source23c6 gives the four bounded15-second verification-profile calls a75-second outer allowance; twelve cases pass on six targets with application/inner deadlines unchanged. Both OpenBSD standard runs retain232 passes and the original 30-second fixture timeout; affected fresh core staging/PNG gates run without repeating those232 entries. Sourcecec1 synchronizes the staged Script replacement fixture with an open reader and holds its writer through cancellation; eighteen complete native repetitions retain strict diagnostics, neighboring/replacement state and helper hashes. Production C/header/Go sources remain unchanged. Both FreeBSD fresh Go/default-X checkpoints pass, including corrected ARM64 transport41.32 seconds and clean teardown; OpenBSD AMD64 passes Go17/installed7/default-X6/two PNG consumers. OpenBSD ARM64 staged completion remains in progress after its retained fixture race. [Report](../verification/VERIFICATION-2026-10-13-CI-PNG-BOOTSTRAP.md).

- 2026-10-13: CI-01 approved PNG/provider checkpoint is locally qualified at finalcec1 with all1082 C/header/Go identities preserved. Helper027890 passes336 on six targets; Linux GCC/Clang PNG builds and both Go17/staged7/race/PNG2 profiles pass. Four BSD standard/install profiles qualify233 each (OpenBSD retained232 plus four affected controls, matching compiler/dependency/configuration, staged PNG4); four BSD Go families pass17/installed7/default-X6/PNG2, with24 total default-X fixtures and20 cookie-less refusals. Final OpenBSD ARM64 transport30.00 seconds, strict staged Script readiness and clean teardown pass. Sixty component test-binary identities, six uncached runtime gates, twelve profile cases and eighteen complete Script controls supplement exact archive/source/consumer audits. Failed trials, subsequent initial FreeBSD Go failures and Linux collection correction stay retained. Candidate-only artifact additions preserve actual loader receipts; active workflows are unchanged. Actual native release CI/workflow adoption remain blocked on an unconfigured repository destination; inherited container contents, physical support and publication remain separate. [Final bootstrap report](../verification/VERIFICATION-2026-10-13-CI-PNG-BOOTSTRAP.md).

- 2026-10-13: The maintainer requested private gonz0w/aether-desktop, PR review, roadmap issues/Project and a brief maintained README, referencing DNS/Nomvium conventions. All review/tests/lint/validation run locally; Actions is disabled and inherited workflow/bot/funding metadata is archived. This supersedes remote-CI/workflow-adoption requirements while preserving native CPU, sanitizer, X11/default-server, hardware and release evidence gaps. Signed commits, author DCO, manual tracker/issue/Project reconciliation and coherent review batches are adopted. Repository bootstrap publishes the qualified frozen snapshot, excluding another chat's newer runtime edits; the original dirty checkout, builds and VM evidence are preserved. [Approved policy](../decisions/LOCAL-REVIEW-GITHUB-2026-10-13.md).

- 2026-10-13: Private [gonz0w/aether-desktop](https://github.com/gonz0w/aether-desktop) is seeded from qualifiedcec1 with upstream history and all1082 C/header/Go files preserved. Actions is disabled before publication; active PR/signature/linear-history/conversation main rules and immutable v-tags are configured with no bypass/required remote checks. [Project6](https://github.com/users/gonz0w/projects/6) mirrors all81 stable tracker IDs, ten milestones and 27 native prerequisites; twelve scoped accepted-component backfills do not close broader release gates. Remaining monitor/protocol and runtime-controller work is correctly assigned to stage5. Local foundation verification passes96 on macOS with5 explicit Meson skips; those5 pass in the isolated Linux ARM64 lab. Legacy imported whitespace and transient Project502 remain retained. Signed [PR #83](https://github.com/gonz0w/aether-desktop/pull/83) is the bounded local-review/roadmap foundation for maintainer review, not an automatic merge/release. [Setup report](../verification/VERIFICATION-2026-10-13-GITHUB-FOUNDATION.md).

- 2026-10-13: MAINT-02 source-tool child #84/#85 is one locally qualified review batch: bounded file hashing and disk-spooled development archives, Go directive/manifest provenance and explicit pkg-config absence. 75 affected Linux/BSD passes retain 15 missing-Git skips; macOS portable 111 passes/five native-Meson skips and archive byte parity are recorded. No configuration, dependency or runtime change; source-release adoption stays separate. [Report](../verification/VERIFICATION-2026-10-13-SOURCE-TOOLS.md).

- 2026-10-13: The maintainer requested reduced build/PR overhead. MAINT-02 #87 groups scalar-option/source identity reuse, no redundant install build and explicit one-PR checkpoint cadence. Final 72 affected Linux/BSD policy/Meson cases pass, with test-only prerequisites preserved; macOS portable 121 passes/seven native-Meson skips and the earlier OpenBSD timeout/retry remain explicit. Related docs/evidence stay together; existing runtime matrices and qualification cache-refresh contracts are unchanged. [Report](../verification/VERIFICATION-2026-10-13-BUILD-EFFICIENCY.md).

- 2026-10-13: MAINT-02 #89 restores the published developer-document/evidence closure: 370 frozen originals, exact receipt data and explicit portable/historical navigation. Current offline file-link checks pass; 96 native Python policy controls and local 137 passes/seven native-Meson skips are recorded. Runtime/source/dependency/default/automation adoption is unchanged; broader source-release and DOCS-01 gates remain. [Report](../verification/VERIFICATION-2026-10-13-DOCUMENTATION-EVIDENCE.md).

- 2026-10-14: LIB-03 child #91 combines six-target advisory/source triage, removal of unused Logrus and one offline native checkpoint. All 426 retained third-party vendor payload files and six used pins are unchanged; 42 executables, 60 Go package results, 3114 test/subtest records, vet and 60 Prompt observations pass. The old Go 1.22.2 scan retains conservative findings and reviewed platform/input limits. Patched optional compiler support is a proposed external requirement, not adopted. Documentation child #89 merged in PR #90 and its board state is reconciled. [Report](../verification/VERIFICATION-2026-10-14-GO-DEPENDENCIES.md).

- 2026-10-14: The user approves current patched Go unless major issues emerge. LIB-03 #12/#91 completes the optional stable compiler policy and combined six-target SDK checkpoint without a first-party C/Go or configuration-format change. Actual Go 1.26.9 is also tested. The BSD provider recipe selects fixed verified Go 1.27.2 SDKs privately; its source/registration/refusal and four BSD extraction controls pass. Two OpenBSD AMD64 VESA startup faults precede any client, then unchanged old/current client and Script replacement controls pass; cause remains unestablished under LIB-07 #93. The original archives are retained and no WM/full distribution matrix is repeated. [Report](../verification/VERIFICATION-2026-10-14-GO-BASELINE.md).

- 2026-10-14: LIB-07 #93 groups server-only repetition, truthful attempt/dependency receipts, cancellation/teardown and signed-updated/rebooted guest comparison in one diagnostic PR. Affected six-target checks pass; original startup failures, preparation lock refusal and extra dispatch controls remain explicit. Cause/repair remains open. Go PR #92 merged; LIB-03/#91 are complete for their bounded compiler/dependency checkpoint. [Report](../verification/VERIFICATION-2026-10-14-BSD-X-STARTUP.md).

- 2026-10-14: The user defers LIB-07 #93 until much later and resumes the window-manager backlog. CACHE-01 #33 qualifies measured variant filtering, reload/refusal and retained pixels in one combined checkpoint. A 65-variant lookup now checks one file stamp instead of 65. Eight standard compiler profiles across six targets pass 1936 entries; optional profiles add 423, default BSD servers pass 12 cache/staged-WM fixtures, and instrumented cache checks pass. 150 installed code identities and 99 catalogs validate. Broader profiling and release/hardware gates remain open. [Report](../verification/VERIFICATION-2026-10-14-PICTURE-CACHE.md).

- 2026-10-14: PR #95 is merged; the user continues window-manager backlog work. LOOP-01 qualifies native poll/deadlines, shared pinned snapshots and actual-core continuation/order/retirement coverage in one combined checkpoint. Typed native poll snapshots and existing death-row pins now serve ordinary/interactive core waits. Eight standard compiler profiles pass 1944 entries across six targets; optional profiles add 425, default BSD servers pass 16 core/cache/interactive geometry fixtures, and two instrumented checks pass. 150 installed code identities and 99 catalogs validate. Broader descriptor/runtime release gates remain open. [Report](../verification/VERIFICATION-2026-10-14-CORE-READINESS.md).

- 2026-10-15: PR #96 merged; the user continues LOOP-01 through the synchronous-wait checkpoint. Unlock, blocked-output and startup waits use native poll with shared absolute-deadline conversion. Retained full coverage passes 1944 standard and 425 optional entries; the final timeout refinement passes 50 affected entries across the same profiles. 150 final installed code identities and 99 catalogs match. Default BSD X passes 20+8 fixtures; three scoped sanitizer entries pass. Broader admission/runtime/release audits remain open. #93 remains deferred. [Report](../verification/VERIFICATION-2026-10-15-MODULE-WAITS.md).

- 2026-10-15: PR #98 merged. STYLE-01's three-story actual-core baseline measures distinct-ID simplification, ordered late lookup and bulk-update matching inside the server grab. The affected checkpoint passes ten profiles, four authenticated default BSD servers and scoped sanitizer: 165 workload observations, unchanged update-ordering controls and 150 code/99 catalog identities. Production optimization remains queued; the parent full suite's two timing gaps remain open and #93 stays deferred. [Report](../verification/VERIFICATION-2026-10-15-STYLE-PROFILE.md).

- 2026-10-15: PR #99 merged. STYLE-01's distinct-ID filter is reviewable in PR #100: fixed 4-KiB transient storage skips unique-ID backward scans, reducing 2016/8128/32640 measured comparisons to zero. All affected tests pass ten profiles, four default BSD X targets and scoped sanitizer. Full scope retains seven original failures; seven unchanged controls pass three and fail four OpenBSD AMD64 cases, leaving its fresh install/staged geometry unperformed. Nine fresh stages validate 135 code/88 catalog identities; 18 geometry invocations, 330 workloads and 120 update observations pass. Full platform/native-CPU/hardware/release and broader matching/grab/repeated-ID work remain open; #93 stays deferred. [Report](../verification/VERIFICATION-2026-10-15-STYLE-FILTER.md).

- 2026-10-15: The user requested faster development through larger implementation batches and less frequent expensive tests. Default to three to five substantive related improvements per combined checkpoint; tests/probes/docs do not inflate that count. Use focused incremental checks between improvements, one required broad qualification pass at the batch boundary, targeted reruns after fixes and documentation-only checks for upkeep. Preserve known failures and final acceptance coverage. [Cadence](../WORKFLOW.md#implementation-batches-and-test-cadence).

- 2026-10-15: PR #100 merged. The user approved continued backlog work with larger substantive batches. STYLE-01 now implements prepared literal/universal matching, prefix rejection, compatibility-field deduplication and early WindowID rejection, plus the reproduced Name-before-WindowID parser repair. Focused Linux policy/filter/core/update checks pass; a single combined checkpoint is running on a frozen candidate with at most two guest jobs concurrently. Prior broad failures stay visible; #93 remains deferred. [Evidence](../verification/VERIFICATION-2026-10-15-STYLE-MATCHING.md).

- 2026-10-15: STYLE-01 five-item matching batch is reviewable in PR #101. Five related matching improvements share one checkpoint. All four affected tests pass ten profiles; core/update probes pass four default BSD X targets, and four scoped sanitizer checks pass. Original full runs pass 1967/1976 standard and 433/433 optional entries. Controls leave five OpenBSD AMD64 gaps and its fresh-install gap open. Nine fresh stages verify 135 code/88 catalog identities; 18 geometry invocations, 330 workloads and 90 matching-cost rows pass. Original failures and exact source/profile scope remain visible; native-CPU/hardware/release and broader matching/grab owners remain open. One matrix run for five substantive items, no retries of previously known failures and one authenticated default display per BSD target implement the clarified cadence. #93 remains deferred. [Report](../verification/VERIFICATION-2026-10-15-STYLE-MATCHING.md).

- 2026-10-15: PR #101 merged. STATE-01 begins a three-item traversal/dispatch batch with focused Linux and OpenBSD ARM64 passes. The single combined checkpoint preserves existing barriers and prior failures; #93 remains deferred. [Report](../verification/VERIFICATION-2026-10-15-EWMH-STATE.md).

- 2026-10-15: STATE-01 traversal batch is reviewable in PR #102. Three related improvements share one checkpoint. Eight affected/retained entries pass ten profiles; core probes pass four default BSD X targets, and three scoped sanitizer entries pass. Original full runs pass 1990/1992 standard and 437/437 optional entries. Fresh 8 stages verify 120 code/77 catalog identities; 16 geometry invocations pass. Exact broader failures/install gaps remain in the report. One combined matrix serves all three substantive improvements; exact failures/source/profile scope remain explicit. VESA #93 stays deferred. [Report](../verification/VERIFICATION-2026-10-15-EWMH-STATE.md).

- 2026-10-16: PR #102 merged. STYLE-01 implements a three-item wildcard batch with focused Linux checks passed; one combined checkpoint is pending. VESA #93 remains deferred. [Report](../verification/VERIFICATION-2026-10-16-STYLE-WILDCARDS.md).

- 2026-10-16: STYLE-01 wildcard checkpoint is locally qualified; Three related wildcard improvements are locally qualified. The original matrix records 1988/1992 standard and 437/437 optional passes; its four BSD counter assertions are resolved by portable outer-call accounting. Final affected scope passes 30 native entries, three scoped sanitizer entries and ten staged client probes / 70 cases; all ten stages verify 150 code/99 catalogs. Four final default BSD displays add eight geometry invocations / 56 cases. One full matrix serves the batch; corrected results and failures retain exact source scopes. [Report](../verification/VERIFICATION-2026-10-16-STYLE-WILDCARDS.md). Public PR review proceeds under the [hosting decision](../decisions/PUBLIC-HOSTING-2026-10-16.md). VESA #93 remains deferred.

- 2026-10-16: PR #103 merged. STYLE-01 continues with one three-story repeated-ID simplification batch. Native Linux baseline records 65 string comparisons, 65 unrelated prefix visits and three surviving records; focused candidates reduce these to one, one and two with unchanged lookup outcomes. Combined six-target qualification follows the focused checks; VESA #93 remains deferred. [Report](../verification/VERIFICATION-2026-10-16-STYLE-SIMPLIFICATION.md).

- 2026-10-16: STYLE-01 three-story repeated-ID checkpoint is locally qualified in PR #104. Three repeated-ID improvements are locally qualified. Original observations pass 1991/1992 standard and 437/437 optional entries across six targets / ten profiles. The one failed startup fixture is corrected and passes on unchanged binaries; its original failure remains visible. 4 scoped sanitizer entries pass. 10 fresh stages bind 150 code/99 catalogs; four default BSD displays and 10 staged real-client invocations pass. One full checkpoint serves the batch; preparation failures and scoped limitations remain explicit. [Report](../verification/VERIFICATION-2026-10-16-STYLE-SIMPLIFICATION.md). VESA #93 remains deferred.

- 2026-10-18: PR #104 merged. STYLE-01 continues with three related ordered
  candidate-lookup improvements, retaining original matching and precedence.
  Focused Linux and OpenBSD ARM64 checks pass; one combined checkpoint remains
  pending. VESA #93 remains deferred.
  [Report](../verification/VERIFICATION-2026-10-18-STYLE-LOOKUP.md).

- 2026-10-18: STYLE-01 ordered candidate lookup is ready for review in PR #105. Three ordered candidate paths share one checkpoint. Original observations pass 1989/1992 standard and 437/437 optional entries across six targets / ten profiles; 4 scoped sanitizer entries pass. 10 fresh stages bind 150 code/99 catalog identities. 5 authenticated default BSD displays and 10 staged real-client invocations pass. One full matrix serves the batch; hashing/collision/cold-build and release limitations remain explicit. [Report](../verification/VERIFICATION-2026-10-18-STYLE-LOOKUP.md). VESA #93 stays deferred.

- 2026-10-18: STYLE-01 #38 subject work completes one three-story checkpoint in
  [PR #106](https://github.com/gonz0w/aether-desktop/pull/106): deferred compatibility
  comparisons, domain-selective index queries and shared hash/length scans.
  Exact source, focused checks, one combined matrix and release limits are in
  the [report](../verification/VERIFICATION-2026-10-18-STYLE-SUBJECT.md).

- 2026-10-18: MAINT-02/CLEAN-01 interleaves one three-story development-speed checkpoint after merged PR106. PR107 shares 74 production core objects, reduces operation-only style header fanout to 7 and makes index-layout changes private to 2 owner objects. One affected six-target/ten-profile checkpoint passes 70 entries, preserves allocated sections in 1502 core/probe objects and ten WM executables, and verifies 249 fresh staged identities. Four continuations retain earlier successful commands and finish remaining profiles without rerunning passed phases. Portable 166 passes/11 capability skips and exact source/failed-collection scopes are recorded. Broader runtime/default-X/sanitizer evidence and its original failure/control stay with PR106; native-CPU/hardware/release gaps and VESA93 remain separate. [Report](../verification/VERIFICATION-2026-10-18-DEVELOPMENT-BUILD-REUSE.md).

- 2026-10-18: STYLE-01's three unescaped wildcard families complete one combined checkpoint in PR #108 after merged PR #107. Exact-width question rejection, anchored one-star question spans and constant-stack general matching retain the independent legacy predicate and empty-tail/escape behavior. Original runs pass 1992/1992 standard and 437/437 optional entries; four scoped sanitizers, 10 fresh stages, 4 authenticated BSD displays and 630 family rows retain exact source scope. Metadata adds eight bytes per rule on the measured ABI; no universal linear-time/latency claim. Historical failures and release/native-CPU/hardware gaps remain explicit. No full suite is repeated per story/PR/report; VESA #93 stays deferred. [Report](../verification/VERIFICATION-2026-10-18-STYLE-CURSORS.md).

- 2026-10-18: PR #108 merged. STYLE-01 batches exact/minimum length, fixed-position and literal-membership disjointness proofs. Three measured actual-core lists shrink from three records to two with unchanged witness results and deletion; focused Linux/OpenBSD ARM pass four affected entries and twenty real-client cases each. One combined checkpoint follows; no update/grab/lifetime change or global glob replacement is implied. [Report](../verification/VERIFICATION-2026-10-18-STYLE-OVERLAP.md). VESA #93 stays deferred.

- 2026-10-18: PR #109 is ready for review after merged PR #108. Three selector proofs reduce three selected lists from three records to two, preserving reference/collision/matching/removal owners. Final bounded source passes 40/40 affected entries plus four scoped sanitizers, nine fresh stages and four authenticated BSD displays; original broad source passes 1991/1992 standard and 437/437 optional entries. The unchanged OpenBSD AMD64 SVG startup failure and its fresh-install/staged-geometry gap remain under IMAGE-01. No universal latency claim. [Report](../verification/VERIFICATION-2026-10-18-STYLE-OVERLAP.md). One broad matrix serves all three stories; the review bounds correction repeats affected gates only. Proof helpers add no retained metadata/heap storage; existing merge copy/free paths remain. VESA #93 stays deferred.

- 2026-10-18: PR #109 merged. STYLE-01 batches three escaped matching families: decoded fixed widths, anchored one-star spans and constant-stack general cursors. Focused Linux checks pass, including 396396 independent legacy comparisons and 26 real-client cases. Nine measured legacy matcher calls become zero with unchanged results/removal; metadata adds sixteen inline bytes. One combined checkpoint follows; IMAGE-01's SVG startup/install gap remains, and #93 stays deferred. [Report](../verification/VERIFICATION-2026-10-18-STYLE-ESCAPED.md).

- 2026-10-18: PR #110 is ready for review after merged PR #109. Three escaped matching families replace recursive entries with decoded fixed widths, anchored one-star spans and constant-stack general cursors. Nine selected legacy calls become zero with unchanged results/removal. 1991/1991 executed standard and 437/437 optional entries pass; one known required OpenBSD AMD64 SVG test stays omitted under IMAGE-01, preserving its install/staged-geometry gap. Four scoped sanitizers, nine fresh stages, four authenticated BSD displays and 810 family rows pass. Metadata adds sixteen inline bytes; no universal latency/linear-time claim. [Report](../verification/VERIFICATION-2026-10-18-STYLE-ESCAPED.md). One full matrix serves all three stories; no repeat for a story, PR or documentation update. VESA #93 stays deferred.

- 2026-10-18: PR #110 merged. STYLE-01 batches three escaped selector disjointness proofs using decoded lengths, quoted fixed positions and bounded literal membership. Three selected lists reduce from three records to two while reference ownership/results/removal remain asserted. Combined qualification pending; IMAGE-01's known required SVG omission/install gap and deferred #93 stay separate. [Report](../verification/VERIFICATION-2026-10-18-STYLE-ESCAPED-OVERLAP.md).

- 2026-10-18: PR #111 is ready for review after merged PR #110. Three escaped selector proofs use decoded lengths, quoted fixed positions and bounded literal membership. Three selected lists retain two records instead of three, preserving initialized lookup, precedence and removal. Original breadth passes 1991/1991 executed standard and 437/437 optional entries; the final literal-fast-path correction passes 40/40 affected entries plus four scoped sanitizers. Nine final stages, four authenticated BSD displays and 290 final client cases pass. One required OpenBSD AMD64 SVG test stays omitted under IMAGE-01 with its install/staged-geometry gap. No metadata/allocation owner change or universal latency claim. [Report](../verification/VERIFICATION-2026-10-18-STYLE-ESCAPED-OVERLAP.md). One broad matrix plus affected-only review fixes serves the three stories; no full rerun for a story, formatting, docs or PR. Six observed detached guest jobs remain capacity-bound, and each correction waits for its guest’s broad archive before source changes. VESA #93 stays deferred.

- 2026-10-19: PR #111 merged. STATE-01 batches three EWMH atom changes; focused Linux checks pass. The combined checkpoint passes in its executed scope, preserving IMAGE-01's known required SVG omission/install gap and deferred VESA #93. [Report](../verification/VERIFICATION-2026-10-19-EWMH-ATOMS.md).

- 2026-10-19: STATE-01 atom checkpoint is ready for review. Three EWMH atom improvements pass one combined checkpoint: 1991/1991 executed standard and 437/437 optional entries across six targets/ten profiles, three scoped sanitizers, nine fresh stages, four authenticated default BSD displays and 18 geometry invocations/126 cases. The known required OpenBSD AMD64 SVG omission/install gap remains under IMAGE-01. Warm builds and one matrix serve the three items; no full tests repeat for publication. [Report](../verification/VERIFICATION-2026-10-19-EWMH-ATOMS.md).

- 2026-10-19: PR #112 merged. STYLE-01 batches decoded head/tail conflicts and zero-slack interior contradictions; three measured lists reduce from three records to two with unchanged initialized results/removal. Focused checks pass; one combined checkpoint follows. OpenBSD owner storage is byte/mode/mtime-verified and relocated before writes. Known IMAGE-01 required SVG/install gap and deferred VESA #93 remain. [Report](../verification/VERIFICATION-2026-10-19-STYLE-ANCHORS.md).

- 2026-10-19: STYLE-01 decoded-anchor checkpoint is ready for review. Three decoded style proofs pass the affected scope of one combined checkpoint: 1990/1991 executed standard (one retained CI-worker timeout) and 437/437 optional entries across six targets/ten profiles, four scoped sanitizers, nine fresh stages and four authenticated default BSD displays. OpenBSD AMD64 retains the unchanged CI-01 two-second worker failure and IMAGE-01 required SVG omission/install gap. One matrix serves three stories; no full tests repeat for publication. [Report](../verification/VERIFICATION-2026-10-19-STYLE-ANCHORS.md).

- 2026-10-19: PR #113 merged. STYLE-01 field ordering, cached-length refusal and verified-prefix reuse pass focused Linux checks; one combined checkpoint follows, preserving CI/SVG required gaps without retries. [Report](../verification/VERIFICATION-2026-10-19-STYLE-FIELDS.md).

- 2026-10-19: STYLE-01 field-work checkpoint is ready for review. Three style field improvements pass 40/40 affected entries across six targets/ten profiles. One combined checkpoint passes 1990/1990 executed standard and 437/437 optional entries, four scoped sanitizers, nine fresh stages and four authenticated default BSD displays. Two known required OpenBSD AMD64 CI/SVG entries stay omitted, preserving its install/staged-geometry gap without retries. One matrix serves three stories; no full tests repeat for publication. [Report](../verification/VERIFICATION-2026-10-19-STYLE-FIELDS.md).

- 2026-10-19: PR #114 merged. STYLE-01 batches shared plain/escaped wildcard cursors and anchored literal suffixes; five focused Linux entries and 41 actual-client cases pass. One combined checkpoint follows; CI/SVG required gaps are retained without retries and VESA #93 stays deferred. [Report](../verification/VERIFICATION-2026-10-19-SHARED-WILDCARDS.md).

- 2026-10-19: STYLE-01 shared-wildcard checkpoint is ready for review. Three shared wildcard improvements pass 50/50 affected entries across six targets/ten profiles. One combined checkpoint passes 1998/1998 executed standard and 439/439 optional entries, five scoped sanitizers, nine fresh stages and four authenticated default BSD displays. Two known required OpenBSD AMD64 CI/SVG entries stay omitted, preserving its install/staged-geometry gap without retries. One matrix serves the three families; no full test repeats for final formatting or publication. [Report](../verification/VERIFICATION-2026-10-19-SHARED-WILDCARDS.md).

- 2026-10-19: PR #115 merged. STYLE-01 batches border colorset invalidation, global pass scheduling and lazy sticky contexts. Focused checks and one combined checkpoint retain CI/SVG required gaps and deferred VESA #93. [Report](../verification/VERIFICATION-2026-10-19-STYLE-UPDATE-WORK.md).

- 2026-10-19: STYLE-01 style-update checkpoint is ready for review. Three style-update improvements pass a composed affected checkpoint: one original broad run (2005/2006 executed standard, 441/441 optional), seventy production-correction checks and eighteen fixture-correction checks. The original image-effects timeout is traced to a discarded early acknowledgement and corrected without changing production deadlines. Six original sanitizer checks, three corrected actual-core checks, nine final fresh stages and four final authenticated BSD displays pass. Two known required OpenBSD AMD64 CI/SVG omissions and its install gap remain without retries. One full run; final correction uses affected-only gates. [Report](../verification/VERIFICATION-2026-10-19-STYLE-UPDATE-WORK.md).

- 2026-10-19: PR #116 merged. Three style-command fixes pass a composed checkpoint: one original broad run (2013/2014 executed standard, 443/443 optional), then ten scheduler-fixture correction checks on unchanged production binaries. Fifteen ownership drivers retain zero selected fields and perform zero refused-input grabs. Three scoped sanitizer checks, nine composed fresh stages and four authenticated BSD displays pass. Two known required OpenBSD AMD64 CI/SVG omissions and its install/staged-geometry gap remain without retries. One full source-bound checkpoint serves three substantive fixes; the scheduler correction uses affected-only checks. [Report](../verification/VERIFICATION-2026-10-19-STYLE-COMMAND-OWNERSHIP.md).

- 2026-10-19: PR #117 merged. STYLE-01 batches incremental index append, retirement and simplification moves; seven focused entries and 41 real-client cases pass, followed by the extended fixture only. One combined checkpoint follows; known CI/SVG required gaps and deferred VESA #93 remain. [Report](../verification/VERIFICATION-2026-10-19-STYLE-INDEX-MAINTENANCE.md).

- 2026-10-19: Incremental style-index checkpoint is ready for review. Three incremental style-index improvements pass a composed checkpoint: one original broad run across six targets/ten profiles (2019/2022 executed standard, 445/445 optional), followed by three unchanged isolated fixture controls. Fifteen actual-core index drivers retain zero selected lookup allocations after append, deletion and all three simplification paths. Three scoped sanitizers, nine fresh stages and four authenticated BSD displays pass. Two known required OpenBSD AMD64 CI/SVG omissions and its install/staged-geometry gap remain without retries. [Report](../verification/VERIFICATION-2026-10-19-STYLE-INDEX-MAINTENANCE.md). One matrix serves the three items; no full test repeats for report or publication. VESA #93 stays deferred.

- 2026-10-19: After merged PR #118, MAINT-02/CLEAN-01 completes a three-boundary style dependency checkpoint. Three style dependency boundaries pass 70/70 affected native entries across six targets/ten profiles. 5844 object pairs and all production WM/module outputs retain allocated code/data sections; ten matcher-test objects have separately proved assertion-line-only differences. Ten scoped stages verify 249 code/catalog identities. Broader PR118 runtime failures/controls, required OpenBSD CI/SVG omissions and install/staged-geometry gap remain without retries. [Report](../verification/VERIFICATION-2026-10-19-STYLE-TYPE-BOUNDARIES.md). No full runtime tests repeat for publication; the dependency/indentation amendments retain passing tests with native code/data parity.

- 2026-10-19: After merged PR #119, STYLE-01 completes live-domain accounting, empty-index release and typed category flags. Three related improvements pass a composed affected checkpoint: one original broad run records 2029/2030 executed standard and 447/447 optional entries across six targets/ten profiles, plus one unchanged isolated legacy-property control. Fifteen actual-core retention drivers verify live-domain counts, empty-table release and seven-category precedence; fifteen retained maintenance drivers cover incremental mutation and simplification. Four scoped sanitizers, nine fresh stages and four authenticated BSD displays pass. Two known required OpenBSD AMD64 CI/SVG omissions and its install/staged-geometry gap remain without retries. Selected long-field hashing drops from four fields to one, category records from 96 to 56 bytes, and active indexes add 48 bytes each. [Report](../verification/VERIFICATION-2026-10-19-STYLE-INDEX-RETENTION.md).

- 2026-10-19: After merged PR #120, MAINT-02/CLEAN-01 completes three command/update dependency boundaries. Three command/update dependency improvements pass 100/100 affected native entries across six targets/ten profiles. All 5864 object pairs and ten WM executables retain identical allocated code/data sections; 249 installed-output pairs preserve their code/data or non-ELF bytes. Ten scoped stages verify 249 code/catalog identities. Parser, complex-function and update-plan layout edits now compile six, four and four objects instead of 204–209, 71 and 116–121. Broader PR120 runtime evidence/failures and required OpenBSD CI/SVG/install gaps remain without retries. One affected checkpoint serves the batch; no full runtime matrix repeats for publication. [Report](../verification/VERIFICATION-2026-10-19-COMMAND-TYPE-BOUNDARIES.md).

- 2026-10-19: After merged PR #121, STATE-01 completes three EWMH publication improvements. Three EWMH publication improvements pass one combined checkpoint: 2029/2029 executed standard and 447/447 optional entries across six targets/ten profiles. Selected strut walks fall from two to one, permission queries from nine to six and converted-name length scans from 189 to 63. Four scoped sanitizers, 9 fresh stages and four authenticated BSD displays pass. Three required OpenBSD AMD64 omissions and its broader install/staged-geometry gap remain without retries. Original compile/capacity attempts and detached-job recovery are preserved; no completed suites repeat for publication. The user requested an isolated interactive QEMU/VNC desktop left running after PR readiness. [Report](../verification/VERIFICATION-2026-10-19-EWMH-PUBLICATION.md).

- 2026-10-19: PR122 merged; user reports a fast, working interactive WM and requests shutdown/continuation. Review-only VM/VNC stopped with disk/logs retained. MAINT-02/CLEAN-01 completes three UI record boundaries. Three font/picture/monitor dependency improvements pass 170/170 affected native entries across six targets/ten profiles (17 focused entries retained by exact source/binary identity, 153 fresh). All 5874 object pairs, ten WM executables and 249 install-output pairs preserve allocated code/data or non-ELF bytes. Ten scoped stages verify 249 code/catalog identities. ARM GCC layout fanout falls from 252/289/226 to 49/66/92 objects. Broader runtime evidence and required OpenBSD gaps remain source-scoped to PR122. One affected checkpoint serves the batch. [Report](../verification/VERIFICATION-2026-10-19-UI-TYPE-BOUNDARIES.md).

- 2026-10-19: PR123 merged. STATE-01/CLEAN-01 starts one bounded existing-tray membership batch: reuse insertion and retirement links and the inline snapshot helper. Four focused Linux entries pass, with 141 baseline / 145 candidate cases per mode. Two selected 64-window snapshot requests become zero; source-structural duplicate scans disappear. Combined qualification remains pending; required OpenBSD gaps and deferred VESA remain.

- 2026-10-19: STATE-01/CLEAN-01 existing-tray membership checkpoint is ready for review after PR123. Three existing legacy-tray insertion/retirement/publication improvements pass one combined checkpoint: 2029/2029 standard results, fresh or retained after source/binary verification, and 447/447 optional entries across six targets/ten profiles. Four focused standard entries are retained; 2025 standard entries run fresh. Selected 64-window add/remove snapshots each reduce heap requests from one to zero. Source review shows two insertion/retirement searches become one, and two publication walks become one. Four scoped sanitizers, 9 fresh full stages and four authenticated BSD displays pass. Three required OpenBSD AMD64 omissions and its broader install/staged-geometry gap remain without retries. One full checkpoint serves the batch; focused GCC results are retained through exact source/binary identity. Original probe failure/correction and all required gaps remain explicit. [Report](../verification/VERIFICATION-2026-10-19-EWMH-TRAY.md).

- 2026-10-19: PR124 merged. STYLE-01/CLEAN-01 selects three style-matching operations for one combined checkpoint: selector preparation, universal explicit predicates and ordered candidate merging. Production remains unchanged while independent baseline probes are captured; focused and combined qualification remain pending.

- 2026-10-19: The three STYLE-01/CLEAN-01 matching changes pass eight focused Linux entries. Unchanged-production unit and corrected actual-core baselines are source-bound; the first probe assumption and diagnostic remain. Preparation escape scans fall eight to zero. Linear rule/result equivalence and all nine stream slots pass; one combined checkpoint remains pending.

- 2026-10-19: STYLE-01/CLEAN-01 matching checkpoint is ready for review after merged PR124. Three related style preparation/predicate/candidate-merge improvements pass one combined checkpoint: 2029/2029 standard results (2021 fresh / eight retained by exact source and ten binary identities), plus 447/447 optional entries across six targets/ten profiles. Instrumented escape scans fall eight to zero for twelve preparations. 180 actual-core merge cases and 132 preparation cases pass. Four scoped guest sanitizers, nine fresh full stages and four authenticated BSD displays pass. Three required OpenBSD AMD64 omissions and its full-install/staged-geometry gap remain without retries. Failed/diagnostic/corrected baseline evidence and timing limits remain; one full checkpoint serves the batch. Prior gate-command wording is corrected without rerunning or relabelling evidence. [Report](../verification/VERIFICATION-2026-10-19-STYLE-MATCH-WORK.md).

- 2026-10-20: After merged PR127, MAINT-02/CLEAN-01 qualifies three private condition/startup/monitor-adapter record boundaries. Three condition/startup/monitor-adapter dependency improvements pass 149/149 affected native entries across six targets/ten profiles (15 retained focused / 134 fresh). All 5914 object pairs, ten WM executables and 249 install-output pairs preserve allocated code/data or non-ELF bytes. Ten scoped stages verify 249 identities. ARM GCC layout fanout falls 214/214/230 to 2/22/2 objects. Broader PR127 runtime evidence and required OpenBSD gaps remain source-scoped. [Report](../verification/VERIFICATION-2026-10-20-PRIVATE-RECORD-BOUNDARIES.md).

- 2026-10-20: After merged PR128, CACHE-01/CLEAN-01 qualifies three cache variant/name/retirement improvements. Three picture-cache variant/name/retirement improvements pass one combined checkpoint: 2045/2045 standard results (2038 fresh / seven retained by exact source and nine binary identities), plus 451/451 optional entries across six targets/ten profiles. Selected pathname comparisons fall 65 to one/two; two predecessor walks fall 16,384/32,385 to zero. Five scoped guest sanitizers, nine fresh full stages and four authenticated BSD displays pass. Three required OpenBSD AMD64 omissions and its full-install/two staged-geometry gap remain without retries. [Report](../verification/VERIFICATION-2026-10-20-PICTURE-CACHE-WORK.md).

- 2026-10-20: After merged PR129, DATA-01/IMAGE-01/CLEAN-01 qualifies three donated-icon record/size/retirement improvements. Three donated-icon record/size/retirement improvements pass one combined checkpoint: 2045/2045 standard results (2037 fresh / eight retained by unchanged production/test/build inputs and nine binary identities), plus 451/451 optional entries across six targets/ten profiles. Selected partial deletion allocations fall three to two. Fifteen actual-core drivers verify 510 icon cases; four scoped guest sanitizers, nine fresh stages and four authenticated BSD displays pass. Three required OpenBSD AMD64 omissions and its full-install/two staged-geometry gap remain without retries. [Report](../verification/VERIFICATION-2026-10-20-EWMH-ICON-RETENTION.md).

- 2026-10-20: After merged PR130, DATA-01/CLEAN-01 qualifies bounded ancestor lookup, pointer lookup and checked complete frame translations. Three ancestor/pointer/frame lookup improvements pass one combined checkpoint: 2061/2061 standard results (2055 fresh / six retained by unchanged runtime/test/build inputs and eight binary identities), plus 455/455 optional entries across six targets/ten profiles. Fifteen real-X drivers verify 45 hierarchy/pointer/reparent observations; ten boundary-policy profiles and three scoped guest sanitizers pass. Nine fresh stages and four authenticated BSD displays pass. Three required OpenBSD AMD64 omissions and its full-install/two staged-geometry gap remain without retries. [Report](../verification/VERIFICATION-2026-10-20-WINDOW-TREE-WALKS.md).

- 2026-10-20: PR #132 merged. The next FD-01 / PROC-01 / DATA-01 batch
  repairs three active process/session constructors: checked Exec stdin and
  non-flushing failure exit; complete authentication preparation before
  credentials are published; checked session network/environment publication
  with watch/resource rollback. Focused Linux and FreeBSD constructor,
  compatibility and real session checks pass; combined qualification pending.
  The accepted PR132 performance reference starts at 0/5 subsequent merged
  implementation checkpoints; no regular comparison is due for this batch.

- 2026-10-20: Three process/session constructor repairs pass one composed checkpoint after a single full matrix: 2141 composed standard results (2116 original fresh passes, 24 retained after unchanged-input/eight-binary checks per focused target, and one corrected Exec probe), plus 468 optional results across six targets/ten profiles. Eleven actual-core Exec drivers verify 77 observations; seventy session fault/retry entries and nineteen real session integrations pass. Nine scoped guest ASan/UBSan checks, nine fresh stages and four authenticated default BSD displays pass. Three inherited required OpenBSD AMD64 omissions and its full-install/two staged-geometry gap remain without retries. Performance reference PR132 is accepted, at 1/5 subsequent merged implementation checkpoints; no comparison is due. [Process-startup report](../verification/VERIFICATION-2026-10-20-PROCESS-STARTUP.md). No runtime or full matrix repeat is triggered by publication.

- 2026-10-20: Three registration/pending-queue/property repairs pass a composed six-target/ten-profile checkpoint after one original full run: 2197 standard and 475 optional results. The composition retains 2516 unaffected original passes and uses 156 affected entries (122 fresh / 34 retained by exact inputs and eleven binaries per focused target). Fifty callback entries, twenty pending-peer entries, nineteen real-session drivers with 57 independent clients and 171 property replies, fifteen scoped guest sanitizer entries, nine fresh stages and four final authenticated default BSD session displays pass. Three inherited required OpenBSD AMD64 omissions and its install/two staged-geometry gap remain without retries. The existing no-automatic-save policy is preserved. Performance reference PR132 remains at 1/5; no comparison is due. [Session-ownership report](../verification/VERIFICATION-2026-10-20-SESSION-CALLBACKS.md). Final review withdrew the initial-save proposal and qualified only affected session corrections; no full matrix repeat.

- 2026-10-20: PR134 merged; the three-story core record dependency checkpoint passes. Three module/icon-box/event-filter dependency improvements pass 185 affected native checks across six targets/ten profiles (19 focused retained / 166 fresh). All 5981 object pairs, ten WM executables and 249 install-output pairs preserve allocated code/data or non-ELF bytes. Ten scoped stages verify 249 identities. ARM GCC layout fanout falls 68/216/37 to 30/6/2 objects. Broader PR134 runtime evidence and inherited OpenBSD gaps remain source-scoped. [Report](../verification/VERIFICATION-2026-10-20-CORE-RECORD-BOUNDARIES.md). Performance cadence: 2/5; no comparison due.

- 2026-10-21: OpenBSD 8.0 becomes the current qualified OpenBSD release baseline on both architectures. A composed local checkpoint passes 538 standard and 34 optional entries, full installs, 44 authenticated default servers and staged/default-X geometry at 1x/1.5x. One full run per profile is retained; three standard fixture entries and four optional scheduling entries run after scoped corrections. Original failures, 7.9 history and wider release limits remain explicit. [Report](../verification/VERIFICATION-2026-10-20-OPENBSD-80.md).

- 2026-10-21: User clarification: follow future OpenBSD releases, with 8.0 the current qualified baseline and 7.9 out of scope. Refresh fixed inputs and both architecture gates before advancing support claims; existing 8.0 evidence is unchanged.

- 2026-10-21: STANDARDS-01 completes three bounded protocol inventory stories with forty stable requirement IDs, pinned references, source/fixture fingerprints, exact evidence limits and owner acceptance cases. Existing E/S rows are mapped; monitor rows and broader standards/runtime acceptance stay open. No unchanged runtime matrix or performance comparison is repeated. [Register](../verification/STANDARDS-2026-10-21-PROTOCOL-REQUIREMENTS.md).

- 2026-10-21: PR135 is merged on main; PR137 merged into PR136. Resolve their README/tracker overlap while preserving all three checkpoints, current-release OpenBSD policy and historical evidence. Performance cadence advances to 3/5 for merged PR135; the documentation-only inventory does not increment it. No runtime conflict or new runtime behavior is introduced.

- 2026-10-21: After merged PR136, shared string ownership is locally qualified and PR #138 is ready for review. Three shared first-line, multiline and quoted-copy operations retain existing bytes and ownership while avoiding before-source pointers and removing one quoted strlen rescan. One composed six-target checkpoint passes 2208 standard entries, 28 affected optional entries and one scoped guest sanitizer. Ten installs, staged geometry/styles and four authenticated default BSD displays pass; harness failures and wider release limits remain explicit. [Report](../verification/VERIFICATION-2026-10-21-STRING-COPIES.md). Completed guest duplicates are retired after canonical identity checks. Performance cadence stays at 4/5 merged checkpoints; merging PR138 makes the next paired comparison due. No full suite is repeated for publication.

- 2026-10-21: After merged PR138, CI-01/MAINT-02/CLEAN-01 qualifies source modes, atomic live/failure status and separate/repeatable PNG loader proofs. Three preparation/evidence repairs pass 282 native policy cases on six targets, two fresh OpenBSD runner cases and six actual loader invocations; original WM/installed bytes remain exact. Live phases and an expected exit 23 case validate diagnostics/cleanup. Portable 177 passes / 11 skips; PR138 runtime evidence retained. [Report](../verification/VERIFICATION-2026-10-21-BSD-PREPARATION.md). Due performance comparison records PR132/138 and resets the merged-checkpoint counter to 0/5 against preserved PR138; this PR is unmerged.

- 2026-10-21: User prioritizes high-impact safety/maintainability and defers
  remaining performance-only tuning to the next release. Define finite stream,
  external-input and interaction-lifetime pickups plus explicit dispositions
  and feature-handoff criteria; broad audit owners remain open. PR139 is merged,
  so lightweight performance tracking is at 1/5 against PR138. This priority
  update changes no runtime code and does not repeat a qualification matrix.

- 2026-10-21: PR146 merged. PR147 batches typed/range-checked legacy strut
  adoption, explicit deletion revocation and current per-desktop root work areas.
  One broad six-target checkpoint passes 2372 standard / 30 selected optional
  entries; the reproduced sticky-page review correction passes 90 affected
  continuation entries, four final scoped sanitizers, ten final installs and
  four final authenticated BSD displays. Failed selector/compiler/storage
  attempts remain explicit; canonical-verified guest duplicates are retired.
  [Composed report](../verification/VERIFICATION-2026-10-21-WORKAREA.md).

- 2026-10-21: User approves the finite feature handoff: PR147 merged, one bounded manager-target checkpoint, then BUTTON/CFG/IPC features. Remaining general stage 5 maintenance stays open for a future release; only concrete feature prerequisites or reproduced serious safety defects may interrupt. [Decision](../decisions/FEATURE-HANDOFF-2026-10-21.md).

- 2026-10-21: PR148 qualifies the finite manager-target handoff: 2396 standard / 38 selected optional entries, 72 affected follow-ups, nine fixture-continuation groups, four guest sanitizer entries and ten final installs. Original preflight, auxiliary loader and disconnect-observation failures retain explicit composed dispositions. Twenty open general stage 5 owners are in Later; BUTTON-01/02 and CFG-01 follow after review/merge. [Report](../verification/VERIFICATION-2026-10-21-MANAGER-TARGETS.md). No full matrix repeats for publication; native-CPU/hardware/release gaps remain.

- 2026-10-22: merged PR148 completes the selected feature prerequisite. BUTTON-01 navigation/focus/disabled controls and related BUTTON-02 live presentation form the first feature batch; focused Linux/FreeBSD ARM64 checks pass, combined qualification pending. Atomic grouped updates remain next.

- 2026-10-22: PR149 qualifies four native Buttons feature improvements: opt-in traversal/activation, independent visible focus, disabled-action refusal/recovery and live enabled/selected/palette updates. 2412 standard / 8 selected optional entries, four scoped guest sanitizers, ten stages and four authenticated default BSD displays pass. All ten WM executables remain byte-identical to PR148; only the Buttons installed consumer changes. Atomic BUTTON-02 groups remain next, then CFG-01. Canonical-verified guest duplicates are retired; inherited manual diagnostics and physical/native-CPU/release gaps remain explicit. Performance cadence is 4/5 until merge. [Report](../verification/VERIFICATION-2026-10-22-BUTTONS-KEYBOARD.md).

- 2026-10-22: PR149 merged. BUTTON-02 atomic groups form the next coherent
  contract: bounded whole-request validation, owned resource preparation/rollback,
  and final-state focus repair with one affected-controls repaint. Focused Linux
  checks pass; six-target combined qualification is pending. The initial prefix
  dispatch failure is retained and corrected. CFG-01 is next; no extra general
  maintenance is pulled forward. The due PR144→149 preserved-binary performance
  comparison is recorded and resets the cadence to 0/5 against PR149.
  [Performance observation](../verification/PERFORMANCE-2026-10-22-PR149.md).

- 2026-10-22: BUTTON-02 is locally qualified for review. One complete atomic
  resource/state contract covers bounded validation, prepared resource rollback,
  failed-startup filename recovery and final-state focus plus bounded repaint.
  Final source passes 106 fresh affected entries across six targets/ten profiles,
  five leak-enabled guest sanitizers, ten fresh stages and four authenticated
  default BSD displays. 2332 unchanged PR149 standard entries are retained after
  exact input/configuration/consumer checks; composed totals are 2420 standard
  and 18 selected optional. Original fixture/control failures and declined
  failed-copy cleanup remain explicit. BUTTON-02 completes on merge, followed
  by CFG-01. PR149 performance reference remains 0/5; no new tuning is selected.
  [Report](../verification/VERIFICATION-2026-10-22-BUTTONS-ATOMIC.md).

- 2026-10-22: PR150 merged. CFG-01 selects three related existing-helper improvements: shared typed registry/query, safe saved/effective change/reset/reload, and registry-generated native settings menus. Preview/recovery remains open and unavailable; runtime Go port stays with its owner. PR149 performance reference advances to 1/5; no comparison due.

- 2026-10-22: CFG-01 first consumer checkpoint is locally qualified: 2420 composed standard / 531 optional entries across six targets/ten profiles, ten fresh installs, four authenticated default BSD displays and three guest sanitizer checks. 223 completed OpenBSD AMD64 entries retain exact source/binary/config/registration bindings; only 73 unfinished registrations run after the outer timeout, followed by install/default-X completion after an artifact-only correction. Original failures remain canonical. Preview/recovery remains open; no full suite repeats for publication. [Report](../verification/VERIFICATION-2026-10-22-DESKTOP-SETTINGS.md).

- 2026-10-22: PR151 merged. CFG-01 selects a grouped native Form editor, scoped unsaved Defaults/Cancel and bounded generation-bound consumer callbacks. One save publishes all selected fields; later commands/reload/restart retire older drafts. Live desktop preview stays unavailable because the helper cannot observe arbitrary later Style/Colorset changes and must not blindly roll them back. Screenshots are captured from actual-X runs at the user’s request. Focused Linux checks pass; six-target combined affected qualification is pending. All C/build/protocol inputs are unchanged, so exact native target/foundation identities will be retained. PR149 performance reference advances to 2/5; no comparison due.

- 2026-10-22: CFG-01 grouped native editing is functionally qualified: 20 affected registered passes on six targets/ten profiles, two focused observer follow-ups, ten helper stages and four authenticated default BSD displays. All 150 native targets and 77 catalogs retain PR151 identities; 2931 unaffected entries retain their exact foundation scope. One unchanged Linux AMD64 control resolves its pre-editor timeout; an expected retired-window observer correction resolves OpenBSD AMD64. Original failures remain canonical. The new native Form lifecycle and standalone no-editor control expose existing fontconfig/Xft process-exit allocations; CLEAN-01 keeps that gap in Later, and this is not a clean leak/release qualification. Actual-X screenshots are preserved for user review. Live preview remains unavailable pending observable shared-core generations with IPC-02. PR149 cadence stays 2/5 until merge. [Report](../verification/VERIFICATION-2026-10-22-SETTINGS-EDITOR.md).

- 2026-10-22: PR152 merged. CFG-02 selects three related features: bounded non-executing literal desktop-settings/Read checking; source, continuation and include-chain diagnostics with offline text/JSON; and a native paged report from the settings center. Unsupported/dynamic FVWM syntax remains explicitly unchecked. Forty-two policy cases and focused Linux actual-X/CLI checks pass during development; combined six-target qualification is pending. No C/build/protocol inputs change. General live core-parser source diagnostics and whole-language checking remain unimplemented. Visual polish and the existing CLEAN-01 Form exit-cleanup diagnostic stay deferred. PR149 performance cadence advances to 3/5; no comparison due.

- 2026-10-22: CFG-02’s first checker checkpoint is functionally qualified: literal desktop-settings/Read analysis, source spans/include context with offline text/JSON, and a native paged consumer pass 20 affected registered entries across six targets/ten profiles. Ten helper stages and four authenticated default BSD displays pass. All 150 native targets / 77 catalogs retain PR152 identities, preserving 2931 unchanged composed entries (2420 standard / 531 optional total). One original Linux ARM64 software staged palette/reset barrier timeout remains failed; an unchanged isolated staged control and only the unfinished minimal profile pass. Review corrects a checker/runtime whitespace mismatch by sharing the existing option parser; final affected gates pass on all six targets with native foundation retained. No correction follows the final freeze. Forty-two policy cases per profile and actual-X captures verify no actions execute and both report pages work. General core runtime diagnostics and CFG-01 preview remain open; IPC-02 follows. Existing native Form exit cleanup, visual polish and tuning stay deferred. PR149 cadence remains 3/5 until merge. [Report](../verification/VERIFICATION-2026-10-22-CONFIG-CHECKER.md).

- 2026-10-22: PR153 merged. IPC-02 selects three related behaviors: versioned correlated requests and explicit bounded errors; core-owned current desktop/viewport/work-area queries and processed-command-stream barriers over existing Send_Reply; and one-way read-only connection admission with connection/capability queries. Acceptance covers strict schema/IDs, duplicate/pending/deadline limits, partial/coalesced framing, authoritative query/order, late/disconnected replies, healthy/slow-reader isolation and legacy text/events. No native packet/Perl metadata change or new UI is selected. General monitor/binding/settings providers, applied domain actions, progress/cancellation and CFG-01 preview remain open. Combined qualification is pending. PR149 performance cadence advances to 4/5; no comparison due.

- 2026-10-22: IPC-02’s focused Linux and early FreeBSD ARM64 native policy/actual-X checks pass, including independent X-property comparison, existing legacy streams, explicit read-only refusal, eight pending slots, timeout/late-reply and disconnect/slow-reader isolation. Pre-freeze review tightens duplicate-ID handling for malformed requests, checks deadlines in the input callback as well as the timer, and preserves allocation-failure ownership. The selected combined checkpoint builds all ten profiles, runs seven IPC/consumer entries per profile plus Linux backpressure/interaction checks, tests ten staged native modules and four authenticated default BSD displays, and adds scoped leak-enabled request policy/module lifecycle sanitizers. Unchanged core/other native targets retain exact identities; broader old MFL-dependent results are historical and will not be counted as freshly/composition-qualified for the changed MFL binary. No new UI is selected; native UI screenshots remain required for later visible consumers.

- 2026-10-22: IPC-02’s first correlated query/barrier/read-only subset is locally qualified: 82 selected registered passes across six targets/ten profiles, ten staged request-X sessions, four authenticated default BSD displays and two leak-enabled scoped guest sanitizer exercises. Only ten MFL executables change; 140 other native ELF targets and 77 catalogs remain exact, with all 927 install files verified. Both original OpenBSD selected tests/complete installs are retained through exact source/cache/compiler/package identity while unfinished staged/default-X gates complete; the overstrict RUNPATH verifier and recovery proof-path failures remain canonical. An ASan target-registration setup failure is preserved; explicit reconfigure and scoped follow-up pass without suppression. Old broad MFL-dependent results remain historical, not current composed passes. No runtime/observer correction follows freeze 5f898d6. Full providers, typed applied actions, progress/cancellation and CFG-01 preview remain open. No new UI; later visible work retains screenshots. PR149 cadence stays 4/5 until merge. [Report](../verification/VERIFICATION-2026-10-22-IPC-REQUESTS.md).

- 2026-10-22: user requests substantially faster feature delivery. Adopt focused PR merge gates on one incremental Linux profile, early affected-target checks for sensitive work, one accumulated affected six-target checkpoint per roughly three feature PRs/ten substantive stories, and full milestone/release acceptance. Ordinary PRs do not repeat installs or four BSD default-X sessions. Explicit cycle/deferred-check ledger prevents silent coverage debt; PR154's already-qualified candidate starts the next cycle after merge. This documentation-only cadence update stays in open PR154 and repeats no product tests. [Decision](../decisions/FEATURE-TEST-CADENCE-2026-10-22.md).

- 2026-10-22: PR154 merged. IPC-02 settings provider batches registry/value snapshots, generation-checked atomic updates and correlated scoped reset/reload. Six affected registered entries pass on reused Linux ARM64 GCC, including 49 desktop policy cases and actual core/MFL/desktop plus independent partial/malformed producer controls. Two leak-enabled scoped guest sanitizer exercises pass. A Clang test-vector warning is corrected by explicit grouping; only native policy repeats on GCC/ASan, retaining exact product/fixture integration evidence. No new UI, installs, BSD boots or full matrix. Shared cycle is 0/3 merged with this three-story batch in review, 1/3 after merge; deferred gates are explicit. Due PR149→PR154 telemetry uses existing binaries in 31.536 seconds and resets the separate performance reference to PR154 at 0/5. [Feature report](../verification/VERIFICATION-2026-10-22-IPC-SETTINGS.md), [performance](../verification/PERFORMANCE-2026-10-22-PR154.md).

- 2026-10-22: PR155 merged. IPC-02 batches generation-checked non-publishing validation, connection-local pending snapshots and wait-only cancellation. Six selected Linux GCC entries (51 desktop policy cases) and three scoped leak-enabled guest sanitizer exercises pass. Actual-X proves a cancelled write can still commit, plus read-only/capacity/isolation/partial cleanup and late-result controls. The initial simultaneous-expiry ordering assumption is corrected in the fixture; final checks pass. Cycle 1/3 merged, 2/3 after this merge; deferred affected six-target/alternate-profile/release gates remain explicit. Performance reference PR154 is 1/5, 2/5 on merge; no observation due. No new UI/screenshots or matrix/install/BSD repeats. [Report](../verification/VERIFICATION-2026-10-22-IPC-LIFECYCLE.md).

- 2026-10-22: After merged PR156, IPC-02 core topology/workspace/global-binding queries and a reproduced startup-readiness fence qualify the accumulated three-PR cycle: 113 composed selected passes across six targets/nine profiles and five scoped guest sanitizer exercises. The readiness correction retains 74 unchanged entries and runs 39 affected/missing entries; original setup/storage/fixture/provider failures and incomplete AMD64 capture stay explicit. Portable 177 passes/14 skips; no new UI, install/default-X repeats or benchmark. On merge reset the integration reference/count; performance PR154 is 2/5, 3/5 on merge. [Report](../verification/VERIFICATION-2026-10-22-IPC-CORE-STATE.md).

- 2026-10-22: PR157 merged as the new integrated reference. IPC-02 finishes binding scope inspection with regular/fallback menu records, normalized placement controls and context/modifier policy. Seven focused Linux GCC entries and three scoped leak-enabled guest sanitizer exercises pass; the frozen gate commands take 23.738 seconds. Original unescaped-variable fixture failures remain recorded; the final escaped literal passes without action execution. No new UI, BSD boots, install/default-X/matrix or benchmark repeats. Cycle 0/3 merged, 1/3 on merge; affected six-target/alternate profiles remain due at shared closure, release acceptance separate. Performance PR154 is 3/5, 4/5 on merge. [Report](../verification/VERIFICATION-2026-10-22-IPC-BINDING-SCOPES.md).

- 2026-10-22: PR158 merged. IPC-02 batches desktop-provider capability/configuration state, bounded opt-in identity/generation invalidations and conditional settings snapshots. Seven focused Linux entries (54 desktop cases) and two scoped leak-enabled guest sanitizer exercises pass; frozen commands take 39.252 seconds, with unchanged PR158 core bytes. Actual-X covers multiple owners, filters, read-only/full-capacity admission, malformed notice recovery and absence without cached liveness. Original policy-fixture scope error and formatter gaps stay explicit. Cycle 1/3 merged, 2/3 on merge; no UI, install/default-X/BSD/matrix repeat. Performance PR154 is 4/5, 5/5 on merge; compare preserved binaries next run. [Report](../verification/VERIFICATION-2026-10-22-IPC-PROVIDER-OBSERVATION.md).

- 2026-10-22: After merged PR159, five owned-operation capabilities adopt existing applications/status workers: typed admission, state/results, generation-checked cancellation, bounded reconnect retention and coalesced invalidations. One frozen accumulated PR158/159/current checkpoint passes 122 selected entries on six targets/nine profiles, five scoped guest sanitizer exercises and portable 177 passes/14 skips. No runtime/fixture correction follows freeze; old broad suites/install/default-X are not recounted. Canonical payload/mode proof precedes completed guest duplicate retirement. On merge reset the integrated reference/count to 0/3. Due PR154→159 performance comparison takes 31.438 seconds with preserved binaries; ranges mostly overlap and feature-size growth is explicit. PR159 resets the independent reference to 0/5, 1/5 after this merge. [Operation report](../verification/VERIFICATION-2026-10-22-IPC-DESKTOP-OPERATIONS.md), [performance](../verification/PERFORMANCE-2026-10-22-PR159.md).

- 2026-10-22: PR160 merged as integrated reference, resetting the cycle to 0/3. IPC-02 batches core colorset inventory pages, exact sparse-ID lookup and scalar summary/freshness with published versus pending/refused image state. Seven selected Linux entries and three scoped guest sanitizer exercises pass. Two final unit readability edits repeat policy only; exact product/fixture identities retain actual-X evidence. No new UI, full matrix, install/default-X or benchmark repeat. The feature becomes 1/3 on merge; performance PR159 is 1/5, 2/5 on merge. Style/decor generations and safe preview stay open. [Report](../verification/VERIFICATION-2026-10-22-IPC-COLORSET-STATE.md).

- 2026-10-22: PR161 merged; appearance configuration freshness, bounded menu/decor pages and reproduced CopyMenuStyle opacity preservation pass eight selected Linux entries and three scoped guest sanitizer exercises. The existing native desktop consumer passes with captured/inspected launcher screenshots. Header-dependency and source73/copied100 controls remain preserved; no runtime/fixture correction follows freeze. Cycle 1/3 merged, 2/3 on merge; no matrix/install/BSD repeat. Performance PR159 is 2/5, 3/5 on merge. Owned snapshots/conditional application/recovery remain open. [Report](../verification/VERIFICATION-2026-10-22-IPC-APPEARANCE-STATE.md).

- 2026-10-22: PR162 merged as `fb510466bb0a034c03014424fc16384b83392777`.
  IPC-02 / CFG-01 now batch an atomic core-owned runtime menu-opacity lease,
  typed connection/view-scoped controls and a native confirmation consumer.
  Focused Linux policy and actual-X controls pass; one stale-start retry remains
  generation-checked. Deadline expiry during menu interaction, disconnect,
  native producer death and conflict refusal are covered. Saved preferences
  remain unchanged. The due accumulated six-target checkpoint passes 140 selected
  entries on nine profiles, seven scoped guest core/MFL sanitizer exercises and
  portable 177 passes/14 skips. No C/helper/fixture change follows freeze;
  generated catalog/docs amendments have separate proof. Original development
  failures and broader install/default-X/release/native-CPU limits remain explicit.
  [Report](../verification/VERIFICATION-2026-10-22-RUNTIME-OPACITY-PREVIEW.md).

- 2026-10-22: PR163 merged as the new integrated reference, resetting to 0/3.
  CFG-01 / IPC-02 now batch launcher-opacity integer metadata/schema migration,
  native scoped Keep and save, captured draft transfer/resume and orphan Form
  retirement. Confirmation and persistence outcomes remain separate. Focused
  Linux/native UI passes nine selected entries (74 desktop policy cases) and
  four scoped leak-enabled guest sanitizer exercises. Screenshot review corrects
  the percent label and off-screen notice; the corrected focused checkpoint is
  source-bound. No repeat six-target cycle is due. Performance PR159 is 4/5
  merged, 5/5 after this merge; compare existing binaries next run.
  [Report](../verification/VERIFICATION-2026-10-22-SAVED-OPACITY-PREVIEW.md).


- 2026-10-23: PR164 merged. User selects file/clipboard foundations and defers
  further opacity expansion. Stable collection metadata/selection, bounded
  isolated directory loading and validated literal actions now have an optional
  native paged consumer. Focused Linux, early native FreeBSD/OpenBSD 8.0 ARM64,
  race/vet and tagged executable/manual/UI checks pass. The only frozen correction
  orders the new registered Go test flags correctly; its unchanged command-client
  pass is retained. Full scrolling/provider/mutation/protected-content handoffs
  remain open. Cycle 1/3 merged, 2/3 on merge. Due PR159→PR164 performance ranges
  overlap; PR164 resets to 0/5, 1/5 on merge. [Report](../verification/VERIFICATION-2026-10-23-FILE-BROWSER-FOUNDATIONS.md).


- 2026-10-23: PR178 merged; close the accumulated PR176–178 platform checkpoint
  before new implementation: 84 native entries on six targets/seven profiles,
  556 Go cases/35 package outcomes and retained source-bound ARM64 themes and
  sanitizers. A bounded FreeBSD AMD64 synthetic-input observer correction repeats
  UI only. Next batch qualifies shared correlated RPC, matching-browser reuse,
  core-owned presentation and optional installed folder entry. Ten native entries,
  251 Go cases/15 outcomes including race, four browser native-X runs, three
  scoped sanitizer exercises, staged entry and three manuals pass. Three themes
  capture 41 images each; new handoff properties/folder views are inspected.
  Storage-only race linking completes after canonical-verified old capture
  retirement, preserving all prior passes; one manual paragraph moves and
  rerenders alone. PR178 starts 0/3, 1/3 on this merge. Due PR174 comparison
  records about 1 ms higher scan median with overlapping ranges and unchanged
  peak RSS; qualified handoff binaries reset the independent reference to 0/5
  on merge. Broad owner/release/default-role/private-content gates stay open.
  [Feature report](../verification/VERIFICATION-2026-10-23-BROWSER-CONSUMER-HANDOFF.md),
  [performance](../verification/PERFORMANCE-2026-10-23-BROWSER-HANDOFF.md).


- 2026-10-23: The user requests larger similar cleanup batches and fewer all-OS
  runs. Supersede the automatic three-PR/ten-story matrix with one focused Linux
  gate per combined batch and a risk review after about five merged batches or
  a substantial handoff. Actual platform/ABI/build/install/server changes and
  concrete regressions still trigger their affected checks; full milestone/
  release qualification remains required. Enlarge open PR186 with four related
  provider maintainability improvements. No new UI is selected; existing gallery
  provenance stays intact. [Decision](../decisions/BATCHED-CLEANUP-CADENCE-2026-10-23.md).


- 2026-10-23: Four related provider cleanup improvements are complete in open
  PR186: consolidate operation capability/admission/routing, share strict typed
  value decoding, separate query/mutation ownership and remove query-result
  interface assertions. One Linux gate passes 85 policy cases, 45 browser race
  cases, vet/build and native provider/handoff integration in 22.399 command
  seconds. No post-freeze correction; native C/client/compiler/configuration
  identities are exact. No BSD/install/full C/theme matrix repeats. Preserve
  old feature and performance receipts as their original candidate evidence;
  the new report binds the final browser source. Retire 62 verified guest
  duplicates (6,321,041 bytes). [Report](../verification/VERIFICATION-2026-10-23-BROWSER-PROVIDER-CLEANUP.md).


- 2026-10-23: PR186 merges while the related cleanup is finalized. Publish cleanup
  as its own follow-up, based on merged PR186 and PR185 dependency-planning docs.
  Two documentation-index conflicts retain both entries; all 1504 qualified
  runtime/test/build inputs stay exact. No test repeats for this baseline-only
  change. PR178 remains integrated reference with one merged implementation
  batch, two on cleanup merge; PR186 preserved comparison reference is 0/5,
  1/5 on cleanup merge. The risk-based cadence replaces automatic all-OS runs.


- 2026-10-23: User pauses feature work and selects source cleanup, legacy removal,
  dependency reduction and maintenance. Reconcile all 73 open issues into 34
  maintenance owners/children in M1–M8 plus three bounded decision lanes, 12
  conditional qualification owners, five deferred performance owners and 22
  paused feature/polish owners. Promote 19 selected maintenance issues from
  Later to milestone 05; #179/#181 Ready, #180 still blocked by #179. Keep
  stages/priorities/native relationships and accepted evidence. Project Work
  batch mirrors the queue. PR187 is merged; no runtime/OS tests are needed for
  this documentation/board plan. [Batch register](../decisions/MAINTENANCE-FIRST-BATCHES-2026-10-23.md).


- 2026-10-23: Maintenance-first queue is mirrored and read back in all 73 open
  issues and Project cards. Nineteen selected maintenance issues move from Later
  to milestone 05; #179/#181 are Ready at the top, #180 remains blocked by #179.
  Work batch contains the logical queue; original relative order of other cards
  is preserved. All native parents/blockers, stage/priority and accepted evidence
  remain intact. Two GitHub gateway failures are reconciled through actual-state
  readback and smaller idempotent setters; final values pass. PR187 is Done;
  planning PR188 is Review. No runtime/OS tests, removals or dependency changes.
  [Receipt](../verification/MAINTENANCE-PLANNING-2026-10-23.md).


- 2026-10-23: Complete M1 as one coherent #179/#180/#181 checkpoint. Require the
  approved offline compiler, retire replaced utility/front-end paths and both
  pre-FVWM3 converter implementations, preserve independent frozen references
  and qualify six targets once for the changed compiler/install contract.
  Thirty utility native-X runs and four BSD default-server settings runs pass;
  fresh source-package build and 27 man/HTML manuals pass. Preserve the two BSD
  obsolete-cache-option failures and scoped continuation receipts. M2 is next
  after review/merge; remaining framework, tooling and broad release owners stay
  open. Broader integration remains PR178 with two merged batches, three on M1
  merge; pre-cleanup PR186 performance reference is 1/5, 2/5 on merge. No new
  performance comparison or rendering/theme/sanitizer matrix is due.
  [M1 report](../verification/VERIFICATION-2026-10-23-M1-RUNTIME-BASELINE.md).


- 2026-10-23: PR189 merges; M1 children #179/#180/#181 are Done. Begin M2.1,
  grouping application discovery, Linux/BSD system metrics, audio/power jobs,
  typed private transport, process ownership and staged consumers. One combined
  Linux and targeted FreeBSD gate passes, with six offline cross-builds instead
  of another native/default-X matrix. Keep original receipts and repeat only
  affected bridge/worker/installed operations after selector and quoting review
  corrections.
  Settings/preview/checker and native capture functions retain source hashes.
  #23/#7/#15 stay open for remaining M2 work; no Python-free or full-session
  acceptance claim. Incremental status acquisitions add about 0.945 ms median
  child-startup cost in a seven-pair observation, with no speedup claim. Full
  session/RSS/idle/input measurements stay mandatory at runtime closure.
  Periodic browser comparison reference PR186 is 2/5, 3/5 on this merge; broader
  integration reference stays PR178 (three merged batches, four on this merge).
  [Report](../verification/VERIFICATION-2026-10-23-M2-DESKTOP-WORKERS.md).

- 2026-10-23: PR190 merges M2.1. M2.2 batches registry/types/schema, candidate/
  query policy and settings/appearance/editor/schedule/preview UI plans into one
  pure Go package. Direct file commits and live generations/leases stay resident;
  complete-plan validation preserves active drafts on failure. Combined Linux
  policy/race/install/actual-X and three theme profiles pass, with six offline
  cross-builds. A fixture-local capture name correction repeats only UI; disk
  recovery finishes only skipped build/manual/adjacent checks. Canonical failed
  attempts remain; exact-hash guest archive duplicates retire, builds/stages
  stay. Whitespace-only Go readability changes retain equal scanner token/literal
  streams. Final diff review restores count-before-copy/scan ordering with one
  direct-call regression and scoped worker normal/race/build/CLI/adjacent passes;
  settings/UI results stay valid. No native C, new feature, full Python retirement
  or size/speed claim.
  Seven paired prepare/query/editor observations add about 1.93 ms median
  process/JSON cost; full-session comparisons stay at #23 closure. This is fifth
  post-PR178 merge coverage review, not an automatic matrix. PR186 periodic
  comparison is 3/5, 4/5 on merge. Remaining resident/state/lifetime/capture
  work stays in M2 before M3. [Report](../verification/VERIFICATION-2026-10-23-M2-SETTINGS-POLICY.md).

- 2026-10-24: PR194 merges M2.3. M2.4 replaces the Python resident with one Go
  state/dispatch/lifetime owner, reusing settings policy and vendored Unix APIs.
  Focused Linux/FreeBSD, installed module peers, native-X services/settings/
  operations and three-theme captures pass; twelve supported-pair builds are
  compile-only. Directed termination, Unicode and build-tree capture regressions
  pass after preserved failures. Full owner/session/capture and broad #23/#7/#15
  remain open. Retire only host-verified guest duplicates. The due preserved-
  binary comparison shows overlapping scan ranges/unchanged RSS; PR194 resets
  performance to 0/5, 1/5 on this merge. No full matrix or resident speed claim.
  [Controller report](../verification/VERIFICATION-2026-10-24-M2-RESIDENT-CONTROLLER.md),
  [performance](../verification/PERFORMANCE-2026-10-24-PR194.md).

- 2026-10-24: Cam explicitly authorizes PR195 merge/cleanup/continuation. Its
  canonical signed squash commit retains the author DCO and reviewed tree;
  completed branches retire. M2.5 replaces the last installed desktop Python
  helper with native Xlib/libpng capture and updates all shipped consumers.
  Linux/FreeBSD ARM64 RGB/private-file/refusal and installed/build-tree dispatch
  pass; Linux desktop/three-theme captures and scoped sanitizers pass. Lead
  corrects a GCC setjmp warning; installation evidence accounts for Meson's
  runtime-path rewrite. Only affected checks repeat, with failures preserved.
  All commands total 47.299 seconds; no full matrix/performance comparison.
  Broad M2/#23/#7/#15 remain open for inventory, complete installed/session
  measurements and owner/platform acceptance before M3.
  [Report](../verification/VERIFICATION-2026-10-24-M2-NATIVE-CAPTURE.md).

- 2026-10-24: Cam explicitly authorizes PR198 merge/cleanup/continuation. Its
  canonical signature/DCO and runtime input identity are verified, preserving
  PR197's policy-only integration. M2.6 batches action ownership, unused policy
  RPC removal and the reproduced self-worker/procfs family. Linux policy/race,
  installed Python-free runtime/utility and locker-survival checks pass, with
  three inspected notice themes and paired session observations. Review fixes
  survival evidence, caller refusal propagation and mapped Slate capture.
  Setup/storage/wrong-reference failures stay explicit; only affected work
  repeats. No BSD/full matrix or C sanitizer repeat. Full M2/platform/session
  acceptance remains before M3; #23/#7/#15 remain open. Independent PR194 scan
  cadence is 2/5, 3/5 on merge. [Report](../verification/VERIFICATION-2026-10-24-M2-SESSION-RUNTIME.md),
  [session observation](../verification/PERFORMANCE-2026-10-24-M2-SESSION.md).

- 2026-10-25: PR204 merges with canonical signature/DCO/tree verification; its
  branch retires. M3.2 batches compile-only libfvwm3 requirements and explicit
  core/Auto/Event/MFL/Rearrange runtime owners. Four focused Linux/FreeBSD
  profiles pass 36 registered entries; all compile commands/archive objects and
  selected runtime closure sets stay exact. Other consumer commands retain
  unchanged coverage. Two full-CRC payload-verified archives precede 210 guest
  duplicate retirements and normal owned-VM shutdown. Due PR194→PR204 preserved
  browser comparison uses no builds, finds overlapping ranges and resets the
  reference to PR204 0/5 (1/5 on this implementation merge). Full M3/#184/#49
  platform/install/static acceptance remains open. [Report](../verification/VERIFICATION-2026-10-25-M3-ARCHIVE-LINKAGE.md).

- 2026-10-25: PR205 merges with canonical signature/DCO/tree verified and branch
  retired. M3.3 batches the remaining nine production dependency owners and
  compile-only libWidgets. Linux default/reduced builds/maps/load checks retain
  exact compile/archive/config inputs and loaded sets; six default staged X
  contracts compose ten invocations after four targeted argv corrections. No
  source/build correction, reduced X, BSD boot or full matrix. Two full-CRC
  archives precede 251 completed guest duplicate retirements and normal owned-VM
  shutdown. Full M3/#184/#49 acceptance remains open; PR204 performance cadence
  is 1/5, 2/5 on this implementation merge. [Report](../verification/VERIFICATION-2026-10-25-M3-MODULE-LINKAGE.md).

- 2026-10-25: PR206 merged, canonical signature/DCO/tree verified and branch
  retired. M3.4 closes the accumulated dependency acceptance with fifteen profiles,
  99 pure entries, 105 X fixtures, 24 program checks and fifteen full installs.
  The reduced-profile SM registration defect is corrected; exact valid prior
  passes are retained. #184/#49/#47 await review/merge closure; #35 completed and
  unsupported #93 not planned reduce open issues from 69 to 67. Package notice
  uncertainties and separate release/native/hardware/advisory gates remain
  explicit. Performance stays PR204 2/5; evidence-only closure advances no count.
  [Report](../verification/VERIFICATION-2026-10-25-M3-CLOSURE.md).

- 2026-10-25: PR207 merged with canonical signature/DCO/tree verified;
  #184/#49/#47 closed completed, 64 open issues remain. M4 consolidates the
  existing modern SVG renderer, removes three backend options/legacy APIs and
  initializer-only dependency edges. Seven affected profiles pass; canonical M3
  pixel comparisons retain a known clipped mask result and original helper
  failures. One OpenBSD AMD64 preparation reboot retry passes without rerunning
  six completed profiles. #183 awaits review/merge closure; #46 comparison and
  broader image/advisory/release gates remain separate. Performance stays PR204
  2/5, 3/5 on merge. [Report](../verification/VERIFICATION-2026-10-25-M4-SVG.md).
