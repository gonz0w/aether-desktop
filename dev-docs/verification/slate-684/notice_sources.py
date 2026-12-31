# SPDX-License-Identifier: GPL-2.0-or-later
"""Compare the #684 stage notices with retained inputs without extracting trees."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile

from static_inputs import HERE, pinned, source_archive

ROOT = HERE.parents[2]
LIMIT = 1024 * 1024
INPUTS = '1b228503e74ed77305749b5390d3e6b6227b23b44401b4bf148dd0c183d9dcad'
PAIR = 'f052c8d7c3656597c2d1ad628bc916ff2489eec468920bc9e3f2b4cb302e8195'
AETHER_LICENSE = '904f4df177e4f135c1c39893a81db4c5199909a3bd9a2f5ad7c449fab7e92c1c'
MUSL = 'b870108ec5e7790e9f9919064f1b9421d62d5f9b0e6c230c6adf7ea2da62e97b'


def read_pin(path, digest):
    pinned(path, {'sha256': digest})
    return path.read_bytes()


def members(archive, names):
    found = {}
    with tarfile.open(archive, 'r|*') as stream:
        for entry in stream:
            if entry.name not in names:
                continue
            if (entry.name in found or not entry.isfile()
                    or not 0 < entry.size <= LIMIT):
                raise ValueError(f'unexpected notice member: {entry.name}')
            found[entry.name] = stream.extractfile(entry).read(entry.size)
    if found.keys() != names:
        raise ValueError(f'missing in {archive}: {names - found.keys()}')
    return found


def check_notice(path, data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'source differs from payload: {path}')
    pinned(path, {'bytes': len(data), 'sha256': digest})


def compare(candidate, builddir, deps):
    inputs = json.loads(read_pin(HERE / 'dependencies.json', INPUTS))
    pair = json.loads(read_pin(HERE / 'pair.json', PAIR))
    evidence = candidate / 'stage/desktop-evidence'
    manifest = json.loads(read_pin(evidence / 'origins.json', inputs['origins_sha256']))
    payload = json.loads(read_pin(evidence / 'payloads.json', inputs['payload_sha256']))
    stage = candidate / 'stage/stage'
    entries = {f['input']: (p['name'], f['path']) for p in manifest['packages']
               for f in p['files'] if f['input'].startswith('notices/')}
    results = {}

    def record(name, source, data):
        key = 'notices/' + name
        owner, target = entries[key]
        digest = payload['files'][key]
        check_notice(stage / owner / target, data, digest)
        results[key] = dict(package=owner, path='/' + target, source=source,
                            sha256=digest, bytes=len(data))

    # Resolve the client and server versions independently, even for common names.
    ports = deps / 'r1-ports/.deps'
    for recipe, folder, group in (
        ('origins_inputs', ports / 'x11', 'xvfb'),
        ('client_recipe', builddir / 'port52-c-package-20261218/inputs', 'fvwm'),
        ('graphics_and_desktop_recipe', builddir / 'port52-event-fontconfig-20261218/inputs', 'fvwm'),
    ):
        prefix = 'notices/' + group + '/'
        for name, pin in inputs[recipe].items():
            archive = folder / name
            source_archive(deps if group == 'xvfb' else builddir, archive, pin)
            directory = name.split('.tar.')[0] + '/'
            names = {key[len(prefix):] for key in entries if key.startswith(prefix + directory)}
            if not names:
                raise ValueError(f'no selected notices: {name}')
            for member, data in members(archive, names).items():
                record(group + '/' + member, name + ':' + member, data)

    host = inputs['host_compiler']
    go = ports / 'go-bootstrap' / host['archive']
    source_archive(deps, go, {k: host[k] for k in ('bytes', 'sha256')})
    record('go-command-client/LICENSE.go', go.name + ':go/LICENSE',
           members(go, {'go/LICENSE'})['go/LICENSE'])
    compiler = builddir / 'port52-native-wm-20261218/compiler-rt-21.1.8.src.tar.xz'
    pinned(compiler, {'sha256': pair['compiler_rt']})
    member = 'compiler-rt-21.1.8.src/LICENSE.TXT'
    record('aether/compiler-rt-LICENSE.TXT', compiler.name + ':' + member,
           members(compiler, {member})[member])

    def desktop(path):
        return subprocess.check_output(['git', 'show', inputs['desktop']['commit'] + ':' + path],
                                       cwd=ROOT, timeout=15)

    for path in ('COPYING', 'THIRD_PARTY_NOTICES.md', 'libs/queue.h'):
        record('fvwm/aether-desktop/' + Path(path).name, 'Desktop:' + path, desktop(path))
    record('go-command-client/COPYING.desktop', 'Desktop:COPYING', desktop('COPYING'))
    header, end, _ = desktop('libs/cJSON.c').partition(b'*/')
    if not end:
        raise ValueError('missing cJSON notice terminator')
    record('aether/cJSON-LICENSE.txt', 'Desktop:libs/cJSON.c (header)', header + end + b'\n')
    record('aether/LICENSE', 'Aether:LICENSE', read_pin(candidate / 'os/LICENSE', AETHER_LICENSE))
    musl = read_pin(deps / 'native-current/sdk/COPYRIGHT.musl', MUSL)
    for name in ('aether/COPYRIGHT.musl', 'fvwm/aether-desktop/COPYRIGHT.musl'):
        record(name, 'SDK:COPYRIGHT.musl', musl)
    if results.keys() != entries.keys() or len(results) != 123:
        raise ValueError('incomplete #684 notice comparison')
    return dict(manifest_sha256=inputs['origins_sha256'], payload_sha256=inputs['payload_sha256'],
                desktop=inputs['desktop']['commit'], notices=results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ('candidate', 'builddir', 'deps'):
        parser.add_argument('--' + option, type=Path, required=True)
    print(json.dumps(compare(**vars(parser.parse_args())), sort_keys=True, indent=2))
