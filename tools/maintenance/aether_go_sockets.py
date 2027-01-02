#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Build the isolated stock Go pair and exercise the Aether socket owner offline."""
import hashlib
import os
from pathlib import Path
import re
import shutil

import aether_go as native
from common import ROOT, source_file
from source import file_identity

PROGRAM = Path('tools/maintenance/native_go/socket')
CODEC = Path('bin/FvwmPrompt/internal/desktopstart')
OWNER = Path('sys-init/prototypes/native-filesystem-session')
INPUTS = {
    'entry.s': 'e7a33544542160846425959df3329c210af1c1153da5134cd488c313e8651582',
    'sys.s': 'd3dd724106b24e556cff17d7a94083a3de615278267a1daaa1633d8c90fd0771',
    'stream.go': '4d4834cbe42d0094c080e8965cca28c3f3d7836e837f19fd0a68a576ef0b103d',
    'desktop_socket.rs': '1bb85e48a87d3b5d0c24c7caa2d1ced25421a5e674f45c666abd58f0731140a2',
    'startup.rs': 'c01ffe7a469a71b3bc75111c2ccf8f05dca1b0f5fe456f8f2d3382494b5f607e',
    'fd_startup.rs': '2081d57c3d09edb4fe72a1e4ec79e5ae27eade50c9208b4efb2a952bebd45294',
}
LIVE_INPUTS = {**INPUTS, 'desktop_socket.rs':
               '1d88411c43e5291367154d9593bf19b43b7763431bc74f2503f4e1fc35b7c1ef'}
LIVE_SOURCES = ['live.go', 'display.go']
ROLES = {'panel': 'FvwmDesktop', 'worker': 'fvwm-desktop-worker'}


def stage(root, work, *, live=False):
    native.stage_port(root, work)
    for name, digest in (LIVE_INPUTS if live else INPUTS).items():
        parent = OWNER if name.endswith('.rs') else native.PORT / 'installed'
        with source_file(root, parent / name).open('rb') as stream:
            data = stream.read(1024 * 1024 + 1)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f'unexpected socket input: {name}')
        (work / name).write_bytes(data)
    host = work / 'host'
    (host / 'desktopstart').mkdir(parents=True)
    (host / 'runtime').mkdir()
    (host / 'go.mod').write_text('module aether\n\ngo 1.27.2\n')
    for name in ('request.go', 'pipe.go', 'startup.go', 'startup_test.go'):
        shutil.copyfile(source_file(ROOT, CODEC / name), host / 'desktopstart' / name)
    shutil.copyfile(source_file(ROOT, PROGRAM / 'owner.rs'), work / 'owner.rs')
    shutil.copyfile(source_file(ROOT, PROGRAM / 'host.go.in'), host / 'runtime/host.go')
    shutil.copyfile(source_file(ROOT, PROGRAM / 'main_test.go'), host / 'main_test.go')
    if live:
        shutil.copyfile(source_file(ROOT, PROGRAM / 'module.rs'), work / 'module.rs')
        shutil.copyfile(source_file(ROOT, PROGRAM / 'live_test.go'), host / 'live_test.go')
        shutil.copyfile(source_file(ROOT, PROGRAM / 'display.rs'), work / 'display.rs')
        for name in LIVE_SOURCES:
            text = source_file(ROOT, PROGRAM / name).read_text()
            (work / name).write_text(text)
            (host / name).write_text(text.replace('//go:nosplit\n', ''))
    client = source_file(ROOT, PROGRAM / 'main.go').read_text()
    (work / 'main.go').write_text(client)
    # Only the freestanding target has a fixed stack without GC barriers.
    for path in (host / 'main.go', host / 'desktopstart/startup.go'):
        text = client if path.name == 'main.go' else path.read_text()
        if path.name == 'startup.go':
            (work / 'startup.go').write_text(text)
        path.write_text(text.replace('//go:nosplit\n', ''))


def select(work, role, persistent=False, readback=False):
    (work / 'host/role.go').write_text('package main\nconst panel = ' +
                                      ('true' if role == 'panel' else 'false') + '\n' +
                                      ('const persistent = true\nconst readback = ' + str(readback).lower() + '\n' if persistent else
                                       'const persistent = false\nfunc session(uint64) bool { return false }\n'))


def exercise(work, run, go, live=False, readback=False):
    run(go, '-C', 'host', 'test', '-p', '1', './desktopstart')
    for role in ROLES:
        select(work, role, live, readback)
        run(go, '-C', 'host', 'test', '-c', '-o', work / (role + '.test'),
            'main.go', 'role.go', 'main_test.go', *([*LIVE_SOURCES, 'live_test.go'] if live else []))
        run('./' + role + '.test', '-test.run=^TestRefusal$')
        if live:
            log = run('./' + role + '.test', '-test.run=^TestLive$', '-test.v')
            if '--- PASS: TestLive ' not in log:
                raise ValueError('missing live session controls')
    rust = ['rustc', '--edition=2024', '--cfg', 'native_package_hash',
            '--cfg', 'native_desktop_stock', '--cfg', 'native_desktop_services']
    if live:
        rust += ['--cfg', 'live_panel']
    if readback:
        rust += ['--cfg', 'readback']
    if not run('rustc', '--version').startswith('rustc 1.98.0 '):
        raise ValueError('unexpected Rust compiler')
    (work / 'identity.rs').write_text('pub mod startup;\n')
    run(*rust, '--crate-name', 'abi29_dispatch_core', '--crate-type=rlib', 'identity.rs')
    run(*rust, '--crate-type=rlib', 'fd_startup.rs', '--extern',
        'abi29_dispatch_core=libabi29_dispatch_core.rlib')
    run(*rust, 'owner.rs', '-L', '.', '--extern', 'abi29_dispatch_core=libabi29_dispatch_core.rlib',
        '--extern', 'fd_startup=libfd_startup.rlib')
    results = {}
    for name, args in [('ordinary', []), ('short', ['--short'])]:
        log = run('./owner', *args)
        rounds = 2 if readback else 4 if live else 1
        if sorted(log.splitlines()) != [f'role 1 sent {56 * rounds} bytes', f'role 3 sent {89 * rounds} bytes']:
            raise ValueError(f'missing socket exchange: {name}')
        results[name] = sorted(log.splitlines())
    return results


def inspect_image(symbols, code, live_role=None, readback=False):
    decoder = 'aether/desktopstart.(*Startup).Decode'
    required = {'_aether_start', decoder, 'go:textfipsstart', 'go:textfipsend'}
    required.update('main.' + name for name in
                    ('main', 'start', 'run', 'move', 'put', 'result', 'rpc', 'transfer', 'exchange'))
    required.update('runtime.' + name for name in
                    ('Exit', 'Call', 'Channels', 'RawRead', 'RawWrite', 'Yield',
                     'read1.abi0', 'write1.abi0', 'yield.abi0', 'exit.abi0', 'call.abi0'))
    if live_role:
        required.remove('main.exchange')
        required.add('main.session')
        if live_role == 'panel':
            required.update('main.' + n for n in
                            ('pipeIO', 'emit', 'word64', 'refresh', 'statusMessage', 'events',
                             'xword', 'xput', 'xio', 'skipSetup', 'xheader', 'openDisplay',
                             'drawRefresh', 'displayEvent'))
            if readback:
                required.remove('main.displayEvent')
                required.remove('main.statusMessage')
                required.update(('main.observeWindow', 'main.samplePixel'))
            required.update('aether/desktopstart.(*Endpoint).' + n
                            for n in ('begin', 'Read', 'Write', 'Complete'))
        else:
            required.add('main.workerLoop')
    allowed = required | {'runtime.panicBounds', 'runtime.panicunsafeslicelen',
                          'runtime.panicunsafeslicenilptr'}
    functions = {}
    for block in re.split(r'^TEXT ', code, flags=re.M)[1:]:
        name, _, body = block.partition('(SB)')
        functions[name] = body
    if not required <= functions.keys() <= allowed or re.search(r'SYSCALL|SYSENTER|morestack', code):
        raise ValueError(f'unexpected installed socket closure: missing {required - functions.keys()}, '
                         f'extra {functions.keys() - allowed}')
    if re.findall(r'\bINT (\S+)', code) != ['$0x81'] * 6 + ['$0x3'] * 2:
        raise ValueError('unexpected installed socket traps')
    for caller, instruction in (
            ('_aether_start', 'CMPQ SP, $0x800c000'),
            ('_aether_start', 'MOVL $0x1009e, AX'),
            ('_aether_start', 'CALL main.main(SB)'),
            ('main.main', 'CALL main.start(SB)'),
            ('main.start', 'CALL main.run(SB)'),
            ('main.run', 'CALL ' + decoder + '(SB)'),
            ('main.run', 'MOVL $0x20004, AX'),
            ('main.run', 'CALL main.session(SB)' if live_role else 'CALL main.exchange(SB)'),
            ('main.move', 'CALL runtime.RawRead(SB)'),
            ('main.move', 'CALL runtime.RawWrite(SB)'),
            ('runtime.read1.abi0', 'MOVL $0x24001, AX'),
            ('runtime.write1.abi0', 'MOVL $0x24002, AX'),
            ('runtime.yield.abi0', 'MOVL $0x1fffe, AX'),
            ('runtime.exit.abi0', 'MOVL $0x100e7, AX')):
        if instruction not in functions[caller]:
            raise ValueError(f'{caller}: missing {instruction}')
    if live_role:
        calls = [('session', 'events'), ('events', 'emit'), ('events', 'refresh'),
                 ('events', 'openDisplay'), ('events', 'displayEvent'),
                 ('displayEvent', 'drawRefresh'), ('displayEvent', 'refresh')] \
            if live_role == 'panel' else [('session', 'workerLoop')]
        if readback and live_role == 'panel':
            calls = calls[:4] + [('events', 'observeWindow'), ('observeWindow', 'drawRefresh'),
                                 ('observeWindow', 'samplePixel'), ('observeWindow', 'refresh')]
        for caller, callee in calls:
            if f'CALL main.{callee}(SB)' not in functions['main.' + caller]:
                raise ValueError(f'{caller}: missing {callee}')
    instructions = re.findall(r'0x[0-9a-f]+\s+[0-9a-f]+\s+([^\n]+)', functions['runtime.call.abi0'])
    ops = [line.strip() for line in instructions]
    trap = ops.index('INT $0x81')
    if ops[trap-2:trap] != ['XORQ R8, R8', 'XORQ R9, R9']:
        raise ValueError('reserved syscall operands')
    frames = re.findall(r'\bSUBQ \$(0x[0-9a-f]+), SP', code)
    if sum(int(n, 16) for n in frames) + len(functions) * 16 >= 8192:
        raise ValueError('socket stack bound exceeded')
    tls = re.search(r'^\s*([0-9a-f]+)\s+16 D runtime.tlsInit$', symbols, re.M)
    entry = re.search(r'^\s*([0-9a-f]+)\s+\d+ T _aether_start$', symbols, re.M)
    if not tls or not entry:
        raise ValueError('missing socket TLS or entry')
    return int(tls[1], 16), int(entry[1], 16)


def build(work, out, *, live=False, readback=False):
    env, run, go = native.toolchain(work)
    env['RUSTUP_HOME'] = os.environ.get('RUSTUP_HOME', str(Path.home() / '.rustup'))
    exchange = exercise(work, run, go, live, readback)
    images = {}
    codecs = ['host/desktopstart/request.go', 'host/desktopstart/pipe.go', 'startup.go']
    for role, name in ROLES.items():
        select(work, role, live, readback)
        image, tls, entry, loader = native.link_image(
            work, env, run, go, ('entry', 'sys', 'sched'), codecs,
            ['main.go', 'host/role.go'] + (LIVE_SOURCES if live else []),
            lambda symbols, code: inspect_image(symbols, code, role if live else None, readback))
        shutil.copyfile(image, out / name)
        (out / name).chmod(0o755)
        images[name] = dict(**file_identity(image), tls=hex(tls), entry=hex(entry),
                            role=file_identity(work / 'host/role.go'), loader=loader.strip())
    if len({image['sha256'] for image in images.values()}) != 2:
        raise ValueError('identical socket images')
    profile = 'development-live-module' if live else 'development-stock-sockets'
    if readback:
        profile = 'development-panel-readback'
    sources = [*codecs, 'main.go'] + (LIVE_SOURCES if live else [])
    return dict(profile=profile, qualified=False, guest='not-run',
                sdk=native.SDK, runtime_inputs=native.PIN, installed_inputs=LIVE_INPUTS if live else INPUTS,
                sources={path: file_identity(work / path) for path in sources},
                rust=run('rustc', '--version').strip(), zig=run('zig', 'version').strip(),
                exchange=exchange, images=images)


if __name__ == '__main__':
    native.build_cli(__doc__, stage, build)
