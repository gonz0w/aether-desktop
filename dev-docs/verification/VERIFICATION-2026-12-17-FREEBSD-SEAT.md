# FreeBSD virtual terminal and authenticated return, December 17, 2026

**The FreeBSD kernel kept the guard terminal active after both test
controllers died.** An independent supervisor allowed return after
fresh stock PAM authentication and confirmation of the original live
login. A correct password after that login died left the guard active.

This is a console result for [#225](https://github.com/gonz0w/fvwm-x/issues/225).
The guest ran a real process-controlled virtual terminal (VT) in place
of a graphical desktop. No Xorg, FVWM or interactive password prompt
ran. Keep installed protection unconfirmed. See the
[design decision](../decisions/NATIVE-SAVER-AND-LOCK-2026-12-17.md#freebsd-seat-candidate)
and [source and result hashes](VERIFICATION-2026-12-17-FREEBSD-SEAT.json).

## What survived

The [guest script](../../tests/freebsd_seat_trial.sh) checked for a
disposable QEMU environment, an independent SSH control path, two unused
terminals and no running X server. It set the guard device to mode 0600
and created a temporary unprivileged account with a non-login shell.
The [native fixture](../../tests/freebsd_seat_trial.c) generated the
password inside the guest and passed it to [pw(8)](https://man.freebsd.org/cgi/man.cgi?query=pw&sektion=8)
through a pipe. The test supplied PAM responses in memory. No password
was requested from a person or placed in arguments, logs or the receipts.

After initial authentication, a session leader established a controlling
terminal on ttyv8 (VT9), set the login name and dropped privileges. It
checked its UID, login name, session ID and controlling terminal on
each private challenge. A separate child controlled VT9 in VT_PROCESS
mode and acknowledged the kernel's release signal. The guard opener
armed the switch lock on ttyv9 (VT10) **before** activating it. Both
unprivileged roles checked that opening the guard read/write failed.

The supervisor killed and reaped the VT controller and the guard opener.
It then opened the original terminal afresh and required VT10 active,
a switch request back to VT9 rejected with EBUSY, and VT10 still active.
No fixture process needed to keep the guard descriptor open between
checks. The supervisor and session leader were outside the two killed
roles. A separate SSH connection remained available for recovery.

| Test | Observation |
| --- | --- |
| Unlocked control | VT9 to VT10 and back to VT9 succeeded. |
| Both controllers killed | The kernel refused return in both lock cycles. |
| Verifier killed after successful authentication and account checks | The kernel still refused return. The next transaction had to start over. |
| Invalid test response | PAM denied it. The guard stayed active and switching back failed. |
| Fresh correct response with original session alive | PAM and account checks succeeded. The supervisor confirmed the same session, released the guard, observed VT9 active and confirmed the same live login again. |
| Original session leader killed and reaped | A fresh correct response still passed PAM. The stale session failed revalidation. The kernel continued to refuse return. |

The positive path used the guest's unchanged `system` PAM stack. Each
transaction required a hidden-input challenge. On success the fixture
checked [account eligibility](https://man.freebsd.org/cgi/man.cgi?query=pam_acct_mgmt&sektion=3),
the returned name and the expected UID. A challenge and response on the
original socket pair checked the session before and after the switch.
The test created its own OS session. It did not start a display manager
or run a full PAM session lifecycle.

## Limits of this result

- The kernel gates ordinary VT changes. The privileged supervisor
  decides when to clear the flag. Another privileged owner, a lost
  device permission boundary or an untrusted recovery path is outside
  this trial. [vidcontrol(1)](https://man.freebsd.org/cgi/man.cgi?query=vidcontrol&sektion=1)
  also cautions against relying on this control with a kernel debugger.
- Session revalidation, clearing the flag and switching are separate
  operations. Loss after the final check could expose another terminal
  before the observer reacts. The verifier died **before** release.
  We did not establish crash-safe release or recovery after supervisor
  loss, or rule out an already pending switch.
- VT identity does not prove pixel coverage or input isolation.
  No physical switching, hotplug, stale framebuffer, direct device
  access, trusted prompt, sleep, resume or real graphical process
  failure was exercised. No claim extends to another OS or CPU.

## Evidence and safe reproduction

One pinned FreeBSD 15.1-RELEASE-p3 ARM64 guest ran under HVF with two
CPUs and 4 GiB. Clang 19.1.7 compiled the 23,584-byte fixture with C11,
optimization and warnings as errors. The runner collected 12 ordered
observations, including account removal. The job and QEMU both exited
zero. The exported evidence contains only the trial log.

Use only an authorized disposable VM with an independent recovery
channel. The script changes a guest account, terminal permissions and
active console state. **Never run it on a workstation or a shared VM.**
Follow the [runner preflight](../ci/README.md#qemu-storage-preflight).
Use a new private output location under builddir and the verified asset
cache. After capacity admission, from the repository root run the
following with `work` and `cache` set to those directories.

```sh
set -eu
umask 077
python3 - "$work/source.tgz" <<'PY'
import sys, tarfile
with tarfile.open(sys.argv[1], 'x:gz') as t:
    t.add('tests/freebsd_seat_trial.c', arcname='freebsd_seat_trial.c')
PY
python3 -B tools/maintenance/qemu_bsd.py --profile freebsd-arm64 \
    --offline --accel hvf --source-archive "$work/source.tgz" \
    --run-script tests/freebsd_seat_trial.sh --output "$work/job" \
    --cache "$cache" --image-budget-gib 416 \
    --boot-timeout 240 --run-timeout 120
tar -xOf "$work/job/guest-evidence.tgz" builddir-bsd/seat.log
```

Verified both source hashes, archive contents, binary receipt and
runner status. The script removed the account. After confirming the
guest stopped, checking the backing chain, references and open files,
and verifying the retained cache, the lead retired the disposable disk
and duplicate compressed image (4,210,282,496 allocated bytes). This
does not certify physical erasure. Retention follows the
[tracker](../PROJECT-TRACKER.md#r1-os-seat-authority-trial--225).
