#!/bin/sh
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
# Run only from a private disposable graphical overlay via the host driver.
set -eu
umask 077
ulimit -c 0
export LC_ALL=C PATH=/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin
test "$(id -u)" = 0
test "$(uname -s)" = FreeBSD
test "$(uname -m)" = arm64
case "$(uname -r)" in 15.1-RELEASE*) ;; *) exit 1 ;; esac
test "$#" = 1
case "$1" in
    --disposable-xorg) ;;
    --disposable-recovery)
        test "$(pwd -P)" = "/root/r1-guard-recovery-20261217/$(basename "$PWD")"
        sha256 /usr/libexec/getty /usr/bin/login /etc/pam.d/login /etc/gettytab
        ;;
    *) exit 1 ;;
esac
test -n "${SSH_CONNECTION:-}"
test -z "${DISPLAY:-}"
test -f ../b/fvwm3
test -n "${SSH_TTY:-}" && exit 1
test "$(stat -f %u .)" = 0
test ! -e /tmp/.X98-lock && test ! -e /tmp/.X11-unix/X98 || exit 1
dmesg | grep -q 'QEMU QEMU USB Keyboard'
dmesg | grep -q 'VT(efifb): resolution 800x600'
ps -axo comm=,tty= >processes
if grep -Eq '(^X(org)?[[:space:]]|[[:space:]](tty)?v[89]$)' processes; then
    echo 'Existing X server or occupied terminal'
    exit 1
fi
for vt in /dev/ttyv8 /dev/ttyv9; do
    test -c "$vt"
    fstat "$vt" >holders
    test "$(wc -l <holders)" -eq 1 || { echo "Busy $vt"; exit 1; }
done
if id seat225 >/dev/null 2>&1; then exit 1; fi
uname -srm
sha256 freebsd_seat_trial.c freebsd_seat_client.c freebsd_seat_graphics.sh
sha256 /etc/pam.d/system /usr/lib/pam_unix.so ../b/fvwm3
echo '#pragma once' >config.h
cc -I. -std=c11 -Wall -Wextra -Werror -O2 freebsd_seat_trial.c -lpam -o trial
cc -I. -I/usr/local/include -std=c11 -Wall -Wextra -Werror -O2 \
    freebsd_seat_client.c -L/usr/local/lib -lX11 -lXtst -o client
sha256 trial client
work=$(mktemp -d /tmp/seat225.XXXXXXXX)
install -m 555 trial client ../b/fvwm3 "$work/"
pw useradd seat225 -g nobody -d /nonexistent -s /usr/sbin/nologin -w no
cleanup() {
    pw userdel seat225 || exit 1
    if id seat225 >/dev/null 2>&1; then exit 1; fi
    echo 'account removed'
    if test -f "$work/Xorg.log"; then
        grep -E 'using VT number|Shadow Framebuffer|No input driver specified|Loading .*/(scfb|libinput|kbd|mouse|evdev)_drv|\(EE\)' \
            "$work/Xorg.log" | head -30
    fi
}
trap cleanup EXIT
chmod 600 /dev/ttyv9
chmod 711 "$work"
cd "$work"
export HOME="$work/home" XAUTHORITY="$work/authority"
export SEAT_XLOG="$work/Xorg.log"
mkdir "$HOME"
python3 - <<'PY'
import os, secrets, struct
with open(os.environ['XAUTHORITY'], 'xb') as out:
    out.write(b'\xff\xff')
    for field in (b'', b'98', b'MIT-MAGIC-COOKIE-1', secrets.token_bytes(16)):
        out.write(struct.pack('!H', len(field)) + field)
PY
chown seat225 "$HOME" "$XAUTHORITY"
timeout 155 ./trial "$1"
ps -axo comm= >after
if grep -Eq '^(fvwm3|client|Xorg)$' after; then exit 1; fi
echo 'no graphical processes remain'
if test "$1" = --disposable-recovery; then
    fstat /dev/ttyv9 >holders
    test "$(wc -l <holders)" -eq 1
    echo 'guard terminal has no open handles'
fi
