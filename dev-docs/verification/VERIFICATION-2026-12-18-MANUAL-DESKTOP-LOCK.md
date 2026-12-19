# Lock and return in the installed Slate desktop

On December 18, 2026, the [#225](https://github.com/gonz0w/fvwm-x/issues/225)
manual flow passed twice on one running desktop. This checkpoint uses
the shipped external locker path on main plus the changes in this PR.
It does not require the experimental work in PR498.
See the [guest observations and hashes](VERIFICATION-2026-12-18-MANUAL-DESKTOP-LOCK.json).

## How to use it

On Linux with XSecureLock installed and no xlock or slock, start Slate
with fvwm-session. Open a window and leave it open. Press Super+L and
wake the locker. Enter your login password only in the locker. After
return, use the same window, then select Session → Lock and unlock
again. The menu should become available without a manual refresh.
If the locker fails to start, stay at the desktop and check the notice.
FVWM does not authenticate users or infer protection from process status.

## Installed observations

Docker Desktop's Linux VM ran the installed FVWM core, fvwm-session,
FvwmDesktop and Slate configuration in an Ubuntu ARM64 container on
private Xvfb at 1440 × 1000. The existing Session harness added its
private module paths and FvwmMFL control connection. The test used
XTEST input, a new non-root account with an ephemeral local password,
packaged XSecureLock 1.9.0-1build1, saver_blank and the system PAM
configuration. No personal login, host display or password recording.

* Super+L started locker 102. A second X connection found keyboard and
  pointer available before Lock and already grabbed while locked.
  After an intentionally incorrect entry the same locker retained
  both grabs at eight samples over four seconds. Its PAM helper stayed
  active. The correct entry returned to the original window.
* The driver read the desktop snapshot without a power refresh, opened
  the real SlateSession menu and selected Lock with Home, Down, Down,
  Return. Locker 127 started under the same parent (42). Both grabs
  were held again. A second successful entry returned to the desktop.
* Each time the child exited with status zero, the desktop observed
  exit, the probe could acquire both grabs, and mapped client 8388609
  received a fresh KeyPress after focus. Attempt generations differed.
  Secure readiness stayed false. The driver exited successfully in
  8.733 seconds. The subreaper collected remaining children, the
  temporary account was removed and both containers were stopped.

The initial driver incorrectly required PAM process exit after the
wrong entry. Its predicate expired after ten seconds and the outer
115-second limit ended the wait for remaining helpers. The account
was removed. XSecureLock [retries within the PAM helper](https://github.com/google/xsecurelock/blob/v1.9.0/helpers/authproto_pam.c#L106-L135).
The corrected observation above used the same installed binaries.

## Reproduction and scope

From bin/FvwmPrompt the focused command on macOS and Linux was

```sh
go test -mod=vendor -count=1 \
  -run '^(TestDirectLinuxLocker|TestLocker|TestOwnedLocker|TestProviderOperationResultRetainsBoundedTypedObservation|TestUnconfirmedLockerAndSuspend|TestSessionPowerMenuAndPanel|TestConfiguredSessionClipboardLifetimeAndLockBarrier|TestPowerStaleNoReplay|TestOwnerEndpointWithoutHandshake|TestXSecureLock)' \
  ./internal/desktopcontroller ./internal/sessionprovider \
  ./internal/sessionowner ./internal/sessionservice
```

The direct Linux menu test first reproduced the disabled row when
only XSecureLock was present. The corrected suite passed (58 Linux
test and subtest records with -v). Linux Go 1.27.2 also passed
`go vet -mod=vendor` on those four packages. Both modified manuals
rendered with Asciidoctor's manpage backend. The incremental offline
build verified the 91-file PR488 prefix and replaced fvwm-session,
FvwmDesktop and fvwm-clipboard. The install manifest was checked
again before execution. The 1,096-entry source manifest matches the
candidate except for the following subsequent test-only edit.

The maintained Linux test now waits for the desktop to observe exit
without issuing a power-status action. It passed on the same install,
including competing grabs, duplicate and suspend refusal, provider
death, rediscovery and missing executable. No unexpected observer X
errors. In a disposable Linux environment with the packaged locker,
a reaping init and P pointing to the tested install prefix, run

```sh
LD_LIBRARY_PATH="$P" python3 -B tests/live_x/session_locker_live.py \
  --session "$P/bin/fvwm-session" --fvwm "$P/bin/fvwm3" \
  --modules-dir "$P/libexec/fvwm3/1.1.6" \
  --data-root "$P/share/fvwm3/default-config" --artifacts-dir "$PWD/refresh"
```

That regression uses no password. The separate automated return check
above is local evidence. This is not a human-operated or physical
seat check. Direct Linux selection has Go coverage only. Broader BSD,
other lockers, hardware, continuous coverage, coordinated suspend,
idle lock, clipboard activation and release qualification remain open.
