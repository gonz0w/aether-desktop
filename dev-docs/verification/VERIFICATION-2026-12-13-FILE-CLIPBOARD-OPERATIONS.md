# File and clipboard operation audit

December 13, 2026 · [#70](https://github.com/gonz0w/fvwm-x/issues/70)
from PR478 `1dc6f47a3ec4ba9770d174d5c1430a1907305ebf`

## Consumer contracts

An MFL request ID correlates a reply on one connection. Dropping the
wait leaves admitted work with its owner. Use the owner's identity
and recovery rules before deciding whether to submit another request.
No common rollback or shared payload store is implied.

| Consumer | Identity and admission | Result, lifetime and cancellation |
| --- | --- | --- |
| [Settings](VERIFICATION-2026-12-13-PREFERENCE-RECOVERY.md) | Desktop provider and current preference generation, one typed preview | The native decision controls the lease. The retained operation distinguishes runtime confirmation, file commit and restoration. Reconnect and use the current operation generation to cancel. |
| [Session](VERIFICATION-2026-12-13-SESSION-PROVIDERS.md) | The public operation and private session tokens have different owners. Power checks bind the provider and action. | Unknown totals stay unknown. Desktop records have a 16-record limit and five-minute terminal retention. Refusal differs from an unknown result. Logout cancellation stops further requests and cannot restore closed apps. |
| [Browser worker](../../bin/FvwmPrompt/cmd/fvwmfilebrowser/provider_work.go) | Current browser provider and generation, then the 16-hex work ID | One worker slot. Recover the latest accepted work via file state. Cancel needs that ID and the current generation. Busy lasts through reap. A new admission replaces the outcome. Browser exit retires it. |
| [Native file jobs](../../bin/FvwmPrompt/cmd/fvwmfilebrowser/jobs.go) | Browser job ID, generation and ordered [private events](../../bin/FvwmPrompt/internal/filejobs/types.go) | One mutation child and zero queued jobs. The latest job summary carries known/unknown total, bytes, decisions and cancellation. Partial effects can remain. The native owner controls decisions and never replays an interrupted job. |
| [Clipboard](../../doc/fvwm-clipboard.adoc) | Private session generation and single-use token, owner epoch, exact item and generation when applicable | One bounded metadata page per CLI invocation. The owner retains the payload. Lost mutation acknowledgment gives no permission to repeat. No clipboard content or capabilities are added to MFL. |

## New evidence

- Against the unchanged PR478 [command](../../bin/FvwmPrompt/cmd/fvwmclipboard/main.go),
  the new list test reached the page with the initial status token
  instead of the capability reply's replacement. A second status request
  could silently select a new session. A list now takes three requests
  under the original five-second deadline. The live fixture logged exactly
  `status`, `clipboard-status`, `clipboard-list`. Directed tests cover
  owner changes, repeated tokens, lost page replies and lost mutation
  acknowledgments without partial output or replay. Existing wire checks
  remain in [sessionservice](../../bin/FvwmPrompt/internal/sessionservice/wire.go).
- The private Slate clipboard fixture passed with the PR478 desktop,
  the PR469 fixture and the actual native capture child on synthetic
  selections. Paging, pin/unpin, stale callbacks and references, remove,
  clear confirmation, blocked and unavailable views and focus return
  passed. Six children exited zero. Checked transcripts contained no
  fixture payload pattern. The capture shows numeric metadata and
  keyboard controls. Direct AT-SPI queries passed with the existing
  cache-interface warning. No installed capture or secure-lock claim.
- The first browser wait expected 27 children with four custom actions.
  The X inventory showed 31. The base count now includes Details, Jobs
  and both choosers. The focused and full drivers passed using the
  original timeout. With a FIFO blocking navigation, a fresh connection
  recovered the same provider and work ID. Read-only, stale, unknown,
  terminal and replaced-ID cancellations were refused. The valid cancel
  preserved the path, kept actions unavailable until refresh and reached
  cancelled after reap. Browser exit removed discovery and returned
  `provider_unavailable` for the old identity. Both captures show the
  cancellation and refresh instructions. The full run also passed the
  4,096-row cases.
- The first Slate jobs run timed out waiting for the legacy theme echo
  after provider registration. The trace ends at the outgoing query.
  The new observer checks a correlated settings reply and requires
  submitted palette, appearance and transparency within the original
  deadline. This does not diagnose the missing legacy reply.
  All eight operations passed in a marked disposable directory. The
  driver checked literal names and data, conflict decisions, zero
  queued jobs, confirmation, stale callback refusal, worker interruption,
  dialog close and WM restart. All three managed children returned zero.
  The conflict and completion views show choices and counts. The long
  destination and delete instruction are abbreviated. Both targets,
  confirmation keys and the no-undo warning are visible.
- Reuse the [earlier partial copy](VERIFICATION-2026-10-27-FILE-JOBS-COMPLETION.md)
  at its recorded revision and scope. That run measured a nonempty
  incomplete destination after cancellation. The new eight-operation
  run does not repeat the 128 MiB progress supplement. Keep the
  [PR469 reply tests](VERIFICATION-2026-12-13-SESSION-REPLIES.md)
  and PR477/478 results for unchanged contracts.

## Reproduction

Used the offline two-CPU LinuxKit ARM64 guest and vendored Go 1.27.2.
From `bin/FvwmPrompt`, vet, ordinary tests and race tests passed for
`./cmd/fvwmclipboard`, `./cmd/fvwmfilebrowser`, `./internal/filejobs`
and `./internal/filemodel`. Built both commands. Rendered the CLI
manual with Asciidoctor at warning threshold and formatted it with
mandoc. From the repository root, use a fresh OUT, the [PR452 build
control](VERIFICATION-2026-12-13-BUILD-CONTROL.md) as B and the
bus-enabled Form for AT-SPI. JOBS is a private build layout with the
current browser, PR477 MFL and PR478 desktop over the same control.

```sh
export FVWM_IMAGE_SVG_WORKER="$B/bin/fvwm-image-svg-worker"
export FVWM_IMAGE_EFFECT_WORKER="$FVWM_IMAGE_SVG_WORKER"
export FVWM_DESKTOP_WORKER="$B/bin/FvwmPrompt/fvwm-desktop-worker"
set -- --fvwm "$B/fvwm3" --mfl "$MFL" --form "$B/modules/FvwmForm/FvwmForm" \
    --browser "$BROWSER" --theme fixture
python3 -B tests/live_x/file_browser_live.py "$@" --worker-recovery-only \
    --artifacts-dir "$OUT/browser-ready"
python3 -B tests/live_x/file_browser_live.py "$@" --artifacts-dir "$OUT/browser-suite"
python3 -B tests/live_x/file_jobs_live.py --build "$JOBS" --profiles slate-dark \
    --artifacts-dir "$OUT/jobs-ready"
python3 -B tests/live_x/native_control_continuity_live.py --build "$B" \
    --desktop "$DESKTOP" --form "$FORM" --clipboard --atspi --profiles slate-dark \
    --clipboard-fixture "$FIXTURE" --clipboard-cli "$CLI" \
    --clipboard-capture "$B/bin/fvwm-clipboard-capture" --artifacts-dir "$OUT/clipboard"
```

The lead retains local logs, source and control hashes, captures and JSON
in `builddir/r1-file-clipboard-20261213` through review. Matched the six
sorted source, manual and test hashes to the guest. Retired its duplicate
source and restored the stopped lab.

| Receipt | SHA-256 |
| --- | --- |
| verified.sha256 | `0f5c751056c95778e11426883762540a993cc489004d626ba07bf0996986a53f` |
| PR478 CLI source | `8fb28256107adc8e2dedcc65ab12e349179f044ab333630863b9fd54feb970a5` |
| fvwm-clipboard | `2f412f840d3907bffe7444d3939c01c3f92af3117aeb57507571e8c7641225ec` |
| fvwm-file-browser | `c6110d92fd8968cecc054dfe0958f663a9f65d7cdd3d1385a8c6d16771232c9a` |
| Focused browser | `f29a0a704b6195c235fb65567dcd5ae4e57d8018c8cca44f8fe9699dd6c7cef0` |
| Full browser | `42e0e83e888369b9c7e6dcf1ac8ff379248ca73581ae16620b0ac826434e6200` |
| Slate jobs | `5d2fee63376e40ef5d2be78b3fea73f7fc06b47704a5119ac70450bf6bfd4762` |
| Slate clipboard | `c9e4df1976454ec05dbc90c58d747f6ae4c25c38a022d8c02388456a53760868` |

Remaining #70 work includes the transport and legacy-command checks,
scoped sanitizer and installed schema, example and manual evidence.
Keep installed session profiles under #72. The extra `make verify`
localization failure was reproduced in PR477 and was not rerun.
Keep #222 flagged, AMD64 deferred and #43/#80 parked.
