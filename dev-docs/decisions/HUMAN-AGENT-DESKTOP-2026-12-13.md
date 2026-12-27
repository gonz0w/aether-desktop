# A lightweight desktop for people working with optional agents

Cam selected this direction for future exploration on December 13, 2026.
[DESKTOP-02](https://github.com/gonz0w/aether-desktop/issues/455) compares the
interactions. The [tracker](../PROJECT-TRACKER.md#human-and-agent-collaboration)
owns selection and pickup. Coordinate with
[Aether’s agent roadmap](https://github.com/gonz0w/Aether/issues/398).
The desktop owns the interaction. Aether OS owns grants, revocation and
trusted approval. These trials add no R1 dependency.

## What the desktop should make possible

Start with a task you can complete yourself. Give a helper just the material
it needs, keep working while it runs, inspect the proposed change and take
over at any point. A useful sequence of actions can become a tool you keep.
The same project should make sense when you return with every agent disabled.

The first example is a field guide called *Alpine lakes*. Choose a cover from
Blue Lake, Copper Ridge and Pine Pass. Correct a mistaken choice, save a
draft and return to it later. Compare four ways of doing that work.

- **Collaborative desktop.** Keep writing while an agent proposes Copper
  Ridge. Inspect its preview, take over and choose Blue Lake. Pause a second
  job independently. A late suggestion must leave the manual edit intact.
- **Spatial desktop.** Arrange two images, an art direction note and the
  cover on a project map. Change the source, focus the cover, then return
  to the map. Offer a list and keyboard actions for the same objects.
- **Voice and touch.** Point to an image and say or type “Use this for the
  cover.” Highlight the target, show a preview and let the user correct it.
  Ask again if the target changes. Keep the microphone off by default.
- **Malleable desktop.** Turn a demonstration or description into an editable
  cover tool. Inspect the steps, change title placement, pin it to the panel
  and reuse it on a new image offline.

The interactive sketches use simulated agents and voice. They illustrate
intent. They establish no native behavior, hardware support or performance
result. Each interaction can earn a place independently.

## What stays small and predictable

Keep ordinary keyboard, mouse and FVWM 3.x configuration paths usable without
a model, microphone, network account or running agent. Keep window and X
state in the single-threaded core. Use the shared command engine for window
actions. Keep optional providers, inference and blocking work outside it.

Start with the existing palette, typed IPC, file actions, settings, native
controls and overview. Expose only the selected objects and supported
operations. Check the target again when applying a change. A submitted
request, a completed change and a cancelled wait have different meanings.
Let users see what changed and which effects cannot be undone.

A project space organizes work. A separate desk on the same X display
does not isolate an untrusted client. Keep authorization in trusted local
code. Exclude raw display access, unrestricted command execution, clipboard
history and background recording from the trials. Store only the references
and decisions a user chooses to retain. Let the user inspect and clear them.
Generated controls may reference known actions. Saved recipes confer no
access to future targets.

Compare each trial with manual work on the same inputs. Measure the added
processes, installed dependencies, memory, wakeups and response times with
the option enabled and disabled. Include keyboard access, enlarged text,
provider loss and recovery. Keep physical input observations distinct from
simulations. The [release plan](RELEASE-PLAN-2026-10-26.md) and
[existing desktop exploration](DESKTOP-EXPLORATION-2026-10-06.md) retain
their other commitments. This direction selects no model vendor, protocol,
new default service, mandatory toolkit or release gate.
