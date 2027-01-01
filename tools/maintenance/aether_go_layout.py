#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Check the development manager and reviewed socket pair without executing them."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

import aether_go_supervisor as supervisor
from aether_go_sockets import PROGRAM, ROLES
from aether_process import PANEL_CLIENT
from common import ROOT, source_file

PAIR = 'dev-docs/verification/GO-SOCKETS-2027-01-01.json'
MANAGER = '/usr/local/bin/fvwm3'


def stage_image(source, dest, expected):
    with source.open('rb') as stream:
        data = stream.read(5 * 1024 * 1024 + 1)
    digest = hashlib.sha256(data).hexdigest()
    if (not 0 < len(data) <= 5 * 1024 * 1024 or
            len(data) != expected['bytes'] or digest != expected['sha256']):
        raise ValueError(f'unexpected image: {source.name}')
    if dest.name == 'fvwm3' and (b'/usr/local/libexec/fvwm3/1.1.6/FvwmDesktop\0' not in data or
                                 b'Module FvwmMFL\0' in data):
        raise ValueError('unexpected manager module selection')
    dest.write_bytes(data)
    return digest


def stage(manager, pair, work):
    receipt = json.loads(source_file(manager, 'receipt.json').read_bytes())
    if (receipt.get('panel_manager') is not True or receipt.get('qualified') is not False or
            receipt.get('target') != 'x86_64-aether' or receipt.get('process_client') != PANEL_CLIENT or
            set(receipt['files']) != {MANAGER}):
        raise ValueError('expected the separate panel manager')
    result = {'fvwm3': stage_image(source_file(manager, 'stage' + MANAGER), work / 'fvwm3',
                                   receipt['files'][MANAGER])}
    images = json.loads(source_file(ROOT, PAIR).read_bytes())['images']
    for name in ROLES.values():
        result[name] = stage_image(source_file(pair, name), work / name, images[name])
    return result


def check(root, manager, pair, work):
    images = stage(manager, pair, work)
    for name, digest in supervisor.PINS.items():
        if name.startswith('kernel/'):
            dest = work / name.removeprefix('kernel/')
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(supervisor.checked(source_file(root, name), digest))
    (work / 'layout.zig').write_bytes(source_file(ROOT, PROGRAM / 'layout.zig').read_bytes())
    env = dict(PATH=os.environ['PATH'], HOME=str(work), TMPDIR=str(work),
               ZIG_GLOBAL_CACHE_DIR=str(work / 'global'), ZIG_LOCAL_CACHE_DIR=str(work / 'local'))

    def run(*args):
        return subprocess.run(['zig', *args], cwd=work, env=env, check=True, timeout=120,
                              text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout.strip()

    if run('version') != '0.16.0':
        raise ValueError('expected Zig 0.16.0')
    log = run('test', '-j1', 'layout.zig', '--test-filter', 'stock desktop programs')
    if any(f'{name} entry=' not in log for name in images):
        raise ValueError('incomplete desktop layout check')
    return dict(images=images, layout=log, guest='not-run', qualified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ('aether', 'manager', 'pair'):
        parser.add_argument('--' + option, required=True, type=Path)
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory() as temp:
            result = check(args.aether, args.manager, args.pair, Path(temp).resolve())
        print(json.dumps(result, indent=2, sort_keys=True))
    except subprocess.CalledProcessError as exc:
        parser.exit(1, f'Zig failed: {exc.stdout[:2048]}\n')
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f'Aether desktop layout: {exc}\n')


if __name__ == '__main__':
    main()
