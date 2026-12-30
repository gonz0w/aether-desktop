# Combined offline Slate checkpoint

The approved combined checkpoint for [Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52)
and [Aether #246](https://github.com/gonz0w/Aether/issues/246) completed
one offline install and two cold sessions on the registered personal
candidate. The guest driver reported success. The strict host controller
rejected qualification after three busy observations. Both issues remain
open. The
[host preparation](SLATE-CHECKPOINT-2026-12-30.md) describes candidate
scope and the [earlier result](SLATE-REBOOT-2026-12-29.md) remains
separate evidence.

The run used the frozen kit
`eaf9db499a17d3d5a8f79df372dc2fa6152c03add85c41ccbccf245e1de2490c`,
one CPU, 512 MiB and no NIC. The reviewed controller and verifier hashes
were respectively
`996cb189b2a5ea8c1967bb37d8df4f3cd8df5535778b2c43499751092366e2ea`
and `d6f096f30e9e75929ada6e35b5e96aa1c2e12d0038ac4cc11a84118fca3bd468`.
The installer completed in 623.198 seconds, or 627.241 seconds including
export and checks. The cold sessions took 133.811 and 103.556 seconds,
within the original 1,500-second install and 180-second session limits.
The driver exited zero and the controller exited one.

| Export | Disk SHA-256 | Serial SHA-256 |
| --- | --- | --- |
| Install | `582c05ad3398ddfaf67bfd9ee3074aa8687e53257b5e5a9f3465edfb9634d68b` | `3e6fe9b4f0af91adb916820c200cb858aef4564673228ef5663b80b7a35c150a` |
| First session | `628100d0b8dd43262a602eb8b3e752ed2ef82fc2bd7532ae34a83561258fe196` | `7af1d56aca201a12045a3d8976419bf2e96ff31b6a9ddb67638f7591002273d3` |
| Second session | `3e6824710a89c4f531bcab73602340fe214fe7c28b2c42845a9f3a0629339116` | `a2a5f1ec93251ca2b5da6a9b5782fb5f96a2e546013dba7d37d1c4b938b6c91b` |

The driver recorded two graphical terminals, C compilation and execution,
package installation, use and removal, saved state through reboot and
Ctrl+] return to the same serial shell in each session. Disk receipts
bind both sessions to the same installed disk and successive exports.
These observations do not establish normal Quit or installed qualification.
The [applicability record](SLATE-CHECKPOINT-2026-12-30.md) retains the
separate #19, #3 and #5 coverage limits.

Two earlier acquisitions stopped during preflight and released without
launching or claiming a guest sequence. The first recorded competing
Python at 100% under a Codevium Git hook. The second recorded a Spotlight
importer at 85%. Codevium confirmed its checks had finished. After
NewLang returned the slot, two minutes of observation recorded a peak
of 51% outside the three live guests.
After a named handoff and fresh NewLang pause confirmation, the sole
guest sequence started at 02:33:43 UTC. Three of 87 running host samples
recorded processes above the 80% threshold. Each had `launchd` as its
direct parent, outside the controller chain.

| UTC, December 30 | Process | CPU |
| --- | --- | ---: |
| 02:43:06 | `duetexpertd` | 96.3% |
| 02:46:07 | `biomesyncd` | 80.4% |
| 02:47:28 | `corespotlightd` | 129.9% |

The host log SHA-256 is
`c671eb1d12ea7d1fe3e164ba9321aa68856f7926cfd47e52d1d7d4c3d8998473`.
It includes five samples from the two stopped preflights, six successful
preflight samples and the 87 runtime samples. The exclusive slot, AC and
parked guests remained confirmed throughout the admitted sequence.
All 76 power and sleep-assertion observations passed. The controller
retained the failed host observations and verified teardown before release
at 02:48:10 UTC. NewLang recorded all three guests resumed and their
endpoints ready that second. Arxwall was notified for the direct handoff.

The authorized sequence is consumed. No retry ran. Both #603 selections,
stock and the previous evidence remain unchanged. The lead retains the
new receipts, frames, logs and failure evidence under the tracker limit.
