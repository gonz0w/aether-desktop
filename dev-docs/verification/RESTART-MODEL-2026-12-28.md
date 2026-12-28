# Host model for one pinned manager Restart

Desktop #18 and #52 with Aether #246. The
[proposal](../decisions/AETHER-RESTART-2026-12-28.md) can restore opening
order while retaining a different stack in a two-client model. Whether the
installed system can perform this handoff remains open.

## Reproduce

Run `make test-aether` on Desktop. All 113 tests passed, including nine
[Restart tests](../../tools/maintenance/tests/test_aether_restart.py).
They take the manager and FvwmMFL hashes from the
[activation receipt](XCB-DEFAULTS-2026-12-28/result.json) and compare the
Slate and 512-byte launch record hashes with the current package helper.
The [model](../../tools/maintenance/tests/aether_restart_model.py) uses
synthetic identities and simulated responses. It runs no pinned program.

- A refused request leaves the live session unchanged. Cancellation spends
  the reservation credit. A second handoff after replacement is refused.
- One confirmed replacement keeps the manager PID, changes channel and
  renews the module generation, socket and pipes. The two terminal records
  bind each window to its connection, terminal process, PTY and shell.
  Both opening orders passed with both stack orders. Capture starts with
  the stack and restores the saved mapping independently.
- A bad save, incomplete drain, busy worker, ambiguous receipt, failed
  publication, missing module greeting, changed client or timeout after
  teardown ends in failure. The model discards state, accounts for retired
  resources once and retains the serial identity. Actual recovery, X service,
  authentication and kernel scheduling need separate evidence.

## Resource limits

The order projection takes 78 bytes for the fixture and 82 for two
eight-digit XIDs. The seven transitions each cost one symbolic credit.
Neither number sets a runtime limit. The
[native serializer](../../fvwm/session.c) also writes window names,
geometry, flags, monitor and global state. No full restart record was
captured in the [activation run](XCB-DEFAULTS-2026-12-28.md).

That run admitted 1,001 manager pages, 94 module pages and 65 pages per
terminal. The retained Aether build log (`activate18/peer4.log`) reported
46,240 of 65,536 code bytes and an entry stack estimate of 19,536 of
65,528 usable bytes. The last periodic cold serial budget sample showed
99,993 remaining. Those figures describe the existing session. The stack
estimate is static and the periodic sample precedes completion. Neither
establishes spare capacity during replacement.

At Aether `254a86ff`, the slot 2 exec restriction and single module
lifetime still prevent this sequence. Before any runtime decision, measure
the full serialized fixture and check owner storage, stack, process and
channel capacity, renewed module lifetime, elapsed budget and continuous
X service. The two owners still need to review the measured constraints
and same-PID handoff. No guest, new permission or stock change here.
