# Installed portable sessions on ARM64, 2026-12-13

The lead checked [SESSION-01 #72](https://github.com/gonz0w/fvwm-x/issues/72)
on PR481 (`6bd11824be39b1f8f8484fdaa7fb714266640070`). The only changes
to test inputs were the [installed startup driver](../../tests/live_x/session_startup_live.py)
and, after the first FreeBSD run, the [default notice layer](../../default-config/desktop.fvwm).
All sessions used isolated homes and Xvfb.

## What failed

On FreeBSD 15.1-RELEASE-p4 the startup driver passed all seven cases.
On F6 in Session and services with no notification provider, the root
stack placed notice frame 2097440 below panel frame 2097450. The
[service driver](../../tests/live_x/session_services_live.py) checked
before its pointer helper could raise either window. No failure screenshot
was taken. Both Forms used layer 6 and launched asynchronously. Refreshing
the panel first cannot guarantee that it maps first.

The shipped style now places temporary notices on layer 7, above the
layer 6 panel. It preserves NeverFocus, placement and the existing
dismissal path. This applies to all SlateNoticeForm messages. Private
style overrides remain possible. No module, command or timeout changed.
The original stacking assertion remains in place.

## Results

| Guest | Startup | Services |
| --- | --- | --- |
| FreeBSD 15.1 ARM64 | Seven passed on the original install | Slate dark passed after the style correction |
| OpenBSD 8.0 ARM64 | Seven passed | Slate dark passed |
| LinuxKit ARM64 | Seven passed | Slate dark, Dune light and enlarged Classic passed |

All three runs observed one literal application launch across real core
exec Restart. The new case reused the login environment, display and
command. A second wrapper exited 1 on the session owner lock before
startup or scanning. The original core still answered on the reconnected
MFL stream, its process and parent identity were unchanged and the marker
still contained one launch. Direct, external SESSION_MANAGER and disabled
autostart paths launched none. Packaged startup reached the desktop.
The stalled core acknowledgment suppressed autostart. Installed queries
returned 38 settings, both schedule keys, five services, no operations
or file providers and a successful stream barrier.

Each service profile passed the pre-raise stacking assertion, rejected
unsupported clients before any close, allowed cancellation, protected
new arrivals, rejected a stale final check and completed cooperative
logout with one WM_DELETE, client self-destruction and wrapper exit 0.
Each first profile also exercised caller loss and guarded cancellation.
The separate product review inspected five 1440×1000 fallback captures
and three Linux waiting views. The complete message and Dismiss were
visible over the panel. The notice temporarily covers rows. Long service
descriptions still use ellipses. Waiting counts, no-force text, the
cancellation warning and Cancel logout fit even in enlarged Classic.
The fixture removed the notice via WM_DELETE. It did not click Dismiss.

FreeBSD reused the stopped installation in a fresh child overlay with
`meson install -C b --no-rebuild --only-changed`. Only desktop.fvwm
changed among 134 installed files. A transfer with macOS extended
attributes failed before test execution. A plain archive with identical
contents worked. OpenBSD installed 106 files. Its initial storage
preflight refused the maximum log reservation before boot. A 280-second
boot limit fit the budget with the original 1,200-second run limit.

Linux used the [PR481 install](VERIFICATION-2026-12-13-INSTALLED-CONTRACTS.md).
We checked all 146 installed files before and after the run. A private
copy of the data directory supplied the changed style. We ran the new
startup driver and all three affected service profiles, reusing the
unchanged recovery, deadline, optional bus and provider results.

## Which evidence covers #72

| Finite requirement | Evidence |
| --- | --- |
| Environment and autostart | [Startup](VERIFICATION-2026-10-29-SESSION-STARTUP.md) covers literal arguments, inheritance, filtering, precedence and bounded acknowledgment. [Owned bus lifetime](VERIFICATION-2026-10-30-OWNED-BUS-LIFETIME.md) covers positive authentication, both lifetime writers, guardian exit and borrowed/off isolation. |
| Restart, failure and exit | [Recovery](VERIFICATION-2026-10-30-SESSION-RECOVERY.md) covers local display equivalence and lease retention. [Installed Linux](VERIFICATION-2026-12-13-INSTALLED-CONTRACTS.md) covers the four recovery groups, owned and borrowed private buses and native notification replacement. [Cooperative logout](VERIFICATION-2026-10-29-SESSION-SERVICES.md) and the new runs below distinguish exec Restart from final Quit. |
| Typed settings, power and locker | [Provider checks](VERIFICATION-2026-12-13-SESSION-PROVIDERS.md) cover missing commands, a simulated locker, refusal, loss and stale confirmations. Reuse the real 30.071-second logout deadline and the [recovery checks](VERIFICATION-2026-12-13-PREFERENCE-RECOVERY.md). No physical power action or authentication was attempted. |
| Installed behavior and examples | [fvwm-session](../../doc/fvwm-session.adoc), [Linux manual checks](VERIFICATION-2026-12-13-INSTALLED-CONTRACTS.md) and the installed ARM64 runs below. |
| Support and presentation | Portable Xvfb checks on each OS, Linux enabled-service evidence above and the three visual profiles below. The [verification policy](../policy/verification.md) reserves the full six-target install and default-server matrix for milestone and release. |

## Reproduction

Use fresh absolute B, P and OUT paths in a private ARM64 guest. Both
BSD jobs used QEMU HVF, Go 1.27.2, libpng 1.6.59 and librsvg/Cairo.
FreeBSD used a prepared guest with Asciidoctor. OpenBSD 8.0 used the
pinned image, signed packages and the repository's Go and PNG setup.
Set MAN to true on FreeBSD and false on OpenBSD. On OpenBSD stage
the six verified architecture-independent PR481 pages under
`$P/share/man/man1` after install. This tests installed content and
mandoc rendering there. Only FreeBSD built the manuals in this batch.

```sh
meson setup "$B" . --prefix="$P" --buildtype=debugoptimized \
    --wrap-mode=nodownload -Db_lto=false -Dsession-dbus=disabled \
    -Dnls=disabled -Dmandoc="$MAN" -Dhtmldoc=false -Dlive-x-tests=false \
    -Dpng=enabled -Dsvg=enabled -Dxcursor=enabled -Dxrender=enabled
ninja -C "$B" -j2
meson install -C "$B" --no-rebuild
M="$P/libexec/fvwm3/1.1.6"
export PATH="$P/bin:$PATH"
unset SESSION_MANAGER DBUS_SESSION_BUS_ADDRESS DBUS_SYSTEM_BUS_ADDRESS
set -- --session "$P/bin/fvwm-session" --fvwm "$P/bin/fvwm3" --mfl "$M/FvwmMFL"
python3 -B tests/live_x/session_startup_live.py "$@" \
    --installed-data "$P/share/fvwm3" --artifacts-dir "$OUT/startup"
python3 -B tests/live_x/session_services_live.py "$@" --build "$B" \
    --modules-dir "$M" --desktop "$M/FvwmDesktop" --form "$M/FvwmForm" \
    --capture "$M/fvwm-desktop-capture" --data-root "$P/share/fvwm3/default-config" \
    --profiles slate-dark --artifacts-dir "$OUT/services"
```

The service harness copies the wrapper next to a link to the selected
core and reads source ConfigFvwmDefaults. This file matched the install.
The startup harness invokes the installed wrapper directly. On each BSD
guest we checked the X session Exec entry, the absence of FvwmNotify,
the installed configuration, mandoc output for fvwm-session, FvwmMFL
and FvwmDesktop and the rendered Hidden=true example.

## Receipts and boundaries

The lead retained inputs, manifests, logs, captures and results under
`builddir/r1-session-bsd-20261213` through review. Both QEMU guests
exited cleanly. FreeBSD backing identities matched. After checking for
open files and dependents, the lead retired only the job disks, duplicates
and superseded archive. The offline Linux lab is stopped.

| Input or result | SHA-256 |
| --- | --- |
| Startup driver | `9552b31462a2078f7b6ea1137ec71502cbb9c54f68182753c4ded7402b465221` |
| Corrected desktop.fvwm | `142c7414f2bc729bc787969835a769e2eba0162f50b56b1d3041cc097fbb4e89` |
| FreeBSD startup and initial service failure | `bd10ee1f2a248bedb2478952b1407b49916af0665bc6ba62f0654e173d5df850` |
| FreeBSD corrected service export | `8eb4bb67f7135e0bd0cc08873abfa633dfcd125a15f2454ebac0480ea674c4d7` |
| OpenBSD export | `99b676cfa98081f06233827a14b9eaa2ef1a78f46673bc0fadde0f0603de7cf6` |
| Linux result manifest | `66cbc693b5b73c4ab34721ed429a5b8618c1e0bd37650366aaf5360912d2e6ce` |

This completes the portable #72 contract. External-session entry used
a fixture value. Real XSMP servers, display managers, dunst, physical
lock and power actions, native Linux sanitizers and release qualification
remain outside these results. Keep physical testing flagged under #222,
AMD64 deferred and #43/#80 parked. The earlier localization failure in
the extra `make verify` check remains recorded in PR477.
