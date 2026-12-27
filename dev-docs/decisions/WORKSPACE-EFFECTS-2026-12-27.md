# R1 workspace transitions with an external compositor

Reject the two tested Picom v13 show/hide slide profiles for
[Desktop #224](https://github.com/gonz0w/aether-desktop/issues/224).
Keep immediate desk and page switching. Ship no transition interface,
background process, startup hook or dependency. Users control any external
compositor separately. The desktop motion preference does not configure it.

## Why

[The core](../../fvwm/virtual.c) changes desk membership visibility and
moves the viewport. It publishes the current desktop and viewport through
[EWMH](../../fvwm/ewmh.c). Those values describe committed state. They
provide no transaction joining an outgoing scene to its replacement,
anchored panels and sticky windows, monitor scope or interruption policy.

[Picom v13's animation interface](https://github.com/yshui/picom/blob/v13/man/picom.1.adoc)
exposes window triggers including show and hide. A preset can specify
duration and direction, but those triggers do not identify a desk switch.
A page move can change positions without a visibility transition. Treating
every window movement as a workspace change would also catch ordinary moves.
Neither a selection owner nor simultaneous changes on two outputs establish
a shared scene transition.

In the [Linux comparison](../verification/EFFECTS-2026-12-27.md),
both slide directions lost the sticky marker even after the destination
desk appeared. The same marker remained visible with motion off.
Reject these profiles regardless of hardware cost. This result applies
to the tested build, backend and configuration. It does not rule out other
external compositor designs. The [earlier Picom surface observations](../verification/THEME-CONSUMERS-2026-12-27.md)
retain their narrower scope.

A future proposal would need explicit scene boundaries, stable anchoring
and cancellation on rapid switching, a reduced-motion bypass, and a
separate decision before changing the core protocol. It would also need
hardware, energy and installed-session evidence. No Aether service or
package request follows from this rejection.
