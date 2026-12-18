#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Build the desktop client SDK and stage the native command module offline."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

import aether_c_deps as deps
from aether_package import C_REQUIREMENTS, plan
from aether_xlib import build_xlib, stage_xlib_data
from aether_xt import build_xt
from common import ROOT, fresh_output
from source import file_identity

# Hash of the six-library sysroot inventory, independent of host tool paths
# and the three probe files. Never consume a host-generated .pc or header.
OVERLAY = 'a1b982a28a66afb4ce35e18704caa642f542945b584ed0c376f46c9ebefae31d'
# Aether #247 client builder at 523bce1f12cc7ea7aaf622baafe5655fa6212c15.
RECIPE = {
    'build.py': '90f17a42b7930610a7f73e4207b2952d3cac80efce87adc80794b7239fe2bfec',
    'authority.c': '863619f54cce847efb3cc26f7f33a0fc6228459aaf05647896c63cdf6364daca',
    'xcb-link.c': 'fea3fe3d3366bf50e9c0d8d3479b1e9345b53bb011f5f61ec7a506c7b0ce93fd',
}
SOURCES = {
    'libICE-1.1.2.tar.xz': (342900,
        '974e4ed414225eb3c716985df9709f4da8d22a67a2890066bc6dfc89ad298625'),
    'libSM-1.2.6.tar.xz': (314040,
        'be7c0abdb15cbfd29ac62573c1c82e877f9d4047ad15321e7ea97d1e43d835be'),
    'libX11-1.8.14.tar.gz': (3223041,
        'ebb8a58549ddde50aa2e742b3b256557f451053d173be8dbfc2e8ac078eee1d6'),
    'libXau-1.0.12.tar.xz': (282624,
        '74d0e4dfa3d39ad8939e99bda37f5967aba528211076828464d2777d477fc0fb'),
    'libXcursor-1.2.3.tar.xz': (292764,
        'fde9402dd4cfe79da71e2d96bb980afc5e6ff4f8a7d74c159e1966afb2b2c2c0'),
    'libXext-1.3.7.tar.gz': (526087,
        '6564608dc3b816b0cfddf0c7ddc62bc579055dd70b2f28113a618df2acb64189'),
    'libXfixes-6.0.2.tar.xz': (270896,
        '39f115d72d9c5f8111e4684164d3d68cc1fd21f9b27ff2401b08fddfc0f409ba'),
    'libXft-2.3.9.tar.xz': (313852,
        '60a25b78945ed6932635b3bb1899a517d31df7456e69867ffba27f89ff3976f5'),
    'libXrandr-1.5.5.tar.xz': (288912,
        '72b922c2e765434e9e9f0960148070bd4504b288263e2868a4ccce1b7cf2767a'),
    'libXrender-0.9.13.tar.gz': (460608,
        'bf264b683d1e49ff9a6bc03af13baa430a556d943731a2b1ac2439dae4fea205'),
    'libXt-1.3.1.tar.xz': (691200,
        'e0a774b33324f4d4c05b199ea45050f87206586d81655f8bef4dba434d931288'),
    'libxcb-1.17.0.tar.xz': (455208,
        '599ebf9996710fea71622e6e184f3a8ad5b43d0e5fa8c4e407123c88a59a6d55'),
    'xcb-proto-1.17.0.tar.xz': (151748,
        '2c1bacd2110f4799f74de6ebb714b94cf6f80fb112316b1219480fd22562148c'),
    'xorgproto-2026.1.tar.xz': (771720,
        'f9bfe4a9ed8c8ab9d2a3b0d49797f046052dadd06b7a8b45dbffaffb137e8290'),
    'xtrans-1.6.0.tar.xz': (177156,
        'faafea166bf2451a173d9d593352940ec6404145c5d1da5c213423ce4d359e92'),
}


def verify_overlay(overlay, digest):
    # Compare the actual files to the pinned tree, not to an editable manifest.
    root = overlay / 'sysroot'
    if root.is_symlink() or not root.is_dir():
        raise ValueError('expected a regular overlay directory')
    inventory = {}
    for path in root.rglob('*'):
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise ValueError(f'unexpected overlay entry: {path}')
        if path.is_file():
            inventory[path.relative_to(overlay).as_posix()] = file_identity(path)
    if hashlib.sha256(json.dumps(inventory, sort_keys=True).encode()).hexdigest() != digest:
        raise ValueError('expected the pinned Aether overlay')
    return root


def copy_overlay(overlay, out):
    shutil.copytree(verify_overlay(overlay, OVERLAY), out / 'sysroot')


def build_extensions(sources, include, archive):
    # Only use Xlib's installed public ABI when compiling extensions.
    for name in ('Xext', 'Xrender', 'Xfixes', 'Xrandr', 'Xcursor', 'Xft'):
        root = sources['lib' + name]
        for header in (root / 'include').rglob('*.h'):
            target = include / header.relative_to(root / 'include')
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(header, target)
        flags = ['-I', include / 'X11/extensions']
        if name == 'Xext':
            flags += ['-DHAVE_REALLOCARRAY', '-DHAVE___BUILTIN_POPCOUNTL']
        if name == 'Xcursor':
            flags += ['-I', include / 'X11/Xcursor', '-DHAVE_XFIXES',
                      '-DICONDIR="/usr/local/share/icons"']
        if name == 'Xft':
            flags += ['-I', include / 'X11/Xft', '-I', include / 'freetype2']
        files = [p for p in (root / 'src').glob('*.c') if p.name != 'reallocarray.c']
        archive('lib' + name + '.a', files, *flags)


def compiler(tools, sdk, include, work):
    return [tools['clang'], '--no-default-config', '--target=x86_64-linux-musl',
            '--sysroot=' + str(sdk / 'stage'), '-std=c11', '-D_GNU_SOURCE', '-Oz',
            '-fno-builtin', '-ffunction-sections', '-fdata-sections',
            '-fstack-protector-strong', '-nostdinc', '-isystem', sdk / 'stage/usr/include',
            '-I', include, '-ffile-prefix-map=' + str(work) + '=.',
            '-ffile-prefix-map=' + str(ROOT) + '=.']


def client_metadata(lib):
    packages = [
        ('xtrans', '1.6.0', '', '', ''),
        ('xau', '1.0.12', 'Xau', '', ''),
        ('xcb', '1.17.0', 'xcb', '', 'xau'),
        ('xcb-render', '1.17.0', 'xcb-render', '', 'xcb'),
        ('xcb-randr', '1.17.0', 'xcb-randr', '', 'xcb-render xcb'),
        ('xcb-xkb', '1.17.0', 'xcb-xkb', '', 'xcb'),
        ('x11', '1.8.14', 'X11', '', 'xcb'),
        ('ice', '1.1.2', 'ICE', '', 'xtrans'),
        ('sm', '1.2.6', 'SM', '', 'ice'),
        ('xt', '1.3.1', 'Xt', '', 'sm ice x11'),
        ('xext', '1.3.7', 'Xext', '', 'x11'),
        ('xrender', '0.9.13', 'Xrender', '', 'x11'),
        ('xrandr', '1.5.5', 'Xrandr', '', 'xext xrender x11'),
        ('xfixes', '6.0.2', 'Xfixes', '', 'x11'),
        ('xcursor', '1.2.3', 'Xcursor', '', 'xfixes xrender x11'),
        ('xft', '2.3.9', 'Xft', '', 'fontconfig freetype2 xrender x11'),
    ]
    deps.write_pc(lib / 'pkgconfig', packages)
    for spec in C_REQUIREMENTS:
        if not (lib / 'pkgconfig' / (spec.split()[0] + '.pc')).is_file():
            raise ValueError(f'missing desktop dependency: {spec}')


def stage_protocols(proto, trans, include):
    for path in (proto / 'include').rglob('*.h'):
        dest = include / path.relative_to(proto / 'include')
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)
    x11 = include / 'X11'
    poll = (proto / 'include/X11/Xpoll.h.in').read_text()
    (x11 / 'Xpoll.h').write_text(poll.replace('@USE_FDS_BITS@', 'fds_bits'))
    transport = x11 / 'Xtrans'
    transport.mkdir()
    # Xtrans is included as source by ICE.
    for path in trans.glob('*.[ch]'):
        shutil.copyfile(path, transport / path.name)


def build_xcb(recipe, inputs, sdk, work, usr, run):
    # Build from isolated, pinned copies. Aether's builder derives its
    # output from __file__, so it never writes to the OS checkout.
    local = work / 'userland/experiments/x11'
    local.mkdir(parents=True)
    for name, digest in RECIPE.items():
        shutil.copyfile(recipe / name, local / name)
        deps.verify(local / name, digest)
    for name, (size, digest) in SOURCES.items():
        if name.startswith(('libXau-', 'libxcb-', 'xcb-proto-', 'xorgproto-')):
            if (inputs / name).stat().st_size != size:
                raise ValueError(f'wrong XCB source size: {name}')
            deps.verify(inputs / name, digest)
    run([sys.executable, '-IB', local / 'build.py', '--inputs', inputs, '--sdk', sdk])
    output = work / 'userland/build/x11'
    for folder in ('include', 'lib'):
        shutil.copytree(output / folder, usr / folder, dirs_exist_ok=True)
    for filename, package in [('COPYING', 'libXau-1.0.12'),
                              ('COPYING-libxcb-1.17.0', 'libxcb-1.17.0'),
                              ('COPYING-xcb-proto-1.17.0', 'xcb-proto-1.17.0')]:
        dest = usr / 'share/licenses' / package
        dest.mkdir()
        shutil.copyfile(output / filename, dest / 'COPYING')


def module_config(work, version):
    # Restricted to the command module and its private library objects.
    # Keep the full desktop configuration under Meson's control.
    features = '''ASPRINTF FCNTL_H FONTCONFIG FREETYPE GETPWUID GETTIMEOFDAY ICE
        INTTYPES_H LIBEVENT LIMITS_H LSTAT MEMCPY MEMMOVE PNG SELECT SOCKET
        STDINT_H STDLIB_H STRCHR STRDUP STRINGS_H STRING_H STRLCAT STRLCPY
        SYS_SELECT_H SYS_STAT_H SYS_TIME_H SYS_WAIT_H UNISTD_H UNSETENV WAITPID
        X11 X11_XKBLIB_H XCURSOR XFIXES XFT XRANDR XRENDER XT XTRANS'''.split()
    (work / 'config.h').write_text(
        '#pragma once\n#define RETSIGTYPE void\n#define SIGNAL_RETURN return\n'
        '#define fd_set_size_t int\n#define SHAPE 1\n#define FMiniIconsSupported 1\n'
        f'#define PACKAGE "fvwm3"\n#define VERSION "{version}"\n#define VERSIONINFO VERSION\n'
        + ''.join(f'#define HAVE_{name} 1\n' for name in features)
        + '#include "config_defines.h"\n')


def consumers(out, work, sdk, runtime, tools, cc, run):
    package = plan()
    module = out / 'runtime' / package['headless_probe'][1].lstrip('/')
    module.parent.mkdir(parents=True)
    module_config(work, module.parent.name)
    usr = out / 'sysroot/usr'
    crt = sdk / 'stage/usr/lib'
    probes = ROOT / 'tools/maintenance'

    def compile_c(source, *flags):
        obj = work / (source.stem + '.o')
        run([*cc, '-I', work, '-I', ROOT, '-I', usr / 'include/freetype2',
             *flags, '-c', source, '-o', obj])
        return obj

    tls = compile_c(probes / 'aether_tls.c')

    def link(elf, objects, libraries, symbols, *flags):
        run([tools['lld'], '-static', '--gc-sections', '--undefined=fvwm_aether_tls',
             '--undefined=aether_runtime_init', '-z', 'noexecstack', '--no-undefined',
             *flags, crt / 'crt1.o', crt / 'crti.o', *objects, tls,
             '-L', usr / 'lib', *['-l' + name for name in libraries.split()],
             '--whole-archive', runtime, '--no-whole-archive', crt / 'libc.a',
             crt / 'crtn.o', '-o', elf])
        headers = run([tools['readelf'], '-h', '-l', '-d', '-r', elf])
        names = run([tools['nm'], elf])
        required = deps.COMMON_SYMBOLS | set(symbols.split())
        if elf == out / 'combined.elf':
            # Measure the joined client even when it exceeds the trial limits.
            # This diagnostic is never included in the module stage.
            deps.check_static(headers, names, required)
        else:
            deps.check_link(headers, names, required, size=elf.stat().st_size)

    support = '''Module background_plan module_monitor fd_safety safemalloc cJSON
                 fvwmsignal getpwuid envvar log Parse module_packet_reader'''.split()
    sources = [ROOT / 'modules/FvwmMFL' / name for name in ('FvwmMFL.c', 'request.c', 'stream.c')]
    sources += [ROOT / 'libs' / (name + '.c') for name in support]
    link(module, [compile_c(source) for source in sources], 'event',
         'ParseModuleArgs mfl_request_parse event_base_dispatch evconnlistener_new_bind')
    module.chmod(0o755)
    for tag, libraries, symbols in [
            ('X11', 'Xrandr Xext Xcursor Xfixes Xrender X11 xcb Xau',
             'XOpenDisplay XkbKeycodeToKeysym XRRGetMonitors XShapeQueryExtension '
             'XFixesQueryExtension XRenderQueryExtension XcursorGetDefaultSize'),
            ('XT', 'Xt SM ICE X11 xcb Xau',
             'XtToolkitInitialize IceConnectionNumber SmcProtocolVersion'),
            ('XFT', 'Xft fontconfig freetype png16 z expat Xrender X11 xcb Xau',
             'XftInit FcInit FT_Init_FreeType XML_ParserCreate'),
            ('COMBINED', 'Xft fontconfig freetype png16 z expat Xrandr Xext '
             'Xcursor Xfixes Xrender X11 xcb Xau',
             'XOpenDisplay XRRGetMonitors XftFontOpenName FcFontMatch FT_Init_FreeType')]:
        obj = compile_c(probes / 'aether_client_probe.c', '-DCHECK_' + tag)
        link(out / (tag.lower() + '.elf'), [obj], libraries, symbols, '--discard-all')
    return module.relative_to(out).as_posix()


def build(sdk, runtime, overlay, x11_recipe, sources, out, work):
    tools = deps.sdk_tools(sdk)
    deps.verify(runtime, deps.RUNTIME)
    copy_overlay(overlay, out)
    usr = out / 'sysroot/usr'
    include, lib = usr / 'include', usr / 'lib'
    cc = compiler(tools, sdk, include, work)

    def run(command, cwd=work):
        return subprocess.run(command, cwd=cwd, check=True, timeout=180,
                              env={'LC_ALL': 'C', 'TMPDIR': str(work)},
                              stdout=subprocess.PIPE, text=True).stdout

    def archive(name, files, *flags):
        objects = []
        folder = work / name
        folder.mkdir()
        for index, path in enumerate(sorted(files)):
            obj = folder / f'{index:04}-{path.stem}.o'
            run([*cc, *flags, '-c', path, '-o', obj])
            objects.append(obj)
        run([tools['ar'], 'rcsD', lib / name, *objects])

    roots = {}
    for name in SOURCES:
        if name.startswith(('libXau-', 'libxcb-', 'xcb-proto-')):
            continue
        source = deps.unpack(sources, name, work, SOURCES)
        roots[name.split('-')[0]] = source
        dest = usr / 'share/licenses' / source.name
        dest.mkdir()
        for notice in source.glob('COPYING*'):
            shutil.copyfile(notice, dest / notice.name)
    build_xcb(x11_recipe, sources, sdk, work, usr, run)
    stage_protocols(roots['xorgproto'], roots['xtrans'], include)
    build_xlib(roots['libX11'], include, archive, run)
    stage_xlib_data(roots['libX11'], usr, tools['clang'], run)
    build_xt(roots['libICE'], roots['libSM'], roots['libXt'], include, archive, run)
    build_extensions(roots, include, archive)
    client_metadata(lib)
    module = consumers(out, work, sdk, runtime, tools, cc, run)
    notices = usr / 'share/licenses/aether-desktop'
    notices.mkdir()
    for name in ('COPYING', 'THIRD_PARTY_NOTICES.md', 'libs/queue.h'):
        shutil.copyfile(ROOT / name, notices / Path(name).name)
    deps.verify(sdk / 'COPYRIGHT.musl',
                'b870108ec5e7790e9f9919064f1b9421d62d5f9b0e6c230c6adf7ea2da62e97b')
    shutil.copyfile(sdk / 'COPYRIGHT.musl', notices / 'COPYRIGHT.musl')
    members = {}
    for path in sorted(lib.glob('*.a')):
        count = len(run([tools['ar'], 't', path]).splitlines())
        headers = run([tools['readelf'], '-h', path])
        if not count or headers.count('Advanced Micro Devices X86-64') != count:
            raise ValueError(f'invalid target archive: {path.name}')
        members[path.name] = count
    tools.update(python=Path(sys.executable), host_cc=Path('/usr/bin/clang'))
    return {
        'target': 'x86_64-aether', 'qualified': False, 'executed': False,
        'sdk_sha256sums': deps.SDK, 'runtime_sha256': deps.RUNTIME,
        'overlay_sha256': OVERLAY, 'x11_recipe': RECIPE,
        'tools': {role: file_identity(path)['sha256'] for role, path in tools.items()},
        'sources': {name: pin for name, (_, pin) in SOURCES.items()},
        'archive_members': members, 'runtime_module': module,
        'diagnostic': {'path': 'combined.elf', 'file_limit': deps.APPLICATION_BYTES,
                       'exceeds_file_limit': (out / 'combined.elf').stat().st_size
                       > deps.APPLICATION_BYTES},
        'files': {p.relative_to(out).as_posix(): file_identity(p)
                  for p in out.rglob('*') if p.is_file()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('sdk', 'runtime', 'overlay', 'x11-recipe', 'sources', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        inputs = [path.resolve() for path in (args.sdk, args.runtime, args.overlay,
                                               args.x11_recipe, args.sources)]
        if any(args.output.resolve().is_relative_to(path) for path in
               [*inputs, args.runtime.parent.resolve()]):
            raise ValueError('keep output outside the SDK, recipe and inputs')
        with fresh_output(args.output, ROOT) as out:
            with tempfile.TemporaryDirectory(dir=out.parent) as work:
                receipt = build(*inputs, out, Path(work))
            (out / 'receipt.json').write_text(
                json.dumps(receipt, sort_keys=True, indent=2) + '\n')
    except (OSError, ValueError, RuntimeError, tarfile.TarError, subprocess.SubprocessError) as exc:
        parser.exit(1, f'Aether client dependencies: {exc}\n')


if __name__ == '__main__':
    main()
