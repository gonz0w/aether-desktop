#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Exercise panel and worker pipe messages against Aether's host owner."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from common import ROOT, source_file

OWNER = Path('sys-init/prototypes/native-filesystem-session')
PIN = '18233ed3faebf59c0e606171d3d58b80b4914cd59df6172983d2a1f8b49dcc81'
PROFILE = ('native_package_hash', 'native_desktop', 'fs_process_views', 'fs_wait',
           'fs_namespace', 'fs_lifetimes', 'fs_mixed', 'fs_in_place',
           'fs_bulk', 'fs_runtime', 'fs_activation', 'fs_names',
           'fs_directories', 'fs_metadata')


def stage(root, work):
    seal = hashlib.sha256()
    for name in ('children', 'desktop_exec', 'fd_startup', 'fork_pipe',
                 'fork_streams', 'lib', 'startup'):
        file = name + '.rs'
        with source_file(root, OWNER / file).open('rb') as src:
            data = src.read(1024 * 1024 + 1)
        if len(data) > 1024 * 1024:
            raise ValueError('oversize owner input')
        seal.update(f'{hashlib.sha256(data).hexdigest()}  {file}\n'.encode())
        (work / file).write_bytes(data)
    if seal.hexdigest() != PIN:
        raise ValueError('unexpected Aether owner inputs')
    shutil.copyfile(source_file(ROOT, 'tools/maintenance/native_go/session.rs'), work / 'session.rs')


def stock_driver(root, work):
    # Instrument only the pinned host fixture in private scratch. Expose
    # post-exec records before the existing stream relay starts.
    with source_file(root, OWNER / 'stock_pair.rs').open('rb') as src:
        data = src.read(1024 * 1024 + 1)
    if hashlib.sha256(data).hexdigest() != (
            '1debdcda76e60a85667fc3b28c26a99f6b3cb40eac55e5055f28284b200be4a1'):
        raise ValueError('unexpected stock pair fixture')
    # The panel handshake reads stdin before the worker relay. Leave stdin
    # unlocked across exercise so the handshake cannot lock it recursively.
    source = data.decode().replace('std::io::stdin().lock()', 'std::io::stdin()')
    for marker, addition in (
            ('let mut service = owner();', 'panel_reply(&mut manager, &panel);'),
            ('tx.write_all(&worker.inherited)', 'tx.write_all(&worker.startup).unwrap();')):
        if source.count(marker) != 1:
            raise ValueError('unexpected stock relay layout')
        source = source.replace(marker, addition + '\n    ' + marker)
    hook = source_file(ROOT, 'tools/maintenance/native_go/stock.rs')
    (work / 'stock.rs').write_text(source + '\n' + hook.read_text())


def check(root, work, stock=False):
    stage(root, work)
    env = dict(os.environ, GOWORK='off', GOENV='off', GOPROXY='off', GOSUMDB='off',
               GOTOOLCHAIN='local', CGO_ENABLED='0', GOMAXPROCS='2', GOTELEMETRY='off',
               FVWM_SESSION_OWNER=str(work / 'owner'), FVWM_SESSION_WORKER=str(work / 'worker'))
    for name in ('GOOS', 'GOARCH', 'GOFLAGS', 'RUSTC_WRAPPER'):
        env.pop(name, None)
    go = ROOT / 'bin/FvwmPrompt'

    def run(*args, cwd=work, extra=None):
        result = subprocess.run(args, env=env | (extra or {}), cwd=cwd,
                                timeout=120, text=True, stdout=subprocess.PIPE)
        if result.returncode:
            print(result.stdout[-4096:], end='')
            result.check_returncode()
        return result.stdout

    if run('go', 'env', 'GOVERSION').strip() != 'go1.27.2':
        raise ValueError('expected Go 1.27.2')
    rust = ['rustc']
    if not run(*rust, '--version').startswith('rustc 1.98.0 '):
        raise ValueError('expected Rust 1.98.0')
    rust += ['--edition=2024', '-Dwarnings', '-Ldependency=.']
    rust += ['--cfg=' + flag for flag in PROFILE]
    for name, src in [('abi29_dispatch_core', 'lib'), ('fd_startup', 'fd_startup'),
                      ('fork_streams', 'fork_streams'), ('desktop_exec', 'desktop_exec')]:
        out = f'lib{name}.rlib'
        run(*rust, '--crate-type=lib', '--crate-name=' + name, src + '.rs', '-o', out)
        rust += ['--extern', name + '=' + out]
    if stock:
        stock_driver(root, work)
        env['FVWM_SESSION_STOCK'] = '1'
    else:
        env.pop('FVWM_SESSION_STOCK', None)
    run(*rust, 'stock.rs' if stock else 'session.rs', '-o', 'owner')

    asm = run('go', 'tool', 'compile', '-S', '-p', 'desktopstart', '-o', work / 'pipe.o',
              'internal/desktopstart/pipe.go', 'internal/desktopstart/startup.go',
              cwd=go, extra={'GOOS': 'linux', 'GOARCH': 'amd64'})
    calls = set(re.findall(r't=R_CALL (\S+)\+0', asm))
    if calls != {'runtime.panicBounds', 'desktopstart.(*Endpoint).begin'}:
        raise ValueError(f'unexpected amd64 pipe calls: {calls}')
    run('go', 'test', '-mod=vendor', '-tags=aether_session_test', '-c',
        '-o', work / 'worker', './cmd/fvwmdesktopworker', cwd=go)
    log = run('go', 'test', '-mod=vendor', '-tags=aether_session_test', '-count=1',
              '-v', '-run', '^TestSessionStatus$', './internal/desktopcontroller', cwd=go)
    print(log, end='')
    if ((stock and 'panel reply received by manager' not in log) or
            '--- PASS: TestSessionStatus' not in log or
            any(f'generation {i}: request 52, response 89, worker reaped' not in log
                for i in (1, 2))):
        raise ValueError('missing panel result')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--aether', required=True, type=Path)
    parser.add_argument('--stock', action='store_true')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        check(args.aether, Path(directory).resolve(), args.stock)
