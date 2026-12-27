#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Observe idle saver activation and manual Lock in an owned Xvfb session.

Requires the test guest's libXss. run_group creates the display and supplies
only harmless private locker and power fixtures. Never accept a live display.
"""
import argparse
import ctypes as C
import ctypes.util
import hashlib
from pathlib import Path
import time

from legacy_property_live import Event
from live_x_harness import wait_for_predicate
from session_providers_live import operation, outcome, reprobe, run_group
from session_services_live import dismiss_panel


class SaverInfo(C.Structure):
    _fields_ = [('window', C.c_ulong), ('state', C.c_int), ('kind', C.c_int),
        ('til_or_since', C.c_ulong), ('idle', C.c_ulong), ('event_mask', C.c_ulong)]


def observe_idle(s, tools):
    library = ctypes.util.find_library('Xss')
    if not library:
        raise RuntimeError('libXss is required for the idle observation')
    query = C.CDLL(library).XScreenSaverQueryInfo
    query.argtypes = [C.c_void_p, C.c_ulong, C.POINTER(SaverInfo)]
    query.restype = C.c_int
    s.x.XGetScreenSaver.argtypes = [C.c_void_p] + [C.POINTER(C.c_int)] * 4
    s.x.XSetScreenSaver.argtypes = [C.c_void_p] + [C.c_int] * 4
    s.x.XResetScreenSaver.argtypes = [C.c_void_p]
    s.evidence['inputs'] = {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (s.options.session, s.options.fvwm, s.options.desktop,
            s.options.mfl, Path(__file__).resolve())}

    locker = reprobe(s)['locker']
    assert locker['state'] == 'installed' and locker['provider'] == 'xlock', locker
    assert not locker['secure_ready'] and not tools.starts('xlock', 'slock')
    samples = s.evidence['cases']['idle'] = {}

    def read_saver():
        info = SaverInfo()
        assert query(s.d, s.client.root, C.byref(info)), 'screen saver query failed'
        return dict(state=info.state, kind=info.kind, idle_ms=info.idle,
            til_or_since_ms=info.til_or_since)

    def activated():
        observed = read_saver()
        if observed['state'] == 1 and observed['idle_ms'] >= 1000:
            return observed

    def unchanged():
        request = operation(s, 'power-status')
        assert request['operation']['state'] == 'completed', request
        current = s.status()['locker']
        assert current == locker, current
        assert not tools.starts('xlock', 'slock') and not tools.powers()
        return current

    original = [C.c_int() for _ in range(4)]
    s.x.XGetScreenSaver(s.d, *(C.byref(item) for item in original))
    try:
        # Wait for a genuine server timeout. Never force the saver on.
        s.x.XResetScreenSaver(s.d)
        samples['before'] = read_saver()
        assert samples['before']['state'] == 0, samples
        s.x.XSetScreenSaver(s.d, 1, 0, 1, 1)
        samples['active'] = wait_for_predicate('idle saver activation',
            activated, time.monotonic() + 8, process=s.process)
        samples['during'] = unchanged()
        assert read_saver()['state'] == 1
    finally:
        s.x.XSetScreenSaver(s.d, *(item.value for item in original))
        s.x.XResetScreenSaver(s.d)
        s.x.XSync(s.d, 0)
    samples['reset'] = read_saver()
    assert samples['reset']['state'] == 0, samples
    samples['after'] = unchanged()
    refusal = operation(s, 'suspend')
    assert outcome(refusal) == 'unavailable', refusal
    assert not tools.powers() and not tools.starts('xlock', 'slock')
    samples['suspend'] = outcome(refusal)

    # A working manual request is the positive control for the launch log.
    manual = operation(s, 'lock')
    assert outcome(manual) == 'started', manual
    child = manual['operation']['result']['locker']
    assert child['state'] == 'running' and child['provider'] == 'xlock', child
    assert child['generation'] != locker['generation'] and not child['secure_ready']
    wait_for_predicate('manual fixture launch', lambda: tools.starts('xlock'),
        time.monotonic() + 5, process=s.process)
    assert len(tools.starts('xlock', 'slock')) == 1 and not tools.powers()
    samples['manual'] = child
    observe_retry(s, tools, child)


def observe_retry(s, tools, child):
    # The fixture has already recorded its start. Move both names out of
    # the private PATH while that same foreground child waits for release.
    for name in ('xlock', 'slock'):
        (tools.bin / name).rename(tools.root / name)
    assert reprobe(s)['locker'] == child
    assert outcome(operation(s, 'lock')) == 'busy'
    tools.release_and_observe_exit()

    def observed_exit():
        assert operation(s, 'power-status')['operation']['state'] == 'completed'
        locker = s.status()['locker']
        assert locker['generation'] == child['generation'], locker
        return locker if locker['state'] == 'exited' else None

    exited = wait_for_predicate('last child exit without replacement',
        observed_exit, time.monotonic() + 6, process=s.process)
    assert exited['provider'] == 'xlock' and exited.get('retry_unavailable'), exited
    assert not exited['secure_ready'] and not exited.get('startup_acknowledged')
    refused = operation(s, 'lock')
    assert outcome(refused) == 'unavailable', refused
    assert refused['operation']['result']['locker'] == exited
    assert len(tools.starts('xlock', 'slock')) == 1

    def current_panel():
        window = s.form('Session and services')
        s.x.XSelectInput(s.d, window, 1 << 17)  # StructureNotifyMask
        s.x.XSync(s.d, 0)
        return window

    def replacement(previous):
        s.barrier()
        wait_for_predicate('previous panel retired',
            lambda: s.x.XCheckTypedWindowEvent(s.d, previous, 17, C.byref(Event())),
            time.monotonic() + 5, process=s.process)
        return current_panel()

    # Opening the panel publishes a pending frame first. Force a complete
    # status cycle and observe the old frame retire before sending F8.
    s.command('SendToModule FvwmDesktop session-panel')
    previous = current_panel()
    assert observed_exit() == exited
    panel = replacement(previous)
    s.capture('no-replacement.png')
    (tools.root / 'slock').rename(tools.bin / 'slock')
    s.key(panel, 'F8')

    def rediscovered():
        locker = s.status()['locker']
        s.evidence['after_f8'] = locker
        return locker if locker['state'] == 'installed' else None

    ready = wait_for_predicate('Probe power discovers slock',
        rediscovered, time.monotonic() + 8, process=s.process)
    assert ready['provider'] == 'slock' and not ready.get('retry_unavailable')
    assert not tools.starts('slock')
    replacement(panel)
    s.capture('replacement.png')
    dismiss_panel(s)
    retry = operation(s, 'lock')
    assert outcome(retry) == 'started', retry
    started = retry['operation']['result']['locker']
    assert started['provider'] == 'slock' and started['generation'] != exited['generation']
    assert not started['secure_ready'] and not started.get('retry_unavailable')
    wait_for_predicate('replacement fixture launch', lambda: tools.starts('slock'),
        time.monotonic() + 5, process=s.process)
    assert len(tools.starts('xlock', 'slock')) == 2 and not tools.powers()
    s.evidence['cases']['retry'] = dict(exited=exited, refusal=outcome(refused),
        rediscovered=ready, started=started)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enabled assertions required')
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('session', 'fvwm', 'modules-dir', 'data-root', 'artifacts-dir'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    args.session, args.fvwm = args.session.resolve(), args.fvwm.resolve()
    args.modules_dir, args.data_root = args.modules_dir.resolve(), args.data_root.resolve()
    args.mfl = args.modules_dir / 'FvwmMFL'
    args.desktop = args.modules_dir / 'FvwmDesktop'
    args.form = args.modules_dir / 'FvwmForm'
    args.capture = args.modules_dir / 'fvwm-desktop-capture'
    out = args.artifacts_dir.resolve()
    out.mkdir(parents=True, exist_ok=False)
    result = run_group(args, out, 'idle-lock', observe_idle)
    assert result['status'] == 'passed', result
