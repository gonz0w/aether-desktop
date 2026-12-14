# R1 selection transfers, December 14, 2026

The adopted transfers in [#22](https://github.com/gonz0w/fvwm-x/issues/22)
passed the Linux ARM64 checkpoint, including refusal on a real server
without XFixes. No production code or capture default changed. The
[role map](SELECTION-2026-12-14-ROLES.md) gives the targets, limits,
refusals and ownership of each row. It closes the
[frozen inventory](SELECTION-2026-11-01-ROLES.json) at the scope of
the [R1 contract](../decisions/RELEASE-CONTRACTS-2026-10-26.json).

## What the independent clients established

Nine policy and linked tests and twelve private-X invocations passed.
The browser installation and observer controls below ran separately.

| Rows | Evidence on the current inputs |
| --- | --- |
| S01–S03 | [Two screens](../../tests/live_x/manager_ownership_live.py) retained independent owners. Synthetic clears had no effect. Genuine loss preserved each successor and the other screen still answered. [Handoff](../../tests/live_x/manager_handoff_live.py) passed announcement, replacement and failure. |
| S04–S06 | [Manager peers](../../tests/live_x/manager_targets_live.py) checked typed values, acquisition time, foreign and stale requests, ordered MULTIPLE results, rejected writes, vanished requestors and recovery. The linked manager test covered queue bounds, errors, expiry and continuation. |
| S07–S11 | [Actual Script and native owner API](../../tests/live_x/script_selection_owner_live.py) passed immutable PRIMARY, stale and future times, private FIFO and MULTIPLE, 40-message admission and overflow refusal, replacement, grace and shutdown. Direct and incremental paste worked during periodic service. A nested read was refused while the outer read completed. |
| S09–S14 | [Independent transport](../../tests/test_selection_x.c) passed 12 legacy and 51 typed cases, including TARGETS negotiation, correlation, malformed lengths, missing terminals, cancellation during INCR, owner death and late replies. The flood hit the **4,096 nonempty chunk limit** in 339 ms before timeout. [Real widgets](../../tests/live_x/selection_live.py) passed six Script and six Form paste cases including invalid properties, recovery and Form's UTF-8 boundary. |
| S15 | No participant adopted CLIPBOARD_MANAGER or SAVE_TARGETS. The [clipboard owner](https://github.com/gonz0w/fvwm-x/issues/62) retains adoption, competing-manager and persistence semantics. No handoff pass is claimed. |
| S16 | [Independent helper peers](../../tests/live_x/file_transfer_live.py) passed 19 groups, including send and receive INCR, ownership replacement, stale data, malformed input and XDND v3/v5. This driver simulates the controller and Form. See the installed participants below. |
| Configured capture | [Borrowed transport](../../tests/test_content_selection_x.c) passed source, capacity and producer checks. The [native child](../../tests/live_x/clipboard_capture_live.py) passed direct and INCR data, hint exclusion, retention, synthetic lock barriers and EOF. Injected cleanup failure remained a failure and slow preparation could not restart the deadline. |

The nine tests were `manager-selection`, `script-message`,
`script-selection`, `script-selection-wait`, `script-base-owner`,
`selection-source-policy`, `clipboard-policy`, `file-transfer-policy`
and `file-transfer-protocol`. The twelve invocations were ownership,
three handoffs, four target cases, module selection, Script owner,
configured capture and raw file transfer.

## XFixes capability boundary

The [earlier Xvfb runs](VERIFICATION-2026-11-02-SELECTION-OBSERVER.md)
aborted with a server assertion. They remain failed. The old positive
fixture sets a selection owner before probing support. The new
[observer probe](../../tests/test_selection_observer_x.c) can test startup
without that mutation, as capture does. The cause of the Xvfb aborts
remains unknown.

On a private Xorg 21.1.11 dummy display, the enabled probe required a
negative XQueryExtension reply before accepting UNAVAILABLE on open and
refresh. Open cleared all three prefilled token fields. No observer window
remained. Close and a server round trip succeeded. The configured capture
child exited 1 with no reply. That exit alone cannot identify the cause.
A separate xdpyinfo connection listed no XFIXES and Xorg shut down with
status 0. This supplies the missing runtime observation in the
[observer decision](../decisions/SELECTION-SOURCE-OBSERVER-2026-11-02.md).

To repeat, use a private copy of [xorg-dummy.conf](../../tests/live_x/xorg-dummy.conf)
with this section appended. Start it with the existing
[start_xorg_dummy harness](../../tests/live_x/live_x_harness.py).

```text
Section "Extensions"
    Option "XFIXES" "Disable"
EndSection
```

With DISPLAY set to that server and an XFixes-enabled live-X build, run
`tests/test-selection-observer-x --expect-no-xfixes` from the build
directory and check `xdpyinfo -queryExtensions`. Expect exit 0 from both.
On regular Xvfb the explicit negative mode rejected the enabled and
compiled-disabled binaries with status 1. Without the flag both passed
their own profiles. The enabled observer advanced generation 2 to 3 on
same-window reacquisition and 4 to 6 across A to B to A.

## Installed file participants

[Installed discovery](../../tests/live_x/file_transfer_browser_live.py)
passed nine groups with seven actual jobs. The browser, Form and native
helper exercised Copy, Cut, confirmation, cancellation, external URIs,
remote refusal, drag in and out, a fast group drag and navigation during
transfer. The driver used the existing private installation, no helper
override and a bare fixed-font configuration. Xvfb, core and browser
returned 0. The installed mode skips the helper stdin-EOF fault because
there is no relay. Retain [the direct EOF and theme results](VERIFICATION-2026-10-31-FILE-TRANSFER.md)
at their original scope. No installed helper exit status is inferred.

Product review of four captures found visible controls, Copy and drop
confirmations and a completed copy. The single-item wording uses plural
nouns. Leave that wording with late polish. The captures do not qualify
themes or accessibility. The transfer driver verified file contents.

## Source and execution record

The offline Ubuntu 24.04.5 LinuxKit ARM64 lab reused the
[PR481 GCC 13.3 profile](VERIFICATION-2026-12-13-INSTALLED-CONTRACTS.md).
The lead checked 1,280 source, test and build inputs against PR483
`0409027884e4363540d884fc9f2a8610f3da7414`, plus all 114 installed
fixture and 11 raw fixture source entries. Ninja's dry run required
no work for 16 reused products and tests. Build and installed binaries
have distinct hashes. The live-X option was off in this profile.
Six private probes used its compile flags, generated config and archive
with the [test source lists](../../tests/meson.build), assertions enabled,
and the cleanup and delay macros on their respective test children.
The only subsequent source delta was the observer fixture. Both its
enabled and disabled builds ran the controls above. No payload from a
user desktop was read.

The lead verified all 230 exported files in
`builddir/r1-selection-20261214/export`. Each command and output is
retained through review. Only defunct processes remained under the test
UID before stopping the lab. Its idle process exited 137 on stop, with
OOM false. The container is stopped.

| SHA-256 binding | Digest |
| --- | --- |
| Original source list | `e2a59a7d418894714f6dd9868a951321d095fe8e7c8d045290bd3cb0f4d63330` |
| Reused binaries and config | `615f0b4a430e1e44d12cc8a643b7b16e93ab71481255834de184968f5f1744e0` |
| Six probe binaries | `920e72f167f1e43a7044098881dbf44ee5ab098c6ee442d7395f22a6be724af8` |
| Revised observer test source | `b6ce8b49f8d67b5c3fd6dd1b3c61e5215a5e7b5f1438709a85b5f4a29dd90933` |
| Complete export manifest | `145a982fb33cfbcf9ca1f5c97ace56a662743cc4291b06214c9166bbf26ebcfc` |

Repository, local link and whitespace checks passed. The broader
`make verify` failed in maintenance discovery (141 tests, 21 skips,
one error). The #80 configuration comment manifest expects a different
digest for `default-config/desktop.fvwm`. The same mismatch exists in
PR483 and neither input changed here. All 15 subsequent Makefile test
scripts passed when run separately. Keep the manifest review with #80.

The [shared manager and Script](VERIFICATION-2026-11-01-CONTENT-SHARED.md)
and [capture](VERIFICATION-2026-11-02-CLIPBOARD-CAPTURE.md) sanitizer
results retain their original instrumentation and platform limits.
No new sanitizer, six-target, physical, theme or release pass is claimed.
The [release gates](../SUPPORT.md) remain required. Keep installed capture
off pending #225 and the clipboard feature contracts.
