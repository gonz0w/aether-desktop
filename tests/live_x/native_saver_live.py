#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Compare an uninstalled saver with server blanking on new private servers.

Linux lab only. No real display, user input, authentication or power tools.
"""
import argparse
import ctypes as C
import hashlib
from pathlib import Path
import secrets
import signal
import time
import traceback

from live_x_harness import (run_required_xrandr, wait_for_authoritative_state,
    wait_for_predicate)
from session_idle_lock_live import SaverInfo
from session_providers_live import operation, outcome, reprobe, run_group


def elapsed(start):
    return round((time.monotonic() - start) * 1000, 3)


def counters(process):
    root = Path('/proc') / str(process.process.pid)
    stats = dict(line.split(':', 1) for line in (root / 'status').read_text().splitlines()
        if ':' in line)
    return dict(rss_kib=int(stats['VmRSS'].split()[0]),
        voluntary=int(stats['voluntary_ctxt_switches']),
        involuntary=int(stats['nonvoluntary_ctxt_switches']),
        scheduled_ns=int((root / 'schedstat').read_text().split()[0]))


class Saver:
    def __init__(self, s):
        self.s = s
        self.root = s.client.root
        self.token = secrets.token_hex(16)
        self.samples = s.evidence['cases']
        self.process = None
        x, d = s.x, s.d
        self.query = C.CDLL('libXss.so.1').XScreenSaverQueryInfo
        self.query.argtypes = [C.c_void_p, C.c_ulong, C.POINTER(SaverInfo)]
        x.XGetScreenSaver.argtypes = [C.c_void_p] + [C.POINTER(C.c_int)] * 4
        x.XSetScreenSaver.argtypes = [C.c_void_p] + [C.c_int] * 4
        x.XResetScreenSaver.argtypes = x.XActivateScreenSaver.argtypes = [C.c_void_p]
        x.XChangeProperty.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong, C.c_ulong,
            C.c_int, C.c_int, C.c_char_p, C.c_int]
        x.XGetImage.argtypes = [C.c_void_p, C.c_ulong, C.c_int, C.c_int,
            C.c_uint, C.c_uint, C.c_ulong, C.c_int]
        x.XGetImage.restype = C.c_void_p
        x.XGetPixel.argtypes = [C.c_void_p, C.c_int, C.c_int]
        x.XGetPixel.restype = C.c_ulong
        x.XDestroyImage.argtypes = [C.c_void_p]
        marker = x.XInternAtom(d, b'_FVWM_SAVER_TRIAL', 0)
        x.XChangeProperty(d, self.root, marker, 31, 8, 0, self.token.encode(), 32)
        x.XSync(d, 0)
        self.original = self.settings()
        self.samples['original'] = self.original

    def settings(self):
        values = [C.c_int() for _ in range(4)]
        self.s.x.XGetScreenSaver(self.s.d, *(C.byref(v) for v in values))
        return [v.value for v in values]

    def restore(self):
        s = self.s
        s.x.XSetScreenSaver(s.d, *self.original)
        s.x.XResetScreenSaver(s.d)
        s.x.XSync(s.d, 0)
        self.samples['restored'] = self.settings()
        assert self.samples['restored'] == self.original

    def read(self):
        info = SaverInfo()
        assert self.query(self.s.d, self.root, C.byref(info))
        return info

    def wait(self, label, predicate):
        return wait_for_predicate(label, predicate, time.monotonic() + 6,
            process=self.process or self.s.process)

    def launch(self, label, token):
        env = self.s.runtime.environment()
        env.pop('DISPLAY', None)
        return self.s.runtime.start(label, [str(self.s.options.saver),
            self.s.display, token], label + '.log', env)

    def start(self):
        wrong = self.launch('unmarked', '0' * 32)
        assert wrong.wait_until_exit(time.monotonic() + 4) == 2
        start = time.monotonic()
        self.process = self.launch('native', self.token)
        self.wait('saver claimed root', lambda:
            'ready roots=1' in self.process.log_path.read_text())
        self.samples['ready_ms'] = elapsed(start)
        other = self.launch('competitor', self.token)
        assert other.wait_until_exit(time.monotonic() + 4) == 3
        assert 'error=10' in other.log_path.read_text()  # BadAccess
        self.samples['competitor'] = 'BadAccess'
        assert self.settings() == self.original

    def pixels(self, rects):
        x, d = self.s.x, self.s.d
        values = []
        for left, top, w, h in rects:
            for dx, dy in [(0, 0), (w-1, 0), (0, h-1), (w-1, h-1), (w//2, h//2)]:
                image = x.XGetImage(d, self.root, left + dx, top + dy,
                    1, 1, C.c_ulong(-1).value, 2)
                assert image
                try:
                    values.append(x.XGetPixel(image, 0, 0))
                finally:
                    x.XDestroyImage(image)
        return values

    def coverage(self, width, height, rects):
        misses = 0

        def covered():
            nonlocal misses
            info = self.read()
            assert info.state == 1 and info.kind == 2, (info.state, info.kind)
            attrs = self.s.attrs(info.window)
            diagnostic = dict(mapped=attrs.map_state if attrs else None)
            if attrs and attrs.map_state == 2:
                assert attrs.override_redirect, 'saver redirected to window manager'
                actual = [attrs.x, attrs.y, attrs.width, attrs.height]
                diagnostic['geometry'] = actual
                if actual == [0, 0, width, height]:
                    values = self.pixels(rects)
                    diagnostic['pixels'] = [hex(v) for v in values]
                    if set(values) == {0x142130}:
                        return dict(rect=actual, override=True, pixel='142130', points=len(values),
                            incomplete_samples=misses)
            if not misses:
                self.samples.setdefault('first_misses', []).append(diagnostic)
            misses += 1

        return self.wait('external saver geometry and fill', covered)

    def wake(self, x):
        start = time.monotonic()
        self.s.pointer.motion(x, 333)
        self.wait('motion stopped saver', lambda: self.read().state == 0)
        return elapsed(start)

    def idle(self, name):
        s = self.s
        sample = self.samples[name] = {}
        s.pointer.motion(91, 201)
        s.x.XResetScreenSaver(s.d)
        assert self.read().state == 0
        start = time.monotonic()
        s.x.XSetScreenSaver(s.d, 1, 0, 1, 1)
        try:
            def active():
                info = self.read()
                return info if info.state == 1 and info.idle >= 1000 else None

            info = self.wait('real one-second idle', active)
            sample.update(activation_ms=elapsed(start), idle_ms=info.idle, kind=info.kind)
            assert (info.kind == 2) == bool(self.process)
            if self.process:
                sample['coverage'] = self.coverage(1440, 1000, [(0, 0, 1440, 1000)])
                self.wait('idle event', lambda:
                    'state=1 kind=2 forced=0' in self.process.log_path.read_text())
                sample['before'] = counters(self.process)
            time.sleep(.5)
            if self.process:
                sample['after'] = counters(self.process)
                sample['settled'] = self.coverage(1440, 1000, [(0, 0, 1440, 1000)])
            assert self.read().state == 1 and self.settings() == [1, 0, 1, 1]
            sample['wake_ms'] = self.wake(109)
        finally:
            self.restore()

    def force(self):
        start = time.monotonic()
        self.s.x.XActivateScreenSaver(self.s.d)
        info = self.read()
        assert info.state == 1 and (info.kind == 2) == bool(self.process)
        result = dict(kind=info.kind, activation_ms=elapsed(start))
        if self.process:
            self.wait('forced event', lambda:
                'state=1 kind=2 forced=1' in self.process.log_path.read_text())
        return result

    def retire(self):
        assert self.read().state == 1 and self.process.poll() is None
        self.process.process.kill()
        assert self.process.wait_until_exit(time.monotonic() + 4) == -signal.SIGKILL
        self.process = None
        self.wait('renderer gone', lambda: self.read().kind != 2)
        info = self.read()
        self.samples['after_death'] = dict(state=info.state, kind=info.kind)
        self.wake(205)
        assert self.settings() == self.original


def exercise_idle(s, tools, saver):
    initial = reprobe(s)['locker']
    assert initial['state'] == 'installed' and initial['provider'] == 'xlock'
    saver.idle('server')
    control = saver.samples['server_forced'] = saver.force()
    control['wake_ms'] = saver.wake(151)
    saver.start()
    saver.idle('native')
    sample = saver.samples['native_forced'] = saver.force()
    sample['coverage'] = saver.coverage(1440, 1000, [(0, 0, 1440, 1000)])
    assert operation(s, 'power-status')['operation']['state'] == 'completed'
    assert s.status()['locker'] == initial
    assert outcome(operation(s, 'suspend')) == 'unavailable'
    assert not tools.starts('xlock', 'slock') and not tools.powers()
    assert saver.read().state == 1
    manual = operation(s, 'lock')
    assert outcome(manual) == 'started', manual
    child = manual['operation']['result']['locker']
    assert child['state'] == 'running' and not child['secure_ready']
    assert child['generation'] != initial['generation']
    saver.wait('manual fixture', lambda: tools.starts('xlock'))
    sample['wake_ms'] = saver.wake(163)
    assert operation(s, 'power-status')['operation']['state'] == 'completed'
    assert s.status()['locker'] == child
    saver.samples['manual'] = child
    saver.force()
    saver.retire()
    assert operation(s, 'power-status')['operation']['state'] == 'completed'
    assert s.status()['locker'] == child
    assert len(tools.starts('xlock', 'slock')) == 1
    assert outcome(operation(s, 'suspend')) == 'unavailable'


def exercise_layout(s, tools, saver):
    initial = reprobe(s)['locker']
    saver.start()
    saver.samples['forced'] = saver.force()
    setup = s.evidence['topology']

    def layout(label, primary, args):
        start = time.monotonic()
        if args:
            run_required_xrandr(s.runtime, s.display, args, label, setup['operations'])
        outputs = {'DUMMY0': (0, 0, 1920, 1080)}
        if label in ('extend', 'primary'):
            outputs['DUMMY1'] = (1920, 0, 1280, 1024)
        width = sum(rect[2] for rect in outputs.values())

        def matches(state):
            monitors = state['monitors']
            return (state['root']['width'] == width and state['root']['height'] == 1080
                and {k: (m['x'], m['y'], m['width'], m['height'])
                    for k, m in monitors.items()} == outputs
                and {k for k, m in monitors.items() if m['primary']} == {primary})

        state = wait_for_authoritative_state(s.runtime, s.display, label,
            matches, time.monotonic() + 6, label)
        sample = saver.coverage(width, 1080, outputs.values())
        sample.update(label=label, monitors=state['monitors'], observed_ms=elapsed(start))
        time.sleep(.25)
        sample['settled'] = saver.coverage(width, 1080, outputs.values())
        setup['samples'].append(sample)

    layout('initial', 'DUMMY0', [])
    layout('extend', 'DUMMY0', ['--output', 'DUMMY1', '--mode', '1280x1024',
        '--pos', '1920x0', '--fb', '3200x1080'])
    layout('primary', 'DUMMY1', ['--output', 'DUMMY1', '--primary'])
    layout('remove', 'DUMMY0', ['--output', 'DUMMY1', '--off', '--output',
        'DUMMY0', '--primary', '--fb', '1920x1080'])
    saver.retire()
    assert operation(s, 'power-status')['operation']['state'] == 'completed'
    assert s.status()['locker'] == initial and not tools.starts('xlock', 'slock')


def exercise(s, tools):
    paths = [s.options.saver, s.options.session, s.options.fvwm, s.options.desktop,
        s.options.mfl, Path(__file__), Path(__file__).with_name('session_providers_live.py')]
    s.evidence['inputs'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    saver = Saver(s)
    try:
        if s.options.topology:
            exercise_layout(s, tools, saver)
        else:
            exercise_idle(s, tools, saver)
        assert not tools.powers()
    except Exception:
        traceback.print_exc()
        raise
    finally:
        saver.restore()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enabled assertions required')
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--topology', action='store_true')
    for name in ('saver', 'session', 'fvwm', 'modules-dir', 'data-root', 'artifacts-dir'):
        parser.add_argument('--' + name, type=lambda p: Path(p).resolve(), required=True)
    args = parser.parse_args()
    args.mfl = args.modules_dir / 'FvwmMFL'
    args.desktop = args.modules_dir / 'FvwmDesktop'
    args.form = args.modules_dir / 'FvwmForm'
    args.artifacts_dir.mkdir(parents=True, exist_ok=False)
    result = run_group(args, args.artifacts_dir, 'saver', exercise,
        topology=args.topology)
    assert result['status'] == 'passed', result
