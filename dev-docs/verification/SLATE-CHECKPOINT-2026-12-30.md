# Registered offline Slate checkpoint applicability

This host-only preparation maps the registered `OFFLINE_SLATE_ORDER`
personal selection for [Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52)
and [Aether #246](https://github.com/gonz0w/Aether/issues/246). It contains
the [#684 client-order fix](https://github.com/gonz0w/aether-desktop/pull/684),
the standard terminal and existing personal defaults. Its staged snapshot
is `268c91d8b950a8d7699a20276a4887dd22386f6e063fa21bfde22d5d154fd114`.
The [candidate record](SLATE-OFFLINE-684-2026-12-29.md) and
[tracker](../PROJECT-TRACKER.md#execution-order) retain the package inputs
and registered selection. The stock panel and image worker are outside
this personal stage.

| Owner and observation | Applicability and remaining work |
| --- | --- |
| #11 and #13 · dependencies and offline operation | The candidate record identifies the manager, module, terminal, launch data and notices. Host capture verified all six x86_64 executable hashes and found no dynamic segment or interpreter. It also checked the embedded keymap and terminal glyphs. Verify installed dependencies, licenses and offline behavior on the selected system. Fonts, server extensions, full image closure, upgrade and recovery remain open. |
| #19 · monitor and scale | The retained driver checks an 800 × 600 framebuffer and the desktop frames it displays. Both retained frame receipts confirm those dimensions. They cannot establish RandR topology, output loss or physical behavior. Applicable installed topology and scaling evidence and physical qualification remain open. The [Linux monitor report](MONITOR-2026-12-27.md) retains its own scope. |
| #3 C1 · Read and PipeRead | The [frozen corpus](CONFIG-CORPUS-2026-12-29.md) requires the ordered nested Read and PipeRead observations on the actual candidate. They were not established by the personal session driver. |
| #3 C2 · FvwmMFL and descriptor probe | The corpus requires module echoes and descriptor reports from `module-fd-probe` for both included files. The registered personal stage does not supply that probe. Identify an authorized candidate-bound way to supply and observe it before treating this row as covered. |
| #3 C3 and C4 · styles, reload and function geometry | The corpus specifies the initial and resized geometries, reload preservation and ordered function echoes. Candidate observations remain pending. |
| #3 C5 and C6 · bindings and menu | The corpus requires independent server-generated mouse and key actions and menu grab, dismissal and release. Candidate observations remain pending. |
| #5 · installed package | The personal stage can inform package identity and selected offline behavior. It omits the stock panel and image worker, and does not select or qualify an integrated release package. Full package and installed acceptance remain open. |
| #52 and Aether #246 · installed session | The [one consumed run](SLATE-REBOOT-2026-12-29.md) recorded install, two graphical sessions, package use and removal, persistence and serial recovery on one disk. The host gate rejected qualification after busy observations. Keep both issues open and batch applicable checks with the next separately approved integrated installed checkpoint. |

The original offline and network selections under #603, stock, recorded
limits and spent attempt stay unchanged. This preparation claims no
installed acceptance, new runtime grant, guest run, exclusive slot or
service pause. Any later run needs its own authority, frozen reviewed
inputs and the applicable handoff, power, quiet-host and NewLang preflight.

## Host receipt

The [checkpoint record](slate-684/checkpoint.json) binds Desktop 08e239042
to the registered pair on Aether d3b2ebd5. The [host check](slate-684/checkpoint.py)
uses Aether's package audit with the candidate's verified plan scoped
to one capture. All 131 payloads resolve to the reviewed snapshot.
The nine arguments match the personal launcher. The check rejects either
#603 pair, mixed pins and network mode for this checkpoint. It verifies
the source and tool records, firmware, peer mapping and both images
against the original offline kit. The seed uses 8,111,670 of 8,388,608
bytes. No media were rebuilt.

The [sample adapter](slate-684/host_gate.py) binds the
[process observer](../../tools/maintenance/aether_host.py) to the
reviewed controller interface. The exact work drive and a live controller
ancestor are both required to recognize a running guest. The
[host controls](slate-684/controls.py) substitute a temporary directory,
synthetic processes and stub power, launch and teardown functions.
Each of the three retained command records passed its clean simulation
and rejected a changed disk suffix and a busy Python child followed by
a quiet sample. These are nine host controls. They do not test live
handoff or authorize reuse of the old controller's slot or pause data.

The retained commands use one CPU, 512 MiB and no NIC. Keep 1,500 seconds
for installation and 180 seconds per cold session. A future integrated
controller needs fresh evidence paths, owner coordination, a pinned
adapter and observer, and independent review before launch. Keep the
old claim and failed host samples intact.

## Reproduce on the host

Use a trusted clean Aether d3b2ebd5 checkout with the retained iso29
stage, serial kit and spent evidence. Set `AETHER` to its root. The
media validator queries tool versions only. Run from Desktop with
Python bytecode writes disabled. Compare standard output with the
committed record and check both command exits.

```sh
set -eo pipefail
d=dev-docs/verification/slate-684
python3 -B "$d/checkpoint.py" "$AETHER" | diff -u "$d/checkpoint.json" -
python3 -B "$d/controls.py" "$AETHER"
python3 -B -m unittest tools.maintenance.tests.test_aether_host
python3 -B tests/test_compatibility_corpus.py
```

The seven corpus controls check fixture and receipt handling. The three
fixture files, their driver and the descriptor probe source match
Desktop 08e239042. Keep C1–C6 with the shared real-X checkpoint.
