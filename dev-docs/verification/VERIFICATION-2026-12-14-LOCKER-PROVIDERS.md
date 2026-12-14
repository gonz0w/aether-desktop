# Locker provider evidence, 2026-12-14

The lead compared manual lockers for [#225](https://github.com/gonz0w/fvwm-x/issues/225)
on PR484 (`077a265c66e7ba5d5f20e825172434411212827c`). The
[selection policy](../../bin/FvwmPrompt/internal/sessionprovider/policy.go)
keeps the first available fixed program. The session never tries a second
program after a failed start. The table describes the supported FVWM
contract for each platform. Package availability still depends on the host.

| Platform | Manual selection in order | Strongest observation in FVWM |
| --- | --- | --- |
| Linux | xlock, slock, then xsecurelock for an owned session only | Direct process state for all three. XSecureLock can also report startup. |
| FreeBSD | xlock, slock | Direct process state only. |
| OpenBSD | xlock, slock | Direct process state only. |

## What the provider can establish

- [OpenBSD xlock](https://man.openbsd.org/xlock.1) documents start
  and end commands, delayed locking and a saver-only mode. A generic
  xlock name does not identify the implementation, resources or
  authentication outcome. FVWM supplies no command hooks. Treat other
  xlock installations, including xlockmore, at the same level.
- The [FreeBSD slock port](https://github.com/freebsd/freebsd-ports/blob/main/x11/slock/Makefile)
  inspected here specifies 1.7. The [upstream history](https://git.suckless.org/slock/log.html)
  records removal of the post-lock command after that version. A common
  callback across versions and platforms cannot be assumed.
- [XSecureLock 1.9.0](https://github.com/google/xsecurelock/blob/v1.9.0/main.c#L645-L665)
  can run the [existing startup callback](VERIFICATION-2026-12-13-SESSION-LOCKER-STARTUP.md).
  [Later input coverage can change](https://github.com/google/xsecurelock/blob/v1.9.0/main.c#L1113-L1125).
  The five-second observation expires on child exit. It carries no
  authenticated unlock result.
- [i3lock](https://github.com/i3/i3lock/blob/main/i3lock.c#L849-L860)
  closes a sleep-lock descriptor on mapping and by default can exit
  successfully in the parent at that point. Its
  [foreground mode](https://manpages.debian.org/unstable/i3lock/i3lock.1.en.html)
  helps track the child. Neither event gives FVWM a distinct authentication
  result. Keep it outside the plan. [OpenBSD xidle](https://man.openbsd.org/xidle.1)
  can trigger an idle command. Launching another locker independently
  would bypass the session's single owner and clipboard pause.

This is a source comparison. It does not certify installed BSD packages
or authentication. Retain the present manual choices without new packages
or PAM requirements. Before enabling coordinated suspend or capture,
qualify a provider that reports initial coverage, subsequent loss and
authenticated unlock for the same attempt. Keep missing evidence, provider
death and authentication failure distinct from successful unlock.

## Session contract

The [owner](../../bin/FvwmPrompt/internal/sessionowner/service_control.go)
reports the selected basename at discovery. Admission binds a fresh
generation and provider before clipboard pause or launch. A probe may
replace the next plan while a child is live. The existing observation
survives that probe and records the child's exit. An explicit retry uses
the current plan. Launch failures hide executable paths. Pause refusal,
cancellation and timeout retain distinct diagnostics.

The [wire contract](../../bin/FvwmPrompt/internal/sessionservice/types.go)
allows exactly the three names or an omitted provider from an older
peer. Only a running XSecureLock or an older unnamed running observation
can carry the startup flag. Secure readiness stays false. Upgrade the
session, desktop and clipboard client together because older strict
decoders can reject added fields. See [fvwm-session](../../doc/fvwm-session.adoc)
and [FvwmMFL](../../doc/FvwmMFL.adoc).

## Checks and reproduction

Use the [PR483 commands](VERIFICATION-2026-12-13-SESSION-LOCKER-STARTUP.md#repeat-and-receipts)
with this revision's [driver](../../tests/live_x/session_locker_live.py).
Use an isolated guest with an init that reaps orphaned descendants.
For the retained installation set LD_LIBRARY_PATH to the prefix containing
its matching libpng. Keep the private PATH under fixture control. The
driver selects the packaged blank saver and temporarily adds a symlink
named xlock to /usr/bin/true. No real xlock, credentials, host display
or power action is involved.

On Ubuntu 24.04 ARM64 with XSecureLock 1.9.0-1build1 and Xvfb, the
first run observed a failed discovery worker during the second probe.
The guest reached its 256-task limit with 220 unreaped process-group
placeholders and 690 limit hits. Its idle PID 1 did not collect them.
A live observation alone had masked the failed probe until retry.
Retain that failure. The power branch reported a truncated worker path
in this failure. The locker launch diagnostic tested below is separate.

Restarted the isolated guest, selected the blank saver and added an
explicit check for the expected power result in the private PATH.
Ran the driver once under a test-only Linux child subreaper. It collected
867 adopted children with zero limit hits. Heavy helper turnover in this
fixture needs investigation before provider cost acceptance. This run
does not isolate the cause or establish a typical desktop workload.

| Final private-X case | Result |
| --- | --- |
| Another client held both grabs | XSecureLock exited 1 with no startup acknowledgment. |
| Manual retry | New generation, callback received and both independent grab requests returned AlreadyGrabbed. |
| Reprobe with xlock stand-in present | Live provider, generation and startup flag unchanged. Duplicate Lock busy and Suspend unavailable. |
| Controlled provider death | Direct child exited 143. Same generation, acknowledgment cleared and both grabs available. |
| Retry after provider change | Stand-in exited 0 on a new generation without locking. Secure readiness stayed false. |
| Stand-in removed after selection | Fresh failed xlock attempt with no tool path or implicit fallback. Explicit reprobe found XSecureLock again. |

Vendored Go 1.27.2 on Linux ARM64 passed vet, 713 ordinary and 713 race
test/subtest records in seven packages. Reran vet and the 217 owner and
wrapper records in each mode after narrowing path-error handling.
Totals count each group once. The public result retained the provider,
48-character detail limit and 8 KiB budget. Cross-compiled the final
session wrapper for FreeBSD and OpenBSD ARM64. No BSD runtime claim.
Asciidoctor and mandoc rendered both changed manuals. No UI changed.

Only fvwm-session, fvwm-clipboard and FvwmDesktop changed against the
verified PR483 installation. Their staged sizes changed by +722, +113 and
−296 bytes respectively. These figures describe artifacts only. No new
mandatory dependency or service. The earlier repository-wide verification
failure in the unchanged [#80](https://github.com/gonz0w/fvwm-x/issues/80)
configuration localization manifest remains parked.

## Receipts and remaining work

The lead retains inputs and results under
`builddir/r1-locker-observation-20261214` through review. Both labs
returned to stopped. The source manifest covers 1,090 files before the
driver-only correction. Apply the driver digest below to that manifest
for the final run.

| SHA-256 receipt | Digest |
| --- | --- |
| Source manifest | `204d3ae879649cddf729248b707ee39ab0ef5c6371937a583bdfafa7e1325fc7` |
| Corrected driver | `00ec0415732186618362f65e14271168e205b4f567a926ebe6d8997dea4b8a56` |
| Staged installation manifest | `d4540f36387eb50ee1b2aeb06a1b69475ba5599d5ab088b6a8591f83a70ec684` |
| Go, builds and manpages manifest | `fb0c0e598de3723799f63df827154b7aa81f18e5784ec2e35afa5c2ff752111d` |
| First live result | `cb7ffe95bed286b638ff54105f19592cab37fd099796961e06b60422c33c1d8e` |
| Final live manifest | `684f3a214f57f6aad36ea529b2c2df669ee1e26faa673ece5704e4f886cde4a9` |

Keep #225 open for per-platform provider qualification, authenticated
unlock and failure handling, idle and display policy, hotplug and
multi-monitor coverage, suspend/resume, independent security assessment
and runtime costs. Installed clipboard capture stays off.
