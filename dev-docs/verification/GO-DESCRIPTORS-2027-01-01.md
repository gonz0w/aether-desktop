# Stock panel and worker startup descriptors

For [Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52)
and [Aether #411](https://github.com/gonz0w/Aether/issues/411), Desktop
74d7aabe4 with this change ran both [host session checks](../../tools/maintenance/AETHER-PACKAGING.md#exercise-the-go-session-pipes)
on macOS arm64 with Go 1.27.2 and Rust 1.98.0. The seven existing Rust
inputs and the [stock fixture](https://github.com/gonz0w/Aether/blob/28cd6e57ddad25cc46383e9434afc32a7750b231/sys-init/prototypes/native-filesystem-session/stock_pair.rs)
matched the script pins.

The stock check adds a handshake and exposes the Rust encoder's 304-byte
post-exec records in temporary source. The first attempt failed with the
driver holding stdin while the new handshake tried to acquire it again.
The driver now leaves stdin unlocked between reads and the harness prints
bounded output on error. The next run passed.

- The panel decoded fd 3 for input and fd 4 for output. Its one-byte
  test reply reached the manager. The queued byte in the other direction
  survived both worker generations.
- Each Go worker test process decoded its own stdin and stdout from the
  full record. Both 52-byte requests returned the exact 89-byte status,
  followed by EOF and reaping. The previous generation was refused.
  The original two-pipe control also passed both generations.
- The startup unit test rejected all 7,296 individual bit flips across
  three records and wrong role and generation inputs. No endpoint was
  returned on failure. The stock fixture uses descriptor generation 1.
  The [installed owner](https://github.com/gonz0w/Aether/blob/28cd6e57ddad25cc46383e9434afc32a7750b231/sys-init/prototypes/native-filesystem-session/visible_owner.rs)
  advances that field on exec. The decoder requires an independently
  supplied nonzero 64-bit value. Tests checked an upper-word mismatch,
  an advanced generation and zero. Go tests passed for desktopstart, desktopcontroller
  and the worker command. Tagged vet passed including sessiontest.
  The combined amd64 framing and startup object called only the existing
  endpoint helper and runtime.panicBounds.

The test supplies expected identities over trusted host routes.
The manager byte checks transport only. No live FVWM packet, target exec,
authenticated native channel, application scan or installed boot was tested.
