# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Build Expat and fontconfig for the pinned Aether x86_64 SDK."""
import json
from pathlib import Path
import re
import shutil
import sys
import xml.etree.ElementTree as ET

GPERF = Path('/Library/Developer/CommandLineTools/usr/bin/gperf')
# Leave each function and datum independently discardable by package links.
SIZE_FLAGS = ('-Oz', '-ffunction-sections', '-fdata-sections')


def build_expat(source, include, archive):
    # Select the SDK's libc getrandom entry, never a raw Linux syscall.
    src = source / 'lib'
    config = src / 'expat_config.h'
    config.write_text(
        '#define BYTEORDER 1234\n#define XML_CONTEXT_BYTES 1024\n'
        '#define XML_GE 1\n#define XML_NS 1\n#define XML_DTD 1\n'
        '#define HAVE_GETRANDOM 1\n#define HAVE_UNISTD_H 1\n')
    for name in ('expat.h', 'expat_external.h', 'expat_config.h'):
        shutil.copyfile(src / name, include / name)
    archive('libexpat.a', [src / name for name in (
        'xcs.c', 'xmlparse.c', 'xmlrole.c', 'xmltok.c', 'random_getrandom.c')],
        *SIZE_FLAGS)


def _check_font_paths(fonts):
    """Match the pinned Unix search order without consulting the host."""
    try:
        root = ET.fromstring(fonts)
    except ET.ParseError as error:
        raise ValueError(f'invalid fonts.conf: {error}') from error

    expected = [
        ('dir', {}, '/usr/share/fonts'),
        ('dir', {}, '/usr/local/share/fonts'),
        ('dir', {'prefix': 'xdg'}, 'fonts'),
        ('dir', {}, '~/.fonts'),
        ('include', {'ignore_missing': 'yes'}, '/etc/fonts/conf.d'),
        ('cachedir', {}, '/var/cache/fontconfig'),
        ('cachedir', {'prefix': 'xdg'}, 'fontconfig'),
        ('cachedir', {}, '~/.fontconfig'),
    ]
    # A reset or remap changes the lookup even with identical dir entries.
    directives = {'dir', 'include', 'cache', 'cachedir', 'reset-dirs', 'remap-dir'}
    actual = []
    for node in root.iter():
        if node.tag in directives:
            if node not in root or len(node):
                raise ValueError('nested path directive in fonts.conf')
            actual.append((node.tag, node.attrib, node.text))
    if root.tag != 'fontconfig' or actual != expected:
        raise ValueError('unexpected fonts.conf search paths')


def configure(source, sysroot):
    public = source / 'fontconfig'
    header = (public / 'fontconfig.h.in').read_text()
    for key, number in (('CACHE_VERSION', 12), ('CACHE_MIN_COMPAT_VERSION', 9),
                        ('CACHE_SNAP_VERSION', 0), ('NEXT_CACHE_VERSION', 0)):
        header = header.replace('@' + key + '@', str(number))
    (public / 'fontconfig.h').write_text(header)
    shutil.copyfile(source / 'src/fcstdint.h.in', source / 'fcstdint.h')

    # Match the upstream Unix fallback without probing the build host for
    # X11 directories. Font files and cache creation belong to OS staging.
    paths = {
        'FC_DEFAULT_FONTS': '\t<dir>/usr/share/fonts</dir>\n\t<dir>/usr/local/share/fonts</dir>',
        'FC_FONTPATH': '', 'FC_CACHEDIR': '/var/cache/fontconfig',
        'CONFIGDIR': '/etc/fonts/conf.d', 'FONTCONFIG_PATH': '/etc/fonts',
        'FC_TEMPLATEDIR': '/usr/share/fontconfig/conf.avail',
    }
    fonts = (source / 'fonts.conf.in').read_text()
    for key, value in paths.items():
        fonts = fonts.replace('@' + key + '@', value)
    if re.search(r'@[A-Z_]+@', fonts + header):
        raise ValueError('unresolved fontconfig template field')
    _check_font_paths(fonts)
    etc = sysroot / 'etc/fonts'
    etc.mkdir(parents=True)
    (etc / 'fonts.conf').write_text(fonts)
    dtd = sysroot / 'usr/share/xml/fontconfig'
    dtd.mkdir(parents=True)
    shutil.copyfile(source / 'fonts.dtd', dtd / 'fonts.dtd')

    # Clang's atomic builtins and the native pthread interfaces are available
    # without borrowing a host stdatomic.h. Leave mmap and NLS off.
    capabilities = '''DIRENT_H FCNTL_H SYS_TYPES_H SYS_STAT_H UNISTD_H
        STRUCT_STAT_ST_MTIM STRUCT_DIRENT_D_TYPE PTHREAD INTEL_ATOMIC_PRIMITIVES
        C99_VSNPRINTF VSNPRINTF VASPRINTF USELOCALE STRDUP STRERROR STRERROR_R
        LINK SYMLINK LSTAT READLINK MKSTEMP POSIX_MEMALIGN RANDOM
        FT_DONE_MM_VAR FT_GET_BDF_PROPERTY FT_GET_PS_FONT_INFO
        FT_GET_X11_FONT_FORMAT'''.split()
    (source / 'config.h').write_text(
        '#define ENABLE_FREETYPE 1\n#define FLEXIBLE_ARRAY_MEMBER\n'
        '#define SIZEOF_VOID_P 8\n#define ALIGNOF_DOUBLE 8\n#define ALIGNOF_VOID_P 8\n'
        '#define FC_VERSION_MAJOR 2\n#define FC_VERSION_MINOR 18\n'
        '#define FC_VERSION_MICRO 4\n#define FC_GPERF_SIZE_T unsigned int\n'
        + ''.join(f'#define HAVE_{name} 1\n' for name in capabilities)
        + ''.join(f'#define {key} {json.dumps(value)}\n' for key, value in paths.items()))


def generate(source, cc, run):
    # Execute only the generators from the verified release on the build
    # machine. The object table must be preprocessed with target headers.
    def python(script, *args):
        run([sys.executable, '-IB', '-X', 'utf8', source / script, *args])

    src = source / 'src'
    public = source / 'fontconfig'
    python('src/makealias.py', src, source / 'fcalias.h', source / 'fcaliastail.h',
           public / 'fontconfig.h', src / 'fcdeprecate.h', public / 'fcprivate.h')
    python('src/makealias.py', src, source / 'fcftalias.h', source / 'fcftaliastail.h',
           public / 'fcfreetype.h')
    case = source / 'fc-case'
    python('fc-case/fc-case.py', case / 'CaseFolding.txt', '--template',
           case / 'fccase.tmpl.h', '--output', case / 'fccase.h')
    lang = source / 'fc-lang'
    # The input order determines fontconfig's language bit assignments.
    orth = re.findall(r"'([a-z0-9_]+\.orth)'", (lang / 'meson.build').read_text())
    if len(orth) != 339 or len(set(orth)) != len(orth):
        raise ValueError('unexpected fontconfig orthography list')
    python('fc-lang/fc-lang.py', *orth, '--directory', lang, '--template',
           lang / 'fclang.tmpl.h', '--output', source / 'fclang.h')
    python('fc-const/fc-const.py', source / 'fc-const/fcconst.list', src / 'fcobjs.h',
           '--output', source / 'fcconst.h')
    python('fc-genericfamily/fc-genericfamily.py', '-d', source / 'fc-genericfamily',
           '-o', source / 'fcgenericfamily.gperf')
    run([*cc, '-E', '-P', '-I', source, src / 'fcobjshash.gperf.h',
         '-o', source / 'objects.i'])
    python('src/cutout.py', source / 'objects.i', source / 'fcobjshash.gperf')
    if not run([GPERF, '--version']).startswith('GNU gperf 3.0.3\n'):
        raise ValueError('this fontconfig recipe needs GNU gperf 3.0.3')
    for name in ('fcobjshash', 'fcgenericfamily'):
        run([GPERF, '--pic', '-m', '100', source / (name + '.gperf'),
             '--output-file', source / (name + '.h')])


def build_fontconfig(source, include, archive, cc, run):
    configure(source, include.parents[1])
    generate(source, cc, run)
    public = include / 'fontconfig'
    public.mkdir()
    for name in ('fontconfig.h', 'fcfreetype.h', 'fcprivate.h'):
        shutil.copyfile(source / 'fontconfig' / name, public / name)
    # fcarch is a build check with its own main. Fontations requires Rust.
    files = [p for p in (source / 'src').glob('*.c')
             if p.name not in ('fcarch.c', 'fcfontations.c')]
    flags = ['-DHAVE_CONFIG_H', '-I', source, '-I', source / 'src', '-I', include / 'freetype2']
    run([*cc, *flags, '-fsyntax-only', source / 'src/fcarch.c'])
    archive('libfontconfig.a', files, *SIZE_FLAGS, *flags)
