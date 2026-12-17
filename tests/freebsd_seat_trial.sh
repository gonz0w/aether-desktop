#!/bin/sh
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
# Only the project runner's fresh, disposable FreeBSD ARM64 guest.
set -eu
umask 077
ulimit -c 0
export LC_ALL=C PATH=/usr/bin:/bin:/usr/sbin:/sbin
test "$(pwd -P)" = /root/fvwm-ci/source
test "$(id -u)" = 0
test "$(uname -s)" = FreeBSD
test "$(uname -m)" = arm64
case "$(uname -r)" in 15.1-RELEASE*) ;; *) exit 1 ;; esac
dmesg | grep -q 'QEMU QEMU USB Keyboard'
dmesg | grep -q 'VT(efifb): resolution 800x600'
test -n "${SSH_CONNECTION:-}"
test -z "${DISPLAY:-}"
mkdir builddir-bsd
exec >builddir-bsd/seat.log 2>&1
uname -srm
cc --version | head -1
sha256 freebsd_seat_trial.c /etc/pam.d/system /usr/lib/pam_unix.so
echo '#pragma once' >config.h
cc -I. -std=c11 -O2 -Wall -Wextra -Werror freebsd_seat_trial.c -lpam -o trial
sha256 trial
wc -c trial
ps -axo comm=,tty= >processes
if grep -Eq '(^X(org)?[[:space:]]|[[:space:]](tty)?v[89]$)' processes; then
    echo 'Existing X server or occupied test terminal'
    exit 1
fi
for vt in /dev/ttyv8 /dev/ttyv9; do
    test -c "$vt"
    fstat "$vt" >holders
    test "$(wc -l <holders)" -eq 1 || { echo "Busy $vt"; exit 1; }
done
if id seat225 >/dev/null 2>&1; then exit 1; fi
pw useradd seat225 -g nobody -d /nonexistent -s /usr/sbin/nologin -w no
cleanup() {
    pw userdel seat225 || exit 1
    if id seat225 >/dev/null 2>&1; then exit 1; fi
    echo 'account removed'
}
trap cleanup EXIT
chmod 600 /dev/ttyv9
timeout 50 ./trial --disposable-freebsd-arm64
