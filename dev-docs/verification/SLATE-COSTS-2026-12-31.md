# Personal Slate package costs

For #226 and #52, the [host receipt](slate-684/package-costs.json)
covers the same 131 files as the [#684 linkage check](SLATE-LINKAGE-2026-12-31.md).
The stage contains 5,670,299 program bytes, 1,545 configuration bytes
and 659,944 notice bytes. These sum to 6,331,788 bytes.

Each row includes the package and all its declared requirements.
The last column starts with aether-desktop and its Xvfb dependency
already present. Adding the command client also adds FvwmMFL.
Adding the display and terminal after that brings in the last two files.

| Package | Files with dependencies | Bytes with dependencies | Extra bytes over aether-desktop |
| --- | ---: | ---: | ---: |
| xvfb-aether | 55 | 1,647,583 | 0 |
| aether-desktop | 125 | 5,775,277 | 0 |
| fvwm-mfl | 126 | 6,103,933 | 328,656 |
| go-command-client | 129 | 6,169,068 | 393,791 |
| aether-display | 56 | 1,654,127 | 6,544 |
| aether-terminal | 56 | 1,803,759 | 156,176 |

## Attribution from saved records · January 1

For #226 and #52, the expanded `--package-costs` report gives the
following byte counts for each selection including dependencies.

| Selection | Programs | Configuration | Notices |
| --- | ---: | ---: | ---: |
| xvfb-aether | 1,361,552 | 0 | 286,031 |
| aether-desktop | 5,133,368 | 1,545 | 640,364 |
| fvwm-mfl | 5,462,024 | 1,545 | 640,364 |
| go-command-client | 5,507,579 | 1,545 | 659,944 |
| aether-display | 1,368,096 | 0 | 286,031 |
| aether-terminal | 1,517,728 | 0 | 286,031 |

The original stage was unavailable. To reproduce this calculation,
match the manifest and payload digests on the [programs](slate-684/visible-linkage.json)
and [notices](slate-684/notice-sources.json) to the host receipt.
Group their six and 123 records by owner. Assign both configuration
files to aether-desktop. The decoration fragment contributes 1,372 bytes
and the [launch arguments](slate-684/checkpoint.json) contribute 173
bytes with one LF per argument. The current `visible-decorations`
output matched the saved argument list. Use the saved direct dependencies
to recompute each selection with `aether_package.package_costs`.
All six file counts matched the table above. Removing the two new fields
reproduced the six original cost records, including all 36 increments.

## Incremental costs from saved records · January 1

In the optional `--package-costs` report, look up the desired package
under `package_costs`, then the installed baseline under `additional_after`.
The sorted `packages` list names the missing packages. The `file_count`
and `by_kind` amounts apply only to those additions. The existing
`additional_bytes_after` totals and default report are unchanged.

For example, adding go-command-client over aether-desktop also needs
fvwm-mfl. The four new files contribute 374,211 program bytes and
19,580 notice bytes, with no new configuration. That gives the 393,791
bytes above. Adding xvfb-aether to that same baseline requires no files.

For #226 and #52, used the same saved records and configuration lengths
as above on Desktop 8024301e9 with this inspector change. Reconstructed
131 entries, using one distinct entry for the launch arguments.
The manifest and payload pins agreed across all three receipts.
Independently followed the saved direct dependencies for each package,
subtracted baseline file sets and grouped remaining entries by owner
and kind. All 36 package lists, file counts, category amounts and byte
totals matched. All prior fields in the six saved cost rows agreed.

Three controls first failed on the missing `additional_after` field.
From tools/maintenance, ran `python3 -B tests/test_aether_stage.py`
and `python3 -B -m unittest discover -s tests -p test_aether_package.py`.
All 40 stage and 28 package tests passed. The tests cover both visible
layouts, a shared dependency, empty differences and separate copies of
one notice. The saved-record check does not replace fresh staging or
installed candidate measurements.

## Reproduce the comparison

Run the [pinned command](SLATE-LINKAGE-2026-12-31.md#repeat-the-comparison)
with `--package-costs` in place of `--static-linkage`. Removing the
`package_costs` field reproduced the default report. For the independent
check, walk each package's `depends` list in desktop-evidence/origins.json
until no new package remains. Collect the regular file paths below each
selected stage directory. Sum their lengths, then subtract each baseline's
set of paths before summing again. All six selections and 36 differences
matched. Identical content at different targets contributes once per path.

The new CLI tests initially failed on the unknown option. All 38 stage
and 25 package tests passed after implementation. They cover both layouts,
shared dependencies, repeated notices and refusal of cyclic or missing
dependencies and a mismatched manifest pin. No staged program ran.
These figures exclude filesystem overhead, runtime memory and system
components outside the manifest. Release profile costs remain open.
