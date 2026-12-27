# Orca playback on six Desktop surfaces, December 27

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
continues the [Picom and Orca check](THEME-CONSUMERS-2026-12-27.md)
on `8c88aaad8`. The earlier run inspected bar speech generation.
This Linux test follows an announcement through Speech Dispatcher
and eSpeak NG to a PulseAudio null sink. It records the sink's own
monitor. No host microphone, sound server or physical device is used.

## Results

Slate dark compact opaque and Dune light comfortable high contrast
each passed 15 playback steps and six Escape returns. The two
profiles used identical binaries on separate 1440 × 1200 Xvfb
displays. All 30 expected messages completed. The smallest matched
synthesizer output contained 26,814 bytes. The fewest monitor samples
above threshold in a step was 12,640. Both final Session messages
reached the synthesizer after the pending announcement. No unexpected
observer X errors occurred. All eight tracked processes per run
exited zero.

Offline negative checks against the Slate trace withheld audio counts,
ignored completion events or requested an absent phrase. The receipt
audit rejected all three.

## What the test checks

| Surface | Entry | Expected announcements in order |
| --- | --- | --- |
| SlateBar | Super+F6 | Applications, 1 and 2 as push buttons |
| Action palette | Super+A | Query text, Matches, Query text |
| Window and workspace overview | Super+O | Query text, Matches |
| Configuration inspector | Test binding Super+F9 | All, Settings, Theme |
| Desktop settings | Test binding Super+F12 | Slate, Dune, Grove |
| Session and services | Controller session-panel command | Session request unavailable. Apps still run. |

The harness uses Tab between controls. On each step it checks the
active container and the single focused direct child over AT-SPI.
For the two lists it checks the Matches control. In settings, focus
can move without selecting a new theme. In Session the final status
label is checked on the active dialog. The panel has no Tab stops
in this fixture. Escape must return focus to the original client
after each surface. No preference is applied or session action run.

The private monitor starts before Orca. At least 16,000 bytes must
be zero. The recording format is mono signed 16-bit little-endian
PCM at 22,050 Hz. Each step needs at least 1,000 samples at or above
256 in absolute magnitude followed by a second below that threshold.
The reader and audio processes must stay alive. Measurements cover
the whole step, including key echoes and surrounding explanations.
The sample counts are not individual word durations.

The harness separately checks the ordered Orca speech log and
the text sent to the output module. An interrupted utterance
cannot stand in for an end notification. The evidence audit
also checks exact short messages, the final status within the
Session dialog, a synthesis begin event, positive audio byte
counts and a completion event for each match. This distinguishes
control announcements from the sound of a key echo alone.

The observer stores the zero baseline length, start and end byte
offsets, absolute peak and count above threshold. The
[compact receipts](THEME-PLAYBACK-2026-12-27.json) add the number of
audio bytes produced by the synthesis module for the matched text.
In the Dispatcher trace, follow the command sent to the output module
through 701 BEGIN, sum the “Got audio: eventually” byte counts and
require 702 END. Discard any message with 703 STOP. Match the completed
messages in navigation order against Orca's SPEECH OUTPUT lines.
Source and binary identities and SHA-256 hashes of the private logs
are included. Keep raw logs local. The harness discards the monitor
recording after measurement.

## Reproduction

Use the [Linux arm64 build](THEME-CONTROLS-2026-12-26.md#reproduction)
in a disposable environment with private Xvfb, D-Bus and AT-SPI.
In addition to the build inputs, supply Ubuntu 24.04 packages
`orca`, `speech-dispatcher-espeak-ng`, `pulseaudio` and
`pulseaudio-utils`. The run used Orca 46.1-1ubuntu1, libatspi
2.52.0-1build1, Speech Dispatcher 0.12.0~rc2-2build3, libespeak-ng
1.51+dfsg-12build1 and PulseAudio 16.1. All are test inputs.
Package retrieval used a source-free downloader. The actual
build and runs had networking disabled and no host mounts.

Run as an unprivileged **test account with no running reader**.
Use a writable private home, an empty output directory and
the default English speech settings. Run these commands serially.

```sh
set -e
for profile in slate-dark-compact-opaque dune-light-comfortable-high
do
  timeout 360 python3 tests/live_x/theme_playback_live.py \
    --build out75 --artifacts-dir "$HOME/playback" --profile "$profile"
done
```

The initial short probe showed that Orca can generate the final
Session explanation while the pending announcement is still being
played. The checkpoint waits for the audio to drain before moving
on. An attempted concurrent Dune run under the same user ended
before navigation. Orca checks for an existing reader by user ID
even on different private displays. The isolated Dune run used
a second disposable test account. No existing reader was replaced.

## Limits

The isolated lab reported missing system-bus and initial cookie
lookups in PulseAudio, and the known AT-SPI cache warning. The
monitor and direct accessibility queries worked. Peak values can
reach full scale. These checks establish signal activity and speech
completion, without measuring distortion or intelligibility. They
leave physical devices, human listening, braille, other voices and
readers, arbitrary applications and installed Aether acceptance open.
No new OS dependency surfaced. Keep Desktop pinned to `2e33218b`
for #52.
