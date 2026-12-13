# FvwmButtons startup memory and 1× redraw attribution

December 13, 2026 · #209 and #210 · Linux ARM64

**The candidate maps 12 KiB more executable pages at startup.** A private
relink of the same objects removed the difference. Buttons had the same RSS
before and after the timed pairs. The 605458 ns redraw from
[PR437](VERIFICATION-2026-12-13-DRAWING-REPAINT.md) did not recur.
That observation had only one elapsed time, so the cause of the delay
remains unknown.

Keep both [original limits](R1-BUDGETS-2026-12-13.json) and both
exceptions open for release review. These instrumented samples cannot
replace PR437. The [paired measurements](R1-BUTTONS-ATTRIBUTION-2026-12-13.json)
preserve all launches, memory snapshots and timing pairs.

## Startup memory

The offline lab used GCC 13.3 and GNU ld 2.42 with the default
`--fix-cortex-a53-843419` workaround active. Only DrawTitle changed
size among the named text functions. It shrank from 1904 to 1800
bytes. The final executable grew because later code shifted. Disassembly
shows three extra branch regions with relocated loads and padding at
0x31678, 0x49d60 and 0x5e7c0. Each initial branch skips 4096 bytes.
The control and candidate also share a gap at 0x17920.

| Build | GNU size text, bytes | Executable mapping resident, KiB | Process VmHWM range, KiB |
| --- | ---: | ---: | ---: |
| Caller control | 637245 | 624 | 7316–7368 |
| Candidate | 649485 | 636 | 7324–7344 |
| Diagnostic relink | 637293 | 624 | 7312–7332 |

A normal relink reproduced the candidate SHA-256. The diagnostic link
inserted an object with 104 bytes of empty text immediately after
`draw.c.o` to restore the downstream offsets. All three additional
regions disappeared. Data and BSS stayed at 14768 and 16920 bytes.
No workaround, production object, build flag or shipped source changed.
Do not ship the padding. Its effect depends on this exact layout.

Each variant ran six times. On every launch the entire executable
mapping was resident by the first mapped-window sample. Linux smaps
reported zero anonymous KiB in that mapping. Process VmHWM stayed
constant from that sample through the final pair. The before and after
pair snapshots agreed for all observed memory groups, including heap.
Sampling cannot exclude transient allocations.

Other mappings varied. Control run 12 reached 7368 KiB with 5924 KiB
resident in mappings of other files, against 5888 KiB for control run 8.
The executable mapping was 624 KiB in both. The 12 KiB difference is
reproducible for these binaries, but PR437 did not capture smaps for
the original 7348 KiB maximum. Do not attribute the full peak to any
one mapping or subtract 12 KiB from the original observation.

## Where elapsed time went

Each pair first cleared an already blank title without Expose, then
cleared it with Expose and waited for the original raster. Both phases
used XSync and XGetImage. The blank phase measures the cost of observing
an unchanged crop. It always took one read and recorded zero Buttons CPU.
The repaint phase took two or three reads. The extra reads and fixed
phase order prevent treating a subtraction as pure draw time.

| Build | Blank median / max, µs | Repaint median / max, µs | Repaint CPU medians for Xorg / Buttons / observer, µs |
| --- | ---: | ---: | ---: |
| Caller control | 65.7 / 107.6 | 111.7 / 184.2 | 48.9 / 27.7 / 54.2 |
| Candidate | 62.3 / 174.7 | 112.1 / 200.1 | 50.8 / 28.9 / 53.2 |
| Diagnostic relink | 60.9 / 182.1 | 108.4 / 253.2 | 51.5 / 27.7 / 51.6 |

Each row pools 66 pairs. For the slowest candidate repaint, the
200125 ns elapsed time comprised 86375 ns for clear and sync, 93875 ns
inside two XGetImage calls and 19875 ns for the remaining observer work,
including copy, comparison and timing overhead. Corresponding CPU
deltas were 96749 ns for Xorg, 48875 ns for Buttons and 98376 ns for
the observer. The clocks cover whole processes and can overlap on two
CPUs. Their sampling brackets extend slightly beyond the wall timer.
The X calls include transport and scheduling. Neither measure isolates
server dispatch for an individual request.

Five candidate repaints required three reads. Their median was 142625 ns
against 110125 ns for the 61 two-read cases. Even without Expose one
candidate sample reached 174708 ns. Keep the original 511168 ns limit.
The new measurements show why client-observed completion time alone
cannot establish a slowdown in DrawTitle.

## Reproduction and disposition

Base `edafda7fb635215f29f4abcfb7267f13eae87f60` uses the same runtime
sources as the [retained caller comparison](VERIFICATION-2026-12-01-DRAWING-WIRE-COUNTS.md).
The lab verified PR437's input hashes, including both module pairs,
the core fixture and FvwmMFL. Linux 6.12.76-linuxkit used 4096-byte
pages, two virtual CPUs and 3 GiB RAM. The private lab is stopped.

1. Capture the current Buttons link command from the retained Ninja
   build. Change only the output path and require identical bytes.
   For the diagnostic variant add an assembler object with an empty
   non-executable GNU-stack note and `.text` followed by `.space 104`.
   Compare `size`, `nm -Sn`, `readelf -Wl` and `objdump -d`.
2. Use the [PR437 fixture](../../tests/live_x/drawing_repaint_live.py)
   through its first output only. Run each permutation of control,
   candidate and diagnostic once, each launch with a fresh Xorg dummy.
   Use candidate Form with the diagnostic Buttons. Verify the owned
   process executables, scale, geometry, quiet interval and both original
   raster hashes. Retain the 11 Form redraws before timing Buttons.
3. Read Buttons status and smaps after finding its mapped window, after
   settling and immediately before and after its 11 pairs. Sum executable
   RSS for the owned binary's executable mapping only. Match status and
   mapping fields to the separate columns in the receipt.
4. Verify the blank crop before each pair. Bracket each phase with
   process CPU clocks and time the wall intervals with a monotonic clock.
   Stop on a mismatched raster after 256 polls or one second. Compute
   other elapsed time as total minus clear/sync and all image reads.
   The receipt lists blank first and repaint second. Take medians and
   maxima per build without pooling builds.

All 198 pairs restored the original Buttons raster and all 18 fixtures
passed their Form and X error checks. Run hashes identify the private
results in `builddir/r1-buttons-attribution-20261213/receipts` alongside
the diagnostic tools. No budget or runtime changes are proposed here.

For the next combined candidate check, retain the original uninstrumented
workload and capture startup mapping sizes on the actual release build.
If the latency exception recurs, capture per-phase timing alongside
a matched control before changing the renderer. Require an attributed
fix or an explicit reviewed cost decision under the
[reference policy](../decisions/R1-REFERENCE-PROFILES-2026-10-26.md).
Continue independent theme and support evidence work in the meantime.
