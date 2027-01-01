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
