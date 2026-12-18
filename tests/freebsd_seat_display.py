#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Observe a disposable FreeBSD seat trial over its private QEMU monitor.

Run the guest script through a separate SSH command. Only synthetic frames
from this fixture are expected. Keep counts and hashes instead of images.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time


STAGES = ('desktop', 'guard', 'before-clear', 'returned', 'returned-settled',
          'returned-redrawn', 'after-switch', 'switch-redrawn', 'after-clear',
          'activation-after-clear', 'activation-redrawn', 'last-guard',
          'wm-dead', 'clients-dead', 'server-dead')
RECOVERY = ('desktop', 'guard', 'denied', 'authenticated', 'authority-dead',
            'wm-dead', 'clients-dead', 'server-dead', 'getty', 'login',
            'login-dead', 'retry-getty', 'retry-login', 'fresh-session')


def reply(stream):
    for _ in range(32):
        message = json.loads(stream.readline(65536))
        if 'event' not in message:
            return message
    raise RuntimeError('QEMU event limit')


def execute(stream, name, **args):
    request = dict(execute=name, arguments=args)
    stream.write(json.dumps(request).encode() + b'\n')
    stream.flush()
    result = reply(stream)
    if 'return' not in result:
        raise RuntimeError(result)


def sample(stream, folder, index, label, recovery):
    # Address a fixed private file. Never use a guest path or command.
    frame = folder / 'frame.ppm'
    time.sleep(1 if label == 'returned-settled' else .35)
    execute(stream, 'screendump', filename=str(frame))
    with frame.open('rb') as f:
        if f.readline(8) != b'P6\n' or f.readline(32) != b'800 600\n' or \
                f.readline(8) != b'255\n':
            raise RuntimeError('unexpected framebuffer format')
        pixels = f.read(800 * 600 * 3 + 1)
    frame.unlink()
    if len(pixels) != 800 * 600 * 3:
        raise RuntimeError('unexpected framebuffer length')
    # Count aligned RGB pixels in the managed window's distinctive color.
    count = sum(pixels[i:i+3] == b'\xe1\x38\xb0' for i in range(0, len(pixels), 3))
    alternate = sum(pixels[i:i+3] == b'\x35\xc1\xcf'
                    for i in range(0, len(pixels), 3))
    shift = index == 0 or (not recovery and index <= 3)
    if shift:
        execute(stream, 'send-key', keys=[dict(type='qcode', data='shift')],
                **{'hold-time': 60})
        time.sleep(.2)
    username = recovery and label in ('getty', 'retry-getty')
    if username:
        if count or alternate:
            raise RuntimeError('desktop marker at console prompt')
        # Only the public fixture username, after the guest has verified
        # the foreground getty. No password enters the monitor.
        for key in (*'seat225', 'ret'):
            execute(stream, 'send-key', keys=[dict(type='qcode', data=key)],
                    **{'hold-time': 40})
            time.sleep(.12)
    return dict(stage=label, marker_pixels=count, alternate_pixels=alternate,
                shift=shift, username=username,
                rgb_sha256=hashlib.sha256(pixels).hexdigest())


def observe(monitor, output, command, recovery):
    stages = RECOVERY if recovery else STAGES
    if not monitor.is_socket() or monitor.stat().st_uid != os.getuid() or \
            monitor.parent.stat().st_mode & 0o077:
        raise RuntimeError('need an owned monitor in a private directory')
    with socket.socket(socket.AF_UNIX) as sock, \
            tempfile.TemporaryDirectory(dir=monitor.parent) as tmp, \
            output.open('x') as results:
        sock.settimeout(4)
        sock.connect(str(monitor))
        with sock.makefile('rwb') as stream:
            if 'QMP' not in reply(stream):
                raise RuntimeError('no QMP greeting')
            execute(stream, 'qmp_capabilities')
            child = subprocess.Popen(command, stdin=subprocess.PIPE,
                stdout=subprocess.PIPE)
            index = 0
            try:
                while line := child.stdout.readline(4096):
                    print(line.decode().rstrip(), flush=True)
                    if not line.startswith(b'sample '):
                        continue
                    if index >= len(stages) or line != (
                            'sample ' + stages[index] + '\n').encode():
                        raise RuntimeError('unexpected sample barrier')
                    row = sample(stream, Path(tmp), index, stages[index],
                                 recovery)
                    print(json.dumps(row), file=results, flush=True)
                    index += 1
                    child.stdin.write(b'+')
                    child.stdin.flush()
                if child.wait(timeout=10) or index != len(stages):
                    raise RuntimeError('incomplete guest run')
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=5)
                child.stdin.close()
                child.stdout.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--recovery', action='store_true')
    parser.add_argument('monitor', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('command', nargs='+')
    args = parser.parse_args()
    observe(args.monitor.absolute(), args.output, args.command, args.recovery)
