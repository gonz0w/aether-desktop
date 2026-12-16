# KEYSTORE-01 synthetic provider trial

December 16, 2026 · [#74](https://github.com/gonz0w/fvwm-x/issues/74) ·
[Trial criteria](VERIFICATION-2026-12-16-KEYSTORE-PROVIDERS.md#smallest-useful-trial) ·
[Guest records and source hashes](VERIFICATION-2026-12-16-KEYSTORE-TRIAL.json)

**All six guests passed ordinary clipboard capture without a provider
and the separate scripted approval test.** Four also distinguished a
late reply from a former owner on a private D-Bus. Neither OpenBSD
image had `dbus-daemon`. No guest had a candidate credential provider.
The [later KeePassXC trial](VERIFICATION-2026-12-16-KEEPASSXC.md) used
separately provisioned guests to test approval.
Keep optional storage off and ordinary history session-only.

| Guest | Execution | Capture | Scripted policy | Private bus and libdbus |
| --- | --- | --- | --- | --- |
| Ubuntu 24.04.5 ARM64 | LinuxKit VM | Pass | Pass | Pass, 1.14.10 |
| Debian 13 AMD64 | TCG | Pass | Pass | Pass, 1.16.2 |
| FreeBSD 15.1-p4 ARM64 | HVF | Pass | Pass | Pass, 1.16.2 |
| FreeBSD 15.1-p4 AMD64 | TCG | Pass | Pass | Pass, 1.16.2 |
| OpenBSD 8.0 ARM64 | HVF | Pass | Pass | Unavailable |
| OpenBSD 8.0 AMD64 | TCG | Pass | Pass | Unavailable |

AMD64 used CPU emulation. Ubuntu AMD64 and native hardware qualification
remain separate. The inventory covered package records, executables
for KeePassXC, KWallet, ksecretd and GNOME Keyring, and the conventional
Secret Service activation file under /usr/share and /usr/local/share.
The result describes these guest images only. No packages were added.
No user session, account credentials or clipboard data were imported.

## What ran

1. The [existing peer](../../tests/test_clipboard_capture_x.c) drove
   [capture](../../bin/clipboard_capture.c) on a private Xvfb before
   the bus test. It checked transfer, representation limits, whole-item
   refusal, history charges, retention, lock and EOF. No saved-store
   implementation exists to test prompt suppression or file preservation.
2. The [policy probe](../../tests/keystore_provider_probe.c) used one
   client and a forked peer over a Unix datagram socket pair. The peer
   checked 15 expected requests, withholding each reply until released.
   The client refused absent-provider and out-of-scope requests locally.
   It accepted exchanges 1, 6 and 15 only. It rejected denial, cancellation,
   revocation while pending, cached approval after unlock, wrong store,
   generation, operation, consumer or serial, provider loss, replacement
   and the wrong provider. Unlock alone left the request count unchanged.
   The script **supplies** the fresh or cached label. A second consumer
   here is a numeric identity, so actual caller isolation remains open.
3. The [bus probe](../../tests/keystore_bus_probe.c) used three private
   connections in one process. Client `:1.0` received a valid reply from
   `:1.1`. That owner took a second call, released the name, then replied
   after `:1.2` acquired it. The reply matched the request serial and
   payload but came from the old connection. The third reply came from
   the new owner. All four runs distinguished two current replies and
   one obsolete reply. Unique names establish connection continuity
   only. The experiment used public sequence numbers and a test name,
   with no Secret Service calls, keys or protected transport.

## Reproduction and evidence

Start from `5be6b4be29ebc5bebb918d5f86ae7b8c22fa82f8` with the two
linked probes. Use a fresh private source copy in a disposable guest.
Follow the [direct build](VERIFICATION-2026-12-15-CLIPBOARD-PLATFORM-COSTS.md#build-and-reproduction)
for config.h, platform flags, peer and capture, omitting `-g`. Run
the private X driver without `--capacity-costs`. The trial ran the peer
directly under a 30-second supervisor on a verified 800×600×24 Xvfb
with TCP disabled. It set a 4 MiB memory lock ceiling, disabled cores,
dropped to nobody and used an empty environment apart from PATH and
locale before setting private home and scratch directories. The X
server stopped before either probe. Keep assertions enabled.

Run the probes as a nonroot user in the disposable copy with a short,
simple absolute path. The following reproduces the two experiments
without starting a desktop service. A missing bus prerequisite skips
only the bus experiment.

```sh
set -eu
umask 077
test "$(id -u)" != 0
mkdir home
export HOME="$PWD/home" TMPDIR="$PWD/home" XDG_RUNTIME_DIR="$PWD/home"
unset DISPLAY XAUTHORITY DBUS_SESSION_BUS_ADDRESS DBUS_SYSTEM_BUS_ADDRESS
opts="-O2 -std=c11 -D_DEFAULT_SOURCE=1 $flags -I. -UNDEBUG -Wall -Wextra -Werror"
cc $opts -o keystore-provider-probe tests/keystore_provider_probe.c
./keystore-provider-probe --synthetic-provider-policy
if command -v dbus-daemon >/dev/null && pkg-config --exists 'dbus-1 >= 1.14'
then
    cc $opts $(pkg-config --cflags dbus-1) -o trial-bus \
        tests/keystore_bus_probe.c $(pkg-config --libs dbus-1)
    cat >home/bus.conf <<BUS
<busconfig>
<type>session</type><listen>unix:path=$PWD/home/trial.sock</listen>
<auth>EXTERNAL</auth>
<policy context="default">
<allow user="*"/>
<allow own="org.fvwm.Test.ClipboardProvider"/>
<allow send_destination="*"/>
<allow receive_sender="*"/>
</policy>
</busconfig>
BUS
    dbus-daemon --config-file="$PWD/home/bus.conf" --nofork &
    bus=$!
    trap 'kill "$bus" 2>/dev/null || true; wait "$bus" || true' EXIT
    i=0
    while test ! -S home/trial.sock && test "$i" -lt 12; do
        kill -0 "$bus"
        i=$((i+1))
        sleep 1
    done
    test -S home/trial.sock
    ./trial-bus --private-trial-bus
else
    echo private-bus-unavailable
fi
```

The local verifier matched the archive, source hashes, per-guest input
lists, before and after binary hashes, child waits, expected output and
scratch removal. The records include hashes for the local launch files
and input manifest. OpenBSD AMD64 initially stopped before boot because
the runner looked in the named asset directory. Selecting the verified
content-addressed cache fixed acquisition with the same source bundle.
All five QEMU guests exited zero. Warm backing files retained their
identities. The Linux ARM64 command exited zero before Docker stopped
the container with exit 137 and no OOM flag.

## Remaining decision

The next stage selected an isolated, configured KeePassXC Secret
Service with a dedicated synthetic group. Observe the same client
after FVWM-X revocation while the provider remains open. Require new
approval on the next explicit request and isolation from a second
client. Stop if the provider cannot distinguish a prior grant from a
new decision. Cover the two missing bus cases on provisioned OpenBSD
guests. Provider authentication, protected input and copies, rebinding,
offline recovery, reset, retention, resource costs, installed activation
and [#225](https://github.com/gonz0w/fvwm-x/issues/225) remain open.
