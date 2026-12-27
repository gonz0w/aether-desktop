# Keep Meson and Ninja for R1

December 13, 2026 · Cam · [#182](https://github.com/gonz0w/fvwm-x/issues/182)

Keep [meson.build](../../meson.build) and [meson.options](../../meson.options)
as the single production build description. Keep the existing
[build wrapper](../../build), package instructions and defaults.
Defer both alternatives. Neither demonstrated the entire shipped
build. Maintaining another set of feature probes and install rules
would add work to every R1 change. No migration or rollback is needed.

## What the comparison established

The [control and compatibility manifest](../verification/VERIFICATION-2026-12-13-BUILD-CONTROL.md)
cover 34 project options and 27 definition and option files at
`5627c153ac976252bc098a4b907a15030cc94cf3`. The
[Linux prototypes](../verification/VERIFICATION-2026-12-13-BUILD-PROTOTYPES.md)
tested fvwm3, FvwmButtons, FvwmCommand and a graphics policy test.
Both rebuilt the expected targets on individual C header and Go
source edits. Both staged three programs with matching dependency
sets, and each staged client passed 27 checks. The samples froze
most feature choices. Matching 96 definitions in one configuration
cannot establish detection across supported profiles.

| Target | Meson build and staging | Candidate evidence |
| --- | --- | --- |
| Linux ARM64 | Ubuntu 24.04 LinuxKit, GCC 13.3, Meson 1.7.0, Ninja 1.11.1. Offline archive, 111 files. | Muon 0.2.0 failed on the original project. Isolated Muon and CMake 3.28.3 samples passed both tests and no-op checks. |
| FreeBSD ARM64 | 15.1-RELEASE-p4, Clang 19.1.7, Meson 1.10.2, Ninja 1.13.2. Filtered archive, 100 files. | Muon 0.6.0 and CMake core 3.31.12_3 package previews exited 1 with estimates. Neither ran. |
| OpenBSD ARM64 | 8.0, Clang 22.1.6, Meson 1.12.1, Ninja 1.11.1. Filtered archive, 100 files. | CMake 4.3.5 built the corrected policy sample, passed CTest and installed a prebuilt client. No Muon match in the guest query. |
| Linux AMD64 (emulated) | Ubuntu 24.04, Meson 1.9.1, offline build and 111 files. | Muon 0.2.0 rejected 18 original options. Both isolated samples passed. |
| FreeBSD and OpenBSD AMD64 | Retired December 18 | Unmeasured |

All three ARM64 runs used virtualized guests and Go 1.27.2.
Both BSDs disabled NLS, which explains the eleven omitted catalogs.
The [BSD comparison](../verification/VERIFICATION-2026-12-13-BUILD-BSD.md)
and [completed guest checks](../verification/VERIFICATION-2026-12-13-BSD-PACKAGE-CHECKS.md)
retain the package sources, failed first CMake fixture, header
correction, no-op results and archive round trips. Guest package
preparation on OpenBSD used the network. These checks establish
neither native package publication nor release qualification.

## Why defer each alternative

- **Muon.** The packaged Linux version rejected the project options.
  The diagnostic copy then exposed a dependency constraint mismatch.
  The isolated description required 81 lines plus shared source lists
  and a header template. The Ubuntu preview added 1,524 KiB. The
  package inventory lists GPL-3.0 first. A smaller package does not
  resolve the incompatibility. Newer Muon versions remain untested.
- **CMake.** The 80-line sample also depends on lists of 213 native
  source paths and a 101-line header template. Adopting it would
  require porting the remaining probes, target dependencies, Go
  generation, manuals, catalogs, test registration and distribution
  rules. The Ubuntu preview added 45,159 KiB. The cmake and cmake-data
  packages list BSD-3-clause first. These entries identify inventory
  observations only. Review component terms before any adoption.

The [measured tool inventory](../verification/R1-BUILD-PROTOTYPES-2026-12-13.json)
separates executable and resolved library bytes. The sets overlap.
In one Linux run the 222-action builds took 17.66 s with Meson,
23.10 s with Muon and 21.22 s with CMake. Repeat builds took
20.32, 11.08 and 19.95 ms respectively. Meson configured the full
project and warning settings differed. These samples cannot establish
a general speed advantage.

Changing the generator alone would leave Python in the wrapper,
configuration, manuals and tests, plus Perl helpers and metadata.
The sampled FreeBSD quarterly Ninja dependency set also includes
Python. Keep [#55](https://github.com/gonz0w/fvwm-x/issues/55) separate.
No interpreter retirement follows from this decision.

## December 27 closeout

The [Linux AMD64 comparison](../verification/VERIFICATION-2026-12-27-BUILD-AMD64.md)
completes #182 under the [Aether platform decision](AETHER-DESKTOP-2026-12-18.md).
The pinned Desktop package inputs and launch record matched. Keep the
existing ARM64 profile costs and measure installed Aether profiles under
#226. No alternative was adopted, so migration criteria do not apply.

Reconsider Muon only if a packaged version can configure the unchanged
project. Reconsider CMake only with a concrete maintenance benefit
and a plan to replace the frozen choices with verified probes. Either
change would require separate approval and complete qualification
against the manifest before switching the production build. Continue
R1 with [#46](https://github.com/gonz0w/fvwm-x/issues/46).
