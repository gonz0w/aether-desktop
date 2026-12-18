# Native screensaver and screen locking

**Architecture evaluation for [LOCK-01 #225](https://github.com/gonz0w/fvwm-x/issues/225),
December 17, 2026.** Proposed for review. The
[release contract](RELEASE-CONTRACTS-2026-10-26.json) and
[installed behavior](../../doc/fvwm-session.adoc) stand.

## What can someone rely on when walking away?

A dark display can wake directly into the desktop. Reserve a protected
state for a provider that can keep the session inaccessible, report
loss and verify an authenticated return for the same attempt. None
of the reviewed integrations supplies that evidence today.

**Prototype a native saver separately.** Let the existing session owner
coordinate requests and revocation. Keep enforcement and authentication
with an independently qualified provider outside the WM. Evaluate an
OS-controlled lock or greeter only where it can hold the original
session inaccessible through failure. Keep the existing explicit
manual path and its warning. Leave automatic locking and installed
clipboard capture off. Continue refusing coordinated suspend.

| Choice | Benefit | Limitation and disposition |
| --- | --- | --- |
| Existing manual locker | Already supervised across ordinary WM restart. | Keep for explicit requests. Discovery, startup and successful exit cannot confirm a protected interval. |
| Native X11 saver | FVWM can provide consistent, lightweight idle presentation without handling credentials. | First experiment. Wake dismisses only the saver. Never present a password field or a protected indicator here. |
| Separate FVWM X11 locker with OS authentication | Could own its covers and report its own grabs and authentication events. | Do not select as sole enforcement. Losing its X connection can expose the desktop before a supervisor reacts. |
| Native session adapter to an independent OS lock authority | Could keep input and display isolated even if FVWM or its renderer dies. | Preferred direction for protection, conditional on a real provider and physical evidence per platform. A switch or a login prompt alone is insufficient. |

The [X11 Screen Saver extension](https://xorg.freedesktop.org/archive/X11R7.6/doc/scrnsaverproto/saver.html)
allows deactivation on input or reset. The [X11 protocol, chapter 10](https://www.x.org/releases/current/doc/xproto/x11protocol.pdf#page=92)
releases a client's active keyboard and pointer grabs on disconnect.
Restarting a child cannot close the intervening gap. The
[X trust model](https://www.x.org/guide/communication/) also gives
ordinary trusted clients broad access to the shared display. Do not
use a window on that display to establish trusted credential entry.
Pausing sensitive services limits further access through those services.
It cannot recover exposed pixels or prevent physical interaction.

## Split the responsibilities

- **Idle and presentation.** Try an optional, unprivileged native X client
  with its own connection. Subscribe on every X screen, then query initial
  state and reconcile changes. Distinguish forced activation, idle, cycle,
  reset and unavailable events. Use the existing server timeout. Start
  with server blanking as the control and a single static opaque fill as
  the candidate. Claim external saver attributes only on an explicit
  trial display. On competing ownership, release partial claims and
  leave the other saver alone. No periodic input polling, event recording,
  screenshots, clipboard, network or credential handling. No mandatory
  libXss dependency. With the feature off, start no additional process.
- **Policy.** Keep one admission point in the
  [session owner](../../bin/FvwmPrompt/internal/sessionowner/service_control.go).
  Reuse the session generation, one admitted attempt, fixed provider
  identity and [clipboard pause acknowledgment](../../bin/FvwmPrompt/internal/sessionowner/clipboard.go).
  Reject an absent plan before spending a token. A failed pause stops
  launch. A new probe changes only the next plan. The WM and menus
  can request Lock and read status. They cannot assert protection or
  issue Unlock. Direct external sessions retain their manual fallback.
- **Enforcement.** A candidate provider must control the seat, cover all
  active outputs and inputs, and retain a safe fallback independently
  of optional visuals. Do not start a second competing grab owner. A
  custom saver behind a real lock would require a provider-owned surface
  and a blank fallback on renderer failure. No screenshots of the desktop.
  Keep authentication, retries and recovery inside the platform's trusted
  path. No OS login credentials in FVWM, Go, Lua, an agent or the
  keystore.
- **Consumers.** On admission or loss of trusted state, block sensitive
  actions and invalidate pending grants. A future keystore must relock.
  Recheck authority for late results. A verified desktop return may allow
  a separately qualified clipboard to resume under its own policy. It
  grants no keystore access and never restores a delegated permission.

## Evidence the session would need

Keep presentation, process lifetime and protection as separate observations.
The [current validator](../../bin/FvwmPrompt/internal/sessionservice/types.go)
rejects a true `SecureReady`. The [startup datagram](../../bin/FvwmPrompt/internal/sessionowner/locker_startup.go)
is single-use. Neither is a return channel for authentication. Any
extension needs a versioned producer and consumer change with old peers
remaining unconfirmed.

Require a private channel bound to a verified provider and the intended
login, seat, attempt and current display configuration. Use ordered,
bounded reports with a deadline and a single terminal result. An attempt
ID correlates reports but cannot authenticate the sender. Refuse an old
generation. A gap, silence past the deadline, contradictory evidence or
loss of the current channel invalidates current readiness. A heartbeat
can detect loss late. The independent enforcement must hold throughout.

| Walkthrough | Required result |
| --- | --- |
| Saver activates, cycles or wakes | Only presentation changes. No lock request today. A forced activation cannot count as idle evidence. |
| Manual Lock while the saver is visible | Admit once, pause sensitive work, request the provider. Keep protection unconfirmed until verified coverage. A wake cannot cancel an admitted lock. |
| Provider confirms coverage | Only current, independently backed evidence can authorize a protected status. A competing grab or partial coverage fails the gate. |
| New monitor, input device, seat switch or resume | Require continuous provider isolation including the new device. Invalidate stale evidence and recheck before any dependent action. Report possible exposure on a gap. |
| Authentication fails or its UI dies | The provider must retain protection and offer its own recovery. Missing proof means unknown. No unlock by timeout or FVWM restart. |
| Provider dies or its channel closes | Discard pending success. Keep sensitive services blocked. Warn that the desktop may be exposed. Never report a successful return from child exit. |
| Authentication succeeds | Require the provider's authenticated completion and confirmed return to the same session with uninterrupted protection until release. Consume once. Ignore late events from retired attempts. |
| Suspend requested | Refuse today. A future path must hold a valid sleep delay or equivalent, recheck coverage and power authority before submission, and handle externally initiated sleep separately. Never replay an uncertain request. |

## Platform assessment

The [manual inventory](../verification/VERIFICATION-2026-12-14-LOCKER-PROVIDERS.md)
and [additional provider review](../verification/VERIFICATION-2026-12-14-LOCKER-RETRY.md)
remain applicable. These are documentation and source findings for
AMD64 and ARM64. No new provider or hardware ran in this evaluation.

| Platform | What can be reused | Missing evidence |
| --- | --- | --- |
| Linux Xorg | Keep xlock, slock, then XSecureLock for owned sessions. [XSecureLock](https://github.com/google/xsecurelock/blob/v1.9.0/README.md) separates saver modules from authentication. Optional [login1](https://www.freedesktop.org/software/systemd/man/latest/org.freedesktop.login1.html) can request a lock and expose a session-set hint. | Neither the startup callback nor the hint certifies protection. Identify who prevents return to the existing seat, survives failure and attests authenticated release. A [delay inhibitor](https://www.freedesktop.org/software/systemd/man/latest/systemd-inhibit.html) buys limited time. |
| FreeBSD Xorg | Retain xlock or slock when present. [vt(4)](https://man.freebsd.org/cgi/man.cgi?manpath=FreeBSD+15.1-RELEASE&query=vt&sektion=4) describes switching consoles. | Switching gives no authenticated return for the X session. Require a separately qualified session owner. No required PAM or optional bus dependency. |
| OpenBSD Xenocara | Retain xlock or slock when present. [wsdisplay](https://man.openbsd.org/OpenBSD-8.0/wsdisplay.4) supports display blanking and screen selection. [xenodm](https://man.openbsd.org/OpenBSD-8.0/xenodm.1) authenticates login and starts a session. | Initial login, a screen switch and [xlock command hooks](https://man.openbsd.org/xlock.1) do not establish continuous protection and authenticated return to this running session. |

## Proposed next experiment

The [private display trial](../verification/VERIFICATION-2026-12-17-NATIVE-SAVER.md)
has since run. Keep server blanking as the default. The independent
lock provider and physical checks remain open.

Reuse the [private idle fixture](../../tests/live_x/session_idle_lock_live.py)
and [output fixture](../../tests/live_x/session_locker_topology.py).
Prior [idle and BSD checks](../verification/VERIFICATION-2026-12-14-IDLE-AND-BSD-LOCKERS.md)
observed a real Xvfb timeout and differing locker availability. Prior
[output samples](../verification/VERIFICATION-2026-12-14-LOCKER-HELPERS-AND-OUTPUTS.md)
showed matching rectangles across four layouts. Neither measured
continuous protection.

1. On private Linux ARM64 Xvfb, compare server blanking and an uninstalled
   native saver under real idle, forced activation, wake, a competing
   saver, renderer death and manual Lock with a harmless stand-in.
   Verify no unsolicited provider or power calls, no credential input,
   no protected status and no change to the user's timeout.
2. On the private dummy Xorg layouts, extend, change primary and remove
   an output. Check every active root in actual pixels. Record gaps,
   remaining processes, dependencies, memory, wakeups and response time
   against the control. Prefer server blanking if the client adds no
   useful behavior. Stop on an ownership conflict or an unsafe claim.
3. Keep the security gate independent. Before a lock implementation,
   identify a concrete provider with documented enforcement and a
   same-attempt return path. Require negative tests for stale reports,
   provider death and recovery before physical authentication, hotplug,
   sleep and resume checks on each supported profile. Independent review,
   measured costs and the required theme checks remain outstanding.

## Independent holder and return decision

The [native holder trial](../verification/VERIFICATION-2026-12-17-LOCK-AUTHORITY.md)
kept the same X cover and both grabs after either process died.
[Descriptor passing](https://man7.org/linux/man-pages/man7/unix.7.html)
let another process keep the connection alive. This avoids waiting for
a replacement grab. When the final reference went away, the
[X server released both grabs](https://www.x.org/releases/current/doc/xproto/x11protocol.pdf#page=92).
The desktop looked equally available after a synthetic approval and
after total holder loss. **Reject the pair as sole enforcement.**

A provider would need three separately observable facts before the
session could report an authenticated return.

1. An authority outside the desktop's failure domain must own the seat
   before protection is reported. It must keep the original session
   inaccessible even with every FVWM process gone. If it cannot retain
   the session safely, require platform recovery without exposing it.
2. The platform verifier must approve the original login for a fresh
   challenge tied to this seat, session, attempt and coverage generation.
   A failed or interrupted prompt leaves protection in force. Only the
   trusted provider may direct release. Never accept a result from a
   retired attempt or forward credentials through the WM.
3. The same authority must confirm continuous enforcement up to release
   and return to that login on the same seat. Consume that completion
   once. Invalidate pending evidence on channel loss, generation change,
   discontinuity or uncertain release. Keep sensitive actions blocked.
   Even a valid return confers no keystore or agent access.

### Platform boundary

- **Linux.** A [service descriptor store](https://systemd.io/FILE_DESCRIPTOR_STORE/)
  can preserve a connection across service restarts. Its
  [retention policy](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html#FileDescriptorStorePreserve=)
  governs descriptor lifetime. It cannot attest visible coverage or
  the user's return. The kernel's [VT switch flag](https://github.com/torvalds/linux/blob/v6.12/drivers/tty/vt/vt_ioctl.c#L887-L896)
  requires privilege and supplies no authenticated transaction. A
  [login1 session hint](https://www.freedesktop.org/software/systemd/man/latest/org.freedesktop.login1.html)
  is insufficient. Keep these outside the installed path.
- **FreeBSD and OpenBSD.** Both document descriptor passing in
  [FreeBSD unix(4)](https://man.freebsd.org/cgi/man.cgi?query=unix&sektion=4)
  and [OpenBSD unix(4)](https://man.openbsd.org/OpenBSD-8.0/unix.4).
  A port would need a fresh peer-identity design. The Linux fixture
  depends on Linux ancillary credentials. Passing descriptors alone
  leaves the last-holder failure unchanged.
- **Authentication.** [Linux PAM](https://man7.org/linux/man-pages/man3/pam_authenticate.3.html),
  [FreeBSD PAM](https://man.freebsd.org/cgi/man.cgi?query=pam_authenticate&sektion=3)
  and [OpenBSD BSD Authentication](https://man.openbsd.org/authenticate.3)
  provide user verification interfaces. A successful identity check
  cannot attest seat isolation or which desktop was restored. No new
  authentication implementation or mandatory BSD PAM dependency.

The next candidate must be an OS session owner with a trusted, separate
return path. First require a documented way to prevent return to the
original seat on total client loss and correlate its release with the
platform verdict. Only then try a disposable full-system guest with a
separate recovery console. Verify failed authentication, provider and
controller death, recovery, stale completions, device changes and a
successful same-login return before any physical qualification. No such
provider was demonstrated here. Leave the [installed validator](../../bin/FvwmPrompt/internal/sessionservice/types.go)
and refusal policy in force.

## FreeBSD seat candidate

The [FreeBSD ARM64 trial](../verification/VERIFICATION-2026-12-17-FREEBSD-SEAT.md)
advances the console path to a candidate for graphical testing. The
kernel retained the switch restriction after both test controllers
died. A separate supervisor required a new successful platform verdict
and the original live login before return. No installed provider is
selected.

FreeBSD's [vt driver](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/dev/vt/vt_core.c#L460-L490)
checks the active terminal's lock flag before an ordinary switch.
The [control operation](https://github.com/freebsd/freebsd-src/blob/releng/15.1/sys/dev/vt/vt_core.c#L2835-L2858)
sets or clears that flag on a particular terminal. The test armed a
dedicated guard first and verified arrival and refusal separately.
[Authentication](https://man.freebsd.org/cgi/man.cgi?query=pam_authenticate&sektion=3)
and release policy belong to the independent authority. FVWM gets no
credential or capability to clear the guard.

Before a release-capable design, require both of the following.

1. On a disposable graphical seat, establish ownership of the guard
   device and the original login. Demonstrate that a real Xorg handoff
   isolates output and input, including after all desktop clients or
   the server die. Retain a distinct trusted recovery path. A dead
   login requires fresh platform login, never automatic return to a
   reused VT.
2. Establish how the authority prevents competing activation and
   session replacement through the whole release. The measured flag
   clear and switch are separate. Test interruption at that boundary,
   loss of the supervisor and recovery without replay. If the OS
   cannot keep the seat inaccessible across those steps, reject the
   handoff for secure readiness.

The fixture used the guest's stock PAM only for this trial. It creates
no BSD dependency or portable login requirement. Keep the existing
manual warning and refuse dependent actions until the complete path
qualifies.

## Graphical release result

**Reject clearing the switch lock and then activating the desktop as
a secure handoff.** In the [FreeBSD graphical trial](../verification/VERIFICATION-2026-12-17-FREEBSD-GRAPHICAL-SEAT.md),
the kernel kept the guard active through loss of the entire test
desktop. Once a freshly authenticated worker cleared the flag, its
death left the original session available to a separate privileged
activation. Death after activation left a live session without a
completed return acknowledgement. Even the ordinary authenticated
return left the guard image visible over an active desktop until the
client repainted. Pixels alone cannot establish seat state.

Before adopting a provider, require an OS authority that keeps
exclusive control until it commits return to the authenticated,
still-current session. A lost worker or uncertain outcome must keep
the session inaccessible or lead to a fresh trusted login. A later
watchdog check cannot close an interval with switching enabled.
Require a working device input path before testing isolation, verify
the restored display and input destination independently, and exercise
loss of the supervising authority as well. Keep installed lock status
unconfirmed and dependent operations refused.

## Guarded console recovery

Keep the switch guard armed when return cannot be committed. In the
[FreeBSD recovery trial](../verification/VERIFICATION-2026-12-17-FREEBSD-GUARD-RECOVERY.md),
the original desktop stayed inaccessible at each check. After the
desktop was gone, the OS could present a fresh login on the guarded
terminal and repeat it after interruption. A separate test session
used that terminal after fresh authentication. No test switched back
to the original desktop in this mode.

Keep this as recovery evidence only. A login image persisted after its
process died. A provider must verify who owns input and the foreground
terminal, including after interruption. Require an end-to-end trusted
login with working devices and verified display state before relying
on recovery. Preserving a live desktop still needs a separately proven
OS handoff. This trial authorizes neither forced logout nor a change
to the installed lock, clipboard or suspend policy.

## Interactive console and graphical input

The [December 18 FreeBSD trial](../verification/VERIFICATION-2026-12-18-FREEBSD-INTERACTIVE.md)
established two results on the emulated ARM64 seat. With a working
Xorg keyboard and tablet, the same live X client saw input on VT9
and none during the two guarded intervals. After the test desktop
ended, stock login on VT10 authenticated a fresh account session,
accepted a sign-out action and exited with switching still blocked.
Keep the driver and the guest-only virtual keyboard in the test lab.

Retain this as a recovery option for evaluation after session loss.
The experiment did not preserve the original session or demonstrate
safe graphical return. Do not end a user's working desktop to simulate
unlock. Require a protected handoff to the still-current login,
restored graphics and input, physical device checks and each platform's
own evidence before adopting a provider. Manual Lock stays unconfirmed,
automatic locking and installed clipboard capture stay off, and
coordinated suspend remains refused.

## Guarded desktop return

The [December 18 return trial](../verification/VERIFICATION-2026-12-18-FREEBSD-RETURN.md)
reproduced four delayed clicks on Xorg reacquisition. Require input
isolation at the device boundary through repaint. Keep observing the
same client across resume and require fresh positive controls after
checking for queued input.

In the corrected guest, stock system PAM verified the user on a
root-only console. The original desktop returned with a new frame
and working input. Holding Xorg stopped across the two VT operations
also kept the desktop hidden during the tested release worker loss.
The separate activation still reached VT9. A stopped server can leave
a user stranded. Never assume that restarting an authority can safely
continue that transaction.

Keep these controls in the disposable lab. A guest-wide keyboard
switch and a supervisor-owned tablet grab do not establish lasting
seat ownership. Require a fail-closed path through supervisor loss,
session replacement and device changes, with a trusted recovery path,
before considering installed use. The earlier rejection of a bare
two-step switch and the installed refusal policy stand.

## Recovering a stranded desktop

The [FreeBSD failure and recovery trial](../verification/VERIFICATION-2026-12-18-FREEBSD-STRANDED.md)
kept the tablet grab and original session channel alive across two
active supervisor deaths. Preserve the distinction between retaining
a resource and authorizing its use. Each new owner must discard past
verdicts, authenticate afresh and verify the same living login, server,
terminal and device state. The same account on the same VT cannot
substitute for that login.

Keep this mechanism in the lab. The prepared recovery receivers
survived, and the final credential came from the guest fixture.
An installed design still needs an independent trusted prompt for
the stranded state, a safe fallback on loss of the last receiver
and OS enforcement across the final identity check and resume.
Do not reset a real password, end a user's desktop or resume a
server based on a saved process ID. Installed policy is unchanged.

## Binding resume to the session leader

The [FreeBSD session and receiver trial](../verification/VERIFICATION-2026-12-18-FREEBSD-ANCHOR.md)
makes Xorg the leader of the authenticated guest session. A process
descriptor lets the kernel resolve and signal that exact leader
under one process lock. A replacement after the last userspace
check could not receive the signal. Keep this guarantee narrow.
The terminal, client, device and account checks remain separate,
and the earlier split login and server cannot use this argument.

On guarded VT10 the kernel ended the stopped server when its last
receiver died. This kept the display hidden at the cost of destroying
the session. Keep destructive fallback in the disposable lab. A
trusted, independent SSH terminal can host a new system PAM prompt
while VT9 is stranded. A local user still needs a recognizable path
to that prompt after supervisor loss. Require evidence across the
whole transfer, including device changes and interruption during
return, before considering installed use. Keep installed policy
unchanged.

## Recovery after takeover

The [FreeBSD takeover trial](../verification/VERIFICATION-2026-12-18-FREEBSD-TAKEOVER.md)
combines a prepared recovery launcher with a fresh system PAM
transaction on an independent terminal. Retain the original process
descriptor, tablet grab and client channel across the supervisor's
death. Transfer no authentication verdict. Verify the bound server,
stopped destination and active session before inviting recovery.
Consume each new approval even on refusal.

The successor detected changes to routing, permissions and account
files after authentication. Keep full seat atomicity open. A process
descriptor cannot make a previous observation of the keyboard mask
part of the signal operation. Nor can a userspace lock serialize
unrelated device, credential or VT changes. Require an authority
that can hold those controls across validation and release, or
revoke the return before any desktop output or input becomes
available. A check after exposing a frame would be too late.

Do not install this trial or use destructive teardown on a user's
session. A pinned administrative terminal in a private lab still
requires separate trust in that terminal and the host. It does not
provide a local recovery path for someone at a locked display.
