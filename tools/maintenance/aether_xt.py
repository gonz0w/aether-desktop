# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Build pinned ICE 1.1.2, SM 1.2.6 and Xt 1.3.1 for the Aether SDK."""
import shutil


def build_xt(ice, sm, xt, include, archive, run):
    # These are target choices, not probes of the macOS build machine.
    # Use musl getentropy for ICE cookies, and upstream SM's network-address
    # client IDs without adding libuuid. Socket behavior needs native testing.
    transport = ('#define UNIXCONN 1\n#define TCPCONN 1\n'
                 '#define IPv6 1\n#define HAVE_GETADDRINFO 1\n'
                 '#define HAVE_SOCKLEN_T 1\n')
    (ice / 'config.h').write_text(
        transport + '#define ICE_t 1\n#define TRANS_CLIENT 1\n'
        '#define TRANS_SERVER 1\n#define HAVE_ASPRINTF 1\n'
        '#define HAVE_GETENTROPY 1\n')
    (sm / 'config.h').write_text(transport)
    (xt / 'config.h').write_text(
        '#define INCLUDE_ALLOCA_H 1\n#define HAVE_REALLOCARRAY 1\n'
        '#define USE_POLL 1\n#define XKB 1\n#define _CONST_X_STRING 1\n')

    for source, subdir in ((ice, 'ICE'), (sm, 'SM')):
        public = include / 'X11' / subdir
        public.mkdir(parents=True, exist_ok=True)
        for header in (source / 'include/X11' / subdir).glob('*.h'):
            shutil.copyfile(header, public / header.name)

    archive('libICE.a', sorted((ice / 'src').glob('*.c')),
            '-DHAVE_CONFIG_H', '-DXTHREADS', '-DXUSE_MTSAFE_API', '-I', ice,
            '-I', ice / 'include')
    # sm_auth.c is distributed as an example, not compiled by upstream.
    archive('libSM.a', sorted(p for p in (sm / 'src').glob('*.c')
                             if p.name != 'sm_auth.c'),
            '-DHAVE_CONFIG_H', '-DXTHREADS', '-DXUSE_MTSAFE_API', '-I', sm,
            '-I', sm / 'include')

    # Only the verified upstream string generator runs on the build host.
    # Its relative output names require src as cwd; no shell is involved.
    generator = xt / 'util/makestrs-host'
    run(['/usr/bin/clang', '-std=c11', '-D_DARWIN_C_SOURCE',
         xt / 'util/makestrs.c', '-o', generator])
    strings = run([generator, '-i', xt, '-f', xt / 'util/string.list'],
                  cwd=xt / 'src')
    (xt / 'src/StringDefs.c').write_text(strings)
    for name in ('StringDefs.h', 'Shell.h'):
        shutil.copyfile(xt / 'src' / name, xt / 'include/X11' / name)
    for header in (xt / 'include/X11').glob('*.h'):
        shutil.copyfile(header, include / 'X11' / header.name)

    # Preserve upstream's ordered locale/customization fallback search.
    search = ':'.join(
        f'{base}/{locale}%T/%N{suffix}%S'
        for base in ('/etc/X11', '/usr/share/X11', '/usr/lib/X11')
        for suffix in ('%C', '') for locale in ('%L/', '%l/', ''))
    archive('libXt.a', sorted((xt / 'src').glob('*.c')),
            '-DHAVE_CONFIG_H', '-DLIBXT_COMPILATION', '-DXTHREADS',
            '-DXFILESEARCHPATHDEFAULT="' + search + '"',
            '-DERRORDB="/usr/share/X11/XtErrorDB"',
            '-I', xt, '-I', xt / 'include', '-I', xt / 'include/X11')
