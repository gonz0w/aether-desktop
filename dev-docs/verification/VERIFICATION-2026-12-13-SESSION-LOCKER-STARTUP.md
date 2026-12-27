# Manual locker startup in the Linux session, 2026-12-13

The lead verified one part of [#225](https://github.com/gonz0w/fvwm-x/issues/225)
on PR482 (`5bfbba82948fb7f0a655fb0dc2f4ac010e319e8c`).
[PR428](VERIFICATION-2026-12-01-CLIPBOARD-LOCKER-HOOK.md) observed
XSecureLock in isolation. This run used the real session owner, native
desktop, FvwmMFL and the installed Linux provider on a private Xvfb.

## Contract

Keep the installed xlock and slock choices in order. Only owned Linux
sessions use xsecurelock when neither is available. Selection precedes
launch. Failure never runs another provider. The [upstream post-lock
command](https://github.com/google/xsecurelock/blob/v1.9.0/main.c#L645-L665)
runs the same wrapper in a private callback mode. The parent passes
one end of a new Unix datagram pair on FD3 and removes XSS_SLEEP_LOCK_FD
from that child's environment to avoid reusing the descriptor.

The [observer](../../bin/FvwmPrompt/internal/sessionowner/locker_startup.go)
accepts one fixed message within five seconds. Its endpoint closes on
receipt, error, timeout or direct child exit. No pathname or persistent
listener is needed. Provider descendants may inherit the sending end.
This is only a startup observation within the provider's process tree.
It cannot independently attest the sender, current input coverage or
authentication. The parent rejects a true secure_ready value, continues
to refuse suspend and never resumes clipboard capture from these events.

A successful Start retains its original started/running reply even for
a fast exit. The next status or admission checks for a queued Wait result
and clears the startup flag on exit. The direct child now uses the null
device for output. The Go waiter no longer depends on output pipes that
a descendant could hold open. A controlled descendant regression requires
the direct Wait to complete before the fixture releases the descendant.

## Real provider results

LinuxKit ARM64, Ubuntu 24.04, XSecureLock 1.9.0-1build1 and libXss
1:1.2.3-1build3. Reused the PR428 packages and [PR481 installation](VERIFICATION-2026-12-13-INSTALLED-CONTRACTS.md).
Rebuilt fvwm-session, FvwmDesktop and fvwm-clipboard with vendored Go
1.27.2. Staged the PR482 desktop style and matching libpng. The selected
core, modules and other data matched the earlier installation. No new
package, default service, authentication input or power command.

| Probe | Observed result |
| --- | --- |
| Independent client held both grabs | Lock started a child. It exited 1 without an observed acknowledgment. |
| Explicit retry after release | New locker generation. The startup flag became true on refresh. Both independent keyboard and pointer requests returned AlreadyGrabbed. |
| Second Lock and Suspend | Busy and unavailable respectively. The original direct child remained live with the same observation and both grabs held. |
| Provider death | SIGTERM via a pidfd for the verified direct child. Exit 143 on the same generation, startup flag absent and both grabs available again. No unlock inferred. |

The first integration run passed but public detail cut off the last
character of the warning. Shortened the locker messages within the
existing 48-character projection. The final run checked the full
“Protection unconfirmed.” suffix at discovery, launch, refresh and exit.
The desktop presentation did not change. Reuse the earlier
[provider and theme checks](VERIFICATION-2026-12-13-SESSION-PROVIDERS.md)
and [installed sessions](VERIFICATION-2026-12-13-BSD-INSTALLED-SESSION.md)
at their recorded scopes.

## Additional checks

- Linux vet passed. Across seven packages 697 test and subtest records
  passed normally and 697 with the race detector. The first ordinary run
  lacked the desktop palette fixtures and the callback test omitted the
  standard XDG environment defaults. Restored the verified config files,
  corrected the expected environment and reran both affected packages.
  Reran owner vet and all 203 owner records in each mode after the text
  correction. Totals count each passing group once.
- The existing native and simulated locker Xvfb groups passed before the
  text correction, including requester loss, desktop and core restart,
  duplicate refusal and wrapper exit. The configured clipboard pause
  and refusal tests passed. Retain the [C2 fixture scope](VERIFICATION-2026-12-01-CLIPBOARD-C2-RUNTIME.md).
- Initial macOS runs hit sandbox Unix socket restrictions and two test
  setup errors. Inserted the test binary argument separator and used a
  64-byte oversized datagram within the host send limit. All four
  affected owner, provider, service and wrapper packages passed with
  private socket access before the text correction.
- Cross-compiled the final wrapper for FreeBSD and OpenBSD ARM64. No BSD
  runtime result here. Asciidoctor and mandoc rendered the three changed
  pages. The final Linux run exercised the refreshed MFL projection.

## Repeat and receipts

On an isolated Linux ARM64 guest use Xvfb, procfs, Python with pidfds,
the packaged XSecureLock and a coherent private installation P. Set M
to its versioned module directory and OUT to a fresh location. The
[driver](../../tests/live_x/session_locker_live.py) creates its own
display and supplies a provider PATH containing only xsecurelock.

```sh
timeout 115 python3 -B tests/live_x/session_locker_live.py \
    --session "$P/bin/fvwm-session" --fvwm "$P/bin/fvwm3" \
    --modules-dir "$M" --data-root "$P/share/fvwm3/default-config" \
    --artifacts-dir "$OUT"
cd bin/FvwmPrompt
set -- ./internal/sessionowner ./internal/sessionservice ./internal/sessionprovider \
    ./cmd/fvwmsession ./cmd/fvwmclipboard ./internal/desktopcontroller ./cmd/fvwmdesktop
go vet -mod=vendor "$@"
go test -mod=vendor -count=1 -timeout 150s "$@"
GORACE=atexit_sleep_ms=0 go test -mod=vendor -race -count=1 -timeout 160s "$@"
```

The lead retains local manifests, original failures and results in
`builddir/r1-session-locker-20261213` through review. Both guests
returned to stopped with no live test clients.

| SHA-256 receipt | Digest |
| --- | --- |
| Source and driver manifest | `f8d420a6df63562c307b7fc3b7adf998bd4a8df5e0fdc2fe1915108bc394fb39` |
| Additional default data manifest | `090cdd4a7afdd65306839c76e69e7b41367cf5a605fb65adf876dde626f963ed` |
| Final staged runtime manifest | `7c9c729805262d2f49b6c8aa3e5512b61a01777d11738a123c596cbc3325ecdc` |
| Initial live result | `5f279bae061618f25d28e3bcc49a23eadcaa15ea9437d98e677e794b964ac618` |
| Final live result | `2e44d9bd0cc0cf4ffb7b89f09b20aa82805a721b6fbe8183f854d44df96217d6` |
| Go, native fixture and cross-build manifest | `1437a13ebb5c622e354ddbbf933e877a5bb3a6c6312b292deec244accb874843` |
| Updated owner checks, builds and manuals | `fe386dcc66d1f8839dc635893d454f478d6d5c75acb4e84ccfafb2c9abec5999` |

Keep #225 open for per-OS readiness, authenticated unlock and failure,
idle and display power policy, real suspend/resume, screen coverage,
independent security and cost qualification. Keep physical hardware
flagged under #222, AMD64 deferred and #43/#80 parked.
