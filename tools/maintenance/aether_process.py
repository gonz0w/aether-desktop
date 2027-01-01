# SPDX-License-Identifier: GPL-2.0-or-later
"""Compile Aether's selected descriptor and process client for the desktop."""
import hashlib
import json
from pathlib import Path
import re

import aether_c_deps as deps

SERVICE = Path('userland/experiments/filesystem-service')
CORE = ('client', 'facade', 'routing', 'table', 'write', 'pipe', 'replace',
        'session', 'redirect', 'native', 'context', 'startup', 'libc',
        'fork-frame', 'fork-stage', 'exec', 'desktop')
UNITS = CORE + ('native-trap', 'startup-native', 'libc-bindings', 'fork-native',
                'exec-native', 'desktop-native', 'desktop-io', 'desktop-socket')
REBIND = Path('user/native-connections/desktop-rebind.c')
SOURCES = ([SERVICE / f'fd-{name}.c' for name in UNITS] +
           [SERVICE / f'fd-{name}.h' for name in (*CORE, 'bindings', 'protocol')] +
           [SERVICE / 'aether_desktop_socket.h',
            SERVICE / 'native-trap-vendor.h', SERVICE / 'startup-identity-vendor.h',
            REBIND, Path('user/native-memory/adapter.h')])
CLIENT = '970c40af2e1cb4e3b33f7b9d47bad1649573174ef7917bad14ca929df16a3f70'
MUSL = 'd585fd3b613c66151fc3249e8ed44f77020cb5e6c1e635a616d3f9f82460512a'
WRAPS = ('main', '_exit', '__aether_io', 'read', 'write', 'close',
         'readv', 'writev', 'socket', 'socketpair', 'bind', 'listen',
         'connect', 'accept', 'accept4', 'send', 'recv', 'sendto',
         'recvfrom', 'poll', 'ppoll', 'ioctl', 'getsockopt', 'setsockopt',
         'stat', 'lstat', 'chmod', 'unlink')


# Public Aether 254a86ff includes the terminal and X server adapters.
# Keep the accepted process client for ordinary builds.
RESTART_CLIENT = '751b7daa43cdfb72f66e2cfdb595c5f7ef17332bf38f672fbf1b395fb177514d'


# Aether #684 provides the separate FvwmDesktop exec adapter.
PANEL_CLIENT = '584ca188c7e820c5f53c9a282fd1a20c421f1a346dd9e72b72b26fca0514fcd6'


def client_pin(*, pinned_restart=False, panel_manager=False):
    if panel_manager and pinned_restart:
        raise ValueError('panel manager excludes restart transport')
    if panel_manager:
        return PANEL_CLIENT
    return RESTART_CLIENT if pinned_restart else CLIENT


def stage_client(root, dest, *, pinned_restart=False, panel_manager=False):
    expected = client_pin(pinned_restart=pinned_restart, panel_manager=panel_manager)
    # Compile only these inputs, including headers. Never search another tree
    # for quoted includes or run a build script from the supplied checkout.
    seal = hashlib.sha256()
    for path in SOURCES:
        source = root / path
        if source.is_symlink() or not source.is_file():
            raise ValueError(f'missing native process source: {path}')
        with source.open('rb') as stream:
            data = stream.read(256 * 1024 + 1)
        if len(data) > 256 * 1024:
            raise ValueError(f'oversize native process source: {path}')
        seal.update(f'{hashlib.sha256(data).hexdigest()}  {path.as_posix()}\n'.encode())
        target = dest / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as output:
            output.write(data)
    if seal.hexdigest() != expected:
        raise ValueError(f'unexpected native process client: {seal.hexdigest()}')


RESTART = 'c8499efceee5c395e0787d364226c01486080c34c09ad6d64612dd57b9345821'


def stage_restart(root, work):
    path = SERVICE / 'fd-restart.c'
    source = root / path
    if source.is_symlink() or not source.is_file():
        raise ValueError('missing diagnostic restart transport')
    with source.open('rb') as stream:
        data = stream.read(256 * 1024 + 1)
    if hashlib.sha256(data).hexdigest() != RESTART:
        raise ValueError('unexpected diagnostic restart transport')
    with (work / path).open('xb') as output:
        output.write(data)


def compile_client(root, support, sdk, tools, run, *, pinned_restart=False, panel_manager=False):
    work = support / 'process'
    stage_client(root, work, pinned_restart=pinned_restart, panel_manager=panel_manager)
    musl = deps.unpack(sdk, 'musl-1.2.6.tar.gz', work,
                       {'musl-1.2.6.tar.gz': (1082499, MUSL)})
    # As in Aether's r1-zsh-source.py, keep musl's child TID/list repair
    # after the client has rebound its capabilities and descriptor context.
    original = (musl / 'src/process/_Fork.c').read_text()
    anchor = 'ret = __syscall(SYS_fork);'
    if original.count(anchor) != 1 or original.count('__post_Fork(ret);') != 1:
        raise ValueError('unexpected musl fork implementation')
    fork = work / '_Fork.c'
    fork.write_text('long __aether_fork_stage(void);\n' +
                    original.replace(anchor, 'ret = __aether_fork_stage();'))
    header = musl / 'arch/x86_64/syscall_arch.h'
    header.write_text(header.read_text().replace('"syscall"', '"int $0x81"')
                      .replace('"a"(n)', '"a"(n + 0x10000)'))
    cc = [tools['clang'], '--no-default-config', '--target=x86_64-unknown-none',
          '-std=c17', '-Oz', '-ffreestanding', '-fno-builtin', '-Wall',
          '-ffunction-sections', '-fdata-sections', '-fstack-protector-strong',
          '-nostdinc', f'-ffile-prefix-map={work}=/src/aether']
    inc = ['-isystem', sdk / 'stage/usr/include']
    internal = ['-I', musl / 'arch/x86_64', '-isystem', musl / 'src/include',
                *inc, '-isystem', musl / 'src/internal', '-isystem',
                musl / 'arch/generic', '-D_GNU_SOURCE', '-DREBIND_LIBC_REPAIR']
    flags = [*inc, '-Wextra', '-Werror', '-DAEFD_FORK_BINDINGS',
             '-DAEFD_EXEC_BINDINGS', '-DAEFD_DESKTOP']
    if panel_manager:
        flags.append('-DAEFD_DESKTOP_STOCK')
    objects = []
    if pinned_restart:
        stage_restart(root, work)
    units = UNITS + (('restart',) if pinned_restart else ())
    for unit in [work / SERVICE / f'fd-{name}.c' for name in units] + [work / REBIND, fork]:
        obj = work / (unit.stem + '.o')
        args = internal if unit in (work / REBIND, fork) else flags
        run([*cc, *args, '-c', unit, '-o', obj])
        objects.append(str(obj))
    return ['-Wl,--wrap=' + name for name in WRAPS] + objects


def check_routes(assembly, routes):
    """Check pinned x86_64 objdump output, including folded tail calls."""
    direct = re.compile(r'\s*[0-9a-f]+:\s+(?:callq?|jmpq?)\s+0x[0-9a-f]+ '
                        r'<([^>+]+)(?:\+0x[0-9a-f]+)?>')
    # musl passes main as the first argument to __libc_start_main.
    callback = re.compile(r'\s*[0-9a-f]+:\s+leaq\s+-?0x[0-9a-f]+\(%rip\), '
                          r'%rdi\s+# 0x[0-9a-f]+ <__wrap_main>')
    missing = set(routes)
    caller = None
    for line in assembly.splitlines():
        if line.endswith('>:') and ' <' in line:
            caller = line.split(' <', 1)[1][:-2]
        elif caller == '_start_c' and callback.fullmatch(line):
            missing.discard((caller, '__wrap_main'))
        elif match := direct.fullmatch(line):
            if (caller, match[1]) != ('_start_c', '__wrap_main'):
                missing.discard((caller, match[1]))
    if missing:
        raise ValueError(f'missing native client references: {sorted(missing)}')


def check_event_transfer(assembly):
    # --discard-all removes the local transfer label. In the pinned
    # fd-desktop-io.o both pipe branches tail-jump to this helper just
    # after __wrap_read. Its call at +0x5f must reach the I/O entry.
    labels = {name: int(addr, 16) for addr, name in re.findall(
        r'^([0-9a-f]+) <([^>]+)>:$', assembly, re.M)}
    edges = {int(addr, 16): (op, int(dest, 16)) for addr, op, dest in re.findall(
        r'^\s*([0-9a-f]+):\s+(jmp|callq)\s+0x([0-9a-f]+) ', assembly, re.M)}
    try:
        read = labels['__wrap_read']
        write = labels['__wrap_write']
        io = labels['__wrap___aether_io']
    except KeyError as exc:
        raise ValueError('missing FvwmEvent transfer symbol') from exc
    helper = read + 0x27
    if (edges.get(read + 0x22) != ('jmp', helper) or
            edges.get(write + 0x2a) != ('jmp', helper) or
            edges.get(helper + 0x5f) != ('callq', io)):
        raise ValueError('unexpected FvwmEvent pipe transfer')


def inspect_client(sdk, binary, run):
    # Both libc and the runtime supply I/O paths. Check what the application
    # actually references, including cancellation-point calls and libevent.
    lock = json.loads((sdk / 'tools.lock.json').read_bytes())['tools']['objdump']
    tool = Path(lock['path'])
    deps.verify(tool, lock['sha256'])
    routes = [('aether_wait_syscall', 'getauxval'),
              ('_start_c', '__wrap_main'), ('_start_c', '__libc_start_main'),
              ('__wrap_main', 'aefd_shell_start'),
              ('__wrap_main', 'aefd_shell_ready'), ('__wrap_main', 'main'),
              ('__wrap_main', 'aether_desktop_socket_restore'),
              ('__wrap_read', '__wrap___aether_io'),
              ('__wrap___aether_io', 'aefd_libc_io')]
    # FvwmEvent uses inherited module pipes and never closes a socket.
    if binary.name == 'FvwmEvent':
        routes.extend([('main', 'ReadFvwmPacket'),
                       ('main', 'SendFinishedStartupNotification'),
                       ('__wrap_write', 'aether_desktop_socket_write')])
    else:
        routes.append(('__wrap_close', '__wrap___aether_io'))
    if binary.name == 'fvwm3':
        # RandR initialization gates startup. XKB linkage alone cannot
        # establish which keyboard mapping path the server supplied.
        routes.extend([
            ('main', 'FScreenInit'),
            ('FScreenInit', 'XRRQueryExtension'),
            ('FScreenInit', 'XRRQueryVersion'),
            ('XRRQueryVersion', '_XReply'),
            ('FScreenInit', 'FScreenRefreshTopology'),
            ('main', 'FScreenSelect'),
            ('FScreenSelect', 'XRRSelectInput'),
            ('AddBinding', 'XkbKeycodeToKeysym'),
            ('XkbKeycodeToKeysym', 'XkbUseExtension'),
            ('XkbUseExtension', '_XReply'),
            ('XkbKeycodeToKeysym', 'XkbGetMap'),
            ('XkbGetMap', 'XkbGetUpdatedMap'),
            ('XkbGetUpdatedMap', '_XReply'),
            ('XkbGetUpdatedMap', '_XkbReadGetMapReply'),
        ])
        # The first extension query uses the normal reply queue, unlike
        # the blocking setup reader. Check the flush and receive paths too.
        prefetch = 'xcb_prefetch_maximum_request_length'
        routes.extend([
            ('XOpenDisplay', 'xcb_get_maximum_request_length'),
            ('xcb_get_maximum_request_length', prefetch),
            (prefetch, 'xcb_get_extension_data'),
            ('xcb_get_extension_data', 'xcb_query_extension'),
            ('xcb_query_extension', 'xcb_send_request'),
            ('xcb_send_request', 'xcb_send_request_with_fds64'),
            ('xcb_get_extension_data', 'xcb_query_extension_reply'),
            ('xcb_query_extension_reply', 'xcb_wait_for_reply'),
            ('xcb_wait_for_reply', '_xcb_out_flush_to'),
            ('_xcb_out_flush_to', '_xcb_out_send'),
            ('xcb_wait_for_reply', '_xcb_conn_wait'),
            ('_xcb_conn_wait', '_xcb_in_read'),
            ('_xcb_in_read', '__wrap_recv'),
        ])
        xcb_open = 'xcb_connect_to_display_with_auth_info'
        routes.extend([('main', 'XOpenDisplay'), ('XOpenDisplay', '_XConnectXCB'),
                       ('_XConnectXCB', 'xcb_connect'), ('xcb_connect', xcb_open),
                       (xcb_open, '__wrap_connect'), (xcb_open, 'xcb_connect_to_fd'),
                       ('xcb_connect_to_fd', 'fcntl'),
                       ('xcb_connect_to_fd', '_xcb_out_send'),
                       ('_xcb_out_send', '_xcb_conn_wait'),
                       ('_xcb_conn_wait', '__wrap_poll'),
                       ('_xcb_conn_wait', '__wrap_writev'),
                       ('xcb_connect_to_fd', '_xcb_in_read_block'),
                       ('_xcb_in_read_block', '__wrap_recv'),
                       ('_xcb_in_read_block', '__wrap_poll'),
                       ('fcntl', 'aether_desktop_socket_fcntl'),
                       ('_XDefaultIOError', '__wrap_ioctl'),
                       ('fvwm_pipe_cloexec', 'pipe'), ('pipe', 'aefd_context_pipe'),
                       ('executeModuleDesperate', 'fork'), ('fork', '_Fork'),
                       ('_Fork', '__aether_fork_stage'), ('_Fork', '__post_Fork'),
                       ('__aether_fork_stage', 'copy_rebind'),
                       ('executeModuleDesperate', 'execvp'), ('execvp', 'execve'),
                       ('execve', 'aefd_exec'), ('module_receive_checked', '__wrap_read'),
                       ('FlushMessageQueue', '__wrap_write'),
                       ('fvwm_aether_ipc_check', '__wrap_socketpair'),
                       ('fvwm_aether_ipc_check', '__wrap_stat'),
                       ('module_input_execute', 'execute_function'),
                       ('CMD_Send_Reply', 'SendName'),
                       ('CMD_Quit', 'Done'),
                       ('Done', 'XCloseDisplay'),
                       ('Done', 'module_kill_all'),
                       ('module_kill_all', 'module_cleanup'),
                       ('module_cleanup', 'module_destroy'),
                       ('module_destroy', '__wrap_close'),
                       ('fvwm_aether_ipc_check', '__wrap_socket'),
                       ('fvwm_aether_ipc_check', '__wrap_connect')])
    elif binary.name in ('FvwmButtons', 'FvwmBacker', 'FvwmEvent'):
        routes.append(('main', 'ParseModuleArgs'))
        if binary.name != 'FvwmEvent':
            routes.append(('main', 'XOpenDisplay'))
    else:
        routes.extend([('evbuffer_read', '__wrap_ioctl'),
                       ('evbuffer_read', '__wrap_readv'),
                       ('evbuffer_write_atmost', '__wrap_writev'),
                       ('evconnlistener_new_bind', '__wrap_bind'),
                       ('evutil_socket_', '__wrap_socket'),
                       ('evutil_accept4_', '__wrap_accept'),
                       ('main', 'event_base_new_with_config'),
                       ('__wrap_evsig_init_', 'evsig_init_'),
                       ('evsig_init_', '__wrap_evutil_make_internal_pipe_'),
                       ('__wrap_evutil_make_internal_pipe_', '__wrap_socketpair'),
                       ('main', '__wrap_chmod'), ('main', '__wrap_unlink'),
                       ('main', 'bufferevent_free'),
                       ('main', 'evconnlistener_free'),
                       ('main', 'event_base_free'),
                       ('main', 'event_base_dispatch')])
    callers = ','.join(sorted({name for name, _ in routes}))
    assembly = run([tool, '-d', '--no-show-raw-insn',
                    '--disassemble-symbols=' + callers, binary], True)
    check_routes(assembly, routes)
    if binary.name == 'FvwmEvent':
        check_event_transfer(assembly)
