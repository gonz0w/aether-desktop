# Offline Slate install and reboot observation

The single approved offline run for [Desktop #52](https://github.com/gonz0w/aether-desktop/issues/52)
and [Aether #246](https://github.com/gonz0w/Aether/issues/246) completed
its install and two same-disk sessions on December 29, 2026. The driver
reported success, but the host controller rejected qualification because
it recorded busy processes during the run. Installed acceptance remains
open. See the [owning tracker](../PROJECT-TRACKER.md#execution-order) and
the [separate offline candidate](SLATE-OFFLINE-684-2026-12-29.md).

The independently reviewed kit was
`eaf9db499a17d3d5a8f79df372dc2fa6152c03add85c41ccbccf245e1de2490c`.
The run used one CPU, 512 MiB and no NIC. The original limits were 1,500
seconds for installation and 180 seconds per cold session. Installation
took 672.402 seconds, or 676.417 seconds including export and checks.
The two sessions took 134.497 and 112.438 seconds.
The child driver exited zero. The controller exited one after
retaining the failed host observation. The one authorized attempt is
consumed and no retry ran.

| Export | Disk SHA-256 | Serial SHA-256 |
| --- | --- | --- |
| Install | `5b685890de0288c39c1acf253064904769d277048a078d6a5f777d0758a3283a` | `9869c2ba8441842b81f4296268f892b1772ec7e0c514702f8fc1f181ad257325` |
| First session | `3d170feb9a628522d328459b348844f93a9e1bab8b8cdc443b6e0e31147f79f1` | `ff58b3c3ab4675f58e6b0d2f277d58d038729ab1101b4ecaf714998db0fdae6b` |
| Second session | `61705491a877380a01a484d9650fdc05dc93a78e71ac05998685ca4a2f751354` | `89f72e0e69979d7a7dac6da2de72c639c56d987967e4760c571c4ee9c0150ef3` |

The receipts bind both session generations to the same disk identity and
the preceding export. The driver recorded two terminal prompts, Slate
title, border and stacking, input focus, an edited C program, successful
compilation and the expected program output in each session. The serial
records show a saved home file and preference across reboot, package
installation, verification, execution and removal. The removed package
remained absent on the second boot. Ctrl+] returned each session to the
same serial Zsh process. This observation does not establish normal Quit.

The exclusive slot was acquired at 23:35:28 UTC after the named handoff.
NewLang confirmed its three guests paused at 23:35:29. The controller
recorded AC power, the sleep assertions and the parked guests throughout
its samples. Fifteen of 93 running samples recorded processes above the
controller's 80% CPU threshold. From 23:43:38 through 23:51:21 UTC,
one sample included the Codex renderer, six included Python and eight
included `horvium.test`, `freebsd.test` or `helper.test`.
The samples alone do not establish their ownership or cause.
The SHA-256 of the host sample log is
`ea6681f51eb492f304394923c86b7e87cb5cc3b1e1d7ad35b8f9a6505446392c`.
The controller retained this failed observation even though later samples
were quiet. It verified teardown and released the slot at 23:51:22.
NewLang recorded all three guests resumed and endpoints ready immediately
after release.

The lead retains the driver log, serial logs, frames, receipts, host samples
and failure evidence in `/private/tmp/installed52` under the tracker
retention limit. The existing offline and network selections were preserved.
The emulated observation does not establish native hardware qualification
or resolve the pending installed acceptance.

## Host-only follow-up, December 30, 2026

The shared scheduler recorded that a Horvium #657 race and fuzz campaign
overlapped this run from 23:47:54 to 23:50:50 UTC. That establishes a
campaign overlap. The original samples do not identify the owners of the
Python PIDs or prove which workload caused an individual busy sample.
The scheduler asked owners to defer sustained heavy review, race and fuzz
work during strict acceptance and coordinate compatible heavy turns.
Horvium #150 has requested a later scheduled turn and recorded that it
will wait for classification or a compatible window before heavy work.
The Horvium owner confirmed the hold for strict Desktop windows. Their
Python suite ran from 23:47:56 to 23:49:11 UTC, covering five busy
Python samples. Their receipt identifies the supervisor group only.
It cannot identify the sampled child or explain the sixth Python
sample at 23:51:21.

The host-only [process evidence helper](../../tools/maintenance/aether_host.py)
captures PID, parent PID, process group, user ID, start time, CPU use and
command name in one snapshot. For relevant processes it records the live
parent chain and whether it reaches the controller, reaches PID 1 or is
incomplete. It does not collect arguments or environment values. An
incomplete chain remains unknown, and a later snapshot cannot establish
the ownership of a prior PID sample. The helper retains the existing
busy-process threshold and host gates. It does not reclassify the original
run or qualify it retrospectively.

Before any separately approved installed checkpoint, obtain a named
exclusive handoff and fresh power, quiet-host and candidate checks. Arrange
NewLang's owner-managed pause for that window and require its fresh pause
confirmation before launch. Batch applicable #19 topology, #3
configuration-corpus and #5 package checks with the next approved
integrated installed checkpoint. This follow-up authorizes no guest run or
retry and preserves the original evidence and spent attempt.
