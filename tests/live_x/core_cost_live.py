#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
"""Measure one staged core managing a pre-existing client on private Xvfb."""

import argparse
import ctypes as C
import hashlib
from pathlib import Path
import time

from geometry_transition_live import Client, XEvent
from live_x_harness import HarnessError, HarnessRuntime, start_display_server
from live_x_harness import wait_for_predicate
from responsiveness_profile import finish_profile, summary
from session_observer import SessionObserver


def idle_costs(report, executable):
    """Refuse to label a desktop or an incomplete observation as core-only."""
    samples = [s for s in report['snapshots'] if s['phase'] == 'idle']
    phase = report['phases']['idle']
    if (report['error'] or report['limits_reached'] or
            report['lifecycle'] != 'stopped' or len(samples) < 2 or
            phase['partial_samples'] or phase['partial_intervals'] or
            phase['invalid_time_intervals']):
        raise HarnessError('incomplete idle accounting')
    identity = None
    for sample in samples:
        if len(sample['processes']) != 1:
            raise HarnessError('expected only the core during idle')
        process = sample['processes'][0]
        current = process['pid'], process['start_ticks']
        if (process['executable'] != str(executable) or
                process['pid'] != report['root_pid'] or
                (identity is not None and identity != current)):
            raise HarnessError('unexpected core identity')
        identity = current
    return phase


def measure(client, core, evidence):
    # XCheckTypedWindowEvent leaves unrelated events queued. Limit matching
    # attempts and use the X connection for readiness between polls.
    x = client.x
    x.XConnectionNumber.argtypes = [C.c_void_p]
    x.XConnectionNumber.restype = C.c_int
    fd = x.XConnectionNumber(client.display)
    event = XEvent()

    def received(kind, size=None):
        for _ in range(256):
            if not x.XCheckTypedWindowEvent(
                    client.display, client.window, kind, C.byref(event)):
                return False
            if size is None or (not event.configure.send_event and
                    (event.configure.width, event.configure.height) == size):
                return True
        raise HarnessError('unexpected X event backlog')

    def wait(kind, size=None):
        wait_for_predicate('client X event', lambda: received(kind, size),
                           time.monotonic() + 5, readable_fds=(fd,), process=core)

    wait(21)  # ReparentNotify
    evidence['reparent_ns'] = time.monotonic_ns() - evidence['launch_ns']
    frame = client.frame()
    if not frame or frame == client.root:
        raise HarnessError('client was not framed')
    time.sleep(.5)
    observer = SessionObserver(core.process.pid, evidence['launch_ns'] / 1e9)
    observer.mark_phase('idle')
    observer.start()
    try:
        time.sleep(2)
    finally:
        observer.stop()
        evidence['observation'] = observer.report()
    idle_costs(evidence['observation'], Path(core.argv[0]))

    # Each target differs from the preceding actual size. Exclude the
    # post-notification XGetGeometry confirmation from the latency.
    samples = evidence['configure_ns'] = []
    for i in range(136):
        size = (200, 120) if i % 2 else (240, 144)
        if client.geometry(client.window)[2:] == size:
            raise HarnessError('resize would be a no-op')
        for _ in range(256):
            if not received(22):  # discard prior ConfigureNotify events
                break
        else:
            raise HarnessError('unexpected ConfigureNotify backlog')
        start = time.monotonic_ns()
        x.XResizeWindow(client.display, client.window, *size)
        wait(22, size)
        elapsed = time.monotonic_ns() - start
        if client.geometry(client.window)[2:] != size or client.frame() != frame:
            raise HarnessError('unexpected resize result')
        if i >= 8:
            samples.append(elapsed)
    evidence['configure'] = summary([ns / 1e6 for ns in samples])


def run(executable, artifacts):
    artifacts.mkdir(parents=True, exist_ok=False)
    evidence = {'core_sha256': hashlib.sha256(executable.read_bytes()).hexdigest()}
    runtime = HarnessRuntime(prefix='fvwm-core-cost-')
    client = None
    try:
        _, display = start_display_server(
            runtime, 'Xvfb', ['Xvfb', '-screen', '0', '1280x720x24', '-noreset'],
            'server.log', time.monotonic() + 10)
        client = Client(display)
        client.create()
        env = runtime.environment({'HOME': str(runtime.root),
                                   'FVWM_USERDIR': str(runtime.root),
                                   'SESSION_MANAGER': '', 'DISPLAY': display})
        argv = [str(executable), '-d', display, '-c', 'Style * TileCascadePlacement',
                '-c', 'DefaultFont xft:DejaVu Sans:size=10']
        evidence['argv'] = argv
        evidence['launch_ns'] = time.monotonic_ns()
        core = runtime.start('core', argv, 'core.log', env)
        measure(client, core, evidence)
    except BaseException as error:
        evidence['error'] = str(error)
        raise
    finally:
        finish_profile(runtime, client, evidence, artifacts)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fvwm', type=Path, required=True)
    parser.add_argument('--artifacts-dir', type=Path, required=True)
    args = parser.parse_args()
    run(args.fvwm.resolve(strict=True), args.artifacts_dir.resolve())
