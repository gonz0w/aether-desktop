# Release startup memory and Form redraw attribution

December 13, 2026 · Linux ARM64 · #209, #210, #29 and #226

**The largest Buttons peak was present at first map.** The extra
36 KiB in that run came entirely from a locale file compared with
another launch of the same two executables. A second high launch
had 16 KiB more heap. Neither grew over the redraw sequence.

**Form's 1.25× timing varied with the cost of reading pixels.**
On the same server, the median paired change was +2.376 µs elapsed
and −2.083 µs of Form CPU. The direction changed with measurement
order. This sample does not establish a consistent increase inside
the shared clip helper.

Keep [PR449's two exceptions](VERIFICATION-2026-12-13-BACKGROUND-BUTTONS.md)
open. Its uninstrumented 6392 KiB peak has no simultaneous mapping
record. Its 280042 ns median has no per-call clock measurements. The
[diagnostic record](VERIFICATION-2026-12-13-RELEASE-ATTRIBUTION.json)
accounts for the new observations only.

## Buttons reached its peak before the measured activity

Use `a` for PR449's caller control and `b` for its release candidate.
The first letter selects Buttons and the second selects Form. Swapping
each module separately lets us check both choices with its neighbor
held fixed. Four blocks covered all four combinations. The table gives
VmHWM at the first mapped-window observation in KiB.

| Buttons / Form | Block 1 | Block 2 | Block 3 | Block 4 |
| --- | ---: | ---: | ---: | ---: |
| Control / control | 6376 | 6380 | 6384 | 6380 |
| Control / candidate | 6388 | 6384 | 6388 | 6388 |
| Candidate / control | 6384 | 6380 | 6380 | 6380 |
| Candidate / candidate | 6416 | 6380 | 6364 | 6396 |

Three of eight Buttons controls and two of eight candidates exceeded
6384 KiB, the earlier matched limit. In all 16 launches, VmHWM and
current RSS agreed at first map and at every subsequent boundary.
All seven mapping snapshots per launch agreed. The 448 KiB resident
executable mapping included zero anonymous pages. Data contributed
16 KiB and other non-file mappings outside the heap and stack
contributed 96 KiB.

### Compare the same release binaries across launches

| Both candidates | Heap | Stack | Other files | Of which LC_CTYPE | Of which loader | Total RSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1-bb | 600 | 88 | 5168 | 164 | 172 | 6416 |
| 2-bb | 600 | 88 | 5132 | 128 | 172 | 6380 |
| 3-bb | 600 | 88 | 5116 | 128 | 156 | 6364 |
| 4-bb | 616 | 88 | 5132 | 128 | 172 | 6396 |

All columns use KiB. The last three fields in each machine memory
row are subsets of other files. Relative to 2-bb, the only file
difference in 1-bb was nine more resident pages of
`/usr/lib/locale/C.utf8/LC_CTYPE`. The loader accounted for the
four-page reduction in 3-bb. The higher heap in 4-bb was already
present at first map. Across all four module combinations only three
file paths varied, including the gconv cache. Stack RSS ranged from
88 to 92 KiB and heap RSS from 600 to 616 KiB.

These snapshots locate resident pages. They cannot distinguish live
heap allocations from allocator slack or establish why the kernel
populated particular file pages. They also cannot exclude transient
allocations below the existing high-water mark. The previously
observed [development layout effect](VERIFICATION-2026-12-13-BUTTONS-ATTRIBUTION.md)
is a separate result.

## Form after the 2× to 1.25× density change

The [original fixture](../../tests/live_x/drawing_repaint_live.py)
clears the Form parent and waits for its label pixels to return.
The diagnostic records clear through XSync, each XGetImage call and
remaining observer time, including copying and comparing pixels.
Those three wall intervals sum to the elapsed time. Separate process
CPU clocks bracket that timer. CPU can overlap across processes and
includes work outside the exact wall interval. Do not add it to elapsed
time or treat it as a function-level profile.

After each restoration, clear without Expose and verify the blank
crop with exactly as many reads. All 176 matched blank phases in the
first experiment recorded zero Form CPU. Each row below summarizes
88 trials across eight launches. The medians are in µs and need not
sum across columns.

| Form and phase | Wall | Clear and sync | Image calls | Other observer time | Xorg CPU | Form CPU | Observer CPU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Control repaint | 178.855 | 48.167 | 108.709 | 21.605 | 102.916 | 34.251 | 93.312 |
| Control blank | 154.313 | 37.584 | 92.250 | 22.333 | 63.501 | 0 | 91.896 |
| Candidate repaint | 190.521 | 49.479 | 114.292 | 24.417 | 106.937 | 34.917 | 101.291 |
| Candidate blank | 162.438 | 40.292 | 98.209 | 22.584 | 70.166 | 0 | 93.959 |

The highest candidate launch median was 251542 ns. One control
median reached 256667 ns, above the earlier 253876 ns limit. Its
middle repaint took 69750 ns to clear and sync, 151374 ns in two
image calls and 35543 ns in other observer work. The following
blank check took 246000 ns. The control needed three reads on
3 of 88 repaints. The candidate needed three on 7 of 88 and one
on a single repaint. All others needed two.

Across the 16 launches the no-Expose medians ranged from 107000
to 203250 ns. Their Pearson correlation with the corresponding
repaint medians was 0.946. This is descriptive. Both measurements
share the server, observer and read count. Clearing also follows
painting in a fixed order. Subtraction cannot recover pure draw time.

### Compare both Forms on one X server

Four new servers each ran both release Forms with no Buttons module.
Each server placed two non-overlapping windows side by side, swapped
the build assigned to each side across runs and alternated the first
painter every turn. Each of 44 turns gives one candidate minus control
difference. Every pair of builds used the same display, scale, label
raster and observer. Both sides had 22 first turns.

| Selection | Turns | Median elapsed change (ns) | Median Form CPU change (ns) |
| --- | ---: | ---: | ---: |
| All | 44 | +2375.5 | −2082.5 |
| Control first | 22 | +4125.5 | +5354.5 |
| Candidate first | 22 | −895.5 | −5687.5 |
| Equal read counts across builds | 33 | +1334 | +3916 |

The candidate took longer in 24 turns and used more Form CPU in
20. Pooled control and candidate repaint medians were 219854.5 and
231124.5 ns. The table uses differences within each turn before
taking the median. Across all turns the median paired Xorg and
observer CPU changes were +3061.5 and +457 ns. All 88 blank controls
again recorded zero Form CPU. The turns share four servers and do
not represent 44 independent launches.

## Reproduction and decision

1. Use PR449's verified release modules, PR437 core fixture, MFL,
   Xorg dummy setup and retained library environment. Check the
   executable and helper digests in the record. Use the original
   mixed-output sequence and compare geometry, label and title crops,
   quiet windows and scale replies to PR449's first release control.
2. Use fresh servers in the recorded block order, with two-letter
   directories linking the selected executables. Check the owned
   child PID, start ticks, parent and executable. Read status before
   and after each bounded smaps read. Group RSS by executable text,
   data, heap, stack, other mappings and remaining files by path.
   Sample at first map and before and after the workload at each
   density. Reconcile sums against RSS and all nine original samples.
3. At 1.25×, measure 11 repaint and blank pairs as described above.
   Limit each phase to 256 reads and one second. Record one extra
   restoration before resuming Buttons. Exclude it from the paired
   summary. The separate two-Form control replaces Buttons with a
   second Form and ends each turn on the verified blank. In its
   three-character run names the first two letters specify left
   and right builds. The last letter selects the starting side.
4. For each phase in the JSON, sum the image call array and check
   wall time against the three components. Verify blank and paint
   read counts agree. Use the recorded first painter for order
   comparisons. All 20 launches passed their X error, quiet, scale
   and raster checks. Both exports verified, totaling 287 files.
   Local drivers, logs and receipts remain under
   `builddir/r1-release-attribution-20261213`. The lab is stopped.

Keep the [existing limits](R1-BUDGETS-2026-12-13.json), the original
[PR437 observations](VERIFICATION-2026-12-13-DRAWING-REPAINT.md)
and PR449's release exceptions. At the next release comparison, keep
the mapping breakdown alongside startup RSS and the matched read
control alongside end-to-end timings. Require a measured correction
or explicit reviewed cost decision before accepting the exceptions.
No shipped change, budget revision or release approval follows from
this diagnostic. Reuse prior desktop, service and support results
within their original scopes.
