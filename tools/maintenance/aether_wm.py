#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Cross-build the Aether manager pair or stock Slate C programs offline."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile

import aether_c_deps as deps
import aether_process as process
from aether_clients import verify_overlay
from aether_package import (OPTIONS, check_slate_manager, copy_slate_data, core_defaults,
                            plan, render, slate_plan, visible_decorations)
from common import ROOT, fresh_output
from source import file_identity

# Aether's desktop mapping adapter works before pthread initialization and
# reads the rebound memory grant after single-threaded fork.
DESKTOP_RUNTIME = 'bec00c5d0567052061f8e05372dea5119b9dd7f21fbde2c5fddf5a7b62d13286'
CLIENTS = '491ce492e97ca3e2b697bb151958190eb090827517660350a8505e09a6378411'
COMPILER_RT = 'dd54ae21aee1780fac59445b51ebff601ad016b31ac3a7de3b21126fd3ccb229'
BUILTINS = ('udivti3', 'udivmodti4', 'ashlti3')
TARGETS = {
    'fvwm3': {'AddWindow', 'HandleEvents', 'execute_function', 'XOpenDisplay',
              'XRRGetMonitors', 'XftDrawCreate', 'FT_Init_FreeType', 'FcInit',
              'png_read_info', *('__' + name for name in BUILTINS)},
    'modules/FvwmMFL/FvwmMFL': {'ParseModuleArgs', 'mfl_request_parse',
                                'event_base_dispatch', 'evconnlistener_new_bind'},
}


def stock_targets(stock):
    targets = dict(TARGETS)
    for name in ('FvwmBacker', 'FvwmButtons', 'FvwmEvent'):
        targets[f'modules/{name}/{name}'] = {'ParseModuleArgs', 'GetConfigLine'}
    names = sorted(Path(path).name for path, entry in stock['files'].items()
                   if entry['kind'] == 'c')
    if sorted(Path(target).name for target in targets) != names:
        raise ValueError('stock C targets differ from the Slate plan')
    return targets


def extract_runtime(archive, support, notice):
    # Only these flat, regular inputs are used. Do not unpack LLVM's symlinks.
    with archive.open('rb') as stream:
        data = stream.read(2642260 + 1)
    if hashlib.sha256(data).hexdigest() != COMPILER_RT:
        raise ValueError('expected pinned compiler-rt 21.1.8 archive')
    prefix = 'compiler-rt-21.1.8.src/'
    names = ['int_endianness.h', 'int_lib.h', 'int_types.h', 'int_util.h']
    names.extend(name + '.c' for name in BUILTINS)
    wanted = {prefix + 'lib/builtins/' + n: support / n for n in names}
    wanted[prefix + 'LICENSE.TXT'] = notice
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:xz') as source:
        for member in source:
            if member.name in wanted and member.isfile():
                wanted.pop(member.name).write_bytes(source.extractfile(member).read())
    if wanted:
        raise ValueError('missing compiler-rt inputs')


def cross_file(work, tools, sdk, runtime, clients, run, extra=(), *, startup_diagnostics=False, slate=False, personal=False, pinned_restart=False, panel_manager=False):
    support = work / 'support'
    stage = sdk / 'stage'
    # SDK first even on a case-insensitive host where the source directory
    # libs/Strings.h otherwise shadows the target's <strings.h>. Suppress only
    # the unused linker path in compile-only Meson feature checks.
    cc = [str(tools['clang']), '--no-default-config', '--target=x86_64-linux-musl',
          f'--sysroot={stage}', '--start-no-unused-arguments',
          f'--ld-path={tools["lld"]}', '--end-no-unused-arguments',
          '-nostdinc', '-I', str(stage / 'usr/include')]
    flags = ['-D_GNU_SOURCE', '-Oz', '-fno-builtin', '-ffunction-sections',
             '-fdata-sections', f'-ffile-prefix-map={ROOT}=.', '-fstack-protector-strong']
    # Ninja passes project sources relative to its build directory. Map
    # those __FILE__ strings as well as absolute standalone inputs.
    flags.append(f'-ffile-prefix-map={os.path.relpath(ROOT, work)}=.')
    if extra:
        flags += ['-DAETHER_DESKTOP_IPC',
                  '-I' + str(support / 'process' / process.SERVICE)]
        if panel_manager:
            flags.append('-DAETHER_PANEL_MANAGER')
        if slate:
            fragment = visible_decorations()
            header = support / 'process/aether_slate.h'
            data = ','.join(map(str, fragment['config'].encode('ascii')))
            defaults = ','.join(map(str, core_defaults()))
            header.write_text(f'#define AETHER_SLATE_PATH "{fragment["path"]}"\n'
                              f'static const unsigned char aether_defaults[] = {{{defaults}}};\n'
                              f'static const unsigned char aether_slate[] = {{{data}}};\n')
            flags += ['-DAETHER_SLATE', '-I' + str(header.parent)]
        if startup_diagnostics:
            flags.append('-DAETHER_STARTUP_DIAGNOSTICS')
    if personal:
        flags.append('-DAETHER_PERSONAL_CONFIG')
    if pinned_restart:
        flags.append('-DAETHER_PINNED_RESTART')
    (support / 'config.h').write_text('/* Standalone TLS word only. */\n')

    def compile_one(source):
        obj = support / (source.stem + '.o')
        run([*cc, *flags, '-std=c11', '-I', support, '-c', source, '-o', obj])
        return str(obj)

    tls = compile_one(ROOT / 'tools/maintenance/aether_tls.c')
    if personal:
        client = support / 'aether_config.o'
        run([*cc, *flags, '-std=c11', '-I', support, '-DAEFD_FORK_BINDINGS',
             '-DAEFD_EXEC_BINDINGS', '-DAEFD_DESKTOP', '-c',
             ROOT / 'tools/maintenance/aether_config.c', '-o', client])
        extra = [*extra, str(client)]
    objects = [compile_one(support / (name + '.c')) for name in BUILTINS]
    archive = support / 'builtins.a'
    run([tools['ar'], 'rcsD', archive, *objects])
    crt = stage / 'usr/lib'
    link = ['-static', '-nostdlib',
            '-Wl,-z,noexecstack,-z,relro,--gc-sections,--discard-all,--no-undefined,'
            '--undefined=fvwm_aether_tls,--undefined=aether_runtime_init',
            str(crt / 'crt1.o'), str(crt / 'crti.o'), tls, *extra,
            '-Wl,--whole-archive',
            str(runtime), '-Wl,--no-whole-archive', str(crt / 'libc.a'),
            str(crt / 'crtn.o'), str(archive)]
    pkg = shutil.which('pkg-config')
    if not pkg:
        raise ValueError('missing host pkg-config')
    for arg in [*cc, *flags, *link, str(tools['ar']), str(clients), pkg]:
        if any(c in arg for c in "'\\\r\n"):
            raise ValueError('unsupported path in Meson cross file')
    path = work / 'native.ini'
    path.write_text(f"""[binaries]
c = {cc!r}
ar = '{tools["ar"]}'
pkg-config = '{pkg}'
[properties]
needs_exe_wrapper = true
aether_process = {'true' if extra else 'false'}
sys_root = '{clients}'
pkg_config_libdir = '{clients}/usr/lib/pkgconfig'
[host_machine]
system = 'aether'
cpu_family = 'x86_64'
cpu = 'x86_64'
endian = 'little'
[built-in options]
c_args = {flags!r}
c_link_args = {link!r}
b_pie = false
default_library = 'static'
prefer_static = true
optimization = 'plain'
debug = false
""")
    return path


def build(sdk, runtime, clients, compiler_rt, out, work, process_sources=None,
          startup_diagnostics=False, slate=False, personal=False, pinned_restart=False,
          stock=False, panel_manager=False):
    if panel_manager and (not process_sources or stock or slate or personal or
                          pinned_restart or startup_diagnostics):
        raise ValueError('--panel-manager requires only the development process profile')
    if stock and (not process_sources or slate or personal or pinned_restart
                  or startup_diagnostics):
        raise ValueError('--stock requires --process-sources without visible or diagnostic options')
    if pinned_restart and not (slate and process_sources):
        raise ValueError('--pinned-restart requires --slate and --process-sources')
    if personal and not slate:
        raise ValueError('--personal-config requires --slate')
    if slate and not process_sources:
        raise ValueError('--slate requires --process-sources')
    if startup_diagnostics and not process_sources:
        raise ValueError('--startup-diagnostics requires --process-sources')
    tools = deps.sdk_tools(sdk)
    runtime_pin = DESKTOP_RUNTIME if process_sources else deps.RUNTIME
    deps.verify(runtime, runtime_pin)
    sysroot = verify_overlay(clients, CLIENTS)
    support = work / 'support'
    support.mkdir()
    notice = out / 'compiler-rt-LICENSE.TXT'
    extract_runtime(compiler_rt, support, notice)
    cjson = out / 'cJSON-LICENSE.txt'
    header = (ROOT / 'libs/cJSON.c').read_bytes().split(b'*/', 1)
    if len(header) != 2 or not header[0].startswith(b'/*\n  Copyright (c) 2009-2017 Dave Gamble'):
        raise ValueError('unexpected cJSON license header')
    cjson.write_bytes(header[0] + b'*/\n')
    # Keep host C flags, pkg-config search paths and user machine files out.
    env = dict(PATH=os.environ['PATH'], HOME=str(work), TMPDIR=str(work),
               LC_ALL='C', PYTHONDONTWRITEBYTECODE='1', GOTOOLCHAIN='local',
               GOPROXY='off', GOSUMDB='off', GOTELEMETRY='off')

    def run(command, capture=False):
        return subprocess.run(command, cwd=ROOT, env=env, check=True,
                              stdout=subprocess.PIPE if capture else None,
                              text=True).stdout

    process_options = {'pinned_restart': True} if pinned_restart else {}
    if panel_manager:
        process_options['panel_manager'] = True
    extra = (process.compile_client(process_sources, support, sdk, tools, run,
                                    **process_options) if process_sources else [])
    cross = cross_file(work, tools, sdk, runtime, sysroot, run, extra,
                       startup_diagnostics=startup_diagnostics, slate=slate, personal=personal,
                       pinned_restart=pinned_restart, panel_manager=panel_manager)
    options = ['prefix', 'libexecdir', 'wrap_mode', 'auto_features', 'png',
               'freetype', 'xrender', 'xfixes', 'xcursor']
    args = [f'-D{k}={OPTIONS[k]}' for k in options]
    run(['meson', 'setup', work, ROOT, '--cross-file', cross, *args,
         '-Dmandoc=false', '-Dhtmldoc=false', '-Dimage-gzip=/usr/bin/gzip'])
    package = slate_plan() if stock else plan()
    targets = stock_targets(package) if stock else TARGETS
    if panel_manager:
        targets = {'fvwm3': TARGETS['fvwm3']}
    run(['ninja', '-C', work, '-j2', *targets])
    files = {}
    destinations = package['files'] if stock else package['headless_probe']
    for target, required in targets.items():
        binary = work / target
        elf = run([tools['readelf'], '-h', '-l', '-d', '-r', '-W', binary], True)
        symbols = run([tools['nm'], binary], True)
        needed = deps.COMMON_SYMBOLS | required | {'__stack_chk_fail'}
        if process_sources:
            process.inspect_client(sdk, binary, run)
            # Only the manager and MFL emit the IPC probe markers.
            if target in TARGETS:
                needed.add('aether_ipc_mark')
            if binary.name != 'FvwmEvent':
                needed.update({'__wrap_socket', '__wrap_close', 'aether_desktop_socket_close'})
            needed.update({'aether_desktop_socket_read',
                           'aether_desktop_socket_write',
                           'aether_desktop_socket_restore',
                           '__wrap_main', 'aefd_startup_native', '__wrap___aether_io',
                           '__wrap_read', '__wrap_write'})
            if target == 'fvwm3':
                if pinned_restart:
                    needed.update({'aether_restart_reserve', 'aether_restart_write',
                                   'aether_restart_read', 'aether_restart_ready',
                                   'aether_restart_progress',
                                   'aether_restart_replace', 'fmemopen', 'ftell'})
                if slate:
                    if personal:
                        needed.add('fvwm_aether_config')
                    needed.add('fmemopen')
                    check_slate_manager(binary, visible_decorations())
                needed.update({'__wrap_stat', '__wrap_socketpair', 'CMD_SetEnv',
                               'CMD_Send_Reply', '__wrap_connect', 'waitpid',
                               '__aether_waitpid', 'pipe', 'aefd_context_pipe', 'fork', '_Fork',
                               '__aether_fork_stage', 'copy_rebind', 'execvp',
                               'aefd_exec', 'aefd_desktop_arguments'})
            elif binary.name == 'FvwmMFL':
                needed.update({'__wrap_chmod', '__wrap_unlink',
                               '__wrap_listen', '__wrap_bind', '__wrap_accept',
                               '__wrap_socketpair', '__wrap_gettimeofday',
                               '__wrap_evutil_make_internal_pipe_', '__wrap_poll',
                               'event_base_new_with_config', 'event_base_get_method',
                               'aether_event_pair_ready'})
        deps.check_static(elf, symbols, needed)
        paths = [p for p in destinations if Path(p).name == binary.name
                 and package['files'][p]['kind'] == 'c']
        if len(paths) != 1:
            raise ValueError(f'expected one package destination for {target}')
        path = paths[0]
        dest = out / 'stage' / path.lstrip('/')
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(binary, dest)
        mode = package['files'][path]['mode']
        dest.chmod(int(mode, 8))
        files[path] = dict(mode=mode, **file_identity(dest))
    selection = {}
    if panel_manager:
        selection = dict(panel_manager=True, qualified=False)
    if stock:
        data = copy_slate_data(package, out)
        for path, entry in data.items():
            files[path] = {key: entry[key] for key in ('bytes', 'sha256', 'mode')}
        pending = sorted(path for path, entry in package['files'].items()
                         if entry['kind'] == 'go')
        selection = dict(stock_c_and_data=True, qualified=False, pending_go=pending,
                         plan_sha256=hashlib.sha256(render(package).encode()).hexdigest())
    return {'target': 'x86_64-aether', 'sdk': deps.SDK, 'runtime': runtime_pin,
            **({'process_client': process.client_pin(**process_options)} if process_sources else {}),
            **({'restart_transport': process.RESTART} if pinned_restart else {}),
            **selection,
            **({'personal_config': '/home/fvwm/config'} if personal else {}),
            **({'slate_sha256': visible_decorations()['sha256'],
                'defaults_sha256': hashlib.sha256(core_defaults()).hexdigest()} if slate else {}),
            **({'startup_diagnostics': True} if startup_diagnostics else {}),
            **({'pinned_restart': True, 'restart_capacity': 4096} if pinned_restart else {}),
            'clients': CLIENTS, 'compiler_rt': COMPILER_RT, 'builtins': BUILTINS,
            'notice': file_identity(notice), 'cjson': file_identity(cjson), 'config': file_identity(work / 'config.h'),
            'meson': run(['meson', '--version'], True).strip(),
            'ninja': run(['ninja', '--version'], True).strip(), 'files': files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ('sdk', 'runtime', 'clients', 'compiler-rt', 'output'):
        parser.add_argument('--' + option, required=True, type=Path)
    parser.add_argument('--process-sources', type=Path,
                        help='opt in to the pinned Aether desktop process client')
    parser.add_argument('--panel-manager', action='store_true',
                        help='build only the development manager for the Aether stock pair')
    parser.add_argument('--stock', action='store_true',
                        help='stage stock Slate C programs and data without Go helpers')
    parser.add_argument('--personal-config', action='store_true',
                        help='read the supervisor-provided FVWM config after Slate')
    parser.add_argument('--slate', action='store_true', help='embed reviewed visible decorations')
    parser.add_argument('--startup-diagnostics', action='store_true',
                        help='distinguish process manager startup failures by exit status')
    parser.add_argument('--pinned-restart', action='store_true',
                        help='build the separate one-shot same-PID Restart diagnostic')
    args = parser.parse_args()
    if args.panel_manager and (not args.process_sources or args.stock or args.slate or
                               args.personal_config or args.pinned_restart or args.startup_diagnostics):
        parser.error('--panel-manager requires only the development process profile')
    if args.pinned_restart and not (args.slate and args.process_sources):
        parser.error('--pinned-restart requires --slate and --process-sources')
    if args.personal_config and not args.slate:
        parser.error('--personal-config requires --slate')
    if args.slate and not args.process_sources:
        parser.error('--slate requires --process-sources')
    if args.startup_diagnostics and not args.process_sources:
        parser.error('--startup-diagnostics requires --process-sources')
    try:
        inputs = [p.resolve() for p in (args.sdk, args.runtime, args.clients,
                                        args.compiler_rt)]
        protected = [*inputs, inputs[1].parent]
        selected = {'stock': True} if args.stock else {}
        if args.panel_manager:
            selected['panel_manager'] = True
        if args.process_sources:
            selected['process_sources'] = args.process_sources.resolve()
            protected.append(selected['process_sources'])
            selected['slate'] = args.slate
            if args.personal_config:
                selected['personal'] = True
            selected['startup_diagnostics'] = args.startup_diagnostics
            if args.pinned_restart:
                selected['pinned_restart'] = True
        if any(args.output.resolve().is_relative_to(p) for p in protected):
            raise ValueError('keep output outside the SDK, clients and runtime')
        with fresh_output(args.output, ROOT) as out:
            with tempfile.TemporaryDirectory(dir=out.parent) as work:
                receipt = build(*inputs, out, Path(work).resolve(), **selected)
            (out / 'receipt.json').write_text(
                json.dumps(receipt, sort_keys=True, indent=2) + '\n')
    except (OSError, ValueError, tarfile.TarError, subprocess.SubprocessError) as exc:
        parser.exit(1, f'Aether manager: {exc}\n')


if __name__ == '__main__':
    main()
