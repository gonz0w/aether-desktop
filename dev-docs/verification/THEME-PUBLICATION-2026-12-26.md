# Launcher startup and Session, December 26

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
reproduced the [early launcher finding](THEME-DENSITY-2026-12-26.md#early-launcher-finding-and-capture-correction)
on `480d4a450`. With the replacement paused before Session, Super+Space
then End selected System. Right opened the System submenu. Reopening
after publication could recover, but the first menu was incomplete.

![Before, System selected](../../doc/screenshots/theme-publication/red-early.png)
![Before, System submenu](../../doc/screenshots/theme-publication/red-submenu.png)

## Publication boundary

FvwmDesktop brackets the root launcher rebuild with internal
`Send_Launcher begin` and `Send_Launcher commit` commands. The core
holds up to 48 parsed rows per producer, including the title and hook.
It keeps localized labels literal and copies actions without a second
expansion. A new begin or producer destruction drops unfinished work.
Commit checks the recreate request, title, Session action and popdown
hook. The public root retains its name and style. Mapped or shared
menus keep their items. The newest complete replacement waits on the
shared root until safe to apply. Final destruction releases it.

## Interaction evidence

![Pending launcher with Session selected](../../doc/screenshots/theme-publication/final-early.png)
![Session submenu](../../doc/screenshots/theme-publication/final-submenu.png)

The Slate dark 1× fixture uses the shipped launcher binding, function,
bootstrap menus and empty private application directories. A test relay
holds the second Session packet and everything following it. An Echo
on the same pipe fences the preceding rows. Without that fence an
exploratory run saw the bootstrap before the core processed the prefix.
Release follows End while the menu is open. Right opens Session, then
Escape releases the grab. No session command is activated.

The pending launcher measured 349×458. Its extra disabled row added
30 pixels to the settled 32-pixel pitch layout. The red menu was
287×396. The automated probe compares heights and selection positions,
checks submenu mapping, then follows the settled
[Appearance](../../doc/screenshots/theme-publication/final-appearance.png)
and [Edit](../../doc/screenshots/theme-publication/final-edit.png)
route to the focused [editor](../../doc/screenshots/theme-publication/final-editor.png).
Escape, reopen and dismissal passed without saving or unexpected observer
X errors. Submenu text is checked visually. See the
[receipts and PNG hashes](../../doc/screenshots/theme-publication/manifest.json).

## Checks and corrections

The first implementation rejected the empty separator because the
parser returns a null label. The bootstrap masked this in the early
probe while both fixtures without bootstrap timed out. Preserving the
separator restored them. The tightened height check initially assumed
equal disabled and selectable padding. It now allows the measured
two-pixel difference. The corrected run produced identical pending,
submenu, Appearance and editor images to the previous run.

Using the [offline Linux arm64 lab](THEME-SAVED-2026-12-26.md#reproduction-and-earlier-failures),
run `go test -mod=vendor -count=1 ./internal/desktopcontroller` from
`bin/FvwmPrompt` and the following from the repository root.

```sh
meson test -C out75 -j 1 --print-errorlogs module-runtime \
    theme-startup-xvfb theme-launcher-xvfb theme-density-xvfb
```

Controller and all four targets passed, including 32 settled profiles.
The startup test took 2.33 seconds. The incremental build retained
existing fallthrough warnings. This checkpoint excludes installed Aether,
physical input, other startup scales and themes, sanitizers and release
qualification.
