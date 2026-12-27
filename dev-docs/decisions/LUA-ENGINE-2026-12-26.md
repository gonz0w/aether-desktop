# R1 scripting decision for Desktop #50

**Cam selected Shopify/go-lua on December 26, 2026.** This resolves the
[engine proposal](LUA-ENGINE-PROPOSAL-2026-12-26.md) for
[Desktop #50](https://github.com/gonz0w/aether-desktop/issues/50).
The implementation target is revision
[91a00493ef08bdb8d3fd0d21ab137dd5ca7bca5d](https://github.com/Shopify/go-lua/tree/91a00493ef08bdb8d3fd0d21ab137dd5ca7bca5d).
Keep installation and automatic startup disabled.

## Reason and scope

The [October decision](DEPENDENCY-SIMPLIFICATION-2026-10-23.md)
left the engine open until the two implementations could be compared.
Both passed the [same worker contract](../verification/LUA-SNAPSHOT-2026-12-26.md).
Shopify supports the static, cgo-disabled build model in
[Aether #414](https://github.com/gonz0w/Aether/issues/414).
Its [launch costs](../verification/LUA-WORKER-COST-2026-12-26.md)
were competitive. Official Lua remains a comparison fixture only.
Its allocation ceiling and coroutine support do not transfer to Shopify.

Use the [pinned module](../../tests/lua_eval/palette/go.mod) and
[checksums](../../tests/lua_eval/palette/go.sum) in a separate Go 1.22
module. Preserve the [MIT notice](../../tests/lua_eval/palette/Shopify-LICENSE.md).
Keep the Desktop controller independent of the VM and leave its Go
directive unchanged.

The [proposed contract](LUA-ENGINE-PROPOSAL-2026-12-26.md#proposed-contract)
is the R1 boundary. An explicitly selected trusted Lua 5.2 subset runs
synchronously in disposable processes without standard libraries,
coroutines or persistent globals. The sole action proposes a palette
for validation. No script runs in the window manager or while parsing
preferences. The [source example](../../doc/examples/lua/appearance.adoc)
shows the supported migration task. It does not replace arbitrary Perl,
change FVWM syntax or retire an installed consumer.

## Remaining gates

The [Linux example and provider checks](../verification/LUA-SHOPIFY-2026-12-26.md)
qualify the source workflow only. Require the [installation gates](LUA-ENGINE-PROPOSAL-2026-12-26.md#gates-before-enabling)
including native image fit, actual provider integration and hard limits
under [Aether #481](https://github.com/gonz0w/Aether/issues/481).
A count hook and Go garbage collection cannot enforce a hard process
memory budget. Keep scripting disabled on failure. Changing the engine,
privileges or action set requires a new decision.
