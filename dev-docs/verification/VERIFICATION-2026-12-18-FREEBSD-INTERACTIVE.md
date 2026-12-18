# FreeBSD console login and graphical input, December 18, 2026

**Stock console login and both graphical input exclusion checks passed
in one disposable FreeBSD 15.1-RELEASE-p4 ARM64 guest.** A live FVWM
desktop received emulated keyboard and pointer events before the
switch. The same client observed none on either guarded check. After
graphical teardown, the operating system authenticated a new console
login on the still-guarded terminal. The user could confirm and sign out.

[LOCK-01 #225](https://github.com/gonz0w/fvwm-x/issues/225) stays open.
This is a recovery path in the lab. It does not unlock the original
desktop. See the [decision](../decisions/NATIVE-SAVER-AND-LOCK-2026-12-17.md#interactive-console-and-graphical-input)
and [source hashes, device counts and frames](VERIFICATION-2026-12-18-FREEBSD-INTERACTIVE.json).

## What reached the desktop

The [prior trial](VERIFICATION-2026-12-17-FREEBSD-GUARD-RECOVERY.md)
had no positive Xorg device control. This run used a private evdev
driver with a QEMU USB keyboard and tablet. The
[client](../../tests/freebsd_seat_client.c) selected XInput 2.1 raw
events on the root window and core input on the focused, managed
window. This build used libXi without XTest. The
[observer](../../tests/freebsd_seat_display.py) sent Shift, two
absolute positions and a left click to the guest on each VT.

| Sample | Raw key down/up | Raw button down/up | Raw motion | Core events |
| --- | --- | --- | --- | --- |
| Desktop on VT9 | 1/1 | 1/1 | 2 | 6, including one key press |
| Same sequence with VT10 active | 0/0 | 0/0 | 0 | 0 |
| Public account name and Return at getty on VT10 | 0/0 | 0/0 | 0 | 0 |

The client synchronized with the server and drained its queue twice
per sample, 250 ms apart. Both guarded checks required the same
session leader, controlling terminal and live FVWM child. A failed
X round trip, timeout or event overflow could not pass as silence.
The first getty accepted the account name and became login while X
was still live. The supervisor interrupted that prompt before any
password entry. Xorg left VT9 once. There was no switch back.

## What authenticated

The [supervisor](../../tests/freebsd_seat_trial.c) prelocked VT10 and
required active VT10 on both sides of each refused VT9 activation
(`EBUSY`). It checked again after each loss of FVWM, its client and
Xorg. Only then did it provision a fresh random password inside the
guest and start a second stock getty on VT10.

For both prompts the supervisor verified the unreaped child, executable,
root UID, session, foreground process group and device identity. It
required root-only terminal permissions and echo off at login. It
rechecked login after the sample barrier before supplying the response
through the guest's virtual AT keyboard. No credential went through
QMP, the SSH command, the graphical client or the evidence logs.
No frame was taken during password entry.

The guest used the stock [FreeBSD login program](https://github.com/freebsd/freebsd-src/blob/releng/15.1/usr.bin/login/login.c#L277-L325)
and its login PAM configuration. The disposable account's configured
shell was a [one-action confirmation](../../tests/freebsd_seat_confirm.c).
The supervisor verified the child of login was unprivileged, in its
foreground group on VT10 and using the expected UID, which now owned
the terminal. The program checked its login name and controlling
terminal. It accepted `y` and Return from the emulated USB keyboard,
acknowledged through a private FIFO and exited. The supervisor waited
for login to exit successfully. The kernel still refused return.
FreeBSD accounting recorded login and logout for `seat225` on `ttyv9`.
The driver verified account removal, no remaining graphical processes
and no open guard terminal handles.

All 11 framebuffer samples were 800×600. The 159,888 desktop marker
pixels disappeared on the switch. The first login image persisted
through graphical teardown. The second password prompt, authenticated
confirmation and sign-out images had distinct hashes. Frame hashes
cannot establish foreground ownership or continuous coverage.

## Reproduce in a disposable guest

Use the [graphical lab and core build](VERIFICATION-2026-12-17-FREEBSD-GRAPHICAL-SEAT.md#reproduction-and-limits)
with base `3f69479c4c5accfd77cba7c9b17640ca5d4142c2` and working
directory `/root/r1-seat-input-20261218`. The runner checked 2,768
base files, then transferred the five separately hashed fixtures.
Keep the restricted loopback SSH recovery connection and private
QMP socket independent of the guest console. Reserve VT9, VT10 and
display 98. Never run this on a working seat.

1. Verify the USB keyboard and tablet on root-only event3 and event4,
   respectively. The observed `kern.evdev.rcpt_mask` was 12. Provide
   libXi headers and load the guest's stock vkbd module. Keep the
   guest login configuration unchanged.
2. Verify the three ARM64 packages in the receipt against the signed
   FreeBSD quarterly catalog. Stage the evdev Xorg driver privately
   as `modules/input/evdev_drv.so` and its two libraries as
   `modules/libevdev.so.2` and `modules/libmtdev.so.1` under the working
   directory. Verify the extracted hashes. No package installation
   or system Xorg configuration change is needed.
3. In a new root-only `trial` directory alongside `b`, place the
   three C sources and [guest driver](../../tests/freebsd_seat_graphics.sh)
   from this change. Use the matching host observer from the checkout.
   The driver compiles with warnings as errors. The supervisor and
   client also passed default-mode syntax checks in this guest.
4. **The trial changes guest console state, creates a temporary login,
   ends the test desktop and leaves the guard armed.** From the host
   checkout, with the private directory and pinned non-PTY SSH alias
   set as in the linked recipe, bound the entire command to 180 seconds.

   ```sh
   python3 -B tests/freebsd_seat_display.py --interactive "$private/qmp" \
       "$private/frames.jsonl" -- ssh -T "$guest" \
       'cd /root/r1-seat-input-20261218/trial && exec sh freebsd_seat_graphics.sh --disposable-interactive'
   ```

5. Compare the guest log with the ordered samples and verify logout
   and cleanup. Shut down over the independent channel even on failure.
   Preserve diagnostics and retire only the verified stopped test disk.

## Setup failures and limits

An older catalog pointed to an unavailable package. Refreshing the
catalog resolved the 404. The first archive carried macOS attributes
that guest tar could not restore. A plain archive worked. The guest
accepted the local catalog using the stock pkg fingerprint store.
The file repository produced no separate cache copy. The lead checked
each payload against the catalog's BLAKE2b checksum and matched the
guest SHA-256 before extracting it. The trial itself passed on the
first run. Xorg reported no card0 and used scfb. Unresolved extended
keysyms did not prevent the measured controls.

QEMU exited zero. The first retirement check stopped when allocated
bytes fell from 335,872,000 to 330,235,904. The digest, inode, length
and modification time still matched. The image check was clean.
After a fresh preview, identity, reference and open-file checks,
the lead retired only that child. All seven parents kept their
identities. Retain 53 MiB of inputs, logs and receipts under
`builddir/r1-seat-input-20261218` through review.

These observations cover two bounded intervals on one emulated seat
and a fresh console login after the desktop ended. They do not prove
physical device isolation, exclusion across hotplug or resume, safety
against a compromised privileged server, a human's ability to recognize
a trusted prompt, or a protected return to a live session. No installed
provider or release policy changed.
