# Aether Desktop on Aether OS

Cam selected the Aether Desktop name and
[repository](https://github.com/gonz0w/aether-desktop) on December 18, 2026.
Aether OS on x86_64 is the only production target. This decision replaces
the platform requirements in the [release plan](RELEASE-PLAN-2026-10-26.md),
its frozen issue contracts, reference profiles and all earlier work items.
The [tracker](../PROJECT-TRACKER.md#execution-order) owns delivery order.

Keep the C window manager, Go tools, X11 with RandR 1.5+, module isolation,
existing FVWM 3.x configurations and attribution. Display the new name at
session selection, in the panel, dialogs, file browser and notifications.
Keep commands, paths, protocol identifiers, monitor names, theme identifiers
and personal files stable. The checkout name and Meson project identifier
need no migration. Older screenshots and reports document earlier builds.

## Delivery across the two repositories

Desktop R1 targets the installed software-rendered session required for
[Aether OS R1](https://github.com/gonz0w/Aether/issues/244), alongside
persistent OpenZFS, serial Zsh and native package management. Each project
retains independent acceptance and can work against the same test image.
The December 22 integrated desktop direction supersedes the earlier OS R2
placement. The goal is a cohesive workstation with a broad open-source
software ecosystem, recoverable storage and human-controlled agents.

1. **Prepare the package.** Desktop #52 inventories C and Go binaries,
   modules, configuration, manuals and offline dependencies with #11,
   #13 and #53. Separate host build tools from target libraries and
   executables. Cam owns [Go](https://github.com/gonz0w/Aether/issues/411)
   and [X.Org](https://github.com/gonz0w/Aether/issues/247) on Aether.
   Use [the headless handoff](https://github.com/gonz0w/Aether/issues/417)
   to exercise a real client and the Go command path on Aether.
2. **Bring up the session.** The OS [display and seat work](https://github.com/gonz0w/Aether/issues/249)
   keeps the framebuffer in the Rust display service and routes input to
   the active seat. The [package and session owner](https://github.com/gonz0w/Aether/issues/246)
   installs the desktop offline and starts it separately through sys-init.
   #77 connects session services. #225 needs OS-owned authentication and
   revocation, protected idle and pre-sleep transitions and return to the
   same session. Block desktop suspend on lock failure. Keep capture off
   until #74 has the required protection. Linux locker results stay local
   to that development environment.
3. **Qualify the installed build.** #5 and #79 require actual x86_64 Aether
   binaries in QEMU. Launch graphical Zsh, run a command, change focus,
   move and resize windows, then verify a preference and home file after
   cold boot. Deny unauthorized clients, recover serial control on server
   loss and restart without stale input. Retain release checks for the
   shipped features, dependencies, accessibility, configuration, hardening
   and cost budgets. Record physical claims separately. Aether
   [R3](https://github.com/gonz0w/Aether/issues/245) owns RTX 3060 work.
4. **Build agent-ready interactions.** Prioritize a shared selection and
   action design in #456 with [Aether #399](https://github.com/gonz0w/Aether/issues/399).
   After native milestones, #455–462 share an offline task with
   [Aether #398](https://github.com/gonz0w/Aether/issues/398).
   The desktop presents the selected input, proposed change, confirmation,
   takeover and handback. OS services enforce limited revocable grants,
   reject stale approvals and supervise helpers. Keep manual work usable
   with agents disabled. Optional providers and the trials are not R1 release
   gates. No blanket X11 access or mandatory provider.

## Development and retirement

Continue Linux builds, nested X, native sanitizer, race, theme and regression
checks on the shared cadence. Track results separately from Aether acceptance.
Retire the six-target matrix, BSD packaging and ARM64 production gates.
Close BSD-only #232, #233 and #236 as not planned. Keep #234 for Linux
testing only. #41 owns Aether worker capabilities and #231/#235 cover the
actual Aether toolchain and installed artifacts. Preserve source, historical
evidence and failed results. This decision removes no backend code and
authorizes no publication or claim of a working native port.

## Platform retirement on December 25

Cam authorized [#537](https://github.com/gonz0w/aether-desktop/issues/537)
to remove the retired platform code and tooling. This supersedes the
earlier source retention limit. Meson accepts x86_64 Aether and Linux
test builds. A machine running the build tools can use another OS.
Use [Linux tests](../ci/README.md) only until Aether has equivalent
coverage. A Linux result cannot qualify a shipped desktop.

Keep the offline Go vendor tree, upstream licenses and historical
evidence. Preserve FVWM configuration, installed names and existing
failure behavior where the Aether service is unavailable. The reviewed
guest inputs for #52 stay at `2e33218b`.
