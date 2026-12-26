# Proposed R1 Lua engine and scripting limits

Historical proposal for [Desktop #50](https://github.com/gonz0w/aether-desktop/issues/50).
Cam [selected Shopify](LUA-ENGINE-2026-12-26.md) on December 26, 2026.
Use Shopify/go-lua at
[91a00493ef08bdb8d3fd0d21ab137dd5ca7bca5d](https://github.com/Shopify/go-lua/tree/91a00493ef08bdb8d3fd0d21ab137dd5ca7bca5d)
for the first integration candidate. Limit R1 to an explicitly selected
appearance rule in a disposable worker. Keep the feature disabled until
the gates below pass. Merging this proposal records the recommendation
only. The [existing comparison requirement](DEPENDENCY-SIMPLIFICATION-2026-10-23.md)
remains in force.

## Why start with Shopify

[Aether's Go port](https://github.com/gonz0w/Aether/issues/414) targets
static amd64 binaries with cgo off. Shopify fits that build model.
The official Lua worker tested here needs a C archive and cgo. Its
Linux dependencies include libc, libm and the dynamic loader. A separate
C executable would need a reviewed replacement for the current Go
protocol adapter. Keep both VMs outside the window manager.

The [complete worker comparison](../verification/LUA-WORKER-COST-2026-12-26.md)
gave Shopify a median callback time of 1.08 ms against 1.26 ms for
official Lua. The intervals overlapped. The choice turns on build
requirements and the small API. Both passed the [same 43 shared cases
and 13 host tests](../verification/LUA-SNAPSHOT-2026-12-26.md).

Official Lua [febad3d25596](../verification/LUA-MAINTENANCE-2026-12-26.md)
has real advantages. Its worker was smaller and could enforce a 256 KiB
Lua allocation ceiling. It also completed the coroutine workload. Shopify
has no equivalent hard per-state memory limit. If process controls or
image fit fail, keep scripting disabled and return the evidence for an
engine decision. Do not switch engines silently.

## Proposed contract

- Pin module `github.com/Shopify/go-lua` at
  `v0.0.0-20261217191530-91a00493ef08` with the [verified module sums](../verification/LUA-DISPOSABLE-2026-12-26.md#reproduction).
  Preserve its MIT notice and keep the worker separate from FvwmPrompt
  until the build owner resolves the Go 1.22 versus 1.21 module floors.
- Support the tested Lua 5.2 subset for synchronous callbacks. Allow
  local functions, tables, arithmetic and control flow. Open no standard
  libraries. Exclude coroutines, weak tables, arbitrary commands, loaders,
  persistent globals and callbacks into the host. Each evaluation starts
  in a fresh state.
- The owner selects trusted local text separately from preferences.
  Never infer code from directory entries, settings, clipboard content
  or remote data. Configuration validation must never execute a rule.
  [Replacement preflight](../verification/LUA-RELOAD-2026-12-26.md)
  runs code on twelve synthetic combinations only after explicit selection.
- The [version 1 event](../verification/LUA-PALETTE-2026-12-26.md)
  exposes only palette and appearance to the script. It returns one
  palette name. The adapter preserves opaque counters. The host retains
  provider identity and generation and submits only a validation request.
  No automatic apply, persistence or preview.
- Bound source to 4,096 bytes and each event and reply to 256 bytes.
  Use a [1,000-instruction stop](../verification/LUA-SOURCE-2026-12-26.md)
  per evaluation and a two-second supervisor deadline per process.
  Keep one active callback, one latest observation and one replacement
  check. [Retire stale replies and reap both jobs on shutdown](../verification/LUA-EVENTS-2026-12-26.md).
  A count hook cannot bound compilation, memory or a blocking host call.

## Migration scope

The [FvwmPerl manual](../../doc/FvwmPerl.adoc) shows loading local
policy, generating commands and choosing a background at startup.
Carry forward the narrow task of choosing an appearance from current
conditions. Use the [palette rule](../../tests/lua_eval/palette/palette.lua)
as the starting point. It suggests Ink for dark appearance, Dune for
light and the current palette for automatic selection. The migration
example should show how to change that mapping and check the proposal
without saving it.

A user who needs a random wallpaper, filesystem enumeration, command
generation or a persistent Perl session cannot migrate that behavior
to this interface. Leave ordinary FVWM configuration and FvwmScript
alone. Keep Perl inventory and retirement with the [runtime owners](RUNTIME-GO-LUA-2026-10-06.md).
No installed command or conversion syntax is defined by this proposal.

## Gates before enabling

1. Review offline module closure, build flags, notices, maintenance and
   exact source hashes. Verify the worker can build for x86_64 Aether
   and fits its mapped image, stack and runtime budgets. Linux file size
   and RSS cannot answer that question.
2. Require [Aether #481](https://github.com/gonz0w/Aether/issues/481)
   evidence for hard resource limits, denial, cancellation and cleanup.
   Test memory pressure, hung workers, simultaneous replacement and
   callback teardown on the actual supervisor. Keep the provider usable
   after every failure. Trusted scripts still need these limits.
3. Verify explicit selection, event delivery, replacement, refusal,
   shutdown and unchanged settings through the installed provider.
   Repeat the [X11 walkthrough](../verification/LUA-X11-2026-12-26.md)
   on the chosen build. Include the working example and migration guide
   in installed documentation. Record complete package and runtime costs.
