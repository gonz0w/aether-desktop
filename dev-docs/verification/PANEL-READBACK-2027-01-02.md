# Bounded panel readback · January 2, 2027

Desktop #52 and Aether #411. The [bounded pair](../../tools/maintenance/AETHER-PACKAGING.md#build-the-bounded-panel-readback)
used public Aether #708. The [builder receipt](PANEL-READBACK-2027-01-02.json)
includes the three program hashes for the manager and both Go images.

## Protocol

The offline Xvfb has no seat. The separate diagnostic waits for the
FVWM configuration end, acknowledges status, requests its X window
and signals startup. On exposure it draws the arrow, then requests
two one-pixel ZPixmap images. Sequence 5 must return white at (15, 6)
on the arrow and sequence 6 black at (15, 12) inside it. Both must
match depth 24, reply size and the root visual. Only then does the
panel acknowledge a second status exchange and close the display
and worker sockets. The worker requires exactly two complete exchanges
and EOF. This lets the development supervisor stop after worker exit.

The scripted server and manager passed ordinary and short transfers.
The worker channel carried 112 panel bytes and 178 worker bytes.
Invalid pixel values, sequences, lengths, visuals and errors were
refused. The first target inspection expected persistent event handlers
that the compiler removed. The diagnostic now requires the readback
calls and excludes those handlers. The persistent build separately
passed its four exchanges, including the scripted primary click.

## Host stage

The [four-image result](READBACK-LAYOUT-2027-01-02.json) binds the
reviewed manager and Xvfb with the diagnostic pair. All 23 stock
program checks and joint supervisor fit passed. All 126 staged
files passed read-back. Only the panel and worker changed from the
corrected #779 stage. The manifest and all 122 notices were unchanged.

These host checks used scripted pixel replies. They cannot establish
what a running X server drew. The bounded build does not exercise
physical input, keyboard operation, sustained idle or the full panel.
No installed selection changed.
