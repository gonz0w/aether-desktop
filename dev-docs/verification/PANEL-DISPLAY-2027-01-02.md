# Go panel display protocol · January 2, 2027

For Desktop #52 and Aether #411, the [persistent module recipe](../../tools/maintenance/AETHER-PACKAGING.md#build-the-persistent-module-pair)
used the reviewed [Aether #708 tree](https://github.com/gonz0w/Aether/tree/c30f4e3e4123a56da51668ae917e09f18245d311).
The [receipt](PANEL-DISPLAY-2027-01-02.json) combines builder output and
the joint Owner measurement without the detailed stack path.

## Host behavior

Two host Go processes used Aether's Rust socket implementation. The
fixture held a separate manager X connection and scripted the manager
pipes and X server. The panel requested a 32 by 24 override-redirect
window at the root origin. The server fixture verified all 196 client
bytes including setup, window creation, graphics context, mapping and
two refresh arrow polylines.

An exposure requested the first drawing. A primary click inside the
control refreshed status and requested the second drawing. The other
events covered a secondary click, a click outside the control, a
different window and a synthetic click. Startup, the click and two
FVWM messages yielded four acknowledged exchanges on one connection.
Both ordinary and short runs sent 224 panel and 356 worker bytes on
the worker connection. The panel closed both streams on manager EOF.

The first run stopped because the scalar decoder rejected nonzero
readiness masks. The live client now checks the poll mask separately.
Refusal tests cover hangup, invalid flags, padding, incomplete events,
errors, unexpected replies, variable-length events and invalid setup
lengths. The [module stream controls](LIVE-MODULE-2027-01-02.md)
remain in the builder. Both one-shot images reproduced byte for byte.

## Target limits

Both freestanding images passed admission. The [four-image commands](https://github.com/gonz0w/Aether/blob/c30f4e3e4123a56da51668ae917e09f18245d311/docs/NATIVE-DESKTOP.md#native-stock-launch-development-profile)
used the #779 manager and corrected Xvfb with the new pair. All 23
program controls passed. Owner code used 61,840 of 65,536 bytes.
Runtime state used 4,000 bytes and estimated stack was 11,992 of 65,528.

This is a development protocol control. The reply still reports
unavailable status and the loop polls while idle. No real FVWM or
X server ran. Pixel output, physical input, keyboard operation, full
Slate behavior, long-lived service and installed boot remain open.
