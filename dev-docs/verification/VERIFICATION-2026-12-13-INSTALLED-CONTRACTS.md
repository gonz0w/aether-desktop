# Installed IPC contracts and Linux session, 2026-12-13

The lead qualified the finite [#70 contract](https://github.com/gonz0w/fvwm-x/issues/70)
and the Linux portion of [#72](https://github.com/gonz0w/fvwm-x/issues/72)
on PR480 (`4d34ed6e93000b0f5888576b3590ed4be3841f2d`). Only the two
test drivers and three installed manuals changed during qualification.
The core, helpers, modules and configuration are the PR480 products.

## #70 acceptance

| Criterion | Result and scope |
| --- | --- |
| Versioned state and operations | The installed [MFL manual](../../doc/FvwmMFL.adoc) defines request version 1, provider and generation identity, actions, replies, progress, decisions and cancellation. The session projection uses schema 2. [Consumer contracts](VERIFICATION-2026-12-13-FILE-CLIPBOARD-OPERATIONS.md) identify the authorities for file work, file jobs, settings, session and private clipboard metadata. Payloads remain with their owners. |
| Preference confirmation and image snapshots | [PR477](VERIFICATION-2026-12-13-PREFERENCE-RECOVERY.md) recovered an admitted operation after disconnect. Cancellation restored the same pixmap, geometry and pixels with the wallpaper directory withdrawn. Native Save retained the new image. Submission, runtime confirmation, persistence and restoration remain distinct. |
| Bounded transport and loss | [PR480](VERIFICATION-2026-12-13-SETTINGS-ECHO.md) verified 1000/4096-byte limits, eight pending slots, partial input, continuation, timeout, ID reuse, late replies and slow readers. The installed settings check exercised directed queries and writes, rejected stale writers, read-only watches, filters and partial producer failure. Retain the [fixed watch](VERIFICATION-2026-10-22-IPC-PROVIDER-OBSERVATION.md) and [operation retention](VERIFICATION-2026-10-22-IPC-DESKTOP-OPERATIONS.md) checks. |
| Four real consumers | The native settings dialog above, [browser, jobs and clipboard](VERIFICATION-2026-12-13-FILE-CLIPBOARD-OPERATIONS.md) and [session controls](VERIFICATION-2026-12-13-SESSION-PROVIDERS.md) cover unknown totals, cancellation, stale identities, unavailable and denied outcomes. [Interrupted copy](VERIFICATION-2026-10-27-FILE-JOBS-COMPLETION.md) verified the exact partial destination and child reap. Clipboard used synthetic data and the real capture child. Normal installed capture stays off. |
| Protocol, real X, scoped sanitizers and installed compatibility | Retain PR480's C tests, real-X stream, request and settings drivers, ASan/UBSan module and test objects, literal legacy replies and the original Slate jobs. The installed products passed the checks below. No new command syntax, configuration migration or wire format. |

The public schemas and examples ship in the feature manuals. They describe
the same local interfaces tested here. No separate schema loader or new
public clipboard endpoint is required.

## Installed results

Used the offline two-CPU LinuxKit ARM64 guest, Meson 1.7, GCC 13.3,
vendored Go, libpng 1.6.59, librsvg 2.58 and Cairo in a private prefix.
Checked six installed man pages with mandoc. FvwmDesktop, FvwmMFL and
fvwm-session disagreed about the stored file (versions 11, 9 and 6).
The installed write test observed version 12. FvwmDesktop now owns the
migration details. Removed obsolete key counts and corrected the session
guide's claim that no clipboard history window exists. Verified the
commented, disabled-by-default autostart example and the file-browser,
clipboard and notification commands. Only these three edited pages changed
among 146 regular files. A shell delimiter error prevented the initial
reinstall command from starting. The corrected command passed.

All 51 JSON request lines rendered from FvwmMFL matched the source
examples in order. Replaced only symbolic 32/48-digit hex placeholders
with synthetic hex strings. The native `mfl_request_parse` from the same
build accepted all 51. Parsing exercised no actions. The installed startup
driver exercised seven read-only examples by ID, substituting the live
provider for session and operations. It observed 38 settings, the day
and night schedule, five session services, no outstanding operations,
empty browser discovery and a successful processed-stream barrier.

- Installed startup and real WM Restart kept the same core and parent
  identities. A fresh MFL connection succeeded and autostart ran once.
  Direct, external-session and no-autostart modes ran it zero times.
  Packaged defaults started the desktop. The stalled acknowledgment
  left the core usable without starting applications.
- All four recovery groups passed, covering parent loss, missing
  acknowledgment, normal shutdown and a stopped core with a simulated
  locker. The installed Slate run passed no-bus fallback, unsupported
  client refusal, cancellation, caller loss and cooperative exit.
  The driver uses a private sibling copy of the wrapper and a link to
  the installed core. Its source ConfigFvwmDefaults matched the installed
  copy byte for byte. Reuse [the real deadline, denial and three visual
  profiles](VERIFICATION-2026-12-13-SESSION-PROVIDERS.md).
- The initial optional run was partial because dunst was absent. The
  explicit native run used installed FvwmNotify on two private buses.
  Send, close, suppression, owner loss, replacement with a different
  identity and desktop reconnection passed for both owned and borrowed
  buses. A borrowed daemon survived normal session exit. A separate
  borrowed-bus loss left the desktop responsive. The owned bus stopped.
  The third-party dunst path stays unverified in this run.
- Inspected four installed Slate captures at 1440 × 1000. The session
  panel abbreviates several service descriptions. Its primary controls,
  four settings rows and pending-app cancellation were visible. The
  unavailable notice temporarily overlays panel rows and shows Dismiss.

## Reproduction and receipts

Use an isolated Linux ARM64 lab with Xvfb, private X fixtures and no
ambient session bus. Set B, P and OUT to fresh absolute build, install
and result paths. Use the vendored Go modules and matching PNG library.
The original settings, recovery and Slate runs used the PR480 drivers.
Only the optional and startup paths needed the updated drivers.

```sh
meson setup "$B" . --prefix="$P" --wrap-mode=nodownload \
    -Dbuildtype=debugoptimized -Dmandoc=true -Dhtmldoc=false -Dpng=enabled \
    -Dsvg=enabled -Dxcursor=enabled -Dxrender=enabled -Dsession-dbus=enabled \
    -Dlive-x-tests=false -Dtext-graphemes=disabled -Dsettings-portal=false \
    -Dlucide-menu-icons=false
ninja -C "$B" -j2
meson install -C "$B" --no-rebuild
M="$P/libexec/fvwm3/1.1.6"
export PATH="$P/bin:$PATH"
set -- --session "$P/bin/fvwm-session" --fvwm "$P/bin/fvwm3" --mfl "$M/FvwmMFL"
python3 -B tests/live_x/session_startup_live.py "$@" \
    --installed-data "$P/share/fvwm3" --artifacts-dir "$OUT/startup"
python3 -B tests/live_x/mfl_settings_live.py --fvwm "$P/bin/fvwm3" \
    --mfl "$M/FvwmMFL" --desktop "$M/FvwmDesktop" --artifacts-dir "$OUT/settings"
set -- "$@" --build "$B" --desktop "$M/FvwmDesktop" --form "$M/FvwmForm" \
    --modules-dir "$M" --data-root "$P/share/fvwm3/default-config"
python3 -B tests/live_x/session_recovery_live.py "$@" \
    --execution-profile LinuxKit-ARM64-guest --artifacts-dir "$OUT/recovery"
set -- "$@" --capture "$M/fvwm-desktop-capture"
python3 -B tests/live_x/session_services_live.py "$@" --profiles slate-dark \
    --optional-bus --artifacts-dir "$OUT/session"
python3 -B tests/live_x/session_services_live.py "$@" --optional-only \
    --native-notify --artifacts-dir "$OUT/notify"
```

The lead retains compact results, original and final manual pages, parser
driver, manifests and captures in `builddir/r1-installed-contracts-20261213`
through review. The stopped lab retains the 488 MiB incremental profile
for review at the #72 installed handoff. Host and guest input, page and
result hashes matched.

| Receipt | SHA-256 |
| --- | --- |
| Five changed driver and manual inputs | `1e4874151a79bc0e9d0f622f4e5e46aefc0b51f48a570c88425cf16f220639bc` |
| Final installed files | `c21becaccc8d2381068e9f1bca73e93dbf35eb79a6650287002943467b46519f` |
| Normalized examples | `236aecffcd274e62a41ec9f39b8eee7dfd869fcb0bcbbf116d2564fa798a2cda` |
| Parser log | `d05d9924547944b74a64bdc3ffa42f36fb566ff7be945a5137669c4ae5b9bc74` |
| Installed settings | `6e9920b63fa7cecbd2d94eb25e138a5c11b64dbb33fc7e9820694c033fb62b6e` |
| Startup and example queries | `acc08c701ad1b8fa29571f851ef25a3ff548f7fa054a02324c7cf6d7945271ea` |
| Recovery | `52332dbd5c3bd7c3c8f01f18e23d7c4a55ac18e97afbd9969d148423edec251d` |
| Slate | `7e840194e2424592b9597df0cc2670bc7c6281d9315e282e9a36e0ab38617d6b` |
| Initial combined run, partial | `ef4b2bf0c90c4b84e0f5d3fdc826c793196cfde725bb1500c6be86e0bc4fb881` |
| Native notification cases | `0ad141a87955475f7f06658cd566330de18c516f02e6aa220fc60c3d321ead70` |

Keep #72 open for installed FreeBSD and OpenBSD session checks and
reconciliation of remaining support profiles. No actual login manager,
physical lock, authentication, power action, native-host sanitizer or
release qualification is inferred. Keep #222 flagged, AMD64 deferred
and #43/#80 parked. Retain PR477's extra `make verify` localization failure.
