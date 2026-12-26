# Session provider checkpoint, December 26, 2026

[Desktop #77](https://github.com/gonz0w/aether-desktop/issues/77) and
[#225](https://github.com/gonz0w/aether-desktop/issues/225) remain open.
The shared Linux checks for PR557–560 used Desktop `6fbeffb2d` and the
[provider driver](../../tests/live_x/session_providers_live.py) in this change.
All 19 case records and six group records passed on the corrected run.

## Observations

- Three portable cases exercised fixed commands, failure without replay,
  fallback and absence. All commands used private fixtures.
- The fake locker survived requester disconnect, Desktop and core restart
  and wrapper exit. Duplicate admission and suspend stayed blocked.
- Six private login1 cases covered absent service, independent permissions,
  replacement, requests, denial, loss, stalled replies, policy changes and
  bus reconnection. No host bus or real power action was used.
- Three cases per profile exercised panel, settings, menu, confirmation
  invalidation and explicit submission against a fake command. Product
  review found all selected controls legible in 16 captures. Some long
  rows used ellipses. Settings appeared over the parent panel. Feedback
  distinguished denial, authentication and unknown outcome.
- Focused Go race tests passed across all three packages. The controller
  tests exercised the missing owner, refused Refresh, stale callbacks and
  restoration after the policy handshake. These injected failures were
  tested in Go. The live walkthrough used an observed session owner.
- Asciidoctor rendered FvwmDesktop and fvwm-session. Both outputs contained
  the new recovery guidance.

No physical authentication, secure readiness, real suspend, installed
Aether, hardware, accessibility or release qualification follows from
these checks. Keep installed Desktop at `2e33218b`.

## Driver correction

The original summary passed while the six session logs recorded seven
FvwmMFL lock failures, including a second launch on core Restart.
The provider driver omitted the staged startup check used by the
[session service driver](../../tests/live_x/session_services_live.py).
Reuse that check after resolving the paths. With matching core, build
header and staged executable, the core starts the module and a lock
failure now fails the group. Production launch policy is unchanged.

| Run | Cases | Added StartFunction entries | Lock failures | Aggregate SHA-256 prefix |
| --- | ---: | ---: | ---: | --- |
| Original | 19 | 6 | 7 | `765c00d5ec55` |
| Corrected | 19 | 0 | 0 | `c1191f322884` |
| Native fallback | 3 | 1 | 0 | `5d069b211912` |

For fallback, temporarily move only the lab's staged FvwmMFL out of the
module directory, keeping the build copy available. Restore the staged
file after the run. All ten binary hashes matched. The 16 corrected
images were byte-identical to the reviewed originals. The lead retained
about 4 MiB of logs, manifests and captures under `builddir/provider77`.

## Reproduction

Follow the [offline session setup](SESSION-NOTIFICATIONS-2026-12-26.md#reproduction)
with source root `/tmp/p77`, prefix `/tmp/p77/stage` and the same ARM64
image `4c888f9e`, two CPUs and 3 GiB RAM. Add the Ninja target
`tests/session-power-provider`. The build completed with existing C
initializer, fallthrough and unused-value warnings. A size query for a
missing cache directory after compilation failed. The binary manifest
verified before execution. Run from the source root as the unprivileged
lab user with networking disabled.

```sh
timeout 280 /usr/bin/python3 -B tests/live_x/session_providers_live.py --build out77 \
  --modules-dir stage/libexec/fvwm3/1.1.6 --provider out77/tests/session-power-provider \
  --profiles slate-dark dune-light classic-large --artifacts-dir evidence/corrected
go -C bin/FvwmPrompt test -race -mod=vendor -count=1 \
  -run '^Test(SessionLockReplyIdentity|PowerResultPermission|LostLockNeedsOwnerObservation|ConfirmedLockLeavesDuplicateCheckWithOwner|LockerRetryAvailabilityFollowsLatestProbe|SessionPowerMenuAndPanelSharePerActionProjection|PortablePowerRejectsClaimedAuthorization|SessionPanelOwnerRecovery|SessionRefreshAdmission|SessionPanelBoundsAndStaleCallback|SessionCommittedPolicyWaitsForFreshOwnerBeforeAutomaticConfigure|PowerConfirmationRefusesChangedPolicyProviderAndOwnerCAS|LockerProviderSurvivesRediscoveryExitAndRetry|LockerRetryWithoutProvider|PendingPowerProbeCannotAuthorizeReplacementProvider|PowerProbeIdentityFailureRefusesResult)$' \
  ./internal/sessionservice ./internal/sessionowner ./internal/desktopcontroller
asciidoctor -b manpage -D evidence doc/FvwmDesktop.adoc doc/fvwm-session.adoc
```

For the fallback run replace the profiles argument and its three values
with `--providers-only --provider-cases native` and use a new output
directory. SHA-256 prefixes were `51dc4384a5b2` for the corrected driver,
`88b33e540174` for FvwmDesktop, `39a6804ed60a` for fvwm-session,
`3e55f6dcd1e9` for fvwm3 and `08d96cd2d163` for the race log.
