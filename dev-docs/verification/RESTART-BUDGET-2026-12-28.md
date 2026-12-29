# Personal Slate F9 under the original deadline

One reviewed offline pair on 2026-12-29 UTC (December 28 local) passed
for Desktop #18 and #52 with Aether #246. The [previous runs](RESTART-RECONCILIATION-2026-12-28.md)
remain separate. This run combines the pinned single-monitor optimization
with the Aether supervisor avoiding duplicate empty-peer checks. It does
not isolate either change's contribution to guest time.

## Inputs and execution

- Desktop `9d39ef9ac1f94a40c41ff2fb7a89364dcdcf32b1`, Aether `e198ed729c30aa5799dca993e190e7416d6087f2`.
- FVWM SHA-256 `9c9f76b31a064d7f3f1a71fff3a3dd7eecde5082d9287169532d7fe53a738455`.
- FvwmMFL SHA-256 `390d5402c578299cd6e47e79c66c0d32e48e04fc400be8c541b6ce6fcf357d42`.
- [Preflight](https://github.com/gonz0w/Aether/issues/246#issuecomment-8169600917) and pair `f01578063dee4db03864d480a7b63a24ee0400c49a45ad8eb1a7648eb9577983`.
- QEMU TCG, one CPU, 512 MiB, no NIC. Shared slot held with 79 phase samples and three parked guests at zero CPU. All 68 power samples showed AC and both caffeinate assertions.
- Install 676.845 s of 1,500 s. Cold boot on the same stopped disk 106.226 s of 180 s. Both exports passed.

## Cold trace

All 20 FVWM steps arrived in order. The absolute deadline of 4407
places the start at 2907. The first reservation report arrived at 2913.
The renewed module listener was ready at 3345 during defaults processing.

| Work | Guest ticks | Elapsed |
| --- | --- | --- |
| Embedded defaults | 3210–3550 | 340 |
| Startup commands (4–7) | 3558–3645 | 87 |
| Recapture (9–15), including 219 and 221 for the clients | 3659–4167 | 508 |
| Global restore | 4167–4178 | 11 |
| Manager confirmed and done | 4178 | 229 remaining |

Before and after F9, the published order matched the observed maps
(16777216, 25165824). The stacking list and frame order were reversed
(25165824, 16777216). X focus and F8 destination agreed. Both original
shells rendered their own values again by title (PTY 7 red, PTY 5 mint).
Rendered Quit returned BACK 0 and LIVE harbor on the same serial PID 13.
Eight desktop and four serial reclamations completed. Host teardown was
verified before slot release. Stock, network and repeated restarts are outside this check.

- Cold serial SHA-256 `1f2c10d937be556e9be94a6f0124352b73fd4f142f077908951590f03979f6cf`.
- Install export SHA-256 `5dcb421a47e970df7067d2f918cb11728ed54dcd1f84c1da89b153cd7ff89cb7`.
- Cold export SHA-256 `0546e944249301ac3161b1e8b116ef2c419634909e58b9aaa03477fb4d11cc44`.
