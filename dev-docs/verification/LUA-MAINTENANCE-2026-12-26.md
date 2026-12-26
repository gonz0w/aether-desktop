# Lua worker maintenance review, December 26, 2026

For [Desktop #50](https://github.com/gonz0w/aether-desktop/issues/50),
use [official Lua febad3d25596](https://github.com/lua/lua/tree/febad3d2559631411aaa9916597617ed5a76a185)
as the next **test candidate**. Keep Shopify at the revision below as
the control. Do not ship the unpatched 5.5.1 comparison archive. The
[release directory](https://www.lua.org/ftp/) still lists it as the
latest 5.5 archive, but upstream has since corrected interpreter behavior
that the restricted worker can exercise.

## Corrections since the archive

The [5.5.1 list](https://www.lua.org/bugs.html#5.5.1) had twelve entries.
The numbers below link to their upstream changes. The scope is the
[disposable evaluator](../../tests/lua_eval/palette/official.c), which
accepts text, supplies two strings, opens no libraries and limits each
state to 256 KiB of live Lua allocations. A rule can compute intermediate
values before returning a valid palette. Checking only its final string
cannot establish correct execution.

| Entry | Relevance to the current worker |
| --- | --- |
| [1](https://github.com/lua/lua/commit/0b29f408433e92953cc72b1d3e06c7ac8139e439) | The published collector example changes parameters through an unavailable library. Automatic collection still runs. Keep the collector correction. |
| [2](https://github.com/lua/lua/commit/e8533201cd2448d668c9b64758fc44205544b27f), [3](https://github.com/lua/lua/commit/b35736b9d71182bae67492af2a387b3f6e89fd05) | Numeric loops and signed zero can change which branch a rule takes. Both use ordinary language features. Include numeric branch checks. |
| [4](https://github.com/lua/lua/commit/15b2a78106f85a3f8ef2efe5683148d9dad84b33), [6](https://github.com/lua/lua/commit/4f620271f62bd0ef7e296442ec8917c44b3f93e1) | The worker exposes no coroutine library. Revisit close and error handling before offering resumable scripts. |
| [5](https://github.com/lua/lua/commit/65c3845d78de117995003d4ac5ae14a4df8050a6) | Rules lack the metatable setter used to create weak tables. The change also rewrites general table resizing. Include ordinary table growth under allocation pressure. |
| [7](https://github.com/lua/lua/commit/edb82e92e0a7fccf0821c2d9b6316bb7bd175439) | Tail calls are available. Script debug inspection is absent. Keep the frame bookkeeping fix and check nested tail calls. |
| [8](https://github.com/lua/lua/commit/7e5df65b1e9eab4be86586a713525e89e4199e86), [9](https://github.com/lua/lua/commit/cd5e9cb4bc143b315db65b9e55e9d8ec92b9691c) | The example with custom type names needs additional facilities. Type errors and allocation failures still occur inside protected calls. Preserve both error handling fixes and require silence on failure. |
| [10](https://github.com/lua/lua/commit/0accc329691583426d66a674f86ab56733aadee0) | Rules can use varargs even though debug inspection is hidden. Exercise bounded recursive calls and subsequent fresh-state recovery. |
| [11](https://github.com/lua/lua/commit/750892d825210d0b311ead7b6a87956070af3116) | The archive's luaconf.h normally selects C library conversion outside C89. Check the actual target preprocessing before ruling out the internal hexadecimal parser. |
| [12](https://github.com/lua/lua/commit/564aab7622f11391247b141c827b6aeff937eb29) | The file and finalizer interfaces in the report are absent. The bug list omitted a fix link at review time. The linked December 16 commit covers this entry. |

The [range from v5.5.1](https://github.com/lua/lua/compare/v5.5.1...febad3d2559631411aaa9916597617ed5a76a185)
contains all twelve linked commits. It spans 43 commits and 46 changed
files, including later [table sizing](https://github.com/lua/lua/commit/4510575c7ee057057cd111b3df612e5802a2ea2f)
and [exponent handling](https://github.com/lua/lua/commit/c7a98059e5a1c0aedf1ac3aebae8deb947cc57d1)
changes. Use the complete review snapshot for comparison. Picking only
the first fix for each report would miss follow-ups. This is a development
revision. Commit membership alone establishes neither runtime behavior
nor suitability for distribution.

## Shopify control and build costs

[Shopify 91a00493ef08](https://github.com/Shopify/go-lua/tree/91a00493ef08bdb8d3fd0d21ab137dd5ca7bca5d)
was still the default branch tip. The December [guidance merge](https://github.com/Shopify/go-lua/pull/156)
followed October [loader, panic and register changes](https://github.com/Shopify/go-lua/pull/145)
and a [register correction](https://github.com/Shopify/go-lua/pull/146).
The [repository advisory feed](https://api.github.com/repos/Shopify/go-lua/security-advisories)
and [Go package query](https://api.github.com/advisories?ecosystem=go&affects=github.com%2FShopify%2Fgo-lua)
each returned zero entries. These checks cover public GitHub records only.
Recheck the exact engine, toolchain and dependencies before adoption.

Shopify avoids cgo but requires [Go 1.22](https://github.com/Shopify/go-lua/blob/91a00493ef08bdb8d3fd0d21ab137dd5ca7bca5d/go.mod)
against [FvwmPrompt's 1.21](../../bin/FvwmPrompt/go.mod). Its Lua 5.2
subset lacks coroutine and weak table support. It needs external hard
memory enforcement. Official Lua adds a C build and cgo boundary inside
the worker and allows per-state allocation accounting. Both need process
controls under [Aether #481](https://github.com/gonz0w/Aether/issues/481).
Preserve the MIT notices for [Lua](https://www.lua.org/license.html) and
[Shopify](https://github.com/Shopify/go-lua/blob/91a00493ef08bdb8d3fd0d21ab137dd5ca7bca5d/LICENSE.md)
with any distributed copies.

## Verification and next gate

To reproduce the ancestry check, compare the first column's commit links
against the full commit list from the following read-only query.

```sh
gh api repos/lua/lua/compare/7579fc9d7ed90240487251dfb69168f8e64e9294...febad3d2559631411aaa9916597617ed5a76a185 --jq '.commits[].sha'
```

This review ran no VM or worker. The [40 protocol cases and 13 host tests](LUA-OFFICIAL-WORKER-2026-12-26.md)
for official Lua apply to the archive only. Next record the exact source
digest and build inputs, repeat the [language comparison](LUA-ENGINES-2026-12-26.md)
and worker checks on the candidate, and cover the ordinary language and
resource cases above. Keep synchronous callbacks, validation only and
no libraries. Production adoption requires the [engine decision](../decisions/DEPENDENCY-SIMPLIFICATION-2026-10-23.md)
and installed qualification. No VM belongs in the window manager.
