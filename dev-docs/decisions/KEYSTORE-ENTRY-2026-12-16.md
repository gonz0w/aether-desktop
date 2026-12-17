# KEYSTORE-01 protected entry flow

**Proposed design for review, December 16, 2026.** This walkthrough is for
a person using the optional saved clipboard store. The selected policy lives
in [KEYSTORE-01](KEYSTORE-01-2026-12-16.md#credentials-and-recovery), and
the [tracker](../PROJECT-TRACKER.md#r1-monocypher-prototype-and-entry-boundary--74)
owns the remaining work. No entry mechanism has been selected or qualified.

The person needs to recognize a genuine, protected entry path before typing
anything. The design must explain how to start and independently recognize
that path. A label, masked field or keyboard focus on a shared X11 display
does not establish it. If the path cannot be established, refuse entry and
explain that saved storage is unavailable. Do not fall back to a shared X11
prompt, a terminal, OS login credentials or a third-party application.

## User walkthrough

1. The person explicitly chooses to set up saved clipboard storage on a
   verified unlocked desktop. The flow identifies the clipboard store and
   explains that its passphrase is separate from the OS login password.
   The person enters and confirms the new passphrase through the trusted
   path. Setup proceeds only when no existing store is present.
2. Setup offers an optional offline recovery key. Before choosing, the
   person learns that losing the passphrase without a usable recovery key
   requires resetting the store and losing its saved items. If chosen, the
   protected path displays the key and confirms the person's offline copy
   before enabling recovery. FVWM-X keeps no readable copy. Anyone with
   the recovery key and a copy of the store may gain access.
3. After startup or revocation, the person explicitly requests saved data
   on a verified unlocked desktop, recognizes the trusted path and enters
   the passphrase. The flow reports success only after the intended store
   opens. Desktop unlock and background capture never start a prompt.
4. To change the passphrase, the person explicitly starts a change, enters
   the current passphrase and confirms a new one. Report success only after
   the new binding is verified. An open store does not skip the current
   passphrase check.
5. If the passphrase is lost and recovery was enrolled, the person starts
   recovery, enters the offline key through the trusted path, and sets and
   confirms a new passphrase. After successful recovery, the store remains
   locked until a normal request uses that passphrase.
6. If neither credential is available, the person can separately request
   a reset. Identify the exact store and explain that saved items will be
   lost permanently. Require a separate destructive confirmation on a
   verified unlocked desktop. Reset does not grant read access.

Cancellation, timeout, loss of the entry channel, lock or unknown desktop
state ends the request. Do not accept a late result or replay a save. Keep
the existing store and report failure or an uncertain commit honestly.
Wrong input, unreadable data or unavailable protection must not start a
reset or replace the store. Ordinary session history keeps its own rules.

## Representative flow for review

The following text illustrates the unlock task. It is not a shipped prompt
or a way to establish trust in an entry path. Its presentation and controls
remain open until a protected mechanism is specified and verified.

```text
Unlock saved clipboard items

Store: Clipboard
Enter your keystore passphrase in the verified entry path.

[Continue]  [Cancel]
```

The completed flow must make the current task, destination, progress and
result clear. Provide keyboard operation, visible focus and accessible
labels. Do not expose saved item details before authorization. Explain a
refusal and how to retry without suggesting that the user enter a secret
into an unverified prompt.

## Help and acceptance before release

The installed help must describe how to recognize the qualified entry path,
set up and unlock the store, change the passphrase, enroll and use offline
recovery, and confirm a store-specific reset. Explain that desktop and OS
password changes do not unlock or recover the store, and that a copied store
with its recovery key may be opened. Explain deletion and backup limits in
the [storage policy](CLIPBOARD-PERSISTENCE-2026-12-16.md#file-and-recovery-requirements).

At the UI checkpoint, render a representative flow in a supported
environment and walk through setup, unlock, change, recovery, cancellation,
refusal and reset with synthetic inputs. Inspect keyboard access, focus,
labels, contrast and text scaling. Follow the help from its actual entry
point and verify its action names and results against the implemented flow.
The real interface, secure entry path, accessibility and recovery remain
unverified by this document.

## Proposed native boundary

The [X security model](https://www.x.org/guide/communication/) allows
broad access among trusted clients. A keyboard grab, window decoration,
focus check or private X atom cannot authenticate a prompt to a person.
Reject an ordinary WM dialog, a terminal running on that display and
a hidden-input command. Do not accept passphrases through a public API.

Evaluate an **exclusive local entry mode** for the duration of entry.
The person initiates a platform-controlled switch
out of the shared display using an action the WM cannot synthesize.
The platform must identify the destination independently of application
pixels and establish exclusive input and output for that session.
Use an isolated native entry process with no connection to the user's
X server. It must receive only the authorized operation and store
identity, never clipboard contents or working keys. Do not let X input
methods, clipboard paste, history, screen capture, logs or accessibility
value queries receive the secret. Provide trusted keyboard layout and
accessible non-secret feedback or refuse the affected path.

This is a requirement on the environment. Switching consoles alone does
not prove it. No supported platform has demonstrated trusted attention,
device isolation, protected rendering and a verified return to the same
unlocked session here. If a switch causes unknown state under
[#225](https://github.com/gonz0w/fvwm-x/issues/225), cancel immediately.
Do not suppress a lock event to make a switch work. No privileged helper,
device permission, new display server or lock implementation is approved.

### Request and secret lifetime

1. The approved consumer requests one operation over its existing private
   channel. KEYSTORE-01 verifies desktop state, consumer, store, intended
   action and generation. Mint a single-use request identifier and bind
   it to a fresh entry endpoint. Bind the displayed action and destination
   to this record. Reject unsolicited entry and concurrent prompts.
2. Before prompting, reserve all charged memory. Evaluate an inherited
   anonymous shared mapping dedicated to the request. Use a private
   control channel for readiness, cancellation and completion only.
   No secret bytes in messages, shared names or process arguments.
   The keystore creates the mapping before accepting input. Establish
   lock and dump protection separately in each process before access.
   Keep other keystore mappings and descriptors out of the entry
   process. Do not fork an unlocked keystore to launch the prompt.
   Verify both endpoints and deny unrelated mappings, inheritance and
   debugging access. Opening an endpoint by UID alone is insufficient.
3. The entry process edits in place. On submit, stop accepting input,
   surrender all writable aliases and confirm transfer before the
   keystore reads a validated length. If exclusive handoff cannot be
   proved, fail closed. Compare confirmations inside the keystore.
   For recovery issuance reverse the direction in a separate display
   step, destroy the display copy, then verify reentry. Never show a
   working data key. Audit device, renderer, font, kernel and library
   copies separately. A shared mapping cannot cover these on its own.
4. Run derivation off the WM loop. Recheck session, channel, generation,
   request, expiry and intended store before releasing a result or
   committing any change. Return only the outcome to the requester.
   Cancel on lost authority, timeout, worker failure or user action.
   Invalidate the grant first. Account for any worker still running
   until stopped, wipe all accessible slots and scratch, verify unmap
   and teardown, then release charges. An uncertain cleanup blocks
   further admission. Reconcile interrupted writes under STORE-01.

### Proposed limits for a synthetic prototype

Allow one outstanding transaction across the service, no waiting queue,
one worker and one derivation at a time. Test a 120-second absolute
entry deadline and 30-second worker deadline using a monotonic clock.
A timeout denies publication even if computation cannot stop immediately.
Use a fixed maximum of 1,024 UTF-8 bytes per passphrase, with no silent
normalization or truncation. Use explicit lengths. Reject empty, invalid,
NUL-containing or oversize submissions. Test multibyte boundaries.
Reserve at most three page-rounded slots for current, replacement
and confirmation. Reuse only after wiping.
Bound recovery input or display to one such slot in
a separate phase. Its final encoding and validation remain open.

For the [comparison](../verification/VERIFICATION-2026-12-16-KEYSTORE-CRYPTO.md)
budget 64 MiB for the derivation matrix alone. Charge additional library
scratch, stacks, page rounding, aliases in each process, guard pages,
working keys, ciphertext and transient copies separately. A 4 MiB
allowance cannot cover that matrix. No total protected-memory budget
is approved. Never reduce the derivation cost to fit a failed reservation.

Before selection, test a false prompt, wrong session, duplicate submit,
late completion after relock, worker crash and withheld cleanup. Exercise
limits at minus one, exact and plus one. Require proof of locked memory,
dump exclusion and wiping through failure and recovery on every target.
Keep the [credential policy](KEYSTORE-01-2026-12-16.md#credentials-and-recovery)
and session-only defaults if any condition cannot be met.

### Evidence required from a platform adapter

The [private terminal trial](../verification/VERIFICATION-2026-12-16-KEYSTORE-MONOCYPHER.md)
tests refusal. Treat Linux VT state, the FreeBSD active VT number and
OpenBSD display type as observations only. A terminal or console identity
cannot tell a person which program controls the screen.

Keep two checks separate in an eventual adapter.

1. Before accepting any input, require an explicit, current request,
   a known unlocked session and a user-recognizable platform transition
   to exclusive input and output for the intended seat. Reserve protected
   memory first. If any evidence is missing, stop before asking for input.
2. Invalidate authority immediately on loss of exclusivity, cancellation,
   a changed generation or unknown session state. Before publishing any
   result, verify the return to the original unlocked session against the
   same outstanding request. A fresh desktop unlock cannot restore it.

For each OS and architecture, record the platform that supplies each
observation, how the person recognizes it, and the outcome of losing
it during setup, unlock, change and recovery. The test's synthetic
evidence flags are neither a source of authority nor a proposed IPC
interface. Never accept trust assertions from the requesting consumer.

### Physical qualification still required

**Do not enable protected entry yet.** The current six-profile jobs are
noninteractive and have no trusted session. Their public two-process
handoff can exercise protocol behavior, but cannot qualify a prompt or
physical input path. See the
[Argon2 and entry report](../verification/VERIFICATION-2026-12-16-KEYSTORE-ARGON2.md).

Before adoption, qualify each supported OS and architecture on the
relevant physical input and display environment using public markers only.
Record unavailable environments separately. The review must establish each
of the following for the actual platform and session.

- A person deliberately switches to the entry session and recognizes a
  reviewed platform sign of authenticity independent of application pixels.
- Input and output are exclusive for the intended seat and entry session.
  A false prompt, wrong seat, invalid or unknown lock state, cancellation
  or channel loss safely ends the request and rejects late results.
- The person can verify return to the intended unlocked session. A lock or
  uncertain state during the switch cancels entry.
- Recovery key display and confirmation use the trusted path. Keyboard
  operation and accessible non-secret feedback work without exposing input.

No shortcut, device switch or platform indicator has been approved here.
