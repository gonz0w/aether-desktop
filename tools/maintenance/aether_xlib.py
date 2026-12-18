# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Direct static libX11 1.8.14 build for the pinned Aether musl SDK."""
import re
import shutil


def _sources(directory, variable):
    """Read a literal upstream source list, excluding conditional expansions."""
    text = (directory / 'Makefile.am').read_text().replace('\\\n', ' ')
    match = re.search(r'^' + re.escape(variable) + r'\s*=([^\n]*)',
                      text, re.MULTILINE)
    if match is None:
        raise ValueError(f'missing libX11 source list: {variable}')
    files = [directory / name for name in match[1].split()
             if name.endswith('.c')]
    if not files or not all(path.is_file() for path in files):
        raise ValueError(f'invalid libX11 source list: {variable}')
    return files


def build_xlib(source, include, archive, run):
    """Keep XKB, Xcms and static XIM/locale modules; never probe host X11."""
    src = source / 'src'
    public = source / 'include/X11'
    # Native musl provides these interfaces. mmap/compose cache, dynamic
    # modules and dynamic Xcursor loading are deliberately not selected.
    capabilities = '''GETADDRINFO GETPAGESIZE INET_NTOP INTTYPES_H
        REALLOCARRAY SETEUID SOCKLEN_T STDINT_H STDIO_H STDLIB_H
        STRCASECMP STRINGS_H STRING_H STRLCPY STRTOL STRUCT_SOCKADDR_STORAGE
        SYS_IOCTL_H SYS_PARAM_H SYS_SELECT_H SYS_SOCKET_H SYS_STAT_H
        SYS_TYPES_H UNISTD_H WCHAR_H __BUILTIN_POPCOUNTL'''.split()
    config = ('#define XTHREADS 1\n#define XUSE_MTSAFE_API 1\n'
              '#define XKB 1\n#define XLOCALE 1\n#define XCMS 1\n'
              '#define UNIXCONN 1\n#define TCPCONN 1\n#define IPv6 1\n'
              '#define USE_POLL 1\n#define HASGETRESUID 1\n'
              '#define STDC_HEADERS 1\n'
              '#define PACKAGE_VERSION "1.8.14"\n')
    config += ''.join(f'#define HAVE_{name} 1\n' for name in capabilities)
    for name, value in {
            'X11_DATADIR': '/usr/share/X11', 'X11_LIBDIR': '/usr/lib/X11',
            'XCMSDIR': '/usr/share/X11',
            'XERRORDB': '/usr/share/X11/XErrorDB',
            'XKEYSYMDB': '/usr/share/X11/XKeysymDB',
            'XLOCALEDIR': '/usr/share/X11/locale',
            'XLOCALEDATADIR': '/usr/share/X11/locale',
            'XLOCALELIBDIR': '/usr/lib/X11/locale'}.items():
        config += f'#define {name} "{value}"\n'
    (src / 'config.h').write_text(config)
    conf = (public / 'XlibConf.h.in').read_text()
    for name in ('XTHREADS', 'XUSE_MTSAFE_API'):
        conf = conf.replace(f'#undef {name}', f'#define {name} 1')
    (public / 'XlibConf.h').write_text(conf)
    for path in sorted(public.rglob('*.h')):
        target = include / 'X11' / path.relative_to(public)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)

    # Only this verified release's small generator runs on the host; its
    # keysym inputs are the staged target protocol headers.
    makekeys = src / 'util/makekeys'
    run(['/usr/bin/clang', '-std=c11', src / 'util/makekeys.c',
         '-o', makekeys])
    keys = ['keysymdef.h', 'XF86keysym.h', 'Sunkeysym.h',
            'DECkeysym.h', 'HPkeysym.h']
    (src / 'ks_tables.h').write_text(run(
        [makekeys, *(include / 'X11' / name for name in keys)]))

    files = _sources(src, 'libX11_la_SOURCES')
    for subdir, variable in (
            ('src/xcms', 'libxcms_la_SOURCES'),
            ('src/xkb', 'libxkb_la_SOURCES'),
            ('src/xlibi18n', 'libi18n_la_SOURCES'),
            ('modules/im/ximcp', 'ximcp_la_SOURCES'),
            ('modules/lc/def', 'xlcDef_la_SOURCES'),
            ('modules/lc/gen', 'xlibi18n_la_SOURCES'),
            ('modules/lc/Utf8', 'xlcUTF8Load_la_SOURCES'),
            ('modules/om/generic', 'xomGeneric_la_SOURCES')):
        files += _sources(source / subdir, variable)
    flags = ['-DHAVE_CONFIG_H', '-DTRANS_CLIENT', '-DXIM_t']
    for directory in (source / 'include', public, src, src / 'xcms',
                      src / 'xkb', src / 'xlibi18n'):
        flags += ['-I', directory]
    archive('libX11.a', files, *flags)


def stage_xlib_data(source, usr, clang, run):
    # Follow cpprules.in and nls/Makefile.am. Some Compose files are
    # legacy single-byte encodings, so leave the data as bytes.
    data = usr / 'share/X11'
    target = data / 'locale'
    target.mkdir(parents=True)
    for name in ('XErrorDB', 'xcms/Xcms.txt'):
        shutil.copyfile(source / 'src' / name, data / name.split('/')[-1])
    nls = source / 'nls'
    for path in nls.glob('*/XI18N_OBJS'):
        folder = target / path.parent.name
        folder.mkdir()
        shutil.copyfile(path, folder / path.name)
    for path in sorted(nls.rglob('*.pre')):
        dest = target / path.relative_to(nls).with_suffix('')
        run([clang, '--no-default-config', '--target=x86_64-linux-musl', '-E',
             '-P', '-traditional-cpp', '-nostdinc', '-undef', '-DWCHAR32=1',
             '-x', 'c', path, '-o', dest])
        text = re.sub(rb'(?m)^([ \t]*)(?:XCOMM\b|XHASH)', rb'\1#', dest.read_bytes())
        text = text.replace(b'X11_LOCALEDATADIR', b'/usr/share/X11/locale')
        text = text.replace(b'@@\n', b'\\\n')
        lines = [line for line in text.split(b'\n') if line]
        if dest.parent == target:
            # The historical colon-free lookup format precedes the modern one.
            plain = [re.sub(rb'^([^#\s][^\s:]*):', rb'\1', line) for line in lines]
            lines = [line for line in plain if not re.match(rb'^[^#].*\s.*:', line)] + lines
        dest.write_bytes(b''.join(line + b'\n' for line in lines))
