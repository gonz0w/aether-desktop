# Credential providers for the saved clipboard

December 16, 2026 · [#74](https://github.com/gonz0w/fvwm-x/issues/74) ·
[KEYSTORE-01](../decisions/KEYSTORE-01-2026-12-16.md#credentials-and-recovery)

**No provider qualifies on documentation alone.** The later
[KeePassXC trial](VERIFICATION-2026-12-16-KEEPASSXC.md) ruled out the
tested default confirmation flow. The first candidate offered both a
selectable group and an approval dialog. The decisive
question is whether the same running client gets fresh authorization
after FVWM-X relocks while the provider stays open. Keep a dedicated
KWallet as a second candidate. Do not enable persistence on the strength
of a successful lookup, an unlocked login keyring or a package listing.

This is a source and packaging review against FVWM-X `d30e06a96`.
No service was started or reconfigured. No credentials, user data, VMs
or live accounts were used. No adapter, dependency or provider is adopted.

## What each target offers

Use the [project baselines](../SUPPORT.md). Each row covers AMD64 and
ARM64 (also called aarch64). Package and ports links are moving indexes.
They do not identify the configuration of an installed machine.

| Target | Evidence for the two architectures | Remaining gap |
| --- | --- | --- |
| Linux, Ubuntu 24.04 | Noble lists [GNOME Keyring](https://packages.ubuntu.com/en/noble/gnome-keyring), [KeePassXC](https://packages.ubuntu.com/en/noble/keepassxc) and [KWallet KF5 binaries](https://packages.ubuntu.com/en/noble/libs/libkf5wallet-bin) for both. | Verify the actual build options and owner of the session service. Check KF5 independently of the KF6 documentation. |
| FreeBSD 15.1 | The FreeBSD 15 ABI indexes list [GNOME Keyring](https://www.freshports.org/security/gnome-keyring/), [KeePassXC](https://www.freshports.org/security/keepassxc) and [KWallet KF6](https://www.freshports.org/sysutils/kf6-kwallet/) for both. The [KeePassXC port](https://raw.githubusercontent.com/freebsd/freebsd-ports/main/security/keepassxc/Makefile) lists FDOSECRETS among its default options. | Verify the selected 15.1 repository, package options, session bus and provider configuration on each guest. |
| OpenBSD 8.0 | The [GNOME Keyring](https://openports.pl/path/x11/gnome/keyring) and [KWallet KF6](https://openports.pl/path/devel/kf6/kwallet) ports list both architectures. The [KeePassXC port](https://raw.githubusercontent.com/openbsd/ports/master/security/keepassxc/Makefile) requests Secret Service support. | The 8.0 binary indexes for both architectures were unavailable during this review. Verify release packages and actual feature flags before testing. |

The [subsequent synthetic trial](VERIFICATION-2026-12-16-KEYSTORE-TRIAL.md)
found no configured provider on the initial images. The KeePassXC
trial used separate, provisioned guests. The guide covers 2.8.0. The Noble listing
and FreeBSD port reviewed here use 2.7.x. Check installed behavior
before relying on the guide. Evaluate KeePassXC only in its role as
an existing desktop Secret Service. Never open a password database
directly or require a password manager for FVWM-X.

## Which access policies fit?

The [Secret Service specification](https://specifications.freedesktop.org/secret-service/latest-single/)
permits unlocking without a prompt, leaves access control to providers
and allows public lookup attributes. Its session is tied to a bus
connection. A successful call gives no proof of a new user decision.
Require an authenticated provider identity, a fresh grant for this
store and a reviewed path for provider material. Keep clipboard contents,
working keys, file paths and descriptive item data out of the provider.
Never substitute a locally invented password when a provider fails.

| Candidate | What the documentation establishes | Disposition for #74 |
| --- | --- | --- |
| KeePassXC as the existing Secret Service | The [user guide](https://keepassxc.org/docs/KeePassXC_UserGuide) describes an exposed group including its descendants, optional confirmation and the effect of a new client process on prompting. Only one service owns the bus name at a time. | The default approval was reusable after local revocation in the completed trials. A prompt from a new command-line client cannot prove this. Never displace another provider. |
| KWallet | [KDE access control](https://docs.kde.org/trunk_kf6/en/kwalletmanager/kwalletmanager/wallet-access-control.html) describes application policies and wallet-wide access. | Exclude shared wallets. Test a dedicated wallet only if the installed API can require fresh approval. Check the native interface and any Secret Service bridge separately. |
| GNOME Keyring | The [GNOME security FAQ](https://wiki.gnome.org/Projects/GnomeKeyring/SecurityFAQ) describes login unlock and same-user access to unlocked secrets. | Reject the ordinary login collection as the sole authorization mechanism. A separate collection still needs evidence of caller isolation and fresh approval. |

Login authentication alone cannot supply the persistent binding and
recovery contract. [Linux PAM](https://man7.org/linux/man-pages/man3/pam_authenticate.3.html),
[FreeBSD PAM](https://man.freebsd.org/cgi/man.cgi?query=pam_authenticate&sektion=3)
and [OpenBSD BSD Authentication](https://man.openbsd.org/authenticate.3)
check user credentials. Do not collect login passwords in FVWM-X.
Linux's [persistent keyring](https://man7.org/linux/man-pages/man7/persistent-keyring.7.html)
has a separate expiration timer. It cannot by itself guarantee availability
through the user's chosen saved lifetime.

## Smallest useful trial

Use the existing [optional session bus boundary](../../INSTALL.md#optional-session-bus-services-and-accessibility).
The [current helper](../../bin/session_bus.c) is no evidence of protected
secret transport. Keep the default bus-free build and login path working.
Use an isolated test session with synthetic records. Record exact package,
build options, provider identity, bus owner and architecture for each run.

1. With the provider absent, prove that ordinary history works and storage
   refuses without prompting, overwriting the file or starting a daemon.
2. With the provider open, request a saved operation explicitly. Validate
   the requesting consumer, store, current session and allowed operation.
   Deny a second synthetic consumer. Verify cancellation leaves no grant.
3. Revoke while approval is pending. Reject the delayed result. Without
   restarting the client or locking unrelated wallets, verify desktop
   unlock alone does nothing. The next explicit request must obtain a
   fresh grant. Repeat with provider loss and replacement of the bus owner.
   Stop this candidate if cached access cannot be distinguished from a
   fresh grant or if another client can recover its protected material.
4. Require the current credential for a normal change. Exercise enrollment
   with and without offline recovery, interrupted rebinding, loss of both
   credentials and confirmed reset of the intended store only. The provider
   cannot override [expiry or disable choices](../decisions/CLIPBOARD-PERSISTENCE-2026-12-16.md#saved-item-retention).
5. Before adoption, account for every provider and transport copy, locking,
   cleanup and process boundary. Compare repeated startup, first access,
   reauthorization, CPU, RSS and idle cost with the service absent and
   already running. Separate client, daemon, toolkit, build, transitive
   and installed costs. Keep the [storage comparison](../decisions/CLIPBOARD-PERSISTENCE-2026-12-16.md#what-to-compare-before-selecting-a-backend)
   and [#225](https://github.com/gonz0w/fvwm-x/issues/225) gates open.
