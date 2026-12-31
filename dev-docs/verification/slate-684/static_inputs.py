# SPDX-License-Identifier: GPL-2.0-or-later
"""Reproduce the read-only Desktop #684 client and symbol inventory."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools/maintenance'))
from aether_clients import verify_overlay
from source import file_identity


def pinned(path, expected):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'expected regular file: {path}')
    actual = file_identity(path)
    if any(actual[key] != value for key, value in expected.items()):
        raise ValueError(f'changed input: {path}')
    return actual


def source_archive(builddir, path, expected):
    # The three graphics tarballs share retained copies with earlier builds.
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(builddir.resolve(strict=True)):
        raise ValueError(f'source outside build directory: {path}')
    return pinned(resolved, expected)


def definitions(nm, path):
    output = subprocess.run(
        [nm, '--extern-only', '--defined-only', '--format=posix', path],
        check=True, capture_output=True, text=True, timeout=15)
    if output.stderr:
        raise ValueError(output.stderr)
    names = set()
    for line in output.stdout.splitlines():
        if not line or line.endswith(':'):
            continue
        name, kind, _, _ = line.split()
        if kind == 'T':
            names.add(name)
    if not names:
        raise ValueError(f'no external text symbols: {path}')
    return names


def matches(libraries, programs):
    owners = Counter(name for names in libraries.values() for name in names)
    result = {}
    for library, names in libraries.items():
        unique = {name for name in names if owners[name] == 1}
        result[library] = {program: len(unique & defined)
                           for program, defined in programs.items()}
    return result


def inventory(builddir, stage, nm):
    records = {}
    for name, digest in (
        ('dependencies', '1b228503e74ed77305749b5390d3e6b6227b23b44401b4bf148dd0c183d9dcad'),
        ('pair', 'f052c8d7c3656597c2d1ad628bc916ff2489eec468920bc9e3f2b4cb302e8195'),
    ):
        path = HERE / (name + '.json')
        pinned(path, {'sha256': digest})
        records[name] = json.loads(path.read_text())
    pair = records['pair']
    sources = {}
    for recipe, folder in [('client_recipe', 'c-package'),
                           ('graphics_and_desktop_recipe', 'event-fontconfig')]:
        inputs = builddir / f'port52-{folder}-20261218/inputs'
        for name, expected in records['dependencies'][recipe].items():
            sources[name] = source_archive(builddir, inputs / name, expected)

    clients = builddir / 'port52-module/native'
    root = verify_overlay(clients, pair['clients'])
    binaries = {}
    identities = {target: {k: info[k] for k in ('bytes', 'sha256')}
                  for target, info in pair['files'].items()}
    for target, expected in identities.items():
        package = 'aether-desktop' if target.endswith('/fvwm3') else 'fvwm-mfl'
        path = stage / package / target.lstrip('/')
        pinned(path, expected)
        binaries[target] = path

    lib = root / 'usr/lib'
    archives = {path.name: definitions(nm, path) for path in lib.glob('*.a')}
    programs = {path.name: definitions(nm, path) for path in binaries.values()}
    counts = matches(archives, programs)
    packages = {}
    # Only the pinned overlay's generated, single-library .pc format applies.
    for pc in (lib / 'pkgconfig').glob('*.pc'):
        fields = dict(line.split(': ', 1) for line in pc.read_text().splitlines()
                      if ': ' in line)
        row = {'version': fields['Version'],
               'requires_private': fields['Requires.private'].split()}
        if fields['Libs']:
            flag = fields['Libs'].split()[-1]
            archive = 'lib' + flag.removeprefix('-l') + '.a'
            path = lib / archive
            row.update(archive='/' + path.relative_to(root).as_posix(),
                       **file_identity(path), text_matches=counts.pop(archive))
        packages[pc.stem] = row
    if counts:
        raise ValueError(f'unmapped archives: {sorted(counts)}')
    verify_overlay(clients, pair['clients'])
    for target, path in binaries.items():
        pinned(path, identities[target])
    return {'target': pair['target'], 'sysroot_sha256': pair['clients'],
            'programs': {k: v['sha256'] for k, v in pair['files'].items()},
            'source_archives': sources, 'pkg_config': packages}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ('nm', 'builddir', 'stage'):
        parser.add_argument('--' + option, type=Path, required=True)
    print(json.dumps(inventory(**vars(parser.parse_args())), sort_keys=True, indent=2))
