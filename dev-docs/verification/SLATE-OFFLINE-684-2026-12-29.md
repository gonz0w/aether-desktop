# Separate offline Slate candidate with client-order fix

This host preparation supports Desktop [#52](https://github.com/gonz0w/aether-desktop/issues/52)
and [Aether #246](https://github.com/gonz0w/Aether/issues/246). The
candidate includes [#684](https://github.com/gonz0w/aether-desktop/pull/684),
uses the standard terminal and retains the existing personal defaults.
It is a separate offline selection. The existing planned offline and
network selections remain unchanged.

The source archive is Desktop `08e239042b8877de7c508edef0785f48858a0e5c`,
tree `0273f01d2813f20340051cbcd1452545e01c41fc`. The Aether host tools
are from `af7f83715db704e99c2d652a64dedcd9372f1ae9`. The process client
uses the documented production inputs from Aether `8e58516fdcd9838de9cbf69e17e6cc6e1fc81ced`,
with SHA-256 `970c40af2e1cb4e3b33f7b9d47bad1649573174ef7917bad14ca929df16a3f70`.
Manager and FvwmMFL were built together from the Desktop archive with
Slate and personal configuration enabled, without the restart diagnostic.

| Candidate input | SHA-256 |
| --- | --- |
| Personal Slate plan | `9d4cc15282a9a12fa932cd069bd0cf9c023db14f850b68f3e5424c6da92ab60d` |
| Origins manifest | `9004a7cd533348b6fb97c7000ac779139c9e98b7e5ac7e7cf495addab8888025` |
| Payload receipt | `9504a4d3d116a56ea19ff8a4d17a917acd2b3602d5ca014acdc86acb8ba55fb3` |
| Manager | `141d033e36dce8c7028551136bc42877e175be80fe631f9f745b56bd8739bf01` |
| FvwmMFL | `f408c1c22c39baace374a59e5547dbbf044d663dd15a0f880d5821c9b5ca879c` |
| Standard terminal | `3dc6fe3762cac7a9268d82edfd254557884a79d8ed9c123b09ee50e4acc20f19` |
| Embedded defaults | `5da2867485f5a185061ce79edd84f28966fc0fd3df9c44ed1d184348b26782ce` |

The new payload receipt differs from the fixed-defaults receipt only in
the manager hash and the manifest binding. FvwmMFL rebuilt to the prior
hash. The plan retains eight installed program and configuration records
and nine manager arguments. The staged verification checked 131 files,
including the paired programs and notices. The host launch record matched
the nine arguments and has SHA-256
`02251d9d6d192fb26e8d6c2e958aa108ad5b6f3b33cdc94ac597d10e47cf6fa5`.
The host program checks reported 74 passing tests across eight filtered
groups. A separate audit recorded 159 snapshot entries with SHA-256
`268c91d8b950a8d7699a20276a4887dd22386f6e063fa21bfde22d5d154fd114`.
All six measured images matched the capture. The compact
[plan](slate-684/personal-slate-plan.json), [pair receipt](slate-684/pair.json)
and [host record](slate-684/host.json) retain the candidate identities.

For these host checks, private copies of `check-desktop-program.py` and
`measure-desktop-owner.py` recognize only the new exact offline manifest
and receipt pair and reject a network request. This local adapter selects
the personal profile for the checks. It does not register the candidate in
Aether's accepted selections or grant runtime permissions. The original
scripts and both planned selections remain untouched.

Preparation first stopped because the retained process source directory
was incomplete. The documented public process revision supplied the
matching client digest. A second build stopped because the retained Meson
launcher was missing. A local Meson 1.9.1 wheel supplied the launcher for
the successful build. The initial stage rejected an older display image.
The `native_interactive` display rebuilt to the fixed-defaults digest
`fb5431c57c0ccc13917151b9096ebea09ee994bcdf21808e689995235e7e0e7d`
and the stage then passed.

The host fit measurement passed with 47,504 of 65,536 code bytes and a
static stack estimate of 19,360 of 65,528 usable bytes. The estimate is
not a formal peak or interrupt proof. The candidate is not an installed
or release qualification. No guest, native session or network trial ran.
The retained private workspace is `/private/tmp/desktop52-684`.
