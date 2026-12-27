# Configurable native applications

[APPS-01](https://github.com/gonz0w/aether-desktop/issues/470) proposes two examples
for future intake. The [tracker](../PROJECT-TRACKER.md#configurable-native-applications)
owns pickup and acceptance. R1 and the [existing desktop trials](HUMAN-AGENT-DESKTOP-2026-12-13.md)
keep their scope.

Target x86_64 Aether OS for the trials. Keep Linux results limited to
development and testing. See the [platform decision](AETHER-DESKTOP-2026-12-18.md).

## Two configurations

Compare a project reader with editable notes and a file inspector with a
preview. Let the user arrange panes, choose columns and shortcuts, change
appearance and save views through configuration. Each application owns its
data, operations and permissions.

Start with Form, collections, layout, bindings, palette, theme and reload.
Show what each example can do with the keyboard before proposing new syntax.
Preserve supported FVWM 3.x configurations. Extend a control only when both
examples demonstrate a gap.

| Capability | Project reader | File inspector |
| --- | --- | --- |
| Split panes or tabs | Sources and notes | Folders and preview |
| Tree and table | Chapters and references | Folders and sorted entries |
| Text and change review | Edit a note and compare revisions | Review a proposed rename |
| Token completion | Choose project tags | Narrow a search by file type |

## Actions and private data

A person, a saved tool and an optional assistant should use the same
validated actions. Bind each proposal to its target and revision. A user
can keep editing, inspect the sources, reject a proposal or take over.
A newer edit invalidates the proposal. Saved recipes require fresh access.

The [Form manual](../../doc/FvwmForm.adoc) describes single-line inputs,
bounded lists and public command channels. Keep private labels, text and
credentials out of ordinary commands and Echo traffic. Prefer a local view.
When a transfer is needed, trusted local code must check the recipient and
limit access to the selected material. Separate desks sharing an X display
cannot isolate an untrusted helper. Keep blocking work outside the WM core.

## Optional mail consumer

[MAIL-01](https://github.com/gonz0w/aether-desktop/issues/475) considers an independent
Aether application using the same controls for folders, threads, messages
and drafts. The application owns accounts, filters, storage, sync and sending.
Aether Desktop gains no mail library, special message fields or mandatory service.

Try [LibEtPan 2.0.1](https://github.com/dinhvh/libetpan/releases/tag/2.0.1)
first. Its headless APIs cover Maildir, MIME construction, IMAP and SMTP.
Check C ownership and compare system character conversion with ICU.
[io-email 0.1.0](https://github.com/pimalaya/io-email/blob/v0.1.0/Cargo.toml)
offers typed Rust backends. Its Maildir and SMTP features enable the
standard-library client. [LibSylph](https://sylpheed.sraoss.jp/en/download.html)
offers filtering and accounts. Verify a standalone GTK-free build and
the cost of GLib and helper processes. This is a source comparison only.

Compare equivalent local workloads first. Measure installed dependencies,
cold open, input latency, peak and idle memory, processes and wakeups.
Unused configurations should start no helpers. Check enlarged text,
recovery and ordinary offline work with agents disabled. Keep simulations,
host measurements and native target results separate.
