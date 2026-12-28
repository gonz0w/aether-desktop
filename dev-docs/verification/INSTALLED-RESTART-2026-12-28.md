# Installed Restart diagnostic attempt

The authorized offline attempt for Desktop
[#18](https://github.com/gonz0w/aether-desktop/issues/18) and
[#52](https://github.com/gonz0w/aether-desktop/issues/52), with
[Aether #246](https://github.com/gonz0w/Aether/issues/246), installed
the diagnostic package but did not reach Restart. The
[result record](INSTALLED-RESTART-2026-12-28/result.json) binds the
available observations and receipts.

The frozen pair used Desktop `629be2b79d41b65361d85f47961d1c75a149e9f0`
and Aether `8b52775b12847abb7cb7ec92d37550a4aabc5cda`. Its SHA-256 was
`e6b8d2431307b2d5365a1cc325c962e6e503f403a57bec592f14faa93c24a9b3`.
An independent reviewer cleared the pair, artifacts, source hashes and
observer before execution. The pair used one CPU, 512 MiB and no NIC,
with limits of 1,500 seconds for installation and 180 seconds for the
cold session. Installation passed in 707.9 seconds and produced an
export receipt.

The cold session displayed [both terminal prompts](INSTALLED-RESTART-2026-12-28/windows1.png).
The first terminal accepted `x=oak` and returned a prompt, as shown in
the [capture](INSTALLED-RESTART-2026-12-28/set-oak.png). The second
terminal accepted input, and its [capture](INSTALLED-RESTART-2026-12-28/upper.png)
shows the next prompt. The observer waited for an exact pixel match
of `x=elm`. The pointer at `(106, 38)` obscured the final glyph.
All 11 mismatched logical pixels were in the pointer footprint at
x 105–107, y 37–40. The full value could not be verified.

While the driver waited, the desktop owner exhausted its request
budget and reported `-110` at tick 12751. The serial log then recorded
`NATIVE fault vector=6 rip=400c28 error=0`. The driver stopped QEMU
before sending F9. The stopped disk hash identifies failed media only.
There was no cold export receipt or second attempt.

A host-only control used the captured frame to identify the covered
pixels. A synthetic replay with the pointer at `(200, 38)` accepted the
assignment and readback strings and rejected an altered value. This
control used a separate copy of the focus helper. It left the frozen
driver and the captured pixels unchanged. Use the clear click point
and repeat independent preflight before a separately authorized attempt.

This attempt provides no installed evidence for manager replacement,
module renewal, retained shell values, normal Quit, serial handback or
cold export. Window IDs, original opening order and supporting-window
destruction also remain unverified. The stock package and network trial
were outside the attempt.
