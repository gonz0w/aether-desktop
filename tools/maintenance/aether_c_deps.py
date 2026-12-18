#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Build an offline C dependency overlay for Aether's native x86_64 SDK."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

from aether_fontconfig import GPERF, build_expat, build_fontconfig
from aether_libevent import build_event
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
DESKTOP_SOURCES = {
    'libevent-2.1.13-stable.tar.gz': (1126525,
        'f7e9383b8c0baa81b687e5b5eecc01beefaf1b19b64151d95ed61647fe7a315c'),
    'expat-2.11.0.tar.xz': (559812,
        '61e7614b602201c28a189dafee78f5bceaee192bbde46a930752ff09cf5542fa'),
    'fontconfig-2.18.4.tar.gz': (676378,
        'cecf4125622ed674d5630b6deaeff43e3695afe197bdcc560363a1820d858112'),
}
COMMON_SYMBOLS = {'_start', 'main', 'aether_runtime_init'}
# File ceiling in Aether kernel/native_elf.zig's application_limits.
# The kernel parser separately checks mapped pages and the address window.
APPLICATION_BYTES = 1536 * 1024
EVENT_SYMBOLS = COMMON_SYMBOLS | {
    'event_base_new', 'evbuffer_add', 'bufferevent_socket_new', 'evconnlistener_new',
    'evconnlistener_new_bind', 'event_base_dispatch',
}
FONT_SYMBOLS = COMMON_SYMBOLS | {
    'FcInitLoadConfigAndFonts', 'FcFontMatch', 'XML_ParserCreate', 'FT_Init_FreeType',
}
REQUIRED_SYMBOLS = COMMON_SYMBOLS | {
    'sigaction', 'sigemptyset', 'image_png_decode', 'FImageSizeIsSafe',
    'png_read_info', 'inflate', 'FT_Init_FreeType',
}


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


def unpack(inputs, name, work, pins=None):
    if pins is None:
        pins = SOURCES | DESKTOP_SOURCES
    size, digest = pins[name]
    with (inputs / name).open('rb') as stream:
        data = stream.read(size + 1)
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'wrong source archive: {name}')
    directory = name.split('.tar.')[0]
    # Extract only regular files from the verified bytes, without links.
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


def pkg_config(lib, desktop=False):
    pc = lib / 'pkgconfig'
    pc.mkdir()
    # FreeType uses its libtool interface version in freetype2.pc.
    packages = [
        ('zlib', '1.3.2', 'z', '', ''),
        ('libpng', '1.6.59', 'png16', '', 'zlib'),
        ('freetype2', '26.6.20', 'freetype', '/freetype2', 'libpng zlib'),
    ]
    if desktop:
        packages += [
            ('libevent', '2.1.13-stable', 'event', '', ''),
            ('expat', '2.11.0', 'expat', '', ''),
            ('fontconfig', '2.18.4', 'fontconfig', '', 'freetype2 expat'),
        ]
    write_pc(pc, packages)


def write_pc(pc, packages):
    for name, version, link, subdir, requires in packages:
        flags = '-L${libdir} -l' + link if link else ''
        (pc / (name + '.pc')).write_text(
            'prefix=/usr\nlibdir=${prefix}/lib\nincludedir=${prefix}/include\n\n'
            f'Name: {name}\nDescription: Aether static {name}\nVersion: {version}\n'
            f'Requires.private: {requires}\nLibs: {flags}\n'
            f'Cflags: -I${{includedir}}{subdir}\n')


def check_link(elf, symbols, required=REQUIRED_SYMBOLS, *, size):
    if size > APPLICATION_BYTES:
        raise ValueError('linked probe exceeds Aether application file limit')
    check_static(elf, symbols, required)


def check_static(elf, symbols, required):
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
    missing = sorted(required - defined)
    if missing:
        raise ValueError('missing linked definitions: ' + ', '.join(missing))


def build(sdk, runtime, inputs, out, work, desktop=False):
    tools = sdk_tools(sdk)
    verify(runtime, RUNTIME)
    zlib, png, ft = [unpack(inputs, name, work) for name in SOURCES]
    pins = dict(SOURCES)
    if desktop:
        event, expat, fontconfig = [unpack(inputs, name, work) for name in DESKTOP_SOURCES]
        pins.update(DESKTOP_SOURCES)
        tools.update(python=Path(sys.executable), gperf=GPERF)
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
    notices = [(zlib, ['LICENSE']), (png, ['LICENSE']),
               (ft, ['LICENSE.TXT', 'docs/FTL.TXT', 'docs/GPLv2.TXT',
                     'src/bdf/README', 'src/pcf/README'])]
    if desktop:
        build_event(event, include, archive)
        build_expat(expat, include, archive)
        build_fontconfig(fontconfig, include, archive, cc, run)
        notices += [(event, ['LICENSE']), (expat, ['COPYING']),
                    (fontconfig, ['COPYING', 'fc-case/CaseFolding.txt'])]
    pkg_config(lib, desktop)
    for source, files in notices:
        for name in files:
            destination = usr / 'share/licenses' / source.name / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, destination)

    (work / 'config.h').write_text('#define HAVE_PNG 1\n')
    objects = [compile_c(ROOT / name, '-I', work, '-I', ROOT / 'libs',
                         '-I', include / 'freetype2') for name in
               ('libs/image_png.c', 'libs/ImageSafety.c', 'tools/maintenance/aether_probe.c')]

    def link(name, objects, libraries, required, *flags):
        elf = out / name
        crt = base / 'lib'
        run([tools['lld'], '-static', '-z', 'noexecstack', '--no-undefined', *flags,
             crt / 'crt1.o', crt / 'crti.o', *objects, *libraries,
             '--whole-archive', runtime, '--no-whole-archive',
             crt / 'libc.a', crt / 'crtn.o', '-o', elf])
        check_link(run([tools['readelf'], '-h', '-l', '-d', '-r', elf]),
                   run([tools['nm'], elf]), required, size=elf.stat().st_size)

    graphics = [lib / 'libfreetype.a', lib / 'libpng16.a', lib / 'libz.a']
    link('probe.elf', objects, graphics, REQUIRED_SYMBOLS)
    if desktop:
        probes = ROOT / 'tools/maintenance'
        link('event.elf', [compile_c(probes / 'aether_event_probe.c', '-I', work)],
             [lib / 'libevent.a'], EVENT_SYMBOLS)
        # Drop local symbols to fit the application file limit while keeping
        # the full runtime archive and the public symbols for inspection.
        link('font.elf', [compile_c(probes / 'aether_font_probe.c', '-I', work)],
             [lib / 'libfontconfig.a', lib / 'libexpat.a', *graphics], FONT_SYMBOLS,
             '--discard-all')
    return {
        'target': 'x86_64-aether', 'qualified': False, 'executed': False,
        'sdk_sha256sums': SDK, 'runtime_sha256': RUNTIME,
        'tools': {role: file_identity(path)['sha256'] for role, path in tools.items()},
        'sources': {name: pin for name, (_, pin) in pins.items()},
        'files': {p.relative_to(out).as_posix(): file_identity(p)
                  for p in out.rglob('*') if p.is_file()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('sdk', 'runtime', 'sources', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--desktop-libs', action='store_true',
                        help='also build libevent, Expat and fontconfig')
    args = parser.parse_args()
    try:
        output = args.output.resolve()
        if any(output.is_relative_to(parent.resolve())
               for parent in (args.sdk, args.runtime.parent, args.sources)):
            raise ValueError('keep output outside the SDK, runtime and source inputs')
        with fresh_output(args.output, ROOT) as out:
            with tempfile.TemporaryDirectory(dir=out.parent) as work:
                receipt = build(args.sdk.resolve(), args.runtime.resolve(),
                                args.sources.resolve(), out, Path(work), args.desktop_libs)
            (out / 'receipt.json').write_text(json.dumps(receipt, sort_keys=True, indent=2) + '\n')
    except (OSError, ValueError, RuntimeError, tarfile.TarError, subprocess.SubprocessError) as exc:
        parser.exit(1, f'Aether C dependencies: {exc}\n')


if __name__ == '__main__':
    main()
