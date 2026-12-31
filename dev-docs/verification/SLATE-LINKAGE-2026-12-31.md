# Visible Slate program linkage

For #52, #11 and #13, the [six program records](slate-684/visible-linkage.json)
come from the retained [#684 offline stage](SLATE-OFFLINE-684-2026-12-29.md).
The extract includes the manifest and payload pins, file count and
qualification flag. Every program was an x86_64 ELF64 EXEC with load
segments. None reported an interpreter, dynamic segment, required
shared library or runtime search path.

| Program | LOAD segments |
| --- | ---: |
| Xvfb | 4 |
| fvwm3 | 4 |
| FvwmMFL | 4 |
| FvwmCommand | 3 |
| aether-display | 2 |
| aether-terminal | 4 |

An independent read of the little-endian program header tables confirmed
the six LOAD counts and absence of PT_DYNAMIC and PT_INTERP. All six
program hashes matched. Removing the optional linkage entries reproduced
the default report with 131 files and 6,331,788 staged bytes.

## Repeat the comparison

Follow the [visible stage instructions](../../tools/maintenance/AETHER-PACKAGING.md#verify-the-installed-visible-stage).
The host used LLVM 21.1.8 llvm-readelf under the name readelf in a
temporary directory on PATH. From the repository root with that tool
available, run the following command.

```sh
w=/private/tmp/desktop52-684
python3 -B tools/maintenance/aether_package.py verify-visible-stage \
    --slate --static-linkage --stage-root "$w/stage" \
    --candidate "$w/desktop/builddir/port52-installed/candidate" \
    --manifest-sha256 9004a7cd533348b6fb97c7000ac779139c9e98b7e5ac7e7cf495addab8888025 \
    --payload-sha256 9504a4d3d116a56ea19ff8a4d17a917acd2b3602d5ca014acdc86acb8ba55fb3
```

Before implementation the new tests failed on the missing option and
argument. All 36 stage and 25 package tests then passed. Both visible
layouts used simulated reader output in the CLI tests. A bad digest
stopped the check before inspection. Missing LOAD, an interpreter,
a dynamic segment, a shared dependency, a search path or reader loss
at the final program each prevented a partial report.

Only the retained personal Slate layout used real binaries here.
No staged file ran. Exact [static library contributions](SLATE-STATIC-2026-12-31.md),
loader acceptance, installed service behavior and the release profiles
remain open.
