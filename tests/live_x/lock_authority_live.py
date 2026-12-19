#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Linux-only failure trial. The driver supplies synthetic verdicts.
No login, passwords, real display, physical input or installed service.
"""
import argparse
import ctypes as C
import hashlib
import json
import os
from pathlib import Path
import secrets
import signal
import socket
import subprocess
import sys
import time

from geometry_transition_live import Client, XEvent
from live_x_harness import HarnessRuntime, start_display_server, wait_for_predicate
from session_locker_live import grabs, release


def deadline():
    return time.monotonic() + 4


class Display:
    def __init__(self, name):
        self.name = name
        self.client = c = Client(name)
        c.create()
        self.window = c.window
        self.marker = secrets.token_hex(16).encode()
        x, d = c.x, c.display
        ptr, win, integer = C.c_void_p, C.c_ulong, C.c_int
        x.XInternAtom.argtypes = [ptr, C.c_char_p, integer]
        x.XInternAtom.restype = win
        x.XChangeProperty.argtypes = [ptr, win, win, win, integer, integer,
            C.c_char_p, integer]
        x.XGetImage.argtypes = [ptr, win, integer, integer, C.c_uint,
            C.c_uint, win, integer]
        x.XGetImage.restype = ptr
        x.XGetPixel.argtypes = [ptr, integer, integer]
        x.XGetPixel.restype = win
        x.XDestroyImage.argtypes = [ptr]
        x.XSetWindowBackground.argtypes = [ptr, win, win]
        x.XClearWindow.argtypes = [ptr, win]
        atom = x.XInternAtom(d, b'_FVWM_AUTHORITY_TRIAL', 0)
        x.XChangeProperty(d, c.root, atom, 31, 8, 0, self.marker, 32)
        x.XSetWindowBackground(d, c.window, 0xEEEEEE)
        x.XClearWindow(d, c.window)
        x.XSelectInput(d, c.window, 1 << 2)  # ButtonPress
        x.XSync(d, 0)
        self.xt = C.CDLL('libXtst.so.6')
        self.xt.XTestFakeMotionEvent.argtypes = [ptr, integer, integer, integer, win]
        self.xt.XTestFakeButtonEvent.argtypes = [ptr, C.c_uint, integer, win]

    def click(self):
        c = self.client
        assert self.xt.XTestFakeMotionEvent(c.display, 0, 150, 150, 0)
        for down in (1, 0):
            assert self.xt.XTestFakeButtonEvent(c.display, 1, down, 0)
        c.x.XSync(c.display, 0)
        return bool(c.x.XCheckTypedWindowEvent(c.display, self.window, 4,
            C.byref(XEvent())))

    def pixel(self, x, y):
        c = self.client
        image = c.x.XGetImage(c.display, c.root, x, y, 1, 1,
            C.c_ulong(-1).value, 2)
        assert image
        try:
            return c.x.XGetPixel(image, 0, 0)
        finally:
            c.x.XDestroyImage(image)

    def covered(self):
        assert grabs(self.client) == (1, 1)
        points = [(0, 0), (799, 0), (0, 599), (799, 599), (150, 150)]
        assert all(self.pixel(x, y) == 0x142130 for x, y in points)
        assert not self.click()
        assert grabs(self.client) == (1, 1)

    def returned(self):
        c = self.client
        wait_for_predicate('both grabs released and original window visible',
            lambda: grabs(c) == (0, 0) and self.pixel(150, 150) == 0xEEEEEE,
            deadline())
        assert c.window == self.window and c.parent(self.window) == c.root
        assert self.click()


class Holder:
    def __init__(self, trial, attempt, fd=None):
        role = 'owner' if fd is None else 'keeper'
        label = '%02d-%s' % (len(trial.results), role)
        self.channel, child = socket.socketpair(type=socket.SOCK_SEQPACKET)
        self.channel.settimeout(3)
        self.attempt = attempt
        with child:
            child.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
            arg = trial.display.name if fd is None else str(fd)
            fds = (child.fileno(),) if fd is None else (child.fileno(), fd)
            self.proc = trial.runtime.start(label, [str(trial.program), role,
                str(child.fileno()), arg, trial.display.marker.decode(),
                attempt.decode()], label + '.log', pass_fds=fds)
        trial.holders.append(self)

    def challenge(self):
        self.channel.sendall(b'Q' + self.attempt)
        message = self.channel.recv(64)
        assert len(message) == 17 and message[:1] == b'C'
        return b'Y' + self.attempt + message[1:]

    def kill(self):
        self.proc.process.kill()
        assert self.proc.wait_until_exit(deadline()) == -signal.SIGKILL

    def park(self):
        wait_for_predicate('verifier evidence rejected', lambda:
            b'parked' in self.proc.log_path.read_bytes(), deadline(), process=self.proc)
        assert self.proc.poll() is None

    def approve(self, response):
        self.channel.sendall(response)
        assert self.channel.recv(8) == b'A'
        assert self.proc.wait_until_exit(deadline()) == 0


class Trial:
    def __init__(self, program, runtime, display):
        self.program, self.runtime, self.display = program, runtime, display
        self.results = []
        self.holders = []

    def run(self, case):
        display = self.display
        display.returned()
        attempt = secrets.token_hex(16).encode()
        if case == 'contention':
            assert grabs(display.client, hold=True) == (0, 0)
            try:
                owner = Holder(self, attempt)
                assert owner.proc.wait_until_exit(deadline()) == 3
                assert not owner.channel.recv(1)
            finally:
                release(display.client)
            display.returned()
            return 'refused'
        owner = Holder(self, attempt)
        message, fds, flags, _ = socket.recv_fds(owner.channel, 8, 1)
        assert message == b'H' and len(fds) == 1 and not flags
        try:
            if case != 'single':
                keeper = Holder(self, attempt, fds[0])
                assert keeper.channel.recv(8) == b'K'
        finally:
            os.close(fds[0])  # No observer copy can keep the connection alive.
        display.covered()
        if case == 'single':
            owner.kill()
            display.returned()
            return 'lost without approval'
        if case == 'normal':
            a, b = owner.challenge(), keeper.challenge()
            assert a != b
            owner.approve(a)
            display.covered()
            keeper.approve(b)
            display.returned()
            self.stale = a
            return 'two approvals and observed return'
        if case == 'keeper-death':
            keeper.kill()
            survivor = owner
        else:
            owner.kill()
            survivor = keeper
        display.covered()
        if case == 'both-dead':
            survivor.kill()
            display.returned()
            return 'lost without approval'
        if case == 'early':
            survivor.channel.sendall(b'Y' + attempt + bytes(16))
        else:
            current = survivor.challenge()
            if case in ('owner-death', 'keeper-death'):
                survivor.approve(current)
                display.returned()
                return 'held after death, fresh approval and observed return'
            if case == 'peer-gone':
                survivor.channel.close()
            elif case == 'other-process':
                # Same uid, inherited endpoint and exact current message.
                fd = survivor.channel.fileno()
                subprocess.run([sys.executable, '-I', '-c',
                    'import os,sys; os.write(int(sys.argv[1]),sys.stdin.buffer.read())',
                    str(fd)], pass_fds=(fd,), input=current, timeout=2, check=True)
            elif case == 'expired':
                pass  # Wait for the bounded verdict interval.
            else:
                bad = {'previous-attempt': self.stale,
                    'wrong-challenge': current[:33] + self.stale[33:],
                    'denied': b'N' + current[1:], 'short': current[:-1],
                    'long': current + b'X'}
                survivor.channel.sendall(bad[case])
        survivor.park()
        display.covered()
        survivor.kill()  # Private server fixture cleanup only.
        display.returned()
        return 'held until fixture teardown'

    def execute(self):
        for case in ('single', 'contention', 'normal', 'owner-death',
                     'keeper-death', 'both-dead', 'early', 'previous-attempt',
                     'wrong-challenge', 'denied', 'short', 'long', 'other-process',
                     'peer-gone', 'expired'):
            try:
                outcome = self.run(case)
                self.results.append(dict(case=case, outcome=outcome))
                print(case, outcome, flush=True)
            finally:
                for holder in self.holders:
                    holder.channel.close()
                self.holders.clear()


if __name__ == '__main__':
    if not __debug__ or 'DISPLAY' in os.environ or os.geteuid() == 0:
        raise RuntimeError('use an unprivileged private guest with assertions')
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('program', type=lambda p: Path(p).resolve(strict=True))
    args = parser.parse_args()
    with HarnessRuntime() as runtime:
        server, display = start_display_server(runtime, 'Xvfb',
            ['Xvfb', '-screen', '0', '800x600x24', '-noreset'], 'x.log', deadline())
        observed = Display(display)
        trial = Trial(args.program, runtime, observed)
        try:
            trial.execute()
        finally:
            observed.client.close()
    print(json.dumps(dict(cases=trial.results, binary_sha256=hashlib.sha256(
        args.program.read_bytes()).hexdigest(), verifier='synthetic', secure_ready=False)))
