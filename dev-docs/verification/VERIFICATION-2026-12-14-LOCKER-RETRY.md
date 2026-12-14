# Manual Lock after provider loss, 2026-12-14

The lead continued [#225](https://github.com/gonz0w/fvwm-x/issues/225)
from PR487 (`75b918eaa0bc95ceb5ca3a81d877b9b3f3fec36f`). A running
locker can outlive its executable. A probe can also find a different
program for a later request. The last exit identifies the completed
attempt. It tells the user nothing about which program is available now.

## Reproduction and fix

The focused [owner test](../../bin/FvwmPrompt/internal/sessionowner/locker_observation_test.go)
started an observed xlock fixture, completed a probe with no next plan
and queued a clean exit. Before the fix, the next Lock request was
admitted and changed the operation token. The menu treated every exit
as eligible. Admission also allowed the job to reach the clipboard
pause step before discovering it had no locker to start.

The [owner](../../bin/FvwmPrompt/internal/sessionowner/service_control.go)
now refuses a missing plan before consuming a token or dispatching
work. It still refuses duplicates while the child runs. On exit, the
[observation](../../bin/FvwmPrompt/internal/sessionservice/types.go)
keeps the original provider, generation, exit detail and warning.
`retry_unavailable` is true only on an exit with no plan. An ordinary
exit keeps the prior wire shape. The next probe replaces the observation.
Update strict clients together with the owner. See the
[session](../../doc/fvwm-session.adoc), [desktop](../../doc/FvwmDesktop.adoc)
and [MFL](../../doc/FvwmMFL.adoc) manuals for recovery and wire behavior.

## Results

The default macOS Go cache was initially inaccessible in the sandbox.
With cache access, the owner regression failed on the original code,
then the focused cases passed on macOS ARM64. On Linux ARM64, Go 1.27.2
vet and 51 focused test and subtest records passed. They include the
clipboard pause barrier, same-child duplicate, replacement and empty
probes, token preservation, retry field validation, public projection,
menu and panel policy, reply budget and suspend refusal. The missing-plan
test checks admission directly. The installed session leaves clipboard
capture off.

Staged the three affected Go programs against the verified
[PR485 installation](VERIFICATION-2026-12-14-LOCKER-PROVIDERS.md).
Only fvwm-session, fvwm-clipboard and FvwmDesktop differed among the
91 installed file hashes. Asciidoctor and mandoc rendered all three
changed manuals. The recovery path uses the existing Probe power button.

The first private Xvfb run passed refusal but timed out waiting for
recovery. Its capture showed the pending panel. The driver had targeted
the first mapped frame, which can retire before input arrives. The
staging archive also omitted the referenced fvwm/ConfigFvwmDefaults.
Staged that file and changed the driver to finish a status cycle and
observe the previous frame's destruction before sending F8. The rerun
used the same binaries. Both labs returned to stopped.

| Final installed Slate case, 1440 × 1000 | Observation |
| --- | --- |
| Idle and reset | Saver active at 1,006 ms. No locker or power launch. Suspend refused. |
| Manual Lock | One fixture xlock started. Both executable names moved out of the private PATH. Probing preserved the live child. Duplicate busy. |
| Exit and retry | Exit 0 retained the xlock identity with protection unconfirmed. A fresh request returned unavailable with the same observation. |
| Session and services | One panel in bounds. The first capture showed Probe power and the complete protection warning. No Lock button. |
| F8 after restoring only slock | The second capture showed Lock again. Discovery launched nothing. A manual request started slock under a new generation. |
| Cleanup | Both children recorded release and were absent at cleanup. No power events, unexpected observer X errors or task-limit hits. |

## Other provider signals

Reviewed the following public interfaces for the missing evidence.
These are source and manual checks only. No new provider was installed.

- [XScreenSaver 6.15](https://man.archlinux.org/man/xscreensaver-command.1)
  distinguishes a lock from ordinary blanking. Its watch output reports
  an unblank and timestamps. It supplies no request identifier or separate
  authentication result. Command acceptance alone cannot fill those gaps.
- [Xfce's session listener](https://github.com/xfce-mirror/xfce4-screensaver/blob/master/src/gs-listener-dbus.c#L1182-L1200)
  sends a Boolean activity change. The signal cannot associate a reason
  for deactivation with this session's manual request.
- KDE's [pre-lock signal](https://github.com/KDE/kscreenlocker/blob/master/dbus/org.kde.screensaver.xml)
  precedes locking. The [ScreenSaver interface](https://github.com/KDE/kscreenlocker/blob/master/dbus/org.freedesktop.ScreenSaver.xml)
  reports activity without a per-attempt authenticated unlock result.

None of these observations demonstrates coverage, subsequent loss and
authenticated unlock for the same attempt. Retain the existing selection.
Keep idle locking disabled, coordinated suspend refused and installed
clipboard capture off. Actual authentication and failure, physical
hotplug, resume, independent security assessment, provider costs and
broader platform and theme qualification remain open.

## Repeat and receipts

In bin/FvwmPrompt use the vendored dependencies with the local toolchain.

```sh
go vet -mod=vendor ./internal/sessionowner ./internal/sessionservice ./internal/desktopcontroller
go test -v -mod=vendor -count=1 -run '^(TestLocker|TestProviderOperationResultRetainsBoundedTypedObservation|TestUnconfirmedLockerAndSuspend|TestSessionPowerMenuAndPanel|TestConfiguredSessionClipboardLifetimeAndLockBarrier|TestPowerStaleNoReplay)' ./internal/sessionowner ./internal/sessionservice ./internal/desktopcontroller
```

Use the [idle run instructions](VERIFICATION-2026-12-14-IDLE-AND-BSD-LOCKERS.md#reproduction-and-receipts)
with this revision's [driver](../../tests/live_x/session_idle_lock_live.py),
a 120-second outer limit, matching fvwm/ConfigFvwmDefaults and the
installed fvwm-desktop-capture in the module directory. Run only on a
new private display with fixture commands. Inspect both panel captures
and the event log. A screenshot cannot attest protection.

The lead retains source lists, scripts, failed and final observations
and rendered pages under `builddir/r1-locker-retry-20261214` through
review. The final source list includes the corrected driver.

| Local SHA-256 receipt | Digest |
| --- | --- |
| final-source.sha256, 1,094 entries | `b38315637574b44b47f2aef11729248f50687f9370eceb6b8bbb7f578a4b3ee4` |
| logs/install.sha256 | `e60c35a036c821e14ff0ee1be00a43827df323841f54ce94e97f0626b42a35fd` |
| checks.sha256, 62 entries | `45ac4bbf2f2a2f5f42162d7e25b0f29bc383bedee6789ff1957c4b10ec552530` |
