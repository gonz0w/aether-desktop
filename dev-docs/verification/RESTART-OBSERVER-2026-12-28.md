# Restart diagnostic with corrected observer

The fresh offline attempt for Desktop
[#18](https://github.com/gonz0w/aether-desktop/issues/18) and
[#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246), reached
the single F9 request. The cold session then reached its 180-second
limit while waiting for manager reload and module renewal. Neither
replacement admission nor a new module admission appeared in the
record. The guest trace cannot identify which step refused or stalled.

The independently reviewed pair reused the diagnostic images from
[Desktop #676](https://github.com/gonz0w/aether-desktop/pull/676) on
fresh media. It used Desktop `629be2b79d41b65361d85f47961d1c75a149e9f0`
and Aether `8b52775b12847abb7cb7ec92d37550a4aabc5cda`. The pair SHA-256
was `bf47ec73b9817f14d343558f603de8fd0ab2fdcd4121ef2814035374a8bb0927`.
The [result record](RESTART-OBSERVER-2026-12-28/result.json) binds the
inputs, captures and available receipts. The pair used one CPU, 512 MiB
and no NIC, with 1,500-second installation and 180-second cold limits.
Installation passed in 785.6 seconds and produced an export receipt.

The corrected observer clicked the upper terminal at `(200, 38)`, away
from the assignment text. The cold session displayed
[both prompts](RESTART-OBSERVER-2026-12-28/windows1.png). Each terminal
accepted a distinct assignment and returned a prompt, as captured for
[`x=oak`](RESTART-OBSERVER-2026-12-28/set-oak.png) and
[`x=elm`](RESTART-OBSERVER-2026-12-28/set-elm.png). The driver sent F9
once after both assignments and then waited for the new module and
restored frames until the cold limit expired.

No post-F9 capture, retained shell-value check, normal Quit, serial
return or cold export was recorded. Published client opening order
remains a separate observation. Stock and the network trial were outside
this attempt. Physical and release qualification remain open.

## Host reproduction with two live shells

The manager needs to read its pinned image before committing to
Restart. Aether's [shell admission](https://github.com/gonz0w/Aether/blob/8b52775b12847abb7cb7ec92d37550a4aabc5cda/sys-init/prototypes/native-filesystem-session/hash_runtime.rs#L2742-L2746)
installs a file view for each graphical shell. The
[visible read guard](https://github.com/gonz0w/Aether/blob/8b52775b12847abb7cb7ec92d37550a4aabc5cda/userland/experiments/filesystem-service/query-files.rs#L580-L588)
rejects every secondary view. The
[serial relay](https://github.com/gonz0w/Aether/blob/8b52775b12847abb7cb7ec92d37550a4aabc5cda/sys-init/prototypes/native-filesystem-session/development_runtime.rs#L177-L190)
returns zero bytes on error. A short page fails staging, so the
[reservation](https://github.com/gonz0w/Aether/blob/8b52775b12847abb7cb7ec92d37550a4aabc5cda/sys-init/prototypes/native-filesystem-session/visible_restart.rs#L129-L152)
would be released before manager teardown.

In an isolated copy of the Aether development host fixture with terminal,
desktop and visible roles enabled, insert this check immediately after
the two calls to `admit_graphical_shell` in
[graphical-files-tests.rs](https://github.com/gonz0w/Aether/blob/8b52775b12847abb7cb7ec92d37550a4aabc5cda/userland/experiments/filesystem-service/graphical-files-tests.rs).
Run the `graphical_files_tests::` filter on the filesystem read tests.

```rust
assert!(files.views[0].is_some() && files.descriptions.source.ready);
assert!(!files.retired && files.ticket.is_none());
assert!(!files.pending.iter().any(|p| *p));
assert!(files.views[1].is_some() && files.views[2].is_some());
for role in [1, 2] {
    let mut buf = [0u8; 4096];
    assert_eq!(files.visible_read(role, 0, &mut buf), Err(Error::Invalid));
}
```

The focused test reproduced both refusals before disk I/O. The fixture
would panic on a disk request. The guest did not trace the reservation
or its reply, so this host result cannot establish whether the F9
request reached the file service. No runtime permissions changed.
