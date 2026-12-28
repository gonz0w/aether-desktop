# Installed EWMH geometry observations on Aether

The offline diagnostic in [Aether #599](https://github.com/gonz0w/Aether/pull/599)
passed one installed guest check for selected parts of Desktop
[#16](https://github.com/gonz0w/aether-desktop/issues/16) and
[#18](https://github.com/gonz0w/aether-desktop/issues/18). The
[result](XCB-GEOMETRY-2026-12-28/result.json) binds the inputs, observations
and captures. Desktop was `d6843ed9c6efc616ec6254c58730b811e4f555b0`
and Aether was `6de50a3e21bd5785ea1c2523ea575983f86e6217`. The Origins
manifest SHA-256 was
`04eb0766e3571c305037f34e0640c757b7f8dbf1a6def104c265ec6080072f98`
and the geometry receipt SHA-256 was
`3ee60ca95af2ec11654ee76685c2a6a612cf947fa791869b95d5dc4d53111877`.

Aether merged the reviewed tree as
[`02ae335d`](https://github.com/gonz0w/Aether/commit/02ae335db3faba856314f4d49ede1c27b1ac69bd).
The launch record and 130 of 131 files matched stock. Only the
diagnostic terminal differed. The stock terminal and earlier observer
both rebuilt byte for byte. Before sealing the media we fixed a
misplaced preprocessor guard and a missing Python import in the host
page check. Scripted XCB replies, 10 package tests and 74 program and
provider cases passed. Independent review covered source and sealed
media before launch and the evidence after export.

The separate terminal used its existing XCB connection. After
[both prompts](XCB-GEOMETRY-2026-12-28/windows1.png), F8 produced a
purple marker and ten green swatches in [slot 5](XCB-GEOMETRY-2026-12-28/lower.png).
After raising and focusing the other terminal, the same checks passed in
[slot 7](XCB-GEOMETRY-2026-12-28/upper.png). The first six repeat the
[earlier identity, membership, stacking and focus checks](XCB-16-2026-12-27.md).

The additional four checks observed a nonzero desktop count up to sixteen
and an in-range current desktop, a page-aligned virtual geometry with one
contained viewport pair per desktop, and a full-root work area for each
desktop in this fixture without struts. For each observing terminal, the
reported frame extents matched server geometry and translated coordinates.
The observer checks typed, bounded replies and rejects incomplete values.

The single offline QEMU pair used one CPU and 512 MiB. Installation took
879.4 of 1,500 seconds and the cold session took 71.1 of 180 seconds.
The [root menu](XCB-GEOMETRY-2026-12-28/menu1.png) supplied normal Quit.
The desktop returned status 0 to serial shell PID 13 with `proof` still set
to `harbor`. The next command printed `LIVE harbor 13`. The trace records
the graphical and serial reclaims and clean export.

These observations cover the selected two-client fixture. They do not
establish desktop changes, strut behavior, multi-monitor or physical
qualification, or complete EWMH and release acceptance.
