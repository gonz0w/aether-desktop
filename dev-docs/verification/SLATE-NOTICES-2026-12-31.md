# Personal Slate notice sources

This host comparison supports [#52](https://github.com/gonz0w/aether-desktop/issues/52),
[#11](https://github.com/gonz0w/aether-desktop/issues/11) and
[#13](https://github.com/gonz0w/aether-desktop/issues/13). It covers the
selected notices in the retained [offline #684 stage](SLATE-OFFLINE-684-2026-12-29.md).
The [notice record](slate-684/notice-sources.json) lists each selected input,
package owner, installed path, source, byte count and SHA-256.

The comparison checked 123 selected notice files, totaling 659,944 bytes,
with 74 unique hashes. It checked the pinned manifest and payload records,
archive identities and selected source bytes against the staged files. The
server, client and host compiler sources remain separate even when archive
names overlap. Direct inputs include the pinned Desktop source, compiler-rt,
Aether license and SDK musl copyright. Package ownership in the record
identifies the staged destination and does not imply that a source belongs
exclusively to that package.

The first path check refused an X11 alias. The retained X11 and Go cache
directories resolve inside `Aether/.deps` and outside `r1-ports/.deps`. The
comparison uses the outer dependency directory as the boundary for both.
No digest changed. The retained Aether `LICENSE` matched the Git blob
`f57c20ae92a4f3e67b20bac71f620f9f0f57b009` at
[Aether `af7f83715db704e99c2d652a64dedcd9372f1ae9`](https://github.com/gonz0w/Aether/blob/af7f83715db704e99c2d652a64dedcd9372f1ae9/LICENSE).

A second comparison used the host tar reader, retained source files and
the 66 refreshed Desktop packaging inputs in
`/private/tmp/desktop-246-next/licenses`. All 123 matched. Initially,
checking the older client sysroot instead of the packaging inputs
found one difference. Its `aether-desktop/THIRD_PARTY_NOTICES.md`
predates the Shopify/go-lua entry. The refreshed input and staged copy
both match the [Desktop source](https://github.com/gonz0w/aether-desktop/blob/08e239042b8877de7c508edef0785f48858a0e5c/THIRD_PARTY_NOTICES.md).
The worker is absent from this six-program stage.

The [comparison](slate-684/notice_sources.py) checks archive members
in place. The [controls](slate-684/test_notice_sources.py) cover source
and stage drift, missing and duplicate members and both kinds of tar
links. All four passed, along with six prior input controls. Repeating
the comparison produced the same JSON bytes.

From the repository root, with the same retained inputs available, the
comparison prints its JSON result to standard output.

```sh
python3 -B dev-docs/verification/slate-684/notice_sources.py \
    --candidate /private/tmp/desktop52-684 --builddir builddir \
    --deps ../Aether/.deps
```

The comparison covers selected source and staged bytes. It is not a legal
determination or proof of delivered notices, installed behavior or release
qualification. Those checks remain open with their existing owners.
