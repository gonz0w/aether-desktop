# Proposal for one installed FVWM Restart on Aether

Cam requested design and review only for
[Desktop #18](https://github.com/gonz0w/aether-desktop/issues/18),
[#52](https://github.com/gonz0w/aether-desktop/issues/52) and
[Aether #246](https://github.com/gonz0w/Aether/issues/246).
Implementation, execution permissions and a guest trial need separate
decisions. Keep the accepted FVWM configuration syntax and the decision
to preserve opening order across the manager's own Restart.

## What must survive

Select one plain, state-preserving `Restart` in a separate offline
two-terminal candidate. Keep the same X server, display, desktop epoch,
terminal processes, client connections, XIDs, PTYs, shell state and
serial recovery path. Replace only the pinned manager image in its own
process and renew its FvwmMFL child. A normal Quit still ends the
desktop. The [serial relaunch](../verification/SLATE-RESTORE-2026-12-27.md)
starts fresh clients and cannot establish this result.

## Why a terminal probe alone cannot do this

In [fvwm3.c](../../fvwm/fvwm3.c), `Done` releases the display and uses
`execvp` for a native restart. On the installed path,
[aether_process.py](../../tools/maintenance/aether_process.py) selects
`AEFD_DESKTOP`. At public Aether revision `fd2bd520` the following
constraints apply.

- [The desktop argument check](https://github.com/gonz0w/Aether/blob/fd2bd5201ac098aba212ff6b07715ad00af67b04/userland/experiments/filesystem-service/fd-desktop.c)
  accepts only the module path and a six-entry argument vector. The
  [exec adapter](https://github.com/gonz0w/Aether/blob/fd2bd5201ac098aba212ff6b07715ad00af67b04/userland/experiments/filesystem-service/fd-exec-native.c)
  rejects other invocations before transport. The manager in slot 1
  also fails the slot check in
  [aefd_exec](https://github.com/gonz0w/Aether/blob/fd2bd5201ac098aba212ff6b07715ad00af67b04/userland/experiments/filesystem-service/fd-exec.c).
- [The file adapter](https://github.com/gonz0w/Aether/blob/fd2bd5201ac098aba212ff6b07715ad00af67b04/userland/experiments/filesystem-service/fd-libc.c)
  does not provide the writable restart file expected by
  `save_state_file`. Today `RestartInSession` can continue after a
  failed save. Require explicit success for this proposed path.
- [The visible owner](https://github.com/gonz0w/Aether/blob/fd2bd5201ac098aba212ff6b07715ad00af67b04/sys-init/prototypes/native-filesystem-session/visible_owner.rs)
  admits a single module copy and replacement. Its dispatch loop treats
  a completed manager as the end of the session.
- [Kernel execOperation](https://github.com/gonz0w/Aether/blob/fd2bd5201ac098aba212ff6b07715ad00af67b04/kernel/arch/x86_64/native_c.zig)
  restricts visible replacement and receipt queries to slot 2.
  The manager runs in slot 1. The same file's supervisor dispatch
  checks independently exclude slot 1 from exec, receipt and publish.
  Review both checks and the visible process identity rules together.

## Proposed handoff

1. **Reserve before teardown.** Route plain Restart through the existing
   command engine. Reserve in [CMD_Restart](../../fvwm/builtins.c)
   before entering `Done`, which starts teardown. Ask the visible
   owner to reserve one replacement for the authenticated live manager.
   Check the current epoch, process, image, channel generation, readiness,
   completed initial Go exchange, both live terminals, module retirement
   capacity and remaining budgets. Bind the reviewed manager and module
   hashes, installed argument record, closed environment and exact Slate
   configuration to this reservation. Keep the old session usable on
   refusal. Exclude custom commands, alternate paths, caller-supplied
   arguments or environment, state suppression and nested requests.
   Leave existing module exec validation intact. Keep signal-driven
   restart outside this trial.
2. **Save state once.** Use the existing versioned native restart
   serialization in [session.c](../../fvwm/session.c). Stage a bounded,
   private, owner-held record for this handoff. Publish the complete
   record atomically after the exit hooks have run. Check writes, finalization,
   length and version before releasing X ownership. Do not add general
   file access or trust a root property to authorize replacement. Keep
   the record available for version, window and global reads by the
   confirmed successor, then discard it. Reject overflow, truncation,
   duplicate consumption, a different epoch or missing state. Establish
   the byte limit from measured fixture size and available memory before
   approving implementation.
3. **Retire only the old manager resources.** Preserve FVWM's ordering
   of exit hooks, desktop state, reparenting and X close. Keep Xvfb and
   the display running throughout the interval without a manager.
   Drain the old module, confirm its exit and reclaim, retire its socket,
   both pipe ends and outstanding replies. Keep unrelated socket and
   terminal queues intact. Never classify an ordinary exit as a restart.
   Quiesce workers and join the runtime reaper before freezing the
   manager. Verify this is possible with the existing
   [runtime shutdown](https://github.com/gonz0w/Aether/blob/fd2bd5201ac098aba212ff6b07715ad00af67b04/userland/experiments/native-service-runtime/backend.c)
   and that the final handoff still works afterwards. Shutdown sets
   the closing flag even on a busy return. Treat this step as irreversible.
4. **Replace and confirm.** Propose a distinct owner-mediated operation
   restricted to the reserved slot 1 image. The owner freezes the
   manager and verifies the freeze token, absence of busy threads
   and absence of pending image commits. Stage only the reserved image.
   Require an exact receipt for the process, image and next sequence
   before publication, then confirm publication and clear the pending
   commit. Retain the PID and rotate channel identity. Invalidate
   old handles, replies and the reservation. Keep the existing module-only exec path
   closed to manager requests. No caller-selected executable, generic
   process launch or inherited module descriptors.
5. **Recapture and finish.** Reconnect the manager to the same X server.
   Use the existing restart marker and version checks. Match surviving
   windows by XID. [Capture](../../fvwm/add_window.c) restores the linear
   mapping order before releasing the server grab and leaves the stack
   ring independent. Load global state before releasing the saved record.
   At normal startup `SetRCDefaults` already requests FvwmMFL.
   Admit exactly that one fresh pinned module through the normal path
   with new pipes and a distinct identity. The visible owner must
   distinguish a retired module from a never-used slot. Its current
   `fork` requires generation zero and `replace` rejects a committed
   socket. Keep the desktop epoch and use a fresh module identity
   independent of it. Require the module greeting,
   manager readiness and restored client lists. Do not launch another
   Go client, terminal, shell or display.

Before irreversible work, cancel a failed reservation without changing
focus or closing clients. Once teardown starts, a missing or ambiguous
receipt, timeout, client loss or failed restore ends the diagnostic.
Contain the session, retire each live resource once, preserve the trace
and return to the original serial shell through the existing recovery
path. Record failure even if recovery succeeds. Never replay replacement
or reset the clock, counters or resource limits. Check capacity for the
additional module lifetime and for X server continuity before proceeding.

## Evidence required before acceptance

- Exercise the owner and kernel transitions on the host, including wrong
  caller, stale identity, changed pins, repeated requests, exhausted
  budgets, bad state, busy threads, failed module retirement, late replies,
  ambiguous replacement and ordinary Quit. Prove preflight refusal
  leaves the live session usable and recovery never reports restart success. Check affected
  image, supervisor, stack, channel, process and time budgets.
- Repeat the [Linux order and ownership regression](../verification/R1-PROTOCOLS-2026-12-27.md#restart-order-and-ownership).
  Review the exact source, package, launch record, media, bounded driver,
  failure cleanup and independent observer before any separately
  authorized guest attempt.
- In that guest, establish A then B by observing initial maps independently
  of the published list. Raise A so the expected bottom-to-top stack is
  B, A. Record both client XIDs and unique shell values before invoking
  Restart once. Require the same live clients, mapping A, B and stack
  B, A after recapture. Compare the stack with the root frame tree.
  Verify a fresh supporting window and its self-reference, input focus
  and active publication, keyboard use in both shells, one replacement
  receipt and one new module exchange. Check the old supporting window
  was destroyed, since a numeric XID can be reused. Finish with normal
  Quit, the original live serial shell, complete status and reclaim
  accounting and clean disk export.
  A screenshot alone cannot establish continuity.

## Decision needed before implementation

The proposed first step is a host model of the reservation, state
transfer, module renewal and failure paths. Keep the runtime unchanged
until the Desktop and Aether owners review that model and the measured
resource limits. If the same PID, continuous X service or fresh module
identity cannot fit, stop and return the constraint for a decision.
Do not substitute a new desktop launch or expand general exec access.
