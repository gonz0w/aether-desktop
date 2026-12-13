#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Measure a directly launched Settings backend on private Linux X and D-Bus."""

import argparse
from contextlib import ExitStack
import os
from pathlib import Path
import shutil
import signal
import time
import traceback

from inspector_live import atomic_json
from live_x_harness import HarnessRuntime, start_display_server
from native_settings_live import XObserver
from notify_cost_live import file_identity, idle_interval, process_sample, snapshot
from session_bus_lifetime_live import OwnedProcess
from settings_portal_live import BUS, BUS_PATH, NAME, PortalProbe, payload, publish


def observe(probe, observer, evidence):
    with ExitStack() as stack:
        def capture(child, executable):
            handle = OwnedProcess(child.process.pid, os.getpid(), executable)
            stack.callback(handle.close)
            return handle

        broker_path = Path('/proc/%d/exe' % probe.bus.process.pid).resolve(strict=True)
        broker = capture(probe.bus, broker_path)
        evidence['broker'] = file_identity(broker_path)
        owner = observer.claim()
        publish(observer, payload(1, 1))
        start = time.monotonic()
        evidence['before_launch'] = process_sample(broker, start)
        launch = time.monotonic_ns()
        probe.start_backend()
        probe.wait_value(0, source=dict(kind='injected-XSETTINGS', owner=owner))
        evidence['launch_to_read_ns'] = time.monotonic_ns() - launch
        origin = time.monotonic()
        backend = capture(probe.backend, probe.args.helper)
        handles = {'backend': backend, 'private_broker': broker}
        first = snapshot(evidence, 'first-ready', handles, origin, dict(value=0))
        idle_interval(evidence, 'settled-idle', first, handles, origin,
                      first['state_before_sample'])

        # Start each transition from the previously confirmed opposite value.
        # Elapsed time includes XSync, dbus-send startup and any read retries.
        changes = evidence['transitions'] = []
        for serial in range(2, 34):
            animations = serial % 2
            raw = payload(animations, serial)
            started = time.monotonic_ns()
            publish(observer, raw)
            reply = probe.wait_value(1 - animations)
            changes.append(dict(serial=serial, animations=animations,
                                value=reply['value'],
                                elapsed_ns=time.monotonic_ns() - started))
        probe.wait_owner(NAME, probe.backend)
        active = snapshot(evidence, '32-changes', handles, origin, dict(value=0))
        idle_interval(evidence, 'post-change-idle', active, handles, origin,
                      active['state_before_sample'])
        backend.send(signal.SIGTERM)
        status = probe.backend.wait_until_exit(time.monotonic() + 4)
        assert status == -signal.SIGTERM, status
        evidence['retirement'] = backend.exited()
        evidence['retirement']['wait_status'] = status
        probe.call(BUS, BUS + '.GetNameOwner', ['string:' + NAME],
                   path=BUS_PATH, error='org.freedesktop.DBus.Error.NameHasNoOwner')
        evidence['after_retirement'] = process_sample(broker, origin)


def run(args):
    out = args.artifacts_dir.resolve()
    out.mkdir(parents=True, exist_ok=False)
    evidence = dict(status='failed', samples=[], idle_intervals=[],
                    clock_ticks_per_second=os.sysconf('SC_CLK_TCK'),
                    helper=file_identity(args.helper),
                    reader=file_identity(shutil.which('dbus-send')))
    try:
        with HarnessRuntime(prefix='fvwm-portal-cost-') as runtime:
            _, display = start_display_server(runtime, 'Xvfb',
                ['Xvfb', '-screen', '0', '800x600x24', '-noreset'],
                'xserver.log', time.monotonic() + 10)
            with ExitStack() as stack:
                observer = XObserver(display, evidence)
                stack.callback(observer.close)
                env = runtime.environment({'DISPLAY': display})
                probe = PortalProbe(args, runtime, env, out, evidence)
                stack.callback(probe.close)
                observe(probe, observer, evidence)
            assert not observer.errors.unexpected, observer.errors.unexpected
        evidence['status'] = 'passed'
    except BaseException:
        evidence['traceback'] = traceback.format_exc()
        raise
    finally:
        atomic_json(out / 'result.json', evidence)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--helper', required=True, type=Path)
    parser.add_argument('--artifacts-dir', required=True, type=Path)
    parser.set_defaults(portal_env=None)
    options = parser.parse_args()
    options.helper = options.helper.resolve(strict=True)
    run(options)
