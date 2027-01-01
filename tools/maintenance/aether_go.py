#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Link the Desktop startup codec to Aether's freestanding Go runtime, offline."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import tarfile
import tempfile

from common import ROOT, fresh_output, source_file
from source import file_identity

PORT = Path('userland/experiments/go-runtime')
RUNTIME = ('runtime.go', 'native.go', 'stream.go', 'heap.go', 'bytes.go', 'sched.go')
PIN = '751fb00e594bb4335a276cdc22fa3f4fe7d6e03ef90f7d14b90ed22fce64f52d'
STREAM = 'da283f912282d605d3ed58d9e66e91078c96e69c6bdc38cf82e9161dd4be7e63'
SDK = '76812b213b1b2302c978d28fa52fa92d541704b9e7d9d5db8002c50e4018c4c5'


def stage_port(root, work, status=False):
    # Pin the copied build helper before loading any Python from the port.
    files = {PORT / 'fit.py': 'fit.py', Path('kernel/native_elf.zig'): 'native_elf.zig'}
    for name in ('entry.s', 'sys.s', 'admission.zig'):
        files[PORT / 'ordinary' / name] = name
    for name in (*RUNTIME, 'sched.s', 'command.s', 'host.go.in'):
        files[PORT / 'freestanding/runtime' / name] = name
    seal = hashlib.sha256()
    for path, name in sorted(files.items()):
        with source_file(root, path).open('rb') as src:
            data = src.read(1024 * 1024 + 1)
        if len(data) > 1024 * 1024:
            raise ValueError(f'oversized Aether input: {path}')
        seal.update(f'{hashlib.sha256(data).hexdigest()}  {path}\n'.encode())
        (work / name).write_bytes(data)
    if seal.hexdigest() != PIN:
        raise ValueError('unexpected Aether runtime or loader inputs')
    if status:
        with source_file(root, PORT / 'sys_aether_amd64.s').open('rb') as src:
            data = src.read(1024 * 1024 + 1)
        if hashlib.sha256(data).hexdigest() != STREAM:
            raise ValueError('unexpected byte-stream assembly')
        (work / 'sys.s').write_bytes(data)


def inspect_image(symbols, code, status=False):
    # Check each profile against its own operations and the fixed stack.
    names = set(re.findall(r'^TEXT (\S+)\(SB\)', code, re.M))
    required = {'_aether_start', 'main.main', 'main.exchange',
                'aether/desktopstart.Recognize',
                'runtime.memequal', 'runtime.write1.abi0', 'runtime.exit.abi0'}
    if status:
        required.update({'main.reply', 'runtime.read1.abi0', 'runtime.yield.abi0',
                         'runtime.Receive', 'runtime.Send', 'runtime.Yield'})
    else:
        required.add('aether/desktopstart.Request')
    allowed = required | {'runtime.Write', 'runtime.Exit', 'runtime.panicBounds',
                          'go:textfipsstart', 'go:textfipsend'}
    if not required <= names <= allowed:
        raise ValueError(f'unexpected Go closure: {sorted(names ^ required)}')
    if re.search(r'SYSCALL|SYSENTER|morestack|R12|runtime.grant|runtime.newproc', code):
        raise ValueError('unexpected native runtime dependency')
    if re.findall(r'\bINT (\S+)', code) != ['$0x81'] * (5 if status else 3) + ['$0x3'] * 2:
        raise ValueError('unexpected native traps')
    functions = {}
    for block in re.split(r'^TEXT ', code, flags=re.M)[1:]:
        name, _, body = block.partition('(SB)')
        functions[name] = body
    io_checks = (
        ('main.exchange', 'CALL runtime.Receive(SB)'),
        ('main.exchange', 'CALL runtime.Yield(SB)'),
        ('main.exchange', 'CALL main.reply(SB)'),
        ('main.reply', 'CALL runtime.Send(SB)'),
        ('runtime.Receive', 'CALL runtime.read1.abi0(SB)'),
        ('runtime.Send', 'CALL runtime.write1.abi0(SB)'),
        ('runtime.Yield', 'CALL runtime.yield.abi0(SB)'),
        ('runtime.read1.abi0', 'MOVL $0x21000, AX'),
        ('runtime.write1.abi0', 'MOVL $0x21001, AX'),
        ('runtime.yield.abi0', 'MOVL $0x1fffe, AX'),
    ) if status else (
        ('runtime.write1.abi0', 'MOVL $0x10001, AX'),
        ('main.exchange', 'CALL aether/desktopstart.Request(SB)'),
    )
    for caller, instruction in (
            *io_checks,
            ('_aether_start', 'CMPQ SP, $0x800c000'),
            ('_aether_start', 'MOVL $0x1009e, AX'),
            ('_aether_start', 'CALL main.main(SB)'),
            ('runtime.exit.abi0', 'MOVL $0x100e7, AX'),
            ('main.main', 'CALL main.exchange(SB)'),
            ('main.exchange', 'CALL aether/desktopstart.Recognize(SB)')):
        if instruction not in functions[caller]:
            raise ValueError(f'{caller}: missing {instruction}')
    frames = re.findall(r'\bSUBQ \$(0x[0-9a-f]+), SP', code)
    if sum(int(n, 16) for n in frames) + len(names) * 16 >= 8192:
        raise ValueError('ordinary stack bound exceeded')
    tls = re.search(r'^\s*([0-9a-f]+)\s+16 D runtime.tlsInit$', symbols, re.M)
    entry = re.search(r'^\s*([0-9a-f]+)\s+\d+ T _aether_start$', symbols, re.M)
    if not tls or not entry:
        raise ValueError('missing ordinary TLS or entry')
    return int(tls[1], 16), int(entry[1], 16)


def toolchain(work):
    env = dict(GOMAXPROCS='1', PATH=os.environ['PATH'], HOME=str(work), GOROOT=str(work / 'go'),
               GOENV='off', GOAMD64='v1', CGO_ENABLED='0', GOTOOLCHAIN='local',
               GOPROXY='off', GOSUMDB='off', GOWORK='off', GOTELEMETRY='off',
               GOCACHE=str(work / 'cache'), ZIG_GLOBAL_CACHE_DIR=str(work / 'zig-global'),
               ZIG_LOCAL_CACHE_DIR=str(work / 'zig-local'))

    def run(*args):
        result = subprocess.run(args, cwd=work, env=env, capture_output=True,
                                text=True, timeout=180)
        log = result.stdout + result.stderr
        if result.returncode:
            raise ValueError(f'{args[0]} failed: {log[:2048]}')
        return log

    go = work / 'go/bin/go'
    if run('zig', 'version').strip() != '0.16.0':
        raise ValueError('expected Zig 0.16.0')
    if run(go, 'env', 'GOVERSION').strip() != 'go1.27.2':
        raise ValueError('unexpected compiler')
    return env, run, go


def build(work, out, status=False):
    env, run, go = toolchain(work)
    host = work / 'host'
    (host / 'desktopstart').mkdir(parents=True)
    (host / 'runtime').mkdir()
    (host / 'go.mod').write_text('module aether\n\ngo 1.27.2\n')
    program = Path('tools/maintenance/native_go')
    if status:
        program /= 'status'
    for name in ('main.go', 'main_test.go'):
        shutil.copyfile(source_file(ROOT, program / name), host / name)
    codec = host / 'desktopstart/request.go'
    shutil.copyfile(source_file(ROOT, 'bin/FvwmPrompt/internal/desktopstart/request.go'), codec)
    shutil.copyfile(work / 'runtime.go', host / 'runtime/runtime.go')
    shutil.copyfile(work / 'host.go.in', host / 'runtime/host.go')
    tests = run(go, '-C', 'host', 'test', '-p', '1', '-v', '.')
    if '--- PASS: TestExchange' not in tests or (status and '--- PASS: TestRefusedReply' not in tests):
        raise ValueError('missing host exchange result')

    image, tls, entry, loader = link_image(
        work, env, run, go, ('entry', 'sys', 'sched', 'command'),
        ['host/desktopstart/request.go'], ['host/main.go'],
        lambda symbols, code: inspect_image(symbols, code, status))
    shutil.copyfile(image, out / image.name)
    profile = 'stream-v1-desktop-status' if status else 'ordinary-desktop-startup'
    return dict(profile=profile, qualified=False, guest='not-run',
                stream_assembly=STREAM if status else None,
                sdk=SDK, runtime_inputs=PIN, zig=run('zig', 'version').strip(),
                entry=hex(entry), tls=hex(tls), host='passed', loader=loader.strip(),
                codec=file_identity(codec), program=file_identity(host / 'main.go'),
                image=file_identity(image))


def link_image(work, env, run, go, units, codecs, program, inspector):
    # Linux selects the amd64 ELF writer only. All linked runtime code and
    # entry assembly come from the sealed Aether inputs, with no host stdlib.
    env.update(GOOS='linux', GOARCH='amd64')
    trim = ['-trimpath', str(work) + '=>aether']
    asm = [go, 'tool', 'asm', '-p', 'runtime', *trim, '-I', 'go/pkg/include']
    run(*asm, '-gensymabis', '-o', 'symabis', *(name + '.s' for name in units))
    compile_go = [go, 'tool', 'compile', *trim, '-wb=false']
    run(*compile_go, '-p', 'runtime', '-+', '-symabis', 'symabis', '-o', 'runtime.a', *RUNTIME)
    for name in units:
        run(*asm, '-o', name + '.o', name + '.s')
    run(go, 'tool', 'pack', 'r', 'runtime.a', *(name + '.o' for name in units))
    run(*compile_go, '-p', 'aether/desktopstart', '-o', 'startup.a', *codecs)
    imports = 'packagefile runtime=runtime.a\npackagefile aether/desktopstart=startup.a\n'
    (work / 'imports').write_text(imports + 'importmap aether/runtime=runtime\n')
    (work / 'linkimports').write_text(imports)
    run(*compile_go, '-p', 'main', '-l', '-importcfg', 'imports', '-o', 'main.a', *program)
    run(go, 'tool', 'link', '-importcfg', 'linkimports', '-E', '_aether_start',
        '-T', '0x201000', '-B', 'none', '-buildid=', '-w', '-o', 'raw', 'main.a')

    def inspect(name):
        return inspector(run(go, 'tool', 'nm', '-size', name),
                         run(go, 'tool', 'objdump', name))

    tls, entry = inspect('raw')
    bind = runpy.run_path(str(work / 'fit.py'))['bind_tls']
    image = work / 'aether.elf'
    image.write_bytes(bind((work / 'raw').read_bytes(), tls, entry))
    if inspect('aether.elf') != (tls, entry):
        raise ValueError('startup symbols changed')
    loader = run('zig', 'test', '--dep', 'native_elf', '-Mroot=admission.zig',
                 '-Mnative_elf=native_elf.zig')
    if 'Go: ordinary file=' not in loader:
        raise ValueError('missing loader result')
    return image, tls, entry, loader


def build_cli(description, prepare, compile_images, *, streams=False):
    parser = argparse.ArgumentParser(description=description)
    for name in ('aether', 'sdk', 'output'):
        parser.add_argument('--' + name, required=True, type=Path)
    if streams:
        parser.add_argument('--status-worker', action='store_true',
                            help='build the supervised byte-stream v1 status worker')
    args = parser.parse_args()
    try:
        if args.output.resolve().is_relative_to(args.aether.resolve()):
            raise ValueError('keep output outside the Aether checkout')
        with fresh_output(args.output, ROOT) as out:
            with tempfile.TemporaryDirectory(dir=out.parent) as directory:
                work = Path(directory).resolve()
                options = [args.status_worker] if streams else []
                prepare(args.aether, work, *options)
                with args.sdk.open('rb') as archive:
                    if hashlib.file_digest(archive, 'sha256').hexdigest() != SDK:
                        raise ValueError('unexpected Go SDK archive')
                    archive.seek(0)
                    with tarfile.open(fileobj=archive, mode='r:gz') as sdk:
                        sdk.extractall(work, filter='data')
                result = compile_images(work, out, *options)
            (out / 'receipt.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    except (OSError, ValueError, tarfile.TarError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f'Aether Go: {exc}\n')


def main():
    build_cli(__doc__, stage_port, build, streams=True)


if __name__ == '__main__':
    main()
