# Picom and Orca on Linux, December 27

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
continues the [Session checkpoint](THEME-SESSION-2026-12-26.md)
at `c5e108127`. All 24 private Xvfb cases passed on Ubuntu 24.04
arm64 with Picom 10.2-3build2 (XRender), Orca 46.1-1ubuntu1 and
libatspi 2.52.0-1build1. These programs are test inputs only.

## What changed for screen-reader users

With #608, Orca received the Applications focus event but generated
only key echoes during bar traversal. The trace identified SlateBar
as the containing frame and reported that it lacked active state.
Orca's default focus handler checks the containing frame. Buttons now
publishes the active bit when a mapped, exported command has keyboard
focus. The shared adapter emits changes through its existing bounded
event cursor. Mapping the bar alone leaves it inactive.

Every case starts from an inactive bar. Super+F6, two Tabs and two
Shift+Tabs produced these Orca speech messages in order.

1. Applications push button.
2. 1 push button.
3. 2 push button.
4. 1 push button.
5. Applications push button.

The test checks the active frame and the single focused control
with libatspi at each step. Escape restores the caller and clears
both states. Orca's own debug trace must contain the five button
messages between activation and deactivation. This exercises the
actual reader's speech generation. It does not test audio playback,
braille, other readers or speech for menu items and arbitrary forms.

## What appeared on screen

All four palettes ran in light and dark modes with compact spacing
and motion off at 1440 × 1200, 24-bit, 1×. Each ran opaque, tinted
and high contrast with transparency requested. The harness checks
Picom's compositor selection before and during presentation, opens
the shipped launcher with Super+Space and uses Home to highlight the
first action. It compares the root capture of the entire launcher
with its drawable and checks the backdrop returns after Escape.

![Slate with tint](../../doc/screenshots/theme-consumers/slate-dark-compact-tinted.png)
![Dune high contrast](../../doc/screenshots/theme-consumers/dune-light-compact-high.png)

The eight tinted fields differed from the opaque surfaces. Desktop
prepares the 94% tint. Under Picom the measured dominant field matched
the blend of surface and sampled backdrop within two levels per RGB
channel. All 16 opaque and high contrast fields matched the surface
exactly. Minimum text-to-field contrast was 10.80 to 1 rounded down.
The [manifest](../../doc/screenshots/theme-consumers/manifest.json)
records inputs, effective opacity, colors, frame hashes and the common
speech sequence. All 24 PNG hashes and 120 announcements were checked
against the exported evidence. No observer X errors occurred. Orca,
the core and bus fixtures exited zero. Picom was stopped with SIGTERM
and reaped. The AT-SPI cache warning persists with direct queries.

## Reproduction and corrections

Use the [offline build](THEME-CONTROLS-2026-12-26.md#reproduction)
with this change. Provide the Ubuntu packages `orca` and `picom`
in the disposable test image. The cached Ubuntu index had expired
URLs. Refreshing it in a separate source-free downloader resolved
them. Transfer the packages to the offline lab and use the system
administration PATH when unpacking with dpkg. The initial local
archive install and restricted PATH failed. The final dpkg audit
was clean. Stream the cached Meson wheel into the mounted scratch
directory before setup. The initial Docker copy missed that mount.

```sh
set -e
meson test -C out75 --print-errorlogs form-accessibility
for palette in slate dune grove ink; do
  for mode in dark light; do
    for effect in tinted opaque high; do
      timeout 35 python3 tests/live_x/theme_consumers_live.py \
        --build out75 --artifacts-dir final \
        --profile "$palette-$mode-compact-$effect"
    done
  done
done
```

The first probe omitted the continuity harness's display option.
The next reproduced the inactive frame. After the repair the focused
probe generated button names. The initial matrix timed out polling
for “2 push button.” The finished trace contained it. Orca buffers
its file, so the final run paces keys 400 ms apart and reads the
ordered trace after clean reader shutdown.

The accessibility unit test passed. The existing
`tests/live_x/buttons_atspi_live.py` passed with the normal named
controls, `--keyboard-off`, `--absent` and `--transient-panel`.
Use `--fvwm out75/fvwm3 --mfl out75/modules/FvwmMFL/FvwmMFL`,
`--module out75/modules/FvwmButtons/FvwmButtons` and a fresh
`--artifacts-dir` per run. The initial `--adapter-disabled` check
correctly rejected the enabled module. It passed with only the
module taken from a separate build using `-Dsession-dbus=disabled`.

Keep physical input, real listening, GPU and arbitrary background
coverage and installed Aether qualification open. No new OS dependency
was found. The installed Desktop selection stays at `2e33218b`.
