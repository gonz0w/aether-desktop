#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Collect the four reviewed stock programs and notices for host checks only."""
import argparse
import hashlib
import json
from pathlib import Path

import aether_go_layout as layout
from aether_go_supervisor import checked
from common import ROOT, fresh_output, source_file

# Only the notice identities come from the installed fixture. Its programs
# and origins manifest belong to a different launch profile.
NOTICES = 'pkg-mgr/fixtures/desktop-development/installed.json'
NOTICE_PIN = 'b632962ee5fadda8a0ed811641e98185a0837c99f53fbf1aba569487cf36cda7'
STOCK = 'dev-docs/verification/READBACK-LAYOUT-2027-01-02.json'
STOCK_PIN = '74e6df0e6d1f8fefff6d2ef18de27702f3ca961899da4fe62fc4b7d789babece'


def notice_inputs(args):
    pins = json.loads(checked(source_file(args.aether, NOTICES), NOTICE_PIN))['files']
    direct = {
        'notices/aether/LICENSE': args.aether / 'LICENSE',
        'notices/aether/COPYRIGHT.musl': args.musl_notice,
        'notices/aether/compiler-rt-LICENSE.TXT': args.manager / 'compiler-rt-LICENSE.TXT',
        'notices/aether/cJSON-LICENSE.txt': args.manager / 'cJSON-LICENSE.txt',
        'notices/go-command-client/LICENSE.go': args.go_notice,
    }
    for name, digest in pins.items():
        if name.startswith('installed/'):
            continue
        if name.startswith('notices/fvwm/'):
            path = source_file(args.licenses, name.removeprefix('notices/fvwm/'))
        elif name.startswith('notices/xvfb/'):
            path = source_file(args.x_notices, name.removeprefix('notices/xvfb/'))
        else:
            path = direct[name]
        if path.is_symlink() or not path.is_file():
            raise ValueError(f'expected regular notice: {name}')
        yield name.replace('go-command-client/', 'go-desktop/'), path, digest


def read_back(tree, expected):
    for path in tree.rglob('*'):
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise ValueError('unexpected payload member')
        if path.is_file() and path.relative_to(tree).as_posix() not in expected:
            raise ValueError('unexpected payload file')
    sizes = {}
    for name, digest in expected.items():
        path = source_file(tree, name)
        with path.open('rb') as stream:
            data = stream.read(5 * 1024 * 1024 + 1)
        if len(data) > 5 * 1024 * 1024 or hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f'payload read-back differs: {name}')
        sizes[name] = len(data)
    return sizes


def collect(args):
    stock = json.loads(checked(source_file(ROOT, STOCK), STOCK_PIN))
    for path in (args.aether, args.manager, args.pair, args.licenses, args.x_notices):
        if args.output.resolve().is_relative_to(path.resolve()):
            raise ValueError('keep output outside the input trees')
    with fresh_output(args.output, ROOT) as out:
        tree = out / 'payloads'
        programs = tree / 'installed'
        programs.mkdir(parents=True)
        images = layout.stage(args.manager, args.pair, programs)
        images['Xvfb'] = layout.stage_server(args.xserver, args.server_receipt, programs, images)
        if images != stock['images']:
            raise ValueError('unexpected stock programs')
        files = {'installed/' + name: digest for name, digest in images.items()}
        for name, path, digest in notice_inputs(args):
            dest = tree / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open('xb') as output:
                output.write(checked(path, digest))
            files[name] = digest
        sizes = read_back(tree, files)
        record = dict(profile='stock-pair-host-only', qualified=False, guest='not-run',
                      stock_sha256=STOCK_PIN, notice_source_sha256=NOTICE_PIN,
                      files=files, bytes=sum(sizes.values()))
        (out / 'receipt.json').write_text(json.dumps(record, indent=2, sort_keys=True) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('aether', 'manager', 'pair', 'xserver', 'server-receipt', 'licenses',
                 'x-notices', 'musl-notice', 'go-notice', 'output'):
        parser.add_argument('--' + name, required=True, type=Path)
    try:
        collect(parser.parse_args())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f'Aether stock payloads: {exc}\n')


if __name__ == '__main__':
    main()
