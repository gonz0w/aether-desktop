#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Build an offline image and font overlay for Aether's native x86_64 SDK."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile

from ci_assets import PNG_SOURCE
from common import ROOT, fresh_output
from source import file_identity

# Aether scripts/home_runtime.py pins the SDK manifest and UTC v3 archive.
SDK = 'f6bc6d6da3b051e1e4617e60ae256cbd35d193b608631ac29f7c42dbe73b13dc'
RUNTIME = '693518d97acafe99f427cae5b42b5cc7aea7f0e8656c17f185fc8c24a0e06150'
SOURCES = {
    'zlib-1.3.2.tar.gz': (1502830,
        'bb329a0a2cd0274d05519d61c667c062e06990d72e125ee2dfa8de64f0119d16'),
    PNG_SOURCE['name']: (PNG_SOURCE['size'], PNG_SOURCE['sha256']),
    'freetype-2.14.3.tar.xz': (2670220,
        '36bc4f1cc413335368ee656c42afca65c5a3987e8768cc28cf11ba775e785a5f'),
}
REQUIRED_SYMBOLS = {'_start', 'main', 'sigaction', 'sigemptyset', 'image_png_decode',
                    'FImageSizeIsSafe', 'png_read_info', 'inflate', 'FT_Init_FreeType',
                    'aether_runtime_init'}


def verify(path, digest):
    if not path.is_file() or file_identity(path)['sha256'] != digest:
        raise ValueError(f'missing or mismatched input: {path}')


def sdk_tools(sdk):
    seal = sdk / 'SHA256SUMS'
    verify(seal, SDK)
    pins = {}
    for line in seal.read_text().splitlines():
        digest, name = line.split('  ', 1)
        pins[name] = digest
    # No extra headers, including one that shadows an absent SDK header.
    stage = sdk / 'stage'
    found = set()
    for path in stage.rglob('*'):
        if path.is_symlink():
            raise ValueError(f'symlink in SDK stage: {path}')
        if not path.is_dir():
            found.add(path.relative_to(sdk).as_posix())
    if stage.is_symlink() or found != {n for n in pins if n.startswith('stage/')}:
        raise ValueError('unexpected SDK stage contents')
    for name in sorted(found | {'tools.lock.json'}):
        verify(sdk / name, pins[name])
    lock = json.loads((sdk / 'tools.lock.json').read_bytes())['tools']
    tools = {}
    for role in ('clang', 'ar', 'lld', 'readelf', 'nm'):
        tools[role] = Path(lock[role]['path'])
        verify(tools[role], lock[role]['sha256'])
    return tools


def unpack(inputs, name, work):
    size, digest = SOURCES[name]
    with (inputs / name).open('rb') as stream:
        data = stream.read(size + 1)
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'wrong source archive: {name}')
    directory = name.split('.tar.')[0]
    # Consume exactly the bytes verified above. No archive scripts or links.
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:*') as archive:
        for member in archive:
            path = Path(member.name)
            if (not path.parts or path.parts[0] != directory or '..' in path.parts
                    or not (member.isdir() or member.isfile())):
                raise ValueError(f'unexpected archive member: {member.name}')
            if member.isfile():
                out = work / path
                out.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as src, out.open('xb') as dst:
                    shutil.copyfileobj(src, dst)
    return work / directory


def pkg_config(lib):
    pc = lib / 'pkgconfig'
    pc.mkdir()
    # FreeType uses its libtool interface version in freetype2.pc.
    for name, version, link, subdir, requires in (
            ('zlib', '1.3.2', 'z', '', ''),
            ('libpng', '1.6.59', 'png16', '', 'zlib'),
            ('freetype2', '26.6.20', 'freetype', '/freetype2', 'libpng zlib')):
        (pc / (name + '.pc')).write_text(
            'prefix=/usr\nlibdir=${prefix}/lib\nincludedir=${prefix}/include\n\n'
            f'Name: {name}\nDescription: Aether static {name}\nVersion: {version}\n'
            f'Requires.private: {requires}\nLibs: -L${{libdir}} -l{link}\n'
            f'Cflags: -I${{includedir}}{subdir}\n')


def check_link(elf, symbols):
    if (not re.search(r'Type:\s+EXEC\b', elf)
            or not re.search(r'Machine:.*X86-64', elf)
            or 'INTERP' in elf or '(NEEDED)' in elf):
        raise ValueError('expected static x86_64 ELF executable')
    if len(re.findall(r'^\s*TLS\s+0x', elf, re.M)) != 1:
        raise ValueError('Aether application needs a TLS segment')
    # Aether scripts/fs_home_launch.py permits only the crt _DYNAMIC marker.
    imports = set(re.findall(r'^\s+[Uwv]\s+(\S+)$', symbols, re.M))
    if imports - {'_DYNAMIC'} or 'There are no relocations in this file.' not in elf:
        raise ValueError('unexpected runtime imports or relocations')
    defined = set(re.findall(r'^\S+\s+[TW]\s+(\S+)$', symbols, re.M))
    missing = sorted(REQUIRED_SYMBOLS - defined)
    if missing:
        raise ValueError('missing linked definitions: ' + ', '.join(missing))


def build(sdk, runtime, inputs, out, work):
    tools = sdk_tools(sdk)
    verify(runtime, RUNTIME)
    zlib, png, ft = [unpack(inputs, name, work) for name in SOURCES]
    usr = out / 'sysroot/usr'
    include, lib = usr / 'include', usr / 'lib'
    include.mkdir(parents=True)
    lib.mkdir()
    base = sdk / 'stage/usr'
    # Match Aether's compiler convention. The SDK supplies native headers,
    # crt and libc. Never use the compiler driver's host linker defaults.
    cc = [tools['clang'], '--no-default-config', '--target=x86_64-linux-musl',
          '--sysroot=' + str(sdk / 'stage'), '-std=c11', '-D_GNU_SOURCE', '-O2',
          '-ffreestanding', '-fno-builtin', '-fstack-protector-strong',
          '-nostdinc', '-isystem', base / 'include', '-I', include,
          '-ffile-prefix-map=' + str(work) + '=.', '-ffile-prefix-map=' + str(ROOT) + '=.']

    def run(command):
        return subprocess.run(command, cwd=work, check=True, timeout=60,
                              env={'LC_ALL': 'C', 'TMPDIR': str(work)},
                              text=True, stdout=subprocess.PIPE).stdout

    def compile_c(source, *flags):
        obj = work / (source.stem + '.o')
        if obj.exists():
            raise ValueError(f'duplicate object: {obj.name}')
        run([*cc, *flags, '-c', source, '-o', obj])
        return obj

    def archive(name, sources, *flags):
        objects = [compile_c(src, *flags) for src in sorted(sources)]
        run([tools['ar'], 'rcsD', lib / name, *objects])

    for header in ('zconf.h', 'zlib.h'):
        shutil.copyfile(zlib / header, include / header)
    archive('libz.a', zlib.glob('*.c'), '-DHAVE_UNISTD_H')
    for header in ('png.h', 'pngconf.h'):
        shutil.copyfile(png / header, include / header)
    shutil.copyfile(png / 'scripts/pnglibconf.h.prebuilt', include / 'pnglibconf.h')
    archive('libpng16.a', (p for p in png.glob('png*.c') if p.name != 'pngtest.c'))

    # The source distribution ships a portable stdio backend and module
    # registry. Enable the two external providers in the installed config too.
    options = ft / 'include/freetype/config/ftoption.h'
    config = options.read_text()
    for option in ('SYSTEM_ZLIB', 'USE_PNG'):
        define = '#define FT_CONFIG_OPTION_' + option
        config = config.replace('/* ' + define + ' */', define)
        if '\n' + define + '\n' not in config:
            raise ValueError('unexpected FreeType configuration: ' + option)
    options.write_text(config)
    sources = (ft / 'CMakeLists.txt').read_text().split('set(BASE_SRCS\n', 1)[1]
    ft_sources = [ft / name for name in sources.split('\n)', 1)[0].split()]
    ft_sources += [ft / 'src/base/ftsystem.c', ft / 'src/base/ftdebug.c']
    archive('libfreetype.a', ft_sources, '-DFT2_BUILD_LIBRARY', '-I', ft / 'include')
    shutil.copytree(ft / 'include', include / 'freetype2',
                    ignore=shutil.ignore_patterns('internal', '*.in', '*.txt'))
    pkg_config(lib)
    for source, files in ((zlib, ['LICENSE']), (png, ['LICENSE']),
                          (ft, ['LICENSE.TXT', 'docs/FTL.TXT', 'docs/GPLv2.TXT',
                                'src/bdf/README', 'src/pcf/README'])):
        for name in files:
            destination = usr / 'share/licenses' / source.name / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, destination)

    (work / 'config.h').write_text('#define HAVE_PNG 1\n')
    objects = [compile_c(ROOT / name, '-I', work, '-I', ROOT / 'libs',
                         '-I', include / 'freetype2') for name in
               ('libs/image_png.c', 'libs/ImageSafety.c', 'tools/maintenance/aether_probe.c')]
    elf = out / 'probe.elf'
    crt = base / 'lib'
    run([tools['lld'], '-static', '-z', 'noexecstack', '--no-undefined',
         crt / 'crt1.o', crt / 'crti.o', *objects, lib / 'libfreetype.a',
         lib / 'libpng16.a', lib / 'libz.a', '--whole-archive', runtime,
         '--no-whole-archive', crt / 'libc.a', crt / 'crtn.o', '-o', elf])
    check_link(run([tools['readelf'], '-h', '-l', '-d', '-r', elf]), run([tools['nm'], elf]))
    return {
        'target': 'x86_64-aether', 'qualified': False, 'executed': False,
        'sdk_sha256sums': SDK, 'runtime_sha256': RUNTIME,
        'tools': {role: file_identity(path)['sha256'] for role, path in tools.items()},
        'sources': {name: pin for name, (_, pin) in SOURCES.items()},
        'files': {p.relative_to(out).as_posix(): file_identity(p)
                  for p in out.rglob('*') if p.is_file()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('sdk', 'runtime', 'sources', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        output = args.output.resolve()
        if any(output.is_relative_to(parent.resolve())
               for parent in (args.sdk, args.runtime.parent, args.sources)):
            raise ValueError('keep output outside the SDK, runtime and source inputs')
        with fresh_output(args.output, ROOT) as out:
            with tempfile.TemporaryDirectory(dir=out.parent) as work:
                receipt = build(args.sdk.resolve(), args.runtime.resolve(),
                                args.sources.resolve(), out, Path(work))
            (out / 'receipt.json').write_text(json.dumps(receipt, sort_keys=True, indent=2) + '\n')
    except (OSError, ValueError, RuntimeError, tarfile.TarError, subprocess.SubprocessError) as exc:
        parser.exit(1, f'Aether C dependencies: {exc}\n')


if __name__ == '__main__':
    main()
