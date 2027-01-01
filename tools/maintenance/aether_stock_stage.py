#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Prepare local pkg-mgr inputs or read back a private stock development stage."""
import argparse
import hashlib
import json
from pathlib import Path

from aether_go_supervisor import checked
from aether_package import checked_stage_members, stage_members
from aether_stock_payloads import read_back
from common import ROOT, fresh_output, source_file

BUNDLE_PIN = '70e484d4fb53b238191fe69e4eecb339f66883ceb0de15a9245ad8db362525de'
MODULES = 'usr/local/libexec/fvwm3/1.1.6/'
NOTICES = 'stock-notices'
PROGRAMS = {
    'stock-xserver': ('usr/libexec/aether/Xvfb', []),
    'stock-worker': (MODULES + 'fvwm-desktop-worker', []),
    'stock-panel': (MODULES + 'FvwmDesktop', ['stock-worker']),
    'stock-manager': ('usr/local/bin/fvwm3', ['stock-xserver', 'stock-panel']),
}


def encode(record):
    return (json.dumps(record, indent=2, sort_keys=True) + '\n').encode()


def records(bundle):
    receipt = json.loads(checked(source_file(bundle, 'receipt.json'), BUNDLE_PIN))
    hashes = receipt['files']
    tree = bundle / 'payloads'
    if tree.is_symlink():
        raise ValueError('expected private payload directory')
    read_back(tree, hashes)
    # Both Go images need the same licenses. Keep the whole notice set
    # inseparable from every program without duplicate target ownership.
    notices = [dict(input=name, path='usr/share/licenses/stock/' + name.removeprefix('notices/'), mode='0644')
               for name in sorted(hashes) if name.startswith('notices/')]
    packages = [dict(name=NOTICES, version='1-dev', depends=[], files=notices)]
    for name, (path, dependencies) in PROGRAMS.items():
        program = dict(input='installed/' + Path(path).name, path=path, mode='0755')
        packages.append(dict(name=name, version='1-dev', depends=[NOTICES, *dependencies],
                             files=[program]))
    members, _ = stage_members(packages, hashes)
    manifest = encode(dict(schema='aether-desktop-development-v1',
                           launch_abi='aether-installed-af-unix-v1', packages=packages))
    payloads = encode(dict(schema='aether-desktop-payloads-v1', files=hashes,
                           manifest_sha256=hashlib.sha256(manifest).hexdigest()))
    return {'origins.json': manifest, 'payloads.json': payloads}, members, hashes


def prepare(bundle, output):
    if output.resolve().is_relative_to(bundle.resolve()):
        raise ValueError('keep records outside the bundle')
    files, _, _ = records(bundle)
    with fresh_output(output, ROOT) as out:
        for name, data in files.items():
            (out / name).write_bytes(data)
    return {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}


def verify(bundle, root):
    evidence = root / 'desktop-evidence'
    if root.is_symlink() or evidence.is_symlink():
        raise ValueError('expected private stage directories')
    files, members, hashes = records(bundle)
    for name, data in files.items():
        checked(source_file(evidence, name), hashlib.sha256(data).hexdigest())
    rows = list(checked_stage_members(root, members, hashes, installed=True))
    return dict(scope='private stage read-back only', files=len(rows),
                programs=sum(row['mode'] == '0755' for row in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', required=True, type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--output', type=Path)
    action.add_argument('--verify-root', type=Path)
    args = parser.parse_args()
    try:
        result = (prepare(args.bundle, args.output) if args.output
                  else verify(args.bundle, args.verify_root))
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Aether stock stage: {exc}\n')
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
