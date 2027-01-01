# Stock Slate startup files for Aether

For [Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52),
the [stock build](../../tools/maintenance/AETHER-PACKAGING.md#cross-build-the-stock-slate-c-programs-and-data)
on Desktop 37dc4c37f with this change staged 18 of 20 planned files.
The [receipt](STOCK-SLATE-2027-01-01.json) records file hashes and
modes, input pins, plan digest and the missing Go programs.
The host used Meson 1.9.1, Ninja 1.13.0, Go 1.27.4 and the pinned
Aether 8e58516 process client. The SDK emitted shift precedence warnings.

| Program | Static x86_64 ELF bytes |
| --- | ---: |
| fvwm3 | 3,762,296 |
| FvwmMFL | 328,672 |
| FvwmBacker | 1,245,920 |
| FvwmButtons | 2,888,176 |
| FvwmEvent | 92,824 |

The earlier module work stopped after correcting two assumptions.
Only the manager and MFL emit IPC probe markers. FvwmEvent reads
inherited pipes without the socket close call used by the other programs.
The subsequent direct write check still failed in the retained build.

The pinned fd-desktop-io.o relocations show read and write jumping to
the local transfer function. Linking discards that label. In FvwmEvent
the jumps at 0x207890 and 0x207957 both target 0x207895, displayed as
`__wrap_read+0x27`. The call at 0x2078f4 reaches `__wrap___aether_io`
at 0x207510. The check uses offsets relative to the wrapper labels
and validates all three targets. Recheck those offsets if the pinned
compiler or process client changes. The host controls reject a
conditional branch, redirected jump, moved or redirected call and
missing wrapper label.

With umask 077 the corrected CLI produced 8,473,375 bytes of staged
files. All five binaries matched the first linked outputs byte for byte.
Independently checked all paths against the plan, file lengths,
SHA-256, modes, ELF machine and type, data against source, and both
pending Go paths. The 13 data files account for 155,487 bytes. Run
`python3 -B -m unittest discover -s tools/maintenance/tests -p test_aether_wm.py`
and repeat with test_aether_package.py and test_aether_stage.py.
The suites passed 19, 30 and 40 tests respectively.

No target ran. FvwmDesktop and fvwm-desktop-worker need the
[Aether Go port](https://github.com/gonz0w/Aether/issues/411).
The present installed process profile has a special lookup for FvwmMFL
only. [Aether #246](https://github.com/gonz0w/Aether/issues/246)
still needs the module and data access paths, approved package selection,
notices, and actual graphical launch and recovery on Aether. The
registered personal session remains unchanged.
