# SPDX-License-Identifier: GPL-2.0-or-later
"""Link-only probes of the system providers behind the #684 client SDK."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import tempfile

from static_closure import HERE, pinned, run, sdk_tools, verify_overlay
import aether_c_deps as deps
import aether_wm as wm
from source import file_identity

PAIR = 'f052c8d7c3656597c2d1ad628bc916ff2489eec468920bc9e3f2b4cb302e8195'
CLOSURE = '6e7f210aa2ebc09fe06f4007f2dc9d97671dd9f6acb5a4f8bc8fb95ae3a5dc01'


def record(name, digest):
    path = HERE / (name + '.json')
    pinned(path, {'sha256': digest})
    return json.loads(path.read_bytes())


def member_count(trace, archive, members):
    # LLD archive statistics omit whole archives. Trace lists each input.
    prefix = str(archive) + '('
    actual = [line[len(prefix):-1] for line in trace.splitlines()
              if line.startswith(prefix) and line.endswith(')')]
    if not members or Counter(actual) != Counter(members):
        raise ValueError(f'incomplete archive extraction: {archive}')
    return len(actual)


def link_one(tools, work, crt, runtime, archives, output):
    support = work / 'support'
    trace = run(
        tools['lld'], '--threads=1', '-static', '--no-undefined',
        '--trace', '-z', 'noexecstack', '-z', 'relro', crt / 'crt1.o', crt / 'crti.o',
        support / 'aether_tls.o', work / 'main.o',
        '--whole-archive', archives[0], '--no-whole-archive', *archives[1:],
        '--whole-archive', runtime, '--no-whole-archive', crt / 'libc.a',
        crt / 'crtn.o', support / 'builtins.a', '-o', output)
    members = run(tools['ar'], 't', archives[0]).splitlines()
    return member_count(trace, archives[0], members)


def compare(sdk, runtime, builddir, work):
    pair = record('pair', PAIR)
    closure = record('static-closure', CLOSURE)
    inventory = record('static-inputs', closure['inventory_sha256'])
    if pair['sdk'] != deps.SDK or pair['clients'] != inventory['sysroot_sha256']:
        raise ValueError('inconsistent SDK pins')
    tools = sdk_tools(sdk)
    pinned(runtime, {'sha256': pair['runtime']})
    clients = builddir / 'port52-module/native'
    root = verify_overlay(clients, pair['clients'])
    compiler = builddir / 'port52-native-wm-20261218/compiler-rt-21.1.8.src.tar.xz'
    pinned(compiler, {'sha256': pair['compiler_rt']})
    support = work / 'support'
    support.mkdir()
    wm.extract_runtime(compiler, support, work / 'LICENSE.TXT')
    wm.cross_file(work, tools, sdk, runtime, root, lambda args: run(*args))
    main = work / 'main.c'
    main.write_text('int main(void) { return 0; }\n')
    run(tools['clang'], '--no-default-config', '--target=x86_64-linux-musl',
        '-nostdinc', '-c', main, '-o', work / 'main.o')
    crt = sdk / 'stage/usr/lib'
    output = work / 'probe'
    results = {}
    for package, row in closure['packages'].items():
        if not row['order']:
            continue
        archives = [root / inventory['pkg_config'][name]['archive'].lstrip('/')
                    for name in row['order']]
        members = link_one(tools, work, crt, runtime, archives, output)
        elf = run(tools['readelf'], '-h', '-l', '-d', '-r', output)
        names = run(tools['nm'], output)
        deps.check_static(elf, names, deps.COMMON_SYMBOLS)
        results[package] = dict(file_identity(output), primary_members=members)
    return {'pair_sha256': PAIR, 'closure_sha256': CLOSURE, 'links': results}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ('sdk', 'runtime', 'builddir'):
        parser.add_argument('--' + option, required=True, type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        try:
            result = compare(args.sdk.resolve(), args.runtime, args.builddir, Path(tmp))
        except subprocess.CalledProcessError as error:
            raise SystemExit(error.stderr) from error
    print(json.dumps(result, sort_keys=True, indent=2))
