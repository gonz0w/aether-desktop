# SPDX-License-Identifier: GPL-2.0-or-later
"""Portable checks for the native manager build boundaries."""
import ast
from configparser import ConfigParser
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import aether_package as package
import aether_wm as wm


class NativeManagerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_panel_manager_requires_separate_process_build(self):
        args = ['build', '--sdk', 'sdk', '--runtime', 'runtime/rt.a',
                '--clients', 'clients', '--compiler-rt', 'rt.tar.xz',
                '--output', str(self.root / 'out'), '--panel-manager']
        sources = ['--process-sources', str(self.root / 'os')]
        for option in (None, '--slate', '--stock', '--personal-config',
                       '--pinned-restart', '--startup-diagnostics'):
            extra = sources + [option] if option else []
            with self.subTest(option=option), patch.object(sys, 'argv', args + extra), \
                    patch.object(sys, 'stderr'), patch.object(wm, 'build') as build:
                with self.assertRaises(SystemExit):
                    wm.main()
                build.assert_not_called()
        with patch.object(sys, 'argv', args + sources), patch.object(wm, 'build', return_value={}) as build:
            wm.main()
            self.assertIs(build.call_args.kwargs['panel_manager'], True)

    def test_panel_manager_flags_and_client_pin(self):
        work = self.root / 'build'
        (work / 'support/process').mkdir(parents=True)
        tools = {k: self.root / k for k in ['clang', 'ar', 'lld']}
        for selected in (False, True):
            with patch.object(wm.shutil, 'which', return_value='/usr/bin/pkg-config'):
                path = wm.cross_file(work, tools, self.root, self.root / 'rt.a',
                                     self.root, Mock(), ['process.o'], panel_manager=selected)
            cross = ConfigParser(interpolation=None)
            cross.read(path)
            flags = ast.literal_eval(cross['built-in options']['c_args'])
            self.assertIn('-DAETHER_DESKTOP_IPC', flags)
            self.assertEqual('-DAETHER_PANEL_MANAGER' in flags, selected)
            self.assertEqual(wm.process.client_pin(panel_manager=selected),
                             wm.process.PANEL_CLIENT if selected else wm.process.CLIENT)
        with self.assertRaises(ValueError):
            wm.process.client_pin(panel_manager=True, pinned_restart=True)

    def test_slate_embeds_shipped_core_defaults(self):
        work = self.root / 'build'
        support = work / 'support'
        (support / 'process').mkdir(parents=True)
        tools = {k: self.root / k for k in ['clang', 'ar', 'lld']}
        with patch.object(wm.shutil, 'which', return_value='/usr/bin/pkg-config'):
            wm.cross_file(work, tools, self.root, self.root / 'rt.a', self.root,
                          Mock(), ['process.o'], slate=True)
        header = (support / 'process/aether_slate.h').read_text()
        expected = (wm.ROOT / 'fvwm/ConfigFvwmDefaults').read_bytes()
        self.assertIn('aether_defaults[] = {' + ','.join(map(str, expected)) + '};', header)
        self.assertIn(b'AddToFunc EWMHActivateWindowFunc', expected)

    def test_restart_diagnostic_requires_separate_process_and_slate_build(self):
        args = ['build', '--sdk', 'sdk', '--runtime', 'runtime/rt.a',
                '--clients', 'clients', '--compiler-rt', 'rt.tar.xz',
                '--output', str(self.root / 'out'), '--pinned-restart']
        for extra in ([], ['--slate'], ['--process-sources', str(self.root / 'os')]):
            with patch.object(sys, 'argv', args + extra), patch.object(sys, 'stderr'), \
                    patch.object(wm, 'build') as build:
                with self.assertRaises(SystemExit):
                    wm.main()
                build.assert_not_called()
        extra = ['--slate', '--process-sources', str(self.root / 'os')]
        with patch.object(sys, 'argv', args + extra), patch.object(sys, 'stderr'), \
                patch.object(wm, 'build', return_value={}) as build:
            wm.main()
            self.assertIs(build.call_args.kwargs['pinned_restart'], True)

    def test_restart_diagnostic_is_opt_in_in_cross_file(self):
        work = self.root / 'build'
        (work / 'support/process').mkdir(parents=True)
        tools = {k: self.root / k for k in ['clang', 'ar', 'lld']}
        for selected in (False, True):
            with patch.object(wm.shutil, 'which', return_value='/usr/bin/pkg-config'):
                path = wm.cross_file(work, tools, self.root, self.root / 'rt.a',
                                     self.root, Mock(), ['process.o'], slate=True,
                                     pinned_restart=selected)
            cross = ConfigParser(interpolation=None)
            cross.read(path)
            flags = ast.literal_eval(cross['built-in options']['c_args'])
            self.assertEqual('-DAETHER_PINNED_RESTART' in flags, selected)

    def test_stock_requires_separate_process_build(self):
        args = [self.root] * 6
        for options in ({}, {'slate': True}, {'personal': True},
                        {'startup_diagnostics': True}, {'pinned_restart': True}):
            if options:
                options['process_sources'] = self.root
            with self.subTest(options=options), self.assertRaisesRegex(ValueError, 'stock'):
                wm.build(*args, stock=True, **options)

    def test_stock_destinations(self):
        stock = package.slate_plan()
        destinations = wm.stock_targets(stock)
        self.assertEqual(set(destinations), set(wm.TARGETS) | {
            'modules/FvwmEvent/FvwmEvent', 'modules/FvwmBacker/FvwmBacker',
            'modules/FvwmButtons/FvwmButtons'})
        self.assertEqual(len(wm.TARGETS), 2)
        stock['files'].pop(stock['manager'])
        with self.assertRaisesRegex(ValueError, 'stock'):
            wm.stock_targets(stock)

    def test_bad_core_defaults_are_refused(self):
        path = self.root / 'fvwm/ConfigFvwmDefaults'
        path.parent.mkdir()
        with patch.object(package, 'ROOT', self.root):
            for data in (b'', b'Key x\0Quit', b'x' * 8193):
                path.write_bytes(data)
                with self.assertRaisesRegex(ValueError, 'ConfigFvwmDefaults'):
                    package.core_defaults()

    def test_client_inventory_rejects_redirected_root(self):
        directory = self.root / 'real'
        directory.mkdir()
        (self.root / 'sysroot').symlink_to(directory, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'overlay directory'):
            wm.verify_overlay(self.root, wm.CLIENTS)

    def test_process_runtime_cannot_use_measurement_archive(self):
        self.assertNotEqual(wm.DESKTOP_RUNTIME, wm.deps.RUNTIME)
        archive = self.root / 'runtime.a'
        archive.write_bytes(b'changed')
        for sources, digest in ((None, wm.deps.RUNTIME),
                                (self.root, wm.DESKTOP_RUNTIME)):
            with patch.object(wm.deps, 'sdk_tools'), patch.object(
                    wm.deps, 'verify', wraps=wm.deps.verify) as verify:
                with self.assertRaisesRegex(ValueError, 'mismatched input'):
                    wm.build(self.root, archive, self.root, self.root,
                             self.root, self.root, sources)
                verify.assert_called_once_with(archive, digest)

    def test_runtime_pin_precedes_extraction(self):
        source = self.root / 'wrong.tar.xz'
        source.write_bytes(b'wrong')
        with self.assertRaisesRegex(ValueError, 'compiler-rt'):
            wm.extract_runtime(source, self.root, self.root / 'notice')
        self.assertEqual(list(self.root.iterdir()), [source])

    def test_cross_file_keeps_sdk_first_and_links_target_builtins(self):
        work = self.root / 'build'
        support = work / 'support'
        support.mkdir(parents=True)
        sdk = self.root / 'sdk'
        clients = self.root / 'clients/sysroot'
        tools = {k: self.root / k for k in ['clang', 'ar', 'lld']}
        run = Mock()
        with patch.object(wm.shutil, 'which', return_value='/usr/bin/pkg-config'):
            path = wm.cross_file(work, tools, sdk, self.root / 'rt.a', clients, run)
        cross = ConfigParser(interpolation=None)
        cross.read(path)
        cc = ast.literal_eval(cross['binaries']['c'])
        self.assertEqual(cc[-3:], ['-nostdinc', '-I', str(sdk / 'stage/usr/include')])
        self.assertEqual(cross['host_machine']['system'], "'aether'")
        self.assertEqual(cross['properties']['needs_exe_wrapper'], 'true')
        self.assertEqual(cross['properties']['aether_process'], 'false')
        self.assertEqual(cross['properties']['pkg_config_libdir'],
                         f"'{clients}/usr/lib/pkgconfig'")
        link = ast.literal_eval(cross['built-in options']['c_link_args'])
        self.assertIn('-nostdlib', link)
        self.assertIn('-static', link)
        self.assertIn(str(support / 'aether_tls.o'), link)
        self.assertEqual(link[-1], str(support / 'builtins.a'))
        archive = run.call_args.args[0]
        self.assertEqual(archive[:3], [tools['ar'], 'rcsD', support / 'builtins.a'])
        self.assertEqual([Path(p).stem for p in archive[3:]],
                         ['udivti3', 'udivmodti4', 'ashlti3'])
        self.assertNotIn('-DAETHER_DESKTOP_IPC',
                         ast.literal_eval(cross['built-in options']['c_args']))
        with patch.object(wm.shutil, 'which', return_value='/usr/bin/pkg-config'):
            path = wm.cross_file(work, tools, sdk, self.root / 'rt.a', clients,
                                 run, ['process.o'])
        cross.read(path)
        flags = ast.literal_eval(cross['built-in options']['c_args'])
        self.assertEqual(cross['properties']['aether_process'], 'true')
        self.assertIn('-DAETHER_DESKTOP_IPC', flags)
        self.assertIn(f'-ffile-prefix-map={wm.ROOT}=.', flags)
        relative = os.path.relpath(wm.ROOT, work)
        self.assertIn(f'-ffile-prefix-map={relative}=.', flags)
        self.assertNotIn('-DAETHER_STARTUP_DIAGNOSTICS', flags)
        self.assertIn('-I' + str(support / 'process' / wm.process.SERVICE), flags)
        self.assertIn(wm.process.SERVICE / 'aether_desktop_socket.h', wm.process.SOURCES)
        with patch.object(wm.shutil, 'which', return_value='/usr/bin/pkg-config'):
            path = wm.cross_file(work, tools, sdk, self.root / 'rt.a', clients,
                                 run, ['process.o'], startup_diagnostics=True)
        cross.read(path)
        self.assertEqual(ast.literal_eval(cross['built-in options']['c_args']),
                         flags + ['-DAETHER_STARTUP_DIAGNOSTICS'])

    def test_startup_diagnostics_require_process_sources(self):
        args = ['build', '--sdk', 'sdk', '--runtime', 'runtime/rt.a',
                '--clients', 'clients', '--compiler-rt', 'rt.tar.xz',
                '--output', str(self.root / 'out'), '--startup-diagnostics']
        with patch.object(sys, 'argv', args), patch.object(sys, 'stderr') as stderr, \
                patch.object(wm, 'build') as build:
            with self.assertRaises(SystemExit):
                wm.main()
            build.assert_not_called()
            self.assertIn('requires --process-sources', str(stderr.write.call_args))

    def test_process_profile_keeps_output_separate(self):
        args = ['build', '--sdk', 'sdk', '--runtime', 'runtime/rt.a',
                '--clients', 'clients', '--compiler-rt', 'rt.tar.xz',
                '--process-sources', str(self.root / 'os')]
        for diagnostic in (False, True):
            options = ['--startup-diagnostics'] if diagnostic else []
            for parent in (self.root, self.root / 'os'):
                output = parent / str(diagnostic)
                argv = args + options + ['--output', str(output)]
                with patch.object(sys, 'argv', argv), patch.object(sys, 'stderr'), \
                        patch.object(wm, 'build', return_value={}) as build:
                    if parent == self.root:
                        wm.main()
                        self.assertEqual(build.call_args.kwargs['startup_diagnostics'],
                                         diagnostic)
                    else:
                        with self.assertRaises(SystemExit):
                            wm.main()
                        build.assert_not_called()
                        self.assertFalse(output.exists())

    def test_process_sources_must_match_including_headers(self):
        source = self.root / 'aether'
        for entry in wm.process.SOURCES:
            path = source / entry
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'unexpected native process client'):
            wm.process.stage_client(source, self.root / 'staged')
        header = source / wm.process.SERVICE / 'fd-desktop.h'
        header.unlink()
        header.symlink_to(source / wm.process.REBIND)
        with self.assertRaisesRegex(ValueError, 'missing native process source'):
            wm.process.stage_client(source, self.root / 'redirected')

    def test_event_pipe_transfer(self):
        assembly = ('00001000 <__wrap_read>:\n'
                    '  1022: jmp 0x1027 <__wrap_read+0x27>\n'
                    '  1086: callq 0x800 <__wrap___aether_io>\n'
                    '000010bf <__wrap_write>:\n'
                    '  10e9: jmp 0x1027 <__wrap_read+0x27>\n'
                    '00000800 <__wrap___aether_io>:\n')
        wm.process.check_event_transfer(assembly)
        for before, after in [('1022: jmp', '1022: jne'),
                              ('10e9: jmp 0x1027', '10e9: jmp 0x1028'),
                              ('1086: callq', '1087: callq'),
                              ('callq 0x800', 'callq 0x801'),
                              ('<__wrap_write>', '<other>')]:
            with self.subTest(change=after), self.assertRaisesRegex(ValueError, 'transfer'):
                wm.process.check_event_transfer(assembly.replace(before, after))

    def test_session_socket_and_dispatch_routes(self):
        self.assertTrue({'stat', 'lstat', 'chmod', 'unlink', 'socketpair', 'ioctl'}
                        <= set(wm.process.WRAPS))
        sdk = self.root / 'sdk'
        sdk.mkdir()
        (sdk / 'tools.lock.json').write_text(
            '{"tools":{"objdump":{"path":"objdump","sha256":"test"}}}')
        with patch.object(wm.deps, 'verify'), patch.object(
                wm.process, 'check_routes') as check:
            for app, expected in [
                ('fvwm3', {('main', 'XOpenDisplay'),
                           ('XOpenDisplay', '_XConnectXCB'),
                           ('_XConnectXCB', 'xcb_connect'),
                           ('xcb_connect', 'xcb_connect_to_display_with_auth_info'),
                           ('xcb_connect_to_display_with_auth_info', '__wrap_connect'),
                           ('xcb_connect_to_display_with_auth_info', 'xcb_connect_to_fd'),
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
                           ('module_input_execute', 'execute_function'),
                           ('CMD_Send_Reply', 'SendName'),
                           ('CMD_Quit', 'Done'),
                           ('Done', 'XCloseDisplay'),
                           ('Done', 'module_kill_all'),
                           ('module_kill_all', 'module_cleanup'),
                           ('module_cleanup', 'module_destroy'),
                           ('module_destroy', '__wrap_close'),
                           ('fvwm_aether_ipc_check', '__wrap_stat'),
                           ('fvwm_aether_ipc_check', '__wrap_socketpair')}),
                ('FvwmEvent', {('main', 'ParseModuleArgs'),
                               ('main', 'ReadFvwmPacket'),
                               ('main', 'SendFinishedStartupNotification'),
                               ('__wrap_write', 'aether_desktop_socket_write')}),
                ('FvwmButtons', {('main', 'ParseModuleArgs'),
                                 ('main', 'XOpenDisplay')}),
                ('FvwmBacker', {('main', 'ParseModuleArgs'),
                                ('main', 'XOpenDisplay')}),
                ('FvwmMFL', {('evbuffer_read', '__wrap_ioctl'),
                             ('main', 'bufferevent_free'),
                             ('main', 'evconnlistener_free'),
                             ('main', 'event_base_free'),
                             ('main', 'event_base_new_with_config'),
                             ('__wrap_evsig_init_', 'evsig_init_'),
                             ('main', '__wrap_chmod'),
                             ('main', '__wrap_unlink')}),
            ]:
                with patch.object(wm.process, 'check_event_transfer') as transfer:
                    wm.process.inspect_client(sdk, self.root / app, Mock())
                    self.assertEqual(transfer.call_count, int(app == 'FvwmEvent'))
                routes = set(check.call_args.args[1])
                self.assertTrue(expected <= routes)
                self.assertEqual(('__wrap_close', '__wrap___aether_io') in routes,
                                 app != 'FvwmEvent')
                self.assertIn(('__wrap_main', 'aether_desktop_socket_restore'),
                              routes)

    def test_display_query_checks_request_and_reply_only_for_manager(self):
        sdk = self.root / 'sdk'
        sdk.mkdir()
        (sdk / 'tools.lock.json').write_text(
            '{"tools":{"objdump":{"path":"objdump","sha256":"test"}}}')
        with patch.object(wm.deps, 'verify'), patch.object(
                wm.process, 'check_routes') as check:
            for name in ('fvwm3', 'FvwmMFL'):
                run = Mock()
                wm.process.inspect_client(sdk, self.root / name, run)
                routes = check.call_args.args[1]
                callers = run.call_args.args[0][-2].split('=')[1].split(',')
                for edge in [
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
                        ('XOpenDisplay', 'xcb_get_maximum_request_length'),
                        ('xcb_prefetch_maximum_request_length', 'xcb_get_extension_data'),
                        ('xcb_get_extension_data', 'xcb_query_extension'),
                        ('xcb_query_extension', 'xcb_send_request'),
                        ('xcb_query_extension_reply', 'xcb_wait_for_reply'),
                        ('xcb_wait_for_reply', '_xcb_out_flush_to'),
                        ('_xcb_conn_wait', '_xcb_in_read'),
                        ('_xcb_in_read', '__wrap_recv')]:
                    self.assertEqual(edge in routes, name == 'fvwm3', edge)
                    self.assertEqual(edge[0] in callers,
                                     name == 'fvwm3' or edge[0] == 'main', edge)

    def test_process_client_requires_actual_call_sites(self):
        routes = [('pipe', 'aefd_context_pipe'), ('execvp', 'execve')]
        assembly = ('0001 <pipe>:\n  2: callq 0x3 <aefd_context_pipe>\n'
                    '0004 <execvp>:\n  5: callq 0x6 <execve+0xe>\n')
        wm.process.check_routes(assembly, routes)
        for change in ('0001 <other>:', '0001 <aefd_context_pipe>:'):
            with self.assertRaisesRegex(ValueError, 'missing native client'):
                wm.process.check_routes(assembly.replace('0001 <pipe>:', change),
                                        routes)

    def test_setup_needs_direct_transfer_and_startup_needs_callback(self):
        routes = [('_start_c', '__wrap_main'), ('_start_c', '__libc_start_main'),
                  ('_xcb_conn_wait', '__wrap_poll')]
        assembly = ('0010 <_start_c>:\n'
                    '  11: leaq 0x8(%rip), %rdi  # 0x20 <__wrap_main>\n'
                    '  18: jmp 0x30 <__libc_start_main>\n'
                    '0040 <_xcb_conn_wait>:\n  41: callq 0x50 <__wrap_poll>\n')
        wm.process.check_routes(assembly, routes)
        for old, new in [('callq 0x50', 'leaq 0x1(%rip), %rax # 0x50'),
                         ('callq 0x50', 'callq *%rax # 0x50'),
                         ('callq 0x50', 'jne 0x50'),
                         ('%rdi', '%rcx'),
                         ('jmp 0x30', 'movq %rax, %rsi # 0x30')]:
            with self.subTest(new=new), self.assertRaisesRegex(
                    ValueError, 'missing native client'):
                wm.process.check_routes(assembly.replace(old, new), routes)

    def test_failed_build_does_not_publish_partial_stage(self):
        output = self.root / 'out'
        args = ['build', '--sdk', 'sdk', '--runtime', 'runtime/rt.a',
                '--clients', 'clients', '--compiler-rt', 'rt.tar.xz',
                '--output', str(output)]

        def fail(sdk, runtime, clients, archive, out, work):
            (out / 'stage').mkdir()
            raise ValueError('rejected image')

        with patch.object(sys, 'argv', args), patch.object(sys, 'stderr'), \
                patch.object(wm, 'build', side_effect=fail) as build:
            with self.assertRaises(SystemExit) as failure:
                wm.main()
            self.assertEqual(failure.exception.code, 1)
            build.assert_called_once()
            self.assertEqual(list(self.root.iterdir()), [])
            output.mkdir()
            with self.assertRaises(SystemExit):
                wm.main()
            build.assert_called_once()
            self.assertTrue(output.is_dir())
