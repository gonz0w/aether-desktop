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
LINK = 'dev-docs/verification/PANEL-MANAGER-2027-01-01.json'
# The installed display producer needs seat mappings absent from --stock-pair.
SERVER_RECEIPT = '4949acb622e550182dae920718b8485c3315d86da85106d5870d72f27138764b'
SERVER = dict(bytes=1359520, sha256='f0a82fb4b0e5ab085307323873caaef1f626c10baa1e63b26e15a3b6452c8542')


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


def stage_server(server, receipt, work, images):
    if server.is_symlink() or receipt.is_symlink() or not server.is_file() or not receipt.is_file():
        raise ValueError('expected regular Xvfb and receipt files')
    record = json.loads(supervisor.checked(receipt, SERVER_RECEIPT))
    if (record['display_service'] is not False or record['five_worker_server'] is not False or
            record['launch_abi'] != 'aether-installed-af-unix-v1' or
            record['runtime']['profile'] != 'desktop-runtime-v1' or
            record['compile_failures'] != [] or record['outputs']['Xvfb.elf'] != SERVER):
        raise ValueError('expected ordinary installed Xvfb')
    # Xtrans checks _SC_OPEN_MAX before it binds the installed listener.
    checks = record['checks']
    if (any(step['status'] != 0 for step in checks) or
            sum('--wrap=sysconf' in step['command'] for step in checks) != 1):
        raise ValueError('expected verified Xvfb descriptor limit wrapper')
    reviewed = json.loads(source_file(ROOT, LINK).read_bytes())['desktop_loader']['images']
    if images != reviewed:
        raise ValueError('unexpected Desktop images for stock supervisor')
    return stage_image(server, work / 'Xvfb', SERVER)


def check(root, manager, pair, work, *, server=None, receipt=None):
    if (server is None) != (receipt is None):
        raise ValueError('--xserver and --server-receipt must be used together')
    images = stage(manager, pair, work)
    if server is not None:
        images['Xvfb'] = stage_server(server, receipt, work, images)
    # Only constant flags enter Zig source. Paths and receipt text stay out.
    (work / 'selection.zig').write_text('pub const server = ' +
                                        ('true' if server is not None else 'false') + ';\n')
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


def check_measurement(path, images, work):
    """Bind the separate host link to the exact files admitted by Zig."""
    if path.is_symlink() or not path.is_file():
        raise ValueError('expected a regular supervisor measurement')
    with path.open('rb') as stream:
        data = stream.read(65537)
    if len(data) > 65536:
        raise ValueError('oversize supervisor measurement')
    record = json.loads(data)
    roles = {'manager': 'fvwm3', 'panel': 'FvwmDesktop', 'xserver': 'Xvfb',
             'worker': 'fvwm-desktop-worker'}
    if (record['entry'] != 'stock-pair' or record['native_executed'] is not False or
            set(record['installed']) != set(roles) or
            any(record['installed'][role] != dict(sha256=images[name], bytes=(work / name).stat().st_size)
                for role, name in roles.items())):
        raise ValueError('supervisor selection differs from desktop layout')
    if record['stack']['status'] != 'pass' or record['stack']['usable_stack_bytes'] != 65528:
        raise ValueError('supervisor stack check did not pass')
    sizes = dict(code_bytes=record['code_bytes'], runtime_bytes=record['runtime_bytes'],
                 entry_stack_bytes=record['stack']['entry_stack_bytes'])
    limits = dict(code_bytes=65536, runtime_bytes=4096, entry_stack_bytes=65528)
    if record['code_budget'] != limits['code_bytes'] or any(
            type(n) is not int or not 0 < n <= limits[key] for key, n in sizes.items()):
        raise ValueError('supervisor outside desktop limits')
    return sizes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ('aether', 'manager', 'pair'):
        parser.add_argument('--' + option, required=True, type=Path)
    parser.add_argument('--xserver', type=Path, help='check the reviewed ordinary installed Xvfb')
    parser.add_argument('--server-receipt', type=Path, help='original Xvfb build receipt')
    parser.add_argument('--owner-measurement', type=Path,
                        help='compare the stock supervisor link against the four checked roles')
    args = parser.parse_args()
    if args.owner_measurement and not args.xserver:
        parser.error('--owner-measurement requires the four-image check')
    try:
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp).resolve()
            result = check(args.aether, args.manager, args.pair, work,
                           server=args.xserver, receipt=args.server_receipt)
            if args.owner_measurement:
                result['supervisor'] = check_measurement(args.owner_measurement, result['images'], work)
        print(json.dumps(result, indent=2, sort_keys=True))
    except subprocess.CalledProcessError as exc:
        parser.exit(1, f'Zig failed: {exc.stdout[:2048]}\n')
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f'Aether desktop layout: {exc}\n')


if __name__ == '__main__':
    main()
