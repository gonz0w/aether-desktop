# Session provider feedback, restart and cooperative logout

December 13, 2026 · [#70](https://github.com/gonz0w/fvwm-x/issues/70)
and [#72](https://github.com/gonz0w/fvwm-x/issues/72) · PR477 base
`a622c07881a35eb61e88e1237ea2ae1abfd5288d`

## Results

The desktop keeps the last request outcome separate from the permission
rows. A challenge to Poweroff no longer appears to challenge Reboot.
The waiting row shows the last complete count while polling and keeps
the no-force and no-retry assurance visible. The full logout observation,
deadlines, command ordering and allowed actions are unchanged.

- The settings and session drivers now require the same 38 registry keys.
  The provider evidence measures the count instead of reporting 15.
  The standalone MFL settings driver passed with the PR477 desktop.
- [Logout](../../tests/live_x/session_services_live.py) passed on Slate
  dark, Dune light and enlarged Classic. A non-cooperating application
  prevented any Delete. A new allocation blocked final Quit without a
  Delete to the newcomer. A stale empty check failed. F4 stopped further
  requests with the original application alive after exactly one Delete.
  In each normal exit, the application closed itself after one Delete
  and the wrapper returned zero.
- In Slate, a second connection recovered the operation after the
  requester disconnected. A stale generation failed without changing
  the operation. The current token cancelled it and a further cancel
  returned `operation_finished`. The real deadline fired after 30.071 s
  on PR477 with the desktop alive and one Delete. Repeated the three
  profiles after the waiting-row fix, reusing the deadline result.
- [Providers](../../tests/live_x/session_providers_live.py) used fixture
  commands and a private bus. The portable cases covered requests,
  failure without replay, fallback and absence. One simulated locker
  survived requester loss, desktop and core restart and wrapper exit.
  Suspend remained blocked. These two groups passed on PR477 before
  the initial login1 observation failure below. Reused them for the
  unchanged owner and execution paths.
- The first feedback check waited for the old Form XID to disappear
  from a window list. X reused the number. The corrected observer
  subscribes before the action and waits for DestroyNotify. For example,
  the denial capture recorded 10485767 both before and after destruction.
  The corrected login1 group passed without extending the wait.
- The private login1 fixture covered seven non-yes permissions, provider
  replacement, stale guards, policy changes, loss and reconnection.
  Denial and challenge returned owner-observed refusals. Request stall
  and loss returned unknown application state. Each produced one call,
  a bounded terminal record without the checked private diagnostics or
  paths, and no observed replay or change to the bus and notification
  inventory. Native cancellation and stale confirmation made zero calls.
  A valid confirmation reached the harmless command once per theme.

## Visual review and repeat checks

Inspected real 1440×1000 Xvfb captures. The original waiting row lost
the no-force assurance and the challenge feedback broke off mid-sentence.
The shorter rows fit. A second review showed the shared provider state
on both action rows. After separating the permission hints, reran login1
and the three native UI groups with the final desktop. Checked all four
result captures again. Denial, authentication and unknown outcomes name
Poweroff. Reboot asks for a probe. The menus, panels and confirmation
controls fit across all three themes. Waiting counts and cancellation
warnings were visible in each. Long inventory details and generic pending
or unavailable status lines still use an ellipsis. No accessibility,
physical display, authentication, secure lock or real power claim.

## Reproduction and receipts

Used the offline two-CPU LinuxKit ARM64 lab with the PR452
[build control](VERIFICATION-2026-12-13-BUILD-CONTROL.md) and PR477
[MFL, desktop and wrapper](VERIFICATION-2026-12-13-PREFERENCE-RECOVERY.md).
The optional wrapper used the same sources with `main.busHelperPath`
pointing to the retained bus-enabled helper. Compared its seven C inputs
with the checkout. Built the private provider from
`tests/session_power_provider.c` with GCC and dbus-1. Go 1.27.2 vet,
ordinary tests and race tests passed for `./internal/desktopcontroller`
and `./cmd/fvwmdesktop` under `bin/FvwmPrompt` with vendored modules.
Rebuilt the PNG-enabled desktop after each UI correction.

Use a private Xvfb lab with the build control B, the corresponding
executables below and a fresh OUT. SESSION is the default wrapper.
BUS_SESSION selects HELPER and PROVIDER is the private test executable.

```sh
export FVWM_IMAGE_SVG_WORKER="$B/bin/fvwm-image-svg-worker"
export FVWM_IMAGE_EFFECT_WORKER="$FVWM_IMAGE_SVG_WORKER"
export FVWM_DESKTOP_WORKER="$B/bin/FvwmPrompt/fvwm-desktop-worker"
set -- --fvwm "$B/fvwm3" --mfl "$MFL" --desktop "$DESKTOP"
python3 -B tests/live_x/mfl_settings_live.py "$@" --artifacts-dir "$OUT/settings"
python3 -B tests/live_x/session_services_live.py "$@" --build "$B" \
    --session "$SESSION" --deadline --artifacts-dir "$OUT/logout"
python3 -B tests/live_x/session_providers_live.py "$@" --build "$B" \
    --session "$BUS_SESSION" --helper "$HELPER" --provider "$PROVIDER" \
    --artifacts-dir "$OUT/providers"
```

For the last provider run selected `--provider-cases login1` with all
UI profiles. The lead retains logs, captures and JSON under
`builddir/r1-session-provider-20261213` through shared review. Matched
the nine sorted source and test hashes against the guest and retired
the duplicate guest source. Kept the binaries and returned the lab to
its stopped state.

| Input or result | SHA-256 |
| --- | --- |
| verified.sha256 | `cb6616b781b4a92be7988d6e61b8a54926053d39e6aab10f146859f0e811b1e4` |
| Optional fvwm-session | `fc67b69c4a5aa304f71bb7b0bebfef186249291f38af8c3f3484f77596a12acb` |
| fvwm-session-bus | `5d90ebb9ffa440f642cd8ddc8d3b0116485f58fd875ef853537fbcb92a6966fe` |
| Private test provider | `f4e39d545131b96292eff3c33e922cb5f545ddf1fa2adc638cfd05023f8f0789` |
| Desktop for waiting row | `f871d8360279f696d46e2d11ed519df96faef713ab5ea4a53946d956b18c88bc` |
| Final desktop | `f218fe47f7290f5a5e968b9f28cfc7f37bf611750d9ea3a8074f5e9e69da2bf5` |
| Initial providers, partial failure | `7ca9e0f5b5cc1672a0fb14511a85d85c497e9f568fb396086179dc7c32ca8f51` |
| Logout with deadline | `27ad2ffb501bafe957911dda9d5a8cc6dbd3b7a84c48f4a2e2cc131178a94027` |
| Logout after waiting fix | `363d769a0c18721f41879335b0d14a2a0e77457014950bb85a9d2bba6f06b88f` |
| Final provider and UI evidence | `8df6292d6b7b1ba437eb6a2243ac45ba3fab1d91ca2d52d2f4a0f4d99b5d1f25` |

Keep the file and clipboard audit, installed Linux and BSD profiles,
optional notification server, native sanitizers and release tests open.
The extra `make verify` failure on the unchanged localization manifest
was reproduced in PR477. No rerun here. Hardware stays flagged under
#222, AMD64 deferred and #43/#80 parked.
