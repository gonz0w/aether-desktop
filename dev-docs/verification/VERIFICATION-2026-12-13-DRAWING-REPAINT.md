# Mixed-output redraw and idle observations

December 13, 2026 · #209 and #210 · Linux ARM64

**Release acceptance remains blocked.** Both modules restored the same
pixels as the control throughout the mixed-output workload. Nineteen of
21 cost comparisons fell within the proposed limits. The two exceptions
were in Buttons on candidate run 3. Keep the
[control limits](R1-BUDGETS-2026-12-13.json) unchanged.

## Two measurements to investigate

| Buttons measure | Control observations | Proposed limit | Candidate observations |
| --- | --- | ---: | --- |
| Slowest of 11 redraws at 1×, ns | 379834, 248500, 258333 | 511168 | 261292, **605458**, 197084 |
| Process VmHWM, KiB | 7332, 7324, 7320 | 7344 | 7336, **7348**, 7336 |

Run 3's sixth redraw accounted for the only 1× Buttons sample over
511168 ns. The 11 times in order were 218167, 186375, 202708, 149417,
183250, 605458, 179083, 156542, 172041, 175334 and 236834 ns.
That run's median was 183250 ns against a 218334 ns reference. The
measurement includes observer work and scheduling. It cannot identify
the cause of the delay.

Buttons already had a 7348 KiB high-water mark at the first sample,
before the first timed redraw. In every run its nine VmHWM samples
were constant. All three candidate values exceeded the largest observed
control value. Only run 3 exceeded the proposed limit. This leaves
startup and initial painting in scope for attribution. The observed
pattern supplies no evidence of growth across the timed repaint sequence.

Keep both rows release-blocking under the
[profile policy](../decisions/R1-REFERENCE-PROFILES-2026-10-26.md).
Next isolate Buttons startup memory from the cost of the 1× expose
using matched builds and separate server and observer timings. Require
an attributed fix or explicit reviewed disposition before accepting
these costs. Avoid repeating the same campaign to select a better run.

## What the X server showed

The [fixture](../../tests/live_x/drawing_repaint_live.py) moves both
mapped windows from DUMMY0 (1920×1080, 508×286 mm) to DUMMY1
(1280×1024, 169×135 mm), then changes DUMMY1 to 271×217 mm.
Form reports the target output atom, matching current and desired
quarters and matching nonzero epochs in the ready state. Root coordinates
and client extents confirm placement and separation.

| Step | Form size | Label crop height | Buttons size | Form / Buttons changed bytes after clear |
| --- | --- | ---: | --- | ---: |
| DUMMY0 at 1× | 254×102 | 34 | 220×44 | 2758 / 2584 |
| DUMMY1 at 2× | 508×128 | 68 | 440×88 | 8560 / 2584 |
| DUMMY1 at 1.25× | 508×128 | 42 | 440×88 | 3832 / 2584 |

The Form crop ends above its list child. The Buttons crop spans its
client. Each crop digest, position, size and changed-byte count matched
across all six runs at the same step. Buttons retained its 2× window
and identical raster on the in-place density change. This exercises
title drawing in a resized managed window. Only Form supplies an
explicit font and layout scale adoption witness.

Clearing without Expose removed visible content. Both crops remained
byte-identical to their cleared state at the end of each of 18 half-second
intervals. Every subsequent Expose trial began with a cleared crop and
restored the entire original crop, 396 times in total. No unexpected
observer X errors or core debug-log X errors were recorded. This rules
out a sustained loop that would restore those pixels during the sampled
intervals. It cannot exclude other X requests or measure scheduler wakeups.

## Comparison and reproduction

Use the [control](R1-REPAINT-2026-12-13-CONTROL.json) and
[candidate](R1-REPAINT-2026-12-13-CANDIDATE.json) with the existing
report tool. Each run ID includes its raw result.json SHA-256. For
each module and scale take the median and maximum of 11 monotonic
nanosecond intervals from before XClearArea with exposures through
XSync and the first matching XGetImage comparison. All six median
comparisons and five of six maximum comparisons were within the
control envelopes. These are client-observed restoration times.

For core, Form and Buttons separately, sum CPU tick deltas over the
three idle intervals and separately over the three redraw intervals.
Every sum was zero at 100 ticks per second. Activity below the sampling
resolution remains possible. Take the largest VmHWM of the nine
before-idle, after-idle and after-redraw samples per process. Use
1 ns, 1 tick and 4 KiB as the respective counter increments. Core
and Form candidate maxima were 6500 and 7704 KiB against 6500 and
7716 KiB. The measurements cover only these processes in this fixture.

```sh
python3 tools/maintenance/profile_report.py \
    dev-docs/verification/R1-REPAINT-2026-12-13-CANDIDATE.json \
    --baseline dev-docs/verification/R1-REPAINT-2026-12-13-CONTROL.json
```

Base `93a87eac27a612fabb3008848e2a3c750e3a2220` shares runtime sources
with [PR431 and the PR432 caller control](VERIFICATION-2026-12-01-DRAWING-WIRE-COUNTS.md).
The offline lab reused PR436's modules and shared objects after SHA-256
checks. The core fixture digest is
`145bb950690f5291525d6b4eec36715d852c0a015506cf1705a940c25cfa5a52`
and FvwmMFL is
`9d88e38826f1220f053b3d63eab183ede60cfe0dd24fe33efcc32b7209b8c38e`.
The directly imported live-X helpers and Xorg configuration matched
the checkout. Use an isolated Linux lab with Xorg dummy, the matching
library environment, the shared build and sibling control and candidate
module directories. The destination must be new.

```sh
timeout 120 python3 tests/live_x/drawing_repaint_live.py \
    /tmp/r1-drawing-final /tmp/r1-drawing-wire \
    tests/live_x/xorg-dummy.conf runs
```

The first control failed the right-edge placement assertion at 2×.
The original 900 px offset left 380 px for a 440 px client before
borders. The corrected layout uses 710 px and checks containment
again after adoption. Only the six complete fresh-server runs
(control, candidate, candidate, control, control, candidate) enter
the comparison. The stopped lab and local
`builddir/r1-drawing-repaint-20261213/receipts` retain the initial
failure, corrected driver, results and logs.

Reuse [PR436's lifecycle and linked input, request and wait evidence](VERIFICATION-2026-12-13-DRAWING-LIFECYCLE.md).
The two cost exceptions, representative theme and enlarged-text review,
and support coverage remain open. Whole-session and feature costs stay
with #29 and #226. No physical, AMD64 or release qualification ran here.
