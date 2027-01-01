#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Pair the reviewed status worker with a development AENFD001 supervisor."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile

from common import ROOT, fresh_output, source_file
from source import file_identity

SOURCES = Path('tools/maintenance/native_go')
WORKER = '47759cef5898ca030b3ea14e64453b8495ec35a612531d544c868440df1b928e'
PINS = {
    'sys-init/prototypes/native-supervisor/linker.ld':
        '31de78fba6ee9a2d4e041337f83d1499392503871dd8f3b40fc30071d4a3f841',
    'kernel/native_elf.zig':
        '10e0f9ca72a21e874e671da3c1a91e2da039324b113a74970c66a3eac328d3cf',
    'kernel/arch/x86_64/native_fs_roles.zig':
        '69b63f8f16c84e4f6f0f4db6630dd35f04d317316cbc5b69c3862c377d83279e',
    'kernel/arch/x86_64/native_import_roles.zig':
        '649c1a70b4407380ca1df789ed719ee430fb4c6ccaa09f0180f2a8b698f09594',
    'kernel/native_launch.zig':
        '7e5101bbfefafe3677e78eb375ab29b5f8a25f5716bdec7dff92635b32627549',
}


def checked(path, digest):
    with path.open('rb') as src:
        data = src.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024 or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'unexpected input: {path.name}')
    return data


def verify(data, worker, supervisor):
    if not 0 < len(supervisor) <= 4096 or len(data) != 48 + len(worker) + len(supervisor):
        raise ValueError('invalid supervised size')
    magic, size, code = struct.unpack_from('<8sII', data)
    if (magic != b'AENFD001' or size != len(worker) or code != len(supervisor)
            or data[16:48] != bytes(range(32)) or data[48:48 + size] != worker
            or data[48 + size:] != supervisor):
        raise ValueError('supervised read-back mismatch')


def build(root, worker_dir, work, out):
    worker = checked(source_file(worker_dir, 'aether.elf'), WORKER)
    (work / 'worker').write_bytes(worker)
    for name, digest in PINS.items():
        dest = work / (name.removeprefix('kernel/') if name.startswith('kernel/') else 'linker.ld')
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(checked(source_file(root, name), digest))
    sources = {}
    for name in ('supervisor.c', 'supervisor_test.c', 'layout.zig'):
        shutil.copyfile(source_file(ROOT, SOURCES / name), work / name)
        sources[name] = file_identity(work / name)
    (work / 'config.h').write_text('/* Standalone ABI fixture. */\n')
    env = dict(PATH=os.environ['PATH'], HOME=str(work), TMPDIR=str(work),
               ZIG_GLOBAL_CACHE_DIR=str(work / 'global'),
               ZIG_LOCAL_CACHE_DIR=str(work / 'local'))

    def run(*args):
        return subprocess.run(args, cwd=work, env=env, check=True, timeout=120,
                              text=True, stdout=subprocess.PIPE).stdout.strip()

    if run('zig', 'version') != '0.16.0':
        raise ValueError('expected Zig 0.16.0')
    flags = ('-std=c11', '-Wall', '-Wextra', '-Werror')
    run('cc', *flags, '-DHOST_TEST', 'supervisor.c', 'supervisor_test.c', '-o', 'control')
    run('./control')
    run('zig', 'test', '-j1', 'layout.zig', '--test-filter', 'status worker')
    run('zig', 'cc', *flags, '-target', 'x86_64-freestanding-none', '-Oz', '-ffreestanding',
        '-fno-stack-protector', '-mno-red-zone', '-fno-pic', '-c', 'supervisor.c', '-o', 'owner.o')
    run('zig', 'ld.lld', '-T', 'linker.ld', '--oformat=binary', 'owner.o', '-o', 'owner.raw')
    owner = (work / 'owner.raw').read_bytes()
    image = out / 'supervised.bin'
    # The two fixed development bootstrap slots follow Aether's Go harness.
    header = struct.pack('<8sII', b'AENFD001', len(worker), len(owner))
    image.write_bytes(header + bytes(range(32)) + worker + owner)
    verify(image.read_bytes(), worker, owner)
    return dict(inputs=PINS, sources=sources, worker=WORKER, supervisor=file_identity(work / 'owner.raw'),
                image=file_identity(image), zig='0.16.0', host_cc=run('cc', '--version').splitlines()[0],
                host_model='passed', layout='passed', guest='not-run', qualified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('aether', 'worker', 'output'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    try:
        for root in (args.aether, args.worker):
            if args.output.resolve().is_relative_to(root.resolve()):
                raise ValueError('keep output outside both inputs')
        with fresh_output(args.output, ROOT) as out:
            with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
                result = build(args.aether, args.worker, Path(tmp).resolve(), out)
            (out / 'receipt.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(1, f'Aether supervisor: {exc}\n')


if __name__ == '__main__':
    main()
