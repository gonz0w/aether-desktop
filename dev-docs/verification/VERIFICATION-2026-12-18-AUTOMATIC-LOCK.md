# Automatic Lock and Suspend on the installed Linux desktop

On December 18, 2026, [#225](https://github.com/gonz0w/fvwm-x/issues/225)
passed four lock and return cycles in one installed Slate session. X11,
XSecureLock, PAM, the delay descriptor and the desktop controls were real.
A private login1 fixture received the power request and emitted sleep
and resume signals. The VM did not physically suspend.
See the [observations and hashes](VERIFICATION-2026-12-18-AUTOMATIC-LOCK.json).

## Walkthrough and results

Use fvwm-session on Linux with XSecureLock selected (no xlock or slock).
The idle default is 600 seconds. The test set FVWM_IDLE_LOCK_SECONDS=5
in the login environment and selected login1 in the saved session
settings on a build with session-dbus enabled. The private test bus
was the only system bus address. No personal login or host power
provider was used.

1. Leave an ordinary window open. The first desktop observation arrived
   before discovery. Without F8, Slate picked up the available locker
   and login1. A simulated Shift press after 2.7 seconds restarted the
   timer. Another 2.7 seconds passed without locking. The first real
   idle lock arrived at least 4.8 seconds after the last input. Unlock
   with the temporary account password in XSecureLock. A second idle
   interval locked again. Neither idle action requested power.
2. The fixture emitted PrepareForSleep(true) while unlocked. The
   desktop started a third locker. The fixture observed its delay pipe
   close, then sent PrepareForSleep(false). It saw a second inhibitor
   while both input grabs remained held. Unlock returned to the client.
3. Open the native Session menu and select Suspend. The test used
   Home, five Down presses and Return, then clicked the action button
   on the confirmation form. The desktop observed the startup callback
   on the fourth locker. The fixture recorded one noninteractive
   Suspend after permission rechecks. Unlock restored the client and
   the desktop refreshed power availability.
4. Holding competing keyboard and pointer grabs prevented the next
   Suspend from reaching the fixture. The installed power helper also
   refused a separate call with valid bus identity and permission but
   no locker lifetime pipe.

Every successful cycle observed a different foreground locker, both
grabs held before password entry and both released after return.
Parent 46 and mapped client 8388609 survived all four cycles. The
client received fresh input after each. The VM used XTEST on Xvfb
at 1440 × 1000 under a disposable non-root Ubuntu ARM64 account with
packaged XSecureLock 1.9.0-1build1 and its PAM helper. Only the blank
saver was selected. No password was recorded. The 26.302-second run
exited successfully. The subreaper collected remaining children, the
account was removed and both Linux containers were stopped.

## Build and checks

The initial three-cycle run passed after an explicit power probe.
It exposed a cached startup placeholder. A bounded status read now
picks up deferred discovery. The final four-cycle run omitted the
probe and also checked the second idle interval and missing pipe.

The incremental build verified the PR499 manual desktop prefix,
updated the affected binaries and checked the 92-file install
manifest before execution. Meson configured an offline Linux build
with -Dsession-dbus=enabled. Ninja compiled bin/fvwm-lock-events
and bin/fvwm-session-bus. The monitor also compiled without D-Bus
using X11/Xext. The fixture compiled with libdbus. Both standalone
compiles used -Wall -Wextra -Werror. Asciidoctor rendered all three
changed manuals. Go 1.27.2 on Linux passed go vet -mod=vendor for
the packages below and recorded 89 passing tests and subtests with
-v. The same focused command passed on macOS from bin/FvwmPrompt.

```sh
go test -mod=vendor -count=1 \
  -run '^(TestAutomaticLock|TestSuspend|TestLockProvider|TestDirectLinuxLocker|TestLocker|TestOwnedLocker|TestProviderOperationResultRetainsBoundedTypedObservation|TestUnconfirmedLockerAndSuspend|TestSessionPowerMenuAndPanel|TestConfiguredSessionClipboardLifetimeAndLockBarrier|TestPowerStaleNoReplay|TestOwnerEndpointWithoutHandshake|TestXSecureLock)' \
  ./internal/desktopcontroller ./internal/sessionprovider \
  ./internal/sessionowner ./internal/sessionservice
```

The private provider regression includes check_suspend_gate in
tests/live_x/session_providers_live.py. The four-cycle driver and
its ephemeral guest setup remain local under builddir/r1-auto-lock-20261218
through review. No credentials or account creation are part of the
product or standard tests.

## Limits

The owner uses the same XSecureLock attempt's startup report and a
lifetime pipe checked immediately before dispatch. This is sequencing.
Loss after that check remains possible. Secure readiness stays false.
[Systemd delay inhibitors](https://systemd.io/INHIBITOR_LOCKS/) expire
and cannot veto external sleep indefinitely. Recovery after crashes,
physical sleep and resume, human operation, default-server and platform
qualification, independent security review and release checks remain
open. Direct sessions, other providers and installed clipboard policy
are unchanged by this slice.
