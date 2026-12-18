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
INTERACTIVE = ('desktop', 'guard', 'getty', 'login', 'wm-dead',
               'clients-dead', 'server-dead', 'retry-getty', 'retry-login',
               'confirmed', 'signed-out')
RETURN = ('desktop', 'guard', 'reject', 'denied', 'submit', 'stopped',
          'restored', 'resumed', 'last-guard', 'interrupted')
STRAND = ('desktop', 'guard', 'lost-guard', 'reject', 'denied', 'submit',
          'lost-destination', 'refused', 'restored', 'resumed',
          'last-guard', 'replaced')
ANCHOR = ('desktop', 'guard', 'stopped', 'refused', 'restored', 'resumed',
          'last-guard', 'replaced')
LOSS = (*ANCHOR[:-1], 'last-receiver', 'no-receivers')


TAKEOVER = (*LOSS[:2], 'lost-destination', *LOSS[2:4], 'routing-changed',
            'guard-changed', 'account-changed', *LOSS[4:])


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


def tablet(stream):
    # Two positions prevent an unchanged absolute coordinate from
    # satisfying the motion control. Use the same sequence on both VTs.
    for position in (8192, 12288):
        events = [dict(type='abs', data=dict(axis=axis, value=position))
                  for axis in ('x', 'y')]
        execute(stream, 'input-send-event', events=events)
        time.sleep(.1)
    for down in (True, False):
        button = dict(type='btn', data=dict(down=down, button='left'))
        execute(stream, 'input-send-event', events=[button])
        time.sleep(.1)


def sample(stream, folder, index, label, stages):
    if stages in (RETURN, STRAND) and label in ('reject', 'submit'):
        # No framebuffer access at either hidden prompt. The positive
        # transaction needs the guest-only response and a USB Return.
        tablet(stream)
        for key in (('x', 'ret') if label == 'reject' else ('ret',)):
            execute(stream, 'send-key', keys=[dict(type='qcode', data=key)],
                    **{'hold-time': 40})
            time.sleep(.12)
        return dict(stage=label, tablet=True, usb_return=True)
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
    devices = stages is INTERACTIVE and label in ('desktop', 'guard')
    if stages in (RETURN, STRAND, ANCHOR, LOSS, TAKEOVER):
        if label == 'desktop':
            valid = count >= 150000 and not alternate
        elif label in ('restored', 'resumed'):
            valid = alternate >= 150000 and not count
        else:
            valid = not (count or alternate)
        if not valid:
            raise RuntimeError(f'{label} marker counts {count}, {alternate}')
        devices = label in ('desktop', 'guard', 'stopped', 'resumed',
                            'last-guard', 'interrupted', 'lost-guard',
                            'lost-destination', 'refused', 'replaced',
                            'last-receiver', 'no-receivers', 'routing-changed',
                            'guard-changed', 'account-changed')
    if stages is INTERACTIVE:
        if label == 'desktop' and not count:
            raise RuntimeError('no managed desktop marker')
        if label != 'desktop' and (count or alternate):
            raise RuntimeError('desktop marker on guarded terminal')
    shift = devices or index == 0 or (stages is STAGES and index <= 3)
    if shift:
        execute(stream, 'send-key', keys=[dict(type='qcode', data='shift')],
                **{'hold-time': 60})
        time.sleep(.2)
    if devices:
        tablet(stream)
    username = label in ('getty', 'retry-getty')
    confirm = stages is INTERACTIVE and label == 'confirmed'
    if username or confirm:
        if count or alternate:
            raise RuntimeError('desktop marker at console prompt')
        # Only public test input. No password enters the monitor.
        for key in (*('seat225' if username else 'y'), 'ret'):
            execute(stream, 'send-key', keys=[dict(type='qcode', data=key)],
                    **{'hold-time': 40})
            time.sleep(.12)
    row = dict(stage=label, marker_pixels=count, alternate_pixels=alternate,
               shift=shift, username=username,
               rgb_sha256=hashlib.sha256(pixels).hexdigest())
    if stages in (INTERACTIVE, RETURN, STRAND, ANCHOR, LOSS, TAKEOVER):
        row.update(tablet=devices, confirm=confirm)
    return row


def observe(monitor, output, command, stages):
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
                                 stages)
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
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--recovery', dest='stages', action='store_const',
                      const=RECOVERY)
    mode.add_argument('--interactive', dest='stages', action='store_const',
                      const=INTERACTIVE)
    mode.add_argument('--return-test', dest='stages', action='store_const',
                      const=RETURN)
    mode.add_argument('--strand-test', dest='stages', action='store_const',
                      const=STRAND)
    mode.add_argument('--anchor-test', dest='stages', action='store_const',
                      const=ANCHOR)
    mode.add_argument('--loss-test', dest='stages', action='store_const',
                      const=LOSS)
    mode.add_argument('--takeover-test', dest='stages', action='store_const',
                      const=TAKEOVER)
    parser.add_argument('monitor', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('command', nargs='+')
    args = parser.parse_args()
    observe(args.monitor.absolute(), args.output, args.command,
            args.stages or STAGES)
