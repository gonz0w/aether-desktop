# Idle lock decision and BSD locker checks, 2026-12-14

Cam directed [#225](https://github.com/gonz0w/fvwm-x/issues/225) to keep
automatic idle locking disabled until protection can be verified. This
resolves the option left open after PR486
(`7da365a2106b6b24e52282cfe51cc44ee0c555ac`). The current implementation
already has no idle trigger or supported idle-lock request. Keep manual
Lock explicit. The [session](../../doc/fvwm-session.adoc) and
[desktop](../../doc/FvwmDesktop.adoc) manuals now distinguish inactivity
and blanking from verified protection. No production code or settings
changed.

## Idle transition on an installed Linux session

The [idle driver](../../tests/live_x/session_idle_lock_live.py) used
the [PR485 installation](VERIFICATION-2026-12-14-LOCKER-PROVIDERS.md#receipts-and-remaining-work)
on Ubuntu ARM64, Xvfb 2:21.1.12-1ubuntu1.9 and libXss 1:1.2.3-1build3.
The [provider harness](../../tests/live_x/session_providers_live.py)
creates an isolated display and a PATH containing only fixture lockers
and power commands. The driver uses the [screen saver extension](https://xorg.freedesktop.org/archive/current/doc/scrnsaverproto/saver.pdf#page=17)
only for observation. It sets a one-second X server timeout, waits for
the server to activate the saver on idle and restores the original
settings in cleanup. It never forces activation.

| Observation | Result |
| --- | --- |
| Initial | Saver off, 600-second server timeout. Fixture xlock discovered, no launch. |
| Idle | Saver on at 1,027 ms idle. A refreshed session still reported installed, same generation, secure readiness false. No launch. |
| Reset | Saver off, 600-second timeout restored. Same locker observation. Suspend unavailable. Neither locker nor power fixture invoked. |
| Explicit Lock | One xlock start on a fresh generation. Protection unconfirmed. One matching release and observed exit. |

This verifies one server timeout with a functioning manual control.
No external idle daemon was configured. The test does not measure real
display power, prove physical blanking or establish an authenticated
unlock.

## Platform results

Cross-built the unmodified wrapper and Go test programs with the local
Go 1.27.2 ARM64 SDK, vendored dependencies and CGO disabled. Ran them
inside the repository's [pinned QEMU guests](../ci/README.md#qemu-storage-preflight)
with HVF, two CPUs and 4 GiB each. The checked wrapper's private discovery
worker resolved actual paths without executing any system locker or power
command. The search path was
`/usr/local/bin:/usr/X11R6/bin:/usr/bin:/bin:/usr/sbin:/sbin`.

| Guest | Actual discovery | Wrapper bytes | Passing test and subtest records |
| --- | --- | ---: | ---: |
| FreeBSD 15.1-RELEASE-p3 ARM64 | No xlock, slock or xsecurelock | 5,167,702 | 48 |
| OpenBSD 8.0 GENERIC.MP#1 ARM64 | /usr/X11R6/bin/xlock, 1,523,456 bytes. No slock or xsecurelock | 5,232,777 | 48 |

OpenBSD xlock SHA-256 was
`c61f26f3223736dc5a916c044deaa942a804ed9bd583ac568eeaa2de2a692938`.
These are file sizes and discovery results for the specific images.
They do not measure resident costs or attest a usable authentication
provider. The earlier [installed BSD sessions](VERIFICATION-2026-12-13-BSD-INSTALLED-SESSION.md)
reported unavailable and installed respectively before provider names
were added.

On both guests a separate private PATH with executable xlock, slock and
xsecurelock selected xlock. Removing execute permission on xlock selected
slock. Removing it on slock left no candidate, as expected for the
Linux-only fallback. No discovery marker was written. The
[owner tests](../../bin/FvwmPrompt/internal/sessionowner/locker_policy_test.go)
then used harmless shell children. Probing, status, rejection of an
unsupported idle request and suspend refusal launched none. Status and
refusals kept the operation token. The test observed the manual launch reply,
then collected the selected child's exit. A zero exit left secure readiness false. A
missing selected file caused failure without fallback. Only an explicit
reprobe and retry started slock. The existing tests also covered
clipboard pause and refusal, duplicate requests, cancellation, direct
wait ownership and session teardown.

The first OpenBSD run passed 47 records and failed the manual retry
case. The shell created an empty launch record. The old fixture used
printf followed by an unconditional successful exit. Under the private
PATH the OpenBSD shell could not locate /usr/bin/printf and returned
127 for the write. FreeBSD provided a built-in and wrote six bytes.
The corrected fixture uses built-in echo with two fixed names and
returns the write status. Reran the three affected test records on
both guests. Totals use the final affected results once, including
the self-worker entry point. No skips. Host vet passed across three
packages and macOS ARM64 passed the three focused records. Asciidoctor
and mandoc rendered both manuals. The earlier unrelated #80 manifest
failure remains parked.

## Reproduction and receipts

From the source root on the isolated Linux lab, set P to the matching
installation prefix, M to its versioned module directory and OUT to a
new path. Include P in LD_LIBRARY_PATH for the staged libpng if needed.
Run under a reaping init or child subreaper.

```sh
timeout 80 python3 -B tests/live_x/session_idle_lock_live.py \
    --session "$P/bin/fvwm-session" --fvwm "$P/bin/fvwm3" \
    --modules-dir "$M" --data-root "$P/share/fvwm3/default-config" \
    --artifacts-dir "$OUT"
```

For each guest set OS to freebsd or openbsd. Set DEST to its private
absolute staging directory. From bin/FvwmPrompt run the following.

```sh
export GOOS="$OS" GOARCH=arm64 CGO_ENABLED=0 GOTOOLCHAIN=local GOPROXY=off
go build -mod=vendor -o "$DEST/fvwm-session" ./cmd/fvwmsession
for pkg in owner service provider
do
    go test -mod=vendor -c -o "$DEST/$pkg.test" "./internal/session$pkg"
done
```

In the matching guest, with DISPLAY and bus addresses unset, run
`./fvwm-session --_session-providers` for the paths above. Run the
provider and service test binaries with `-test.v -test.count=1`. For the
owner use the same flags and this selection with a private executable
TMPDIR.

```sh
"$PWD/owner.test" -test.timeout=45s -test.v -test.count=1 \
    -test.run '^(TestLocker|TestDirectLocker|TestDiscoveryDoesNotExecute|TestPowerStaleNoReplayAndSecureSuspendRefusal|TestConfiguredSessionClipboardLifetimeAndLockBarrier|TestParentRetainsLocker|TestManualLock)'
```

The lead retains manifests, scripts, exported evidence and the failed
run under `builddir/r1-locker-bsd-20261214` through review. All four
guests exited, and the Linux labs returned to stopped.

| SHA-256 receipt | Digest |
| --- | --- |
| Final Go source manifest, 829 entries | `ae640a6f05f064ccbb9f1ced9e761eb03d39314c17a6432f125ccde349e164f3` |
| Linux idle evidence manifest | `8d4a92c646f076395e866c3cd5f3122dc105ba4fe4677bd1f5d43464a3fd622e` |
| Combined inputs, scripts, results and status manifest | `a6d3aaa0fcc7ee49463b39e58097dffffc71f34aa515a85dec92b1cea112e9fb` |

## Remaining qualification

Use the [provider comparison](VERIFICATION-2026-12-14-LOCKER-PROVIDERS.md)
and [Linux output samples](VERIFICATION-2026-12-14-LOCKER-HELPERS-AND-OUTPUTS.md)
at their recorded scope. No observed signal confirms continuous protection
and authenticated unlock. Keep idle locking disabled, suspend refused
and installed clipboard capture off. Actual provider and authentication
failure, physical coverage, display power and suspend/resume, independent
security evidence and full provider costs remain open. Credential use and
operational effects require separate authority.
