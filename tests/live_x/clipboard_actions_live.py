#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Exercise the actual metadata CLI and capture child across slot reuse."""
import argparse
import json
from pathlib import Path
import time

from live_x_harness import HarnessRuntime, start_display_server, wait_for_predicate
from native_control_continuity_live import (
    atomic_json, clipboard_cli, clipboard_driver, fixture_control,
)


def exercise(args, runtime, environment):
    root, fixture = clipboard_driver(runtime, args, environment)
    seen = set()

    def cli(*command, code=0):
        status, reply = clipboard_cli(args, environment, list(command))
        assert status == code and reply is not None, (command[0], status)
        return reply

    def action(verb, ref, expected=0):
        reply = cli(verb, '--epoch', ref['epoch'], '--item', ref['item'],
                    '--generation', ref['generation'], code=int(expected != 0))
        assert reply['result'] == expected and reply['ref']['item'] == '0'
        assert reply['length'] == '0' and reply['representation'] == 0
        return reply

    def rows():
        page = cli('list', '--limit', '2')
        assert page['result'] == 0 and page['next'] == '2'
        return page['items']

    def capture(serial, pattern, mask):
        if serial:
            atomic_json(root / 'source-control.json',
                        {'serial': serial, 'operation': 'claim', 'pattern': pattern})
        receipt = root / (f'source-result-{serial}.json' if serial else 'source-ready.json')
        wait_for_predicate('owner claim', receipt.exists, time.monotonic() + 5,
                           process=fixture)
        size = json.loads(receipt.read_text())['bytes']
        targets = ['TARGETS'] + [name for bit, name in (
            (1, 'UTF8_STRING'), (2, 'image/png'), (4, 'text/uri-list')) if mask & bit]

        def observed():
            path = root / 'source-observations.json'
            if not path.exists():
                return False
            requests = json.loads(path.read_text())
            return [r['target'] for r in requests[-len(targets):]
                    if r['pattern'] == pattern] == targets

        wait_for_predicate('all advertised conversions', observed,
                           time.monotonic() + 5, process=fixture)
        items = wait_for_predicate('published row', rows, time.monotonic() + 5,
                                   process=fixture)
        assert len(items) == 1
        item = items[0]
        assert item['slot'] == '0' and item['representation'] == mask
        assert item['length'] == str(size) and not item['pinned']
        ref = item['ref']
        identity = (ref['epoch'], ref['item'], ref['generation'])
        assert identity not in seen
        seen.add(identity)
        return item

    item = capture(0, 0, 1)
    caps = cli('status')
    assert caps['state'] == 'ready'
    assert caps['format'] == 'UTF8_STRING,image/png,text/uri-list'
    assert caps['limits']['total_bytes'] == '1048576'
    assert caps['limits']['per_item_bytes'] == '32768'
    for serial, pattern, mask in [(1, 2, 7), (2, 3, 6), (3, 2, 7)]:
        old = item['ref']
        action('remove', old)
        assert rows() == []
        item = capture(serial, pattern, mask)
        ref = item['ref']
        action('pin', old, 3)
        assert rows() == [item]
        action('pin', ref)
        pinned = dict(item, pinned=True)
        action('unpin', old, 3)
        action('remove', old, 3)
        wrong = dict(ref, generation=str(int(ref['generation']) + 1))
        action('remove', wrong, 3)
        assert rows() == [pinned]
        action('unpin', ref)
        assert rows() == [item]
        print(f'slot 0 reused, mask {mask}, stale actions refused', flush=True)

    fixture_control(root, fixture, 1, 'lock')
    blocked = cli('list', code=1)
    assert blocked['state'] == 'blocked' and 'items' not in blocked
    reply = action('remove', item['ref'], 1)
    assert all(reply[key] == '0' for key in ('items', 'mapped', 'locked'))
    # State transitions request a fresh source snapshot. Wait without
    # polling the CLI, whose controls could cancel an entered conversion.
    path = root / 'source-observations.json'
    count = len(json.loads(path.read_text()))
    fixture_control(root, fixture, 2, 'unlock')
    wait_for_predicate('fresh four-target observation',
        lambda: len(json.loads(path.read_text())) >= count + 4,
        time.monotonic() + 5, process=fixture)
    wait_for_predicate('deduplicated retained reference', lambda: rows() == [item],
                       time.monotonic() + 5, process=fixture)
    assert cli('clear', '--epoch', caps['epoch'])['result'] == 0
    assert not rows()
    action('pin', item['ref'], 3)
    assert not rows()
    fixture_control(root, fixture, 3, 'stop')
    assert fixture.wait_until_exit(time.monotonic() + 8) == 0
    print('blocked metadata, retained identity, clear and clean exit passed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('clipboard-cli', 'clipboard-fixture', 'clipboard-capture'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    with HarnessRuntime(prefix='fvwm-actions-') as runtime:
        _, display = start_display_server(runtime, 'Xvfb',
            ['Xvfb', '-screen', '0', '800x600x24'], 'xserver.log',
            time.monotonic() + 12)
        exercise(args, runtime, runtime.environment({'DISPLAY': display}))


if __name__ == '__main__':
    main()
