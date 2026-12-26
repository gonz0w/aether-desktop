# Session notification controls on Linux, December 26, 2026

The Desktop lead checked [#77](https://github.com/gonz0w/aether-desktop/issues/77)
at `320c7e32a` after PR546, PR549 and PR550. The
[session walkthrough](../../tests/live_x/session_services_live.py)
uses private D-Bus daemons, the native FvwmNotify module, FvwmForm and
XTest on a 1440 × 1000 Xvfb display. No host session was used.

## Results

- With both a borrowed bus and a bus started by the session, F6 mapped
  one popup. The panel gained the Close own notice button. F5 advanced
  the bus attempt count from two to three and preserved that notification.
  F7 removed both the popup and its close button. The notification attempt
  counts were 0, 1 and 2. The panel had 8, 9 and 8 buttons respectively.
  The driver focused the panel before each key. This checks keyboard
  operation but does not establish automatic focus return.
- The separate public operations reported sent, closed and suppressed.
  Stopping the server made notifications unavailable. Its replacement
  had a different identity. Restarting FvwmDesktop preserved the login
  generation. Clean session exit left the borrowed bus running and the
  owned bus unreachable. Losing the borrowed bus during another login
  recorded failure while the desktop still answered and exited normally.
- Slate dark, Dune light and Classic large passed the no-bus fallback,
  settings, logout refusal, cancellation, stale final check and cooperative
  logout. Each closing client received one delete request and destroyed
  its own window. Each session wrapper exited zero.
- Product review inspected all 16 shared captures. Both popup states
  and the close controls matched the action. The fallback, settings
  and waiting views fit. Long status rows end in ellipses.
  Asciidoctor rendered the [session manual](../../doc/fvwm-session.adoc)
  with the F6 and F7 instructions.
- Focused Go race tests passed in sessionservice, sessionowner and
  desktopcontroller. This checkpoint changed the walkthrough and evidence
  only. The 30-second timeout option, external screen reader, physical
  display, installed Aether session and full release matrix remain untested
  here. The installed selection remains at `2e33218b`.

## Reproduction

The offline ARM64 image `fvwm-x-local/text-atspi:20261129-ready`
(`4c888f9e`) ran Ubuntu 24.04.5 with two CPUs and 3 GiB RAM.
Use its unprivileged account, Go 1.27.2 in vendor mode, Meson 1.7.0
and the cached libpng 1.6.59 prefix. Copy the SDK and prefix to readable
directories and update the pkg-config prefix, PATH, PKG_CONFIG_PATH and
LD_LIBRARY_PATH. The original image cache was inaccessible to that account.
Use the [clipboard build options](CLIPBOARD-HISTORY-2026-12-25.md#reproduction-and-limits)
with build directory `out77` and prefix `/tmp/s77/stage`. Existing
FlocaleCharset initializer warnings appeared. Build fvwm3, fvwm-session,
FvwmForm, FvwmMFL, FvwmNotify, FvwmDesktop, fvwm-desktop-worker,
fvwm-desktop-capture and fvwm-session-bus. Copy the modules and helpers
into the configured module directory below. Run from the source root.

```sh
timeout 225 /usr/bin/python3 -B tests/live_x/session_services_live.py \
  --build out77 --modules-dir stage/libexec/fvwm3/1.1.6 --native-notify \
  --profiles slate-dark dune-light classic-large --artifacts-dir shared
go -C bin/FvwmPrompt test -race -mod=vendor -count=1 \
  -run '^Test(SessionBusReply|BusLoss|NotificationHelper|LateProbe|KnownOwned|OutboundNotification|ServiceControls|SessionNoticeTarget|SessionObservation|SessionPanel|NotificationFallback)' \
  ./internal/sessionservice ./internal/sessionowner ./internal/desktopcontroller
```

The first optional run checked send and close. The shared run added F5
and the three profiles. Its aggregate passed but three optional child
reports still said running. After correcting report completion, the last
run replaced the profiles argument with `--optional-only` and used a new
output directory. All three child outcomes and case records matched the
aggregate. The four optional images matched the reviewed captures byte
for byte. The lead exported the logs and captures to `builddir/session77`
and verified the staged binaries. SHA-256 prefixes follow.

| Input or result | Prefix |
| --- | --- |
| FvwmDesktop / fvwm-session | 09291bce / d939bb91 |
| FvwmNotify / fvwm-session-bus | bcdd7b30 / c5444c50 |
| Shared driver / aggregate | a3cddc86 / 0a525cde |
| Final driver / optional aggregate | f79027d2 / 3acf52f1 |

## Module startup follow-up

The shared run logged one FvwmMFL lock refusal in each session.
[SetRCDefaults](../../fvwm/fvwm3.c#L1296) already launches FvwmMFL
before the private configuration runs. The test also added a launch
to StartFunction. The extra copy failed to take the existing lock.
The original copy continued serving the control endpoint.

The session walkthrough now omits the extra launch when the core is
the selected build's fvwm3, its generated module directory matches
the explicit stage, and the staged FvwmMFL is executable and matches
the selected bytes. It checks the session log for lock failures in
this mode. Other drivers retain their existing launch selection.

Using the same build, the lead ran the final driver (`4a27c387`)
with `--optional-only` and fresh output directories. The stock run
(`125b5d0a`) used the configured stage. The fallback run (`1c9a944c`)
temporarily moved only the disposable stage's FvwmMFL outside the
module directory. The build copy remained available through the
private ModulePath. The staged file was restored on exit. All nine
binary hashes matched afterward.

Each run passed the borrowed, owned and borrowed-loss sessions.
All three stock configurations contained zero extra MFL launches.
All three fallback configurations contained one. No session log
reported an MFL lock failure. The public endpoint responded in all
six sessions and the notification screenshots matched the reviewed
images byte for byte. This checks the Linux fixture only.
