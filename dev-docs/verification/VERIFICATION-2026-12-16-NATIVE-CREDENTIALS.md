# Built-in OS credentials for saved clipboard items

December 16, 2026 · [#74](https://github.com/gonz0w/fvwm-x/issues/74) ·
[KEYSTORE-01 policy](../decisions/KEYSTORE-01-2026-12-16.md#credentials-and-recovery) ·
[Six guest records](VERIFICATION-2026-12-16-NATIVE-CREDENTIALS.json)

**Keep saved storage off on all three systems.** The native account
interfaces can check a user. None of the reviewed facilities establishes
both a fresh decision for this store and a protected way to reopen its
key after reboot. No provider or new dependency is selected. Ordinary
clipboard history remains session-only.

## What would qualify?

Consider two separate events. First, the desktop relocks while the
keystore remains alive. On the next explicit request after a verified
unlock, the keystore must distinguish a new approval from any cached
one. A successful account check alone cannot establish which store,
consumer, operation or session generation was approved.

Second, restart the machine with only the saved ciphertext and the
approved OS facilities available. The authorized user must be able to
reopen the same store. A second process with the same user ID must not
be able to use the binding independently. An unprotected key beside the file, or
a key released on machine startup alone, fails this test.

A viable combination needs an OS-controlled input path that keeps login
passwords out of FVWM-X, plus an enforceable link from approval to use
of the persistent key. Checking a return code in the client and then
reading an independently accessible key would leave those steps
unconnected. KEYSTORE-01 owns the mapping from that approval to
its consumer, store and operations. It must remain unprivileged, have no X11
connection and keep working keys private. No third-party applications
are eligible, even when preinstalled.

## What the guests established

| Platform | AMD64 | ARM64 | Scope of the observation |
| --- | --- | --- | --- |
| Ubuntu 24.04.5 | PAM exports found | PAM exports found | libpam0g 1.5.3-5ubuntu5.7, no PAM development header in either lab |
| FreeBSD 15.1-p4 | OpenPAM linked | OpenPAM linked | Base headers and libpam resolved all five references |
| OpenBSD 8.0 | BSD Authentication linked | BSD Authentication linked | Base headers and libc resolved all four references |

The Ubuntu containers used LinuxKit. The BSD ARM64 guests used HVF.
All AMD64 results used emulation, with TCG for the BSDs. All jobs
stopped and the FreeBSD backing files retained their identities.
No packages were installed. No linked test executable ran. No authentication, prompts,
keyring operations, protected input, hardware, reboot persistence or
recovery were exercised. There are **zero provider qualification passes**.
The results below combine those availability checks with published
interface contracts. They do not rule out every possible OS configuration.

## Linux

- [Linux-PAM](https://man7.org/linux/man-pages/man3/pam_authenticate.3.html)
  returns account authentication status. The application supplies a
  [conversation function](https://man7.org/linux/man-pages/man3/pam_conv.3.html).
  An ordinary password conversation would put input on the application
  path. The [configured policy](https://man7.org/linux/man-pages/man8/pam_permit.8.html)
  can even allow success without interaction.
  [pam_setcred](https://man7.org/linux/man-pages/man3/pam_setcred.3.html)
  manages session credentials without specifying a persistent,
  application-specific key. Retain PAM only as a possible account check.
- The [persistent keyring](https://man7.org/linux/man-pages/man7/persistent-keyring.7.html)
  is per UID and has its own expiry. Keeping state across logout gives
  no guaranteed recovery after reboot or fresh approval per store.
  [fscrypt](https://docs.kernel.org/filesystems/fscrypt.html) protects
  storage at rest. Once unlocked, ordinary access controls govern reads.
- Both Ubuntu images reported systemd 255.4-1ubuntu8.19. Neither listed
  `--user` in `systemd-creds --help`. The [255 credential mechanism](https://www.freedesktop.org/software/systemd/man/255/systemd-creds.html)
  can bind data to a host secret, a TPM or both. The host secret is
  root-only. The [per-user option](https://man7.org/linux/man-pages/man1/systemd-creds.1.html)
  arrived in 256. A user or host binding alone still supplies no fresh
  decision after FVWM-X revokes access.
- [Kernel trusted keys](https://docs.kernel.org/security/keys/trusted-encrypted.html)
  support stored encrypted blobs with a suitable trust source. This is
  a potential component for specific hardware. A usable trust source,
  authorization tied to the requesting consumer and recovery after
  device replacement would each need evidence. No such hardware is assumed.

## FreeBSD

[OpenPAM](https://man.freebsd.org/cgi/man.cgi?query=pam_authenticate&sektion=3)
checks an account under the configured service policy. The
[FreeBSD PAM guide](https://docs.freebsd.org/en/articles/pam/) describes
the application conversation and separate credential and session steps.
The base library links without a ports dependency. The interface supplies
neither a protected desktop prompt nor a durable clipboard key binding.

[GELI](https://github.com/freebsd/freebsd-src/blob/releng/15.1/lib/geom/eli/geli.8)
protects a storage device. An attached volume cannot express this
consumer's revocation while leaving unrelated access intact. The
[TPM driver](https://man.freebsd.org/cgi/man.cgi?query=tpm&sektion=4)
provides a hardware interface. Its presence alone establishes no policy
connecting an OpenPAM decision to one store. Neither qualifies as the
credential provider.

## OpenBSD

[BSD Authentication](https://man.openbsd.org/OpenBSD-8.0/authenticate.3)
offers a yes/no check and challenge-response sessions. The interactive
path uses standard streams. The challenge interface requires a caller
to handle a response. An authentication style is selected under
[login.conf](https://man.openbsd.org/OpenBSD-8.0/login.conf.5).
Neither a success status nor a live authentication session defines
a binding that survives reboot. Do not forward login responses through
the window manager or collect them in the keystore.

[softraid CRYPTO](https://man.openbsd.org/OpenBSD-8.0/softraid.4)
unlocks a volume, with no separate per-consumer approval. The
[OpenBSD 8.0 TPM manual](https://man.openbsd.org/OpenBSD-8.0/tpm.4)
limits that driver to saving device state before suspend. It provides
no documented sealing service for this purpose. The earlier external
application startup result has no bearing on these base APIs.

## Consequences for #74

Keep the optional path unavailable and preserve any saved file. Startup,
capture, desktop unlock and an unavailable provider must never trigger
a prompt or a reset. Keep [#225](https://github.com/gonz0w/fvwm-x/issues/225)
as a separate prerequisite. Do not substitute a local passphrase, use
the offline recovery key for routine unlock, add a privileged helper
or relax the no-third-party rule on the strength of this evaluation.

Before an adapter trial, identify a specific base-system path for both
protected approval and key use. Require a same-client relock test,
independent second-client refusal, cancellation and late-reply rejection,
then cold restart with the intended store. Verify normal credential
changes, interrupted rebinding, optional offline recovery and confirmed
store-specific reset separately. If no such path is available, changing
the credential policy or R1 persistence scope requires an owner decision.
The existing acceptance criteria remain open.

## Reproducing the availability check

Use an empty private scratch directory in a disposable guest. The
following is the exact `qualify.sh` input hashed in the guest records.
Run it with `sh qualify.sh` from that directory. It creates temporary
files including config.h. No project build or login configuration is
needed. On Ubuntu the check reads dynamic library exports and reports
missing headers separately. On BSD the linker must resolve references
to the listed functions. Discard the scratch directory with the guest.

<details>
<summary>Guest script</summary>

```sh
# GPL version 2 or later. Disposable lab only. Never invoke the linked binary.
set -eu
umask 077
ulimit -c 0
export PATH=/usr/bin:/bin:/usr/sbin:/sbin LC_ALL=C
uname -srm
case $(uname -s) in
 Linux)
  sha256sum qualify.sh
  grep PRETTY_NAME /etc/os-release
  dpkg --print-architecture
  dpkg-query -W libpam0g libpam-modules systemd
  if command -v systemd-creds >/dev/null; then
    systemd-creds --version | head -1
    help=$(systemd-creds --help)
    case "$help" in *--user*) echo user-option-present;; *) echo user-option-absent;; esac
  else echo systemd-creds-absent; fi
  p=$(dpkg-query -L libpam0g | grep '/libpam.so.0$')
  test -f "$p"
  nm -D --defined-only "$p" | awk '{split($NF,n,"@");print n[1]}' >exports
  for f in pam_start pam_authenticate pam_acct_mgmt pam_setcred pam_end; do
   grep -x "$f" exports
  done
  if test ! -f /usr/include/security/pam_appl.h; then
   echo headers-absent
   echo inventory-complete
   exit 0
  fi;;
 FreeBSD|OpenBSD) sha256 qualify.sh;;
 *) exit 3;;
esac
cc --version | head -1
echo '#pragma once' >config.h
cat >symbols.c <<'SRC'
/* GPL version 2 or later. Reference symbols without calling them. */
#include "config.h"
#include <sys/types.h>
#define REF(f) static __typeof__(&f) volatile ref_##f = &f
#ifdef __OpenBSD__
#include <login_cap.h>
#include <bsd_auth.h>
REF(auth_userokay);
REF(auth_userchallenge);
REF(auth_userresponse);
REF(auth_approval);
#else
#include <security/pam_appl.h>
REF(pam_start);
REF(pam_authenticate);
REF(pam_acct_mgmt);
REF(pam_setcred);
REF(pam_end);
#endif
int main(void)
{
#ifdef __OpenBSD__
 return !ref_auth_userokay || !ref_auth_userchallenge ||
  !ref_auth_userresponse || !ref_auth_approval;
#else
 return !ref_pam_start || !ref_pam_authenticate || !ref_pam_acct_mgmt ||
  !ref_pam_setcred || !ref_pam_end;
#endif
}
SRC
case $(uname -s) in
 OpenBSD) cc -std=c11 -Wall -Wextra -Werror -o symbols symbols.c; echo bsd-auth-linked;;
 *) cc -std=c11 -Wall -Wextra -Werror -o symbols symbols.c -lpam; echo pam-linked;;
esac
test -s symbols
echo inventory-complete
```

</details>
