# FVWM-X

FVWM-X is a lightweight, programmable X11 desktop derived from FVWM3.
It preserves FVWM 3.x configurations on Linux, FreeBSD Xorg and OpenBSD
Xenocara (AMD64/ARM64). No built-in compositor or native Wayland backend.

**Status:** R1 development. Builds require Go.

Our [future direction](dev-docs/decisions/HUMAN-AGENT-DESKTOP-2026-12-13.md)
explores project spaces, optional agents, voice, touch and tools you
can create from repeated actions. Everyday work stays usable offline.

- [Session controls](dev-docs/verification/VERIFICATION-2026-12-13-BSD-INSTALLED-SESSION.md),
  scaling, [scratchpads and overview](doc/FvwmDesktop.adoc#_named_scratchpads).
- [Form IME](dev-docs/verification/VERIFICATION-2026-11-29-IME-PROTOCOL.md),
  [graphemes](INSTALL.md#optional-grapheme-editing) and
  [AT-SPI](dev-docs/verification/VERIFICATION-2026-12-01-NATIVE-CONTROL-ACCEPTANCE.md).
- [Optional notifications and history](doc/development-preview.md#native-notifications).
- [Component editors](doc/development-preview.md#independent-component-settings-in-progress)
  and [application preferences](doc/FvwmDesktop.adoc#_application_preferences).
- [Theme reload](doc/development-preview.md#live-theme-color-reload-in-progress)
  and [source inspection](doc/development-preview.md#theme-definition-provenance-in-progress).
- [Verified R1 IPC contracts](dev-docs/verification/VERIFICATION-2026-12-13-INSTALLED-CONTRACTS.md),
  preview and recovery, optional
  [reduced-motion portal](doc/fvwm-settings-portal.adoc).
- [Localized application actions](dev-docs/verification/VERIFICATION-2026-10-29-XDG-INSTALLED.md),
  palette and startup activity.
- Optional file browser with list/grid views, watching, choosers and
  [FileManager1](doc/fvwm-file-browser.adoc#filemanager1-service).
  [SQLite/FTS5 deferred](dev-docs/decisions/DIRECTORY-BACKEND-EVALUATION-2026-11-02.md).
- [Script selection and paste](doc/development-preview.md#script-selection-and-paste-in-progress).
- [Opt-in file clipboard and XDND](doc/development-preview.md#file-clipboard-and-drag-work-in-progress).
- File jobs with progress, conflicts and cancellation.
- [Native tray](doc/FvwmTray.adoc) with XEmbed and optional
  [StatusNotifier](doc/development-preview.md#native-tray-completion-work-in-progress).
- [Optional Lucide glyphs](doc/development-preview.md#optional-lucide-menu-glyphs-in-progress)
  and desktop pinboard.


![Slate dark desktop pinboard manager](doc/screenshots/pinboard-acceptance-slate-dark.png)


![Dune light file browser showing a selected grid entry](doc/screenshots/browser-dune-grid.png)

[Screenshots, theme/config examples and limits](doc/development-preview.md).
[Clipboard](doc/fvwm-clipboard.adoc), file-manager and release qualification remain open.
The [planned native keystore](dev-docs/decisions/KEYSTORE-01-2026-12-16.md)
will serve the clipboard first. Persistence remains off.
OpenBSD baseline: 8.0.
[Native rendering; prototype research deferred](dev-docs/decisions/REJECTED-PROTOTYPE-R1-CUTOFF-2026-11-07.md).

[Foundation and drawing accepted](dev-docs/decisions/R1-FOUNDATION-HANDOFF-2026-12-13.md)
· [Profiles](dev-docs/decisions/R1-REFERENCE-PROFILES-2026-10-26.md)
· [Release scope](dev-docs/decisions/RELEASE-PLAN-2026-10-26.md).

- [Install and build](INSTALL.md)
- [Priorities and evidence](dev-docs/PROJECT-TRACKER.md)
- [Roadmap and review board](https://github.com/users/gonz0w/projects/6)
- [Contribute and validate locally](CONTRIBUTING.md)

Local validation; Actions disabled.
GPL and upstream attribution: see [COPYING](COPYING).
