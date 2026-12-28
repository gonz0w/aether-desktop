#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Run the EWMH inventory through one gated Restart and normal Quit."""
import argparse
import json
import os
from pathlib import Path
import time

import ewmh_inventory_live as inventory
from live_x_harness import wait_for_predicate


def run(options):
    options.artifacts_dir.mkdir(parents=True, exist_ok=True)
    os.environ['AETHER_RESTART_TEST'] = str(options.artifacts_dir)
    restart = inventory.restart_manager
    observations = []

    def one_restart(connection, endpoint, core):
        # The general inventory starts with an empty Restart. The diagnostic
        # requires the later two-client fixture, so keep this first session.
        if not observations:
            observations.append(dict(empty_restart_skipped=True))
            return connection
        children = Path(f'/proc/{core.process.pid}/task/{core.process.pid}/children')
        old = children.read_text().split()
        assert len(old) == 1, old
        replacement = restart(connection, endpoint, core)
        trace = options.artifacts_dir / 'transport.log'
        wait_for_predicate('successor ready', lambda:
            'step-20 ' in trace.read_text(),
            time.monotonic() + 5, process=core)
        new = children.read_text().split()
        assert len(new) == 1 and old != new, (old, new)
        receipts = trace.read_text().splitlines()
        # The uninstalled control has no defaults file to open.
        steps = range(1, 20) if options.installed_defaults else (
            *range(1, 5), 18, 19)
        assert [row.split()[0] for row in receipts] == [
            'reserved', 'saved', 'replace', 'loaded',
            *(f'step-{step}' for step in steps), 'ready', 'step-20'], receipts
        assert {int(row.split()[1]) for row in receipts} == {core.process.pid}
        observations.append(dict(manager_pid=core.process.pid, modules=[old, new], receipts=receipts))
        close = replacement.close

        def quit_after_controls():
            replacement.send(b'Restart\n')
            replacement.echo('second-refused')
            assert trace.read_text().splitlines() == receipts
            replacement.send(b'Quit\n')
            replacement.expect_closed()
            assert core.wait_until_exit(time.monotonic() + 5) == 0
            observations.append(dict(ordinary_quit=0, second_restart_refused=True))
            close()

        replacement.close = quit_after_controls
        return replacement

    inventory.restart_manager = one_restart
    try:
        inventory.run(options)
        evidence = json.loads((options.artifacts_dir / 'results.json').read_bytes())
        rows = evidence['list_lifecycle'][-2:]
        assert [row['step'] for row in rows] == ['remap', 'restart']
        for row in rows:
            assert row['mapping'] == [0x600001, 0x800001], row
            assert row['stack'] == row['actual'] == [0x800001, 0x600001], row
        assert observations[-1]['ordinary_quit'] == 0
    finally:
        (options.artifacts_dir / 'handoff.json').write_text(
            json.dumps(observations, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('fvwm', 'mfl', 'ewmh-source', 'artifacts-dir'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--display')
    parser.add_argument('--installed-defaults', action='store_true',
                        help='expect the shipped defaults in the compiled data path')
    parser.add_argument('--default-mfl', action='store_true',
                        help='use FvwmMFL installed in the compiled module path')
    parser.add_argument('--without-iconv', action='store_true')
    run(parser.parse_args())
