# SPDX-License-Identifier: GPL-2.0-or-later
"""Check the private static dependency lists of the #684 client SDK."""
import argparse
import json
from pathlib import Path
import shlex
import subprocess
import tempfile

from static_inputs import HERE, pinned, verify_overlay
from aether_c_deps import sdk_tools

INVENTORY = 'c4a13ada0221fc1c50f1890f1bff05052c9bcc474934dd0c6162bc1eda7e8c11'


def run(*args, env=None):
    result = subprocess.run(args, env=env, check=True, text=True,
                            capture_output=True, timeout=20)
    if result.stderr:
        raise ValueError(result.stderr)
    return result.stdout.strip()


def ordered_flags(package, records, lib, flags):
    # The pinned inventory has one archive per package except xtrans.
    pending = [package]
    seen = set()
    expected = {}
    while pending:
        key = pending.pop()
        if key in seen:
            continue
        seen.add(key)
        row = records[key]
        pending.extend(row['requires_private'])
        if 'archive' in row:
            expected[key] = '-l' + Path(row['archive']).stem[3:]
    if not expected and not flags:
        return []
    if (not expected or flags[:1] != ['-L' + str(lib)]
            or flags[1:2] != [expected[package]]
            or sorted(flags[1:]) != sorted(expected.values())):
        raise ValueError(f'{package}: unexpected static flags {flags}')
    order = sorted(expected, key=lambda key: flags.index(expected[key]))
    for index, key in enumerate(order):
        if set(records[key]['requires_private']).intersection(order[:index + 1]):
            raise ValueError(f'{package}: misplaced dependency of {key}')
    return order


def symbols(nm, path, option):
    output = run(nm, '-g', '--format=posix', option, path)
    return {line.split()[0] for line in output.splitlines()
            if line and not line.endswith(':')}


def check_imports(imports, providers):
    missing = imports & providers
    if missing:
        raise ValueError(f'unresolved client symbols: {sorted(missing)}')
    return len(imports)


def compare(sdk, clients, pkg):
    inventory = HERE / 'static-inputs.json'
    pinned(inventory, {'sha256': INVENTORY})
    data = json.loads(inventory.read_bytes())
    tools = sdk_tools(sdk)
    root = verify_overlay(clients, data['sysroot_sha256']).resolve()
    lib = root / 'usr/lib'
    env = {'PKG_CONFIG_LIBDIR': str(lib / 'pkgconfig'),
           'PKG_CONFIG_SYSROOT_DIR': str(root), 'PKG_CONFIG_PATH': ''}
    records = data['pkg_config']
    providers = set()
    for row in records.values():
        if 'archive' in row:
            archive = root / row['archive'].lstrip('/')
            names = symbols(tools['nm'], archive, '--defined-only')
            if not names:
                raise ValueError(f'no providers in {archive}')
            providers.update(names)

    results = {}
    for package in records:
        flags = shlex.split(run(pkg, '--static', '--libs', package, env=env))
        order = ordered_flags(package, records, lib, flags)
        row = results[package] = {'order': order}
        if not order:
            continue
        with tempfile.TemporaryDirectory() as tmp:
            obj = Path(tmp) / 'combined.o'
            run(tools['lld'], '-r', '--threads=1', '--warn-backrefs',
                flags[0], '--whole-archive', flags[1], '--no-whole-archive',
                *flags[2:], '-o', obj)
            imports = symbols(tools['nm'], obj, '--undefined-only')
            row['other_import_names'] = check_imports(imports, providers)
    verify_overlay(clients, data['sysroot_sha256'])
    return {'inventory_sha256': INVENTORY, 'pkg_config': run(pkg, '--version'),
            'lld': run(tools['lld'], '--version'), 'packages': results}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('sdk', 'clients', 'pkg-config'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.sdk, args.clients, args.pkg_config.resolve()),
                     sort_keys=True, indent=2))
