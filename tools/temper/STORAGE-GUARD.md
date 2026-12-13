# Pinned read-only storage helper

The unchanged [Agent Temper helper](https://github.com/gonz0w/agent-temper/blob/1c9e9fb7e5e1152691dbc669d5f7222a7c0c377d/tools/storage_guard.py)
at revision `1c9e9fb7e5e1152691dbc669d5f7222a7c0c377d` is retained as
[storage_guard.py](storage_guard.py). SHA-256:
`6b6cab7dd9c0a8ea7844dad99a1f8379f3475348db05c7396e6aa4de9d80487b`.
The unchanged [BSD-3-Clause license](storage_guard.LICENSE), SHA-256
`1bc9ce76b659a58c7b8edb88304880f36fd2a005f7b7f3349d1efc860d8deb87`,
retains its copyright, conditions and disclaimer. It is not relicensed as GPL.

The narrow [QEMU gate](../maintenance/qemu_storage.py) imports only the local exact
copy, never a mutable sibling. This adoption wires no hooks, tree checks, cleanup,
network request or VM run. The helper remains outside the immutable method bundle.
Updates need a bounded tracker item, exact source/license comparison, focused
positive/rejection tests and separate review. See [QEMU storage policy](../../dev-docs/ci/README.md#qemu-storage-preflight).
