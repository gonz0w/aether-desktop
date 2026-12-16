# KeePassXC and clipboard reauthorization

December 16, 2026 · [#74](https://github.com/gonz0w/fvwm-x/issues/74) ·
[Requirements at trial time](https://github.com/gonz0w/fvwm-x/blob/3b7a37f23f207bb6dc81faaf0f03739759b08cfd/dev-docs/decisions/KEYSTORE-01-2026-12-16.md#provider-and-recovery-checks) ·
[Guest evidence](VERIFICATION-2026-12-16-KEEPASSXC.json)

**Do not qualify KeePassXC with the tested confirmation settings.**
On five guests, the first client could still retrieve the public
marker without a fresh decision after local revocation. A new client
received its own prompt. On OpenBSD ARM64 the provider exited before
the first request. None of the six profiles qualifies.
Keep saved clipboard storage off. Ordinary session history has no
provider dependency.

| Guest | Execution | Installed KeePassXC | First client / second client | Same client after local revocation |
| --- | --- | --- | --- | --- |
| Ubuntu 24.04.5 ARM64 | LinuxKit | 2.7.6+dfsg.1-1build3 | Approved / cancelled | Immediate access, reject |
| Ubuntu 24.04.5 AMD64 | LinuxKit, emulated | 2.7.6+dfsg.1-1build3 | Approved / cancelled | Immediate access, reject |
| FreeBSD 15.1-p4 ARM64 | HVF | 2.7.12_2 | Approved / cancelled | Immediate access, reject |
| FreeBSD 15.1-p4 AMD64 | TCG | 2.7.12_2 | Approved / cancelled | Immediate access, reject |
| OpenBSD 8.0 ARM64 | HVF | 2.7.12 | Provider exited before request | Unverified |
| OpenBSD 8.0 AMD64 | TCG | 2.7.12 | Approved / cancelled | Immediate access, reject |

Both Ubuntu guests used Ubuntu packages. This covers the Ubuntu AMD64
package case left open by the [previous synthetic trial](VERIFICATION-2026-12-16-KEYSTORE-TRIAL.md).
All AMD64 results used emulation on ARM64. These are guest observations
only. No physical hardware or installed FVWM-X qualification follows.

## What the provider did

The [driver](../../tests/keystore_keepassxc_trial.py) built one disposable
database with the provider's XML import command. A dedicated group
exposed exactly one public marker. Confirmation was enabled. The driver
accepted the default selection in the first KeePassXC access dialog,
leaving the Remember choice unchanged. The
[2.7.12 dialog source](https://github.com/keepassxreboot/keepassxc/blob/2.7.12/src/fdosecrets/widgets/AccessControlDialog.cpp)
describes this default. We tested the resulting behavior directly.

1. The [client](../../tests/keystore_keepassxc_probe.c) pinned the bus
   owner and checked its process ID against the fixture's KeePassXC
   process. It checked the single open collection and single item and
   opened a Secret Service session. It requested item authorization
   with Unlock and handled the provider's
   [Prompt and Completed exchange](https://specifications.freedesktop.org/secret-service/latest-single/).
   The driver sent Return only to the matching provider dialog.
   The client matched the public marker and discarded the reply.
2. While the first client remained alive, a second instance with a
   distinct PID and bus connection requested the same item. The driver
   dismissed the separate dialog with Escape. No grant was returned.
   This establishes a separate decision for these processes. It does
   not authenticate arbitrary consumers or prove general isolation.
3. The driver discarded its local grant, modelling FVWM-X lock and
   unlock. It left the database open and reused the first process,
   connection, session and item. **Unlock returned the item immediately
   with no prompt object.** The client received the marker again. This
   provider response is the decisive observation, independent of GUI
   polling. Zero test exit means the observation completed. The result
   `rejected-cached-access` fails the freshness requirement.

The driver modelled only the local transition. No desktop locker or
production keystore ran. The trial stopped at the first disqualifying
result per profile. Restarting the client or relying on the user to
uncheck Remember cannot establish an enforceable fresh decision in
the same running client. The [KeePassXC guide](https://keepassxc.org/docs/KeePassXC_UserGuide)
also distinguishes repeated calls made by new processes.

## Setup and limits

The lead used two private Ubuntu containers without host mounts and
fresh FreeBSD and OpenBSD guest layers. Distribution package tools ran
before the test. The Linux containers were disconnected and BSD guests
removed their default routes. The test ran as nobody with core files
disabled, a new private home, Xvfb without TCP and a private session
bus without activation directories. The driver checked for an absent
Secret Service owner before launching its own process. No existing
desktop service was displaced. Only public constants were used, including
the fixture unlock input. The plain test session is unsuitable for
protected material.

Both FreeBSD packages reported FDOSECRETS on. OpenBSD installed the
unflavored package and D-Bus on both architectures. Both providers
registered on their respective test buses. The ARM64 provider did
not reach the probe's owner and item verification. All guest jobs
stopped. Both warm FreeBSD backing chains retained their identities.

The first Ubuntu ARM64 compile stopped on an unchecked diagnostic write.
After that fix, the initial setup incorrectly required the item to be
unlocked before authorization. An open collection still permits a
per-client lock. The corrected test follows the provider prompt before
checking the item. Both FreeBSD preflights initially checked a nonexistent
/home. Limiting the check to paths in use allowed provisioning.

The first OpenBSD ARM64 run registered the service but the provider
exited before database readiness. The first diagnostic omitted the exit
status. The next storage preflight stopped before boot. Shortening the
ARM64 boot allowance from 360 to 180 seconds reduced the log reservation
within the unchanged budget. The corrected run captured SIGSEGV (−11)
at the same stage. The cause is unresolved. No approval result can be
inferred. The two source bundles differ only in exit reporting and
recording OpenBSD process limits. The C probe is identical.

## Reproduce in a disposable guest

Install the distribution's KeePassXC with Secret Service support,
D-Bus daemon and tools, libdbus headers, Python 3, Xvfb, xdotool, fonts,
a C11 compiler and pkg-config. The driver expects a private guest with
display 1074 unused and no user bus or display inherited. Use the
guest paths from the package tools, including /usr/local/bin and
/usr/X11R6/bin on BSD. Ensure the guest has its own D-Bus machine ID.
Disconnect external networking before the experiment. Use an unprivileged
account in a short, private, writable directory containing only the
linked test sources. No FVWM-X service installation is required.

```sh
set -eu
umask 077
ulimit -c 0
printf '#pragma once\n' >config.h
flags="-O2 -std=c11 -D_DEFAULT_SOURCE=1 -I. -Wall -Wextra -Werror"
if test "$(uname -s)" = Linux; then flags="$flags -D_GNU_SOURCE"; fi
cc $flags $(pkg-config --cflags dbus-1) -o probe \
    keystore_keepassxc_probe.c $(pkg-config --libs dbus-1)
env -i PATH="$PATH" LC_ALL=C python3 -IBu keystore_keepassxc_trial.py \
    --disposable-guest
```

## Decision boundary

No tested configuration qualifies. This rules out relying on the
default confirmation flow as the sole authorization gate. Cam later
[excluded all third-party applications](../decisions/KEYSTORE-01-2026-12-16.md#credentials-and-recovery).
The reproduction procedure above documents the completed experiment.
No further wallet or password manager qualification is planned. Keep
credential change, recovery, protected transport, resource measurements,
installed activation and [#225](https://github.com/gonz0w/fvwm-x/issues/225)
open. No changes to saved-item policy or recovery follow from these runs.
