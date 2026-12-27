# Clipboard focus and action checks, December 26, 2026

The Desktop lead checked [#62](https://github.com/gonz0w/aether-desktop/issues/62)
and [#71](https://github.com/gonz0w/aether-desktop/issues/71) on
`8f045b789` after PR553–555. The [native walkthrough](../../tests/live_x/native_control_continuity_live.py)
used two independently captured entries, the real controller, FvwmForm,
CLI and C owner, and a private typed session fixture.

## Results

- In Slate dark, Dune light and Classic large, Down followed by F5 and
  F3 pinned the second item. Up and F5 moved the remembered focus back
  to the first row. Down, F9, Escape and F4 unpinned the second item.
  Each profile recorded exactly two mutations during that sequence.
  Both used epoch 73, item 3, generation 1. The first item was unchanged.
- Eight repeated F9 presses made no changes. Only F10 confirmed Clear.
  Locked and unavailable views offered no item controls. Escape returned
  to the caller. The separate mixed-format test observed masks 7, 6 and
  7 on slot reuse, refused stale actions and confirmed blocked access,
  clear and clean exit.
- An invalid offset returned 2 with no metadata, no fixture marker in
  the diagnostic and no session request. A valid list then used exactly
  one status, capability and page request. Synthetic contradictory lock
  replies were covered by PR555's fixtures. No synthetic success was
  injected into the native owner.
- Scoped Go race tests passed for the clipboard, sessionservice,
  desktopcontroller and fvwmclipboard packages. Asciidoctor rendered the
  [clipboard manual](../../doc/fvwm-clipboard.adoc). The lead checked
  the rendered focus, unconfirmed action and syntax guidance.

## Evidence and scope

The first run stopped on an AT-SPI application disappearing during
Form replacement after unpin. The fixture now waits within its existing
discovery deadline for a different application with the expected second
row. It never replays a key. The corrected run passed all three profiles, but visual review found
a notice above each two-row list. The trace showed the deliberate replay
of the obsolete Pin callback immediately before the stale-view message.
The final walkthrough verified that message, waited for it to expire and
checked that the original view and history survived without a mutation.
All three profiles passed. The other 12 captures were byte-identical.
Visual review confirmed the three new captures show an unobscured,
outlined second row labeled pinned. Item 2 remained unpinned. The
controls and footer fit. The unrelated caller title was truncated.

AT-SPI reported that its cache was unavailable. Direct accessible-object
queries worked. No external screen reader was exercised.

Use the [previous clipboard recipe](CLIPBOARD-HISTORY-2026-12-25.md#reproduction-and-limits)
with `out62` as the build directory. Use the same offline ARM64 image
and its cached libpng 1.6.59 prefix as in the
[session build](SESSION-NOTIFICATIONS-2026-12-26.md#reproduction).
The unprivileged Linux build used two CPUs and 3 GiB RAM. Existing
FlocaleCharset initializer warnings appeared. Run the mixed-format
and three-profile commands from the previous recipe. The focused race
command from the repository root was

```sh
GORACE=atexit_sleep_ms=0 go -C bin/FvwmPrompt test -race -count=1 -mod=vendor \
  -run '^Test(Clipboard|HistoryReplyMode|OwnerRefuses|OwnerConfirmed|LockedItemSuccess|RepliesBind|Page|StaleAction|UncertainMutation|List|Metadata|RejectedArguments)' \
  ./internal/clipboard ./internal/sessionservice ./internal/desktopcontroller ./cmd/fvwmclipboard
```

The lead exported 11 MiB to `builddir/focus62` and checked seven
binary hashes. The driver SHA-256 prefix was `d3d95297685f`.
The final evidence prefixes were `7edf7fdddb3e` for Slate,
`496eb679ccb3` for Dune and `61fc9060ed68` for Classic.

Installed capture remains disabled. Real seat authentication, protected
storage and installed Aether behavior remain open under
[Aether #465](https://github.com/gonz0w/Aether/issues/465) and
[Aether #467](https://github.com/gonz0w/Aether/issues/467).
