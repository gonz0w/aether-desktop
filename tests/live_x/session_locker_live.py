#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Exercise the installed Linux manual locker on a new private Xvfb only.

Requires XSecureLock, /proc and pidfds in a disposable Linux guest. Never
supply a password, use the caller's display or run a power provider.
"""
import argparse
import ctypes as C
import hashlib
import os
from pathlib import Path
import select
import signal
import time

from geometry_transition_live import Client
from live_x_harness import HarnessRuntime, start_display_server, wait_for_predicate
from session_providers_live import operation, outcome, reprobe, stop_session
from session_recovery_live import identity
from session_services_live import Session


def release(client):
    client.x.XUngrabKeyboard(client.display, 0)
    client.x.XUngrabPointer(client.display, 0)
    client.x.XSync(client.display, 0)


def grabs(client, hold=False):
    x, d, root = client.x, client.display, client.root
    x.XGrabKeyboard.argtypes = [C.c_void_p, C.c_ulong, C.c_int, C.c_int,
        C.c_int, C.c_ulong]
    x.XUngrabKeyboard.argtypes = [C.c_void_p, C.c_ulong]
    result = (x.XGrabKeyboard(d, root, 0, 1, 1, 0),
        x.XGrabPointer(d, root, 0, 0, 1, 1, 0, 0, 0))
    if not hold:
        release(client)
    return result


def child_ids(wrapper, executable):
    # Any Go runtime thread may have started this direct child.
    matches = set()
    for children in Path('/proc/%d/task' % wrapper).glob('*/children'):
        try:
            pids = children.read_text().split()
        except FileNotFoundError:
            continue
        for pid in pids:
            try:
                if Path('/proc', pid, 'exe').samefile(executable):
                    matches.add(int(pid))
            except FileNotFoundError:
                continue
    return matches


def observe(s, generation, *, exiting, competing=False, provider='xsecurelock'):
    def refresh():
        # The public desktop snapshot is cached until an explicit Refresh.
        status = operation(s, 'power-status')
        assert status['operation']['state'] == 'completed', status
        locker = s.status()['locker']
        assert locker['provider'] == provider, locker
        assert locker['generation'] == generation and not locker['secure_ready'], locker
        assert locker['detail'].endswith('Protection unconfirmed.'), locker
        if competing or locker['state'] == 'exited':
            assert not locker.get('startup_acknowledged'), locker
        if exiting:
            return locker if locker['state'] == 'exited' else None
        assert locker['state'] == 'running', locker
        return locker if locker.get('startup_acknowledged') is True else None

    return wait_for_predicate('locker exit' if exiting else 'startup callback',
        refresh, time.monotonic() + 8, process=s.process)


def launch(s, provider='xsecurelock'):
    request = operation(s, 'lock')
    assert outcome(request) == 'started', request
    locker = request['operation']['result']['locker']
    assert locker['provider'] == provider, locker
    assert locker['state'] == 'running' and not locker['secure_ready'], locker
    assert locker['detail'].endswith('Protection unconfirmed.'), locker
    return locker['generation']


def exercise(s, client, executable, tools):
    initial = reprobe(s)
    assert initial['locker']['state'] == 'installed', initial
    assert initial['locker']['provider'] == 'xsecurelock', initial
    assert initial['locker']['detail'].endswith('Protection unconfirmed.'), initial
    wrapper = s.process.process.pid
    try:
        assert grabs(client, hold=True) == (0, 0)
        first = launch(s)
        blocked = observe(s, first, exiting=True, competing=True)
        assert not child_ids(wrapper, executable)
        s.evidence['cases']['competing-grabs'] = blocked
    finally:
        release(client)

    assert grabs(client) == (0, 0)
    generation = launch(s)
    assert generation != first
    running = observe(s, generation, exiting=False)
    pid, = child_ids(wrapper, executable)
    before = identity(pid)
    fd = os.pidfd_open(pid)
    try:
        # Bind teardown to the same executable, birth and wrapper.
        current = identity(pid)
        assert before['ppid'] == current['ppid'] == wrapper
        assert before['birth'] == current['birth']
        assert Path('/proc/%d/exe' % pid).samefile(executable)
        try:
            assert grabs(client) == (1, 1)
            # Change only the private discovery directory. The next plan
            # must not overwrite the running child's identity or callback.
            (tools / 'xlock').symlink_to('/usr/bin/true')
            changed = reprobe(s)
            # The private PATH has no power provider. A failed discovery
            # also retains the live child, but cannot supply a retry plan.
            assert changed['power']['state'] == 'unavailable', changed
            assert changed['locker'] == running
            duplicate = operation(s, 'lock')
            assert duplicate['operation']['state'] == 'failed', duplicate
            assert outcome(duplicate) == 'busy', duplicate
            assert child_ids(wrapper, executable) == {pid}
            suspend = operation(s, 'suspend')
            assert suspend['operation']['state'] == 'failed', suspend
            assert outcome(suspend) == 'unavailable', suspend
            assert observe(s, generation, exiting=False) == running
            assert grabs(client) == (1, 1)
            s.evidence['cases']['retry'] = dict(locker=running, pid=pid,
                grabs='AlreadyGrabbed for keyboard and pointer',
                duplicate=outcome(duplicate), suspend=outcome(suspend))
        finally:
            if not select.select([fd], [], [], 0)[0]:
                signal.pidfd_send_signal(fd, signal.SIGTERM)
            assert select.select([fd], [], [], 5)[0], 'locker failed to exit'
    finally:
        os.close(fd)
    exited = observe(s, generation, exiting=True)
    assert grabs(client) == (0, 0)
    assert not child_ids(wrapper, executable)
    s.evidence['cases']['provider-death'] = exited

    # The fixture exits successfully without locking or authenticating.
    retry = launch(s, 'xlock')
    assert retry != generation
    finished = observe(s, retry, exiting=True, provider='xlock')
    assert finished['detail'].startswith('Locker exit 0.'), finished
    assert grabs(client) == (0, 0)
    s.evidence['cases']['rediscovered-stand-in'] = finished

    # Lose the selected executable after discovery. Never retry the real
    # provider implicitly or include the private tool path in status.
    (tools / 'xlock').unlink()
    failed = operation(s, 'lock')
    assert outcome(failed) == 'failed', failed
    locker = failed['operation']['result']['locker']
    assert locker['state'] == 'failed' and locker['provider'] == 'xlock', locker
    assert locker['generation'] != retry and not locker['secure_ready'], locker
    assert not locker.get('startup_acknowledged'), locker
    assert locker['detail'].endswith('Protection unconfirmed.'), locker
    assert str(tools) not in str(failed) and not child_ids(wrapper, executable)
    s.evidence['cases']['missing-stand-in'] = locker
    assert reprobe(s)['locker']['provider'] == 'xsecurelock'


def run(options):
    if not __debug__ or not hasattr(os, 'pidfd_open') or not hasattr(signal, 'pidfd_send_signal'):
        raise RuntimeError('Linux pidfds and enabled assertions required')
    out = options.artifacts_dir.resolve()
    out.mkdir(parents=True, exist_ok=False)
    executable = Path('/usr/bin/xsecurelock')
    with HarnessRuntime(prefix='fvwm-lock-') as runtime:
        _, options.display = start_display_server(runtime, 'Xvfb',
            ['Xvfb', '-screen', '0', '1440x1000x24', '-noreset'],
            'xserver.log', time.monotonic() + 10)
        tools = runtime.root / 'tools'
        tools.mkdir()
        (tools / 'xsecurelock').symlink_to(executable)
        s = Session(runtime, options, out, 'locker', extra_env={
            'PATH': str(tools), 'DBUS_SYSTEM_BUS_ADDRESS': '',
            # The private PATH has no external screensaver programs.
            'XSECURELOCK_SAVER': 'saver_blank',
            'XSS_SLEEP_LOCK_FD': '3'})
        try:
            s.evidence['inputs'] = {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in [options.session, options.fvwm, options.desktop,
                    options.mfl, executable, Path(__file__).resolve()]}
            s.evidence['limits'].append('Startup only. No unlock or secure-readiness witness.')
            client = Client(options.display)
            try:
                exercise(s, client, executable, tools)
            finally:
                client.close()
            stop_session(s)
            s.evidence['status'] = 'passed'
        except BaseException:
            s.evidence['status'] = 'failed'
            raise
        finally:
            s.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ['session', 'fvwm', 'modules-dir', 'data-root', 'artifacts-dir']:
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    args.modules_dir = args.modules_dir.resolve()
    args.data_root = args.data_root.resolve()
    args.fvwm = args.fvwm.resolve()
    args.session = args.session.resolve()
    args.mfl = args.modules_dir / 'FvwmMFL'
    args.desktop = args.modules_dir / 'FvwmDesktop'
    args.form = args.modules_dir / 'FvwmForm'
    run(args)
