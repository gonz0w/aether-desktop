# Supervised Aether Go worker handoff

[Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52)
and [Aether #411](https://github.com/gonz0w/Aether/issues/411) share
the [development package](../../tools/maintenance/AETHER-PACKAGING.md#pair-the-status-worker-with-a-supervisor).
Desktop 2fc262395 with this change used Aether 3b8e4548.
The [receipt](GO-SUPERVISOR-2027-01-01.json) identifies the exact
worker, supervisor, kernel inputs and envelope.

The worker rebuild matched the [prior receipt](GO-STREAM-2027-01-01.json).
The initial output path inside the source was refused before compilation.
The host compiler needed private temporary storage. The layout check
then identified two missing role imports. The builder now sets TMPDIR
and stages both unchanged kernel dependencies by digest.

Aether's parseWithLimits, layout and backingPages checks passed.
The pinned linker placed the 954-byte supervisor at 0x400000 without
writable globals. The 20,090-byte AENFD001 read-back matched the
header, development slots, 19,088-byte worker and supervisor. Inspected
the raw x86_64 instructions for interrupt 0x81, status plus one, readiness
in RDX and terminal kind in R8. Seven Python controls passed with
`python3 -B -m unittest discover -s tools/maintenance/tests -p 'test_aether_go*.py'`.

The host model exercised the C supervisor with simulated operations.
It accepted two reclaims and refused bad ABI and factory values,
persistent input backpressure, stalled query, corrupted and extra
output, stderr data, incorrect exit, stale access, handle reuse,
reclaim failure and acceptance of a suffixed request. The Go worker
ran separately in its host checks. Neither target program ran.

Aether owns the next offline execution. Verify the embedded envelope
against the receipt before launch. Require the exact status reply and
normal exit 0, then a fresh generation with a trailing x, no output
and normal exit 65. Both must retire their handles before supervisor
completion 100 and the kernel's `AETHER NATIVE IO PASS`. Preserve failures.
This profile cannot qualify installed module descriptors, application
discovery or [desktop boot](https://github.com/gonz0w/Aether/issues/246).
