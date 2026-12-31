# Personal Slate dependency inputs

This record supports [#11](https://github.com/gonz0w/aether-desktop/issues/11),
[#13](https://github.com/gonz0w/aether-desktop/issues/13) and
[#52](https://github.com/gonz0w/aether-desktop/issues/52). It describes the
separate offline personal candidate in the [#684 preparation record](SLATE-OFFLINE-684-2026-12-29.md).
The [dependency inventory](slate-684/dependencies.json),
[personal plan](slate-684/personal-slate-plan.json) and
[manager pair receipt](slate-684/pair.json) retain its identities.

The Origins manifest and payload receipt are pinned in the preparation record.
The host comparison checked 131 staged members against those pins. The eight
program and configuration records in the personal plan and the manager pair
matched their retained identities. The stage includes six executables and 123
notice files. The personal candidate excludes the stock panel and image worker.

The inventory separates the 15 Origins server inputs from the 15 client recipe
inputs and six graphics and desktop inputs. The latter two lists come from
Desktop source `08e239042b8877de7c508edef0785f48858a0e5c`, using
[aether_clients.py](https://github.com/gonz0w/aether-desktop/blob/08e239042b8877de7c508edef0785f48858a0e5c/tools/maintenance/aether_clients.py)
and [aether_c_deps.py](https://github.com/gonz0w/aether-desktop/blob/08e239042b8877de7c508edef0785f48858a0e5c/tools/maintenance/aether_c_deps.py).
The Go Darwin arm64 compiler in Origins is a host tool and has its own record.

Compare archive names, byte counts and SHA-256 values across the lists. Five
names match with the same lengths and digests in Origins and the client recipe.
They are libXau, libxcb, xcb-proto, xorgproto and xtrans. Origins names
libX11 1.8.12 and zlib 1.4. The client and graphics recipes respectively
name libX11 1.8.14 and zlib 1.3.2. Keep both records for each library when
reconciling the candidate. A shared name or matching digest does not establish
which objects were linked into a particular executable.

The inventory records manifest and recipe claims. It does not rehash source
archives or prove individual static library linkage. Installed behavior, server
capabilities, font availability, complete dependency closure, notices, patch
provenance and advisory reconciliation require their own evidence. This record
does not qualify the release candidate.
