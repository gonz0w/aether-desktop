# Aether Desktop

Aether Desktop brings FVWM3 to [Aether OS](https://github.com/gonz0w/Aether),
preserving FVWM 3.x configurations and commands.

**Status:** Targeting x86_64 Aether OS only. [Linux testing](INSTALL.md) continues.
Go required. [Offline R1 builds](dev-docs/verification/R1-OFFLINE-2026-12-27.md) verified.
[Headless](https://github.com/gonz0w/Aether/issues/415) and
[personal Slate](dev-docs/verification/SLATE-RESTORE-2026-12-27.md)
trials passed. The installed [Go panel and worker](dev-docs/verification/CORRECTED-XVFB-2027-01-01.md#installed-socket-exchange-on-january-2)
exchanged status once.
[Graphical session](https://github.com/gonz0w/Aether/issues/244) and
release qualification remain open.

Our [roadmap](dev-docs/GITHUB-ROADMAP.md#integrated-workstation) combines Zsh,
OpenZFS and native packages. Work offline, delegate tasks and retain control.

- [Session controls](doc/FvwmDesktop.adoc),
  scaling, [scratchpads and overview](doc/FvwmDesktop.adoc#_named_scratchpads).
- [Form IME](dev-docs/verification/VERIFICATION-2026-11-29-IME-PROTOCOL.md),
  [graphemes](INSTALL.md#optional-grapheme-editing) and
  [AT-SPI](dev-docs/verification/VERIFICATION-2026-12-01-NATIVE-CONTROL-ACCEPTANCE.md).
- [Optional notifications and history](doc/development-preview.md#native-notifications).
- [Component editors](doc/development-preview.md#independent-component-settings-in-progress)
  and [application preferences](doc/FvwmDesktop.adoc#_application_preferences).
- [Lua appearance example](doc/examples/lua/appearance.adoc) for Linux testing only.
- [Theme reload](doc/development-preview.md#live-theme-color-reload-in-progress)
  and [source inspection](doc/development-preview.md#theme-definition-provenance-in-progress).
- [Verified R1 IPC contracts](dev-docs/verification/VERIFICATION-2026-12-13-INSTALLED-CONTRACTS.md),
  preview and recovery, optional
  [reduced-motion portal](doc/fvwm-settings-portal.adoc).
- [Localized application actions](dev-docs/verification/VERIFICATION-2026-10-29-XDG-INSTALLED.md),
  palette and startup activity.
- Optional file browser with list/grid views, watching, choosers and
  [FileManager1](doc/fvwm-file-browser.adoc#filemanager1-service).
  [Eight advanced browser features deferred for R1](dev-docs/decisions/FILE-CANDIDATES-2026-12-26.md).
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
[Platform roadmap](dev-docs/decisions/AETHER-DESKTOP-2026-12-18.md).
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
