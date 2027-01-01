#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
"""Check native gate invocation, staging, profile and failure contracts."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from check_go_stage import check_clients
from check_session_entry import check_entry, check_fields

ROOT = Path(__file__).resolve().parents[1]


class NativeGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="fvwm-native-gate-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.log = self.root / "calls.jsonl"
        self.build = self.root / "build with spaces"
        self.env = dict(os.environ, PATH=str(self.bin)+os.pathsep+os.environ['PATH'],
            NATIVE_GATE_TEST_LOG=str(self.log), NATIVE_GATE_TEST_OS="Linux",
            PKG_CONFIG_PATH="/private/test-libs", FVWM_PNG_SECURITY_BACKPORT="true")
        stub = "#!"+sys.executable+"\n"+'''
import json, os, pathlib, sys
name = pathlib.Path(sys.argv[0]).name
args = sys.argv[1:]
with open(os.environ['NATIVE_GATE_TEST_LOG'], 'a') as out:
    out.write(json.dumps([name, args])+"\\n")
if name == 'go':
    with open(os.environ['NATIVE_GATE_TEST_LOG'], 'a') as out:
        out.write(json.dumps(['offline-env', [os.environ.get(key) for key in
            ('GOTOOLCHAIN', 'GOPROXY', 'GOSUMDB')]])+"\\n")
if name == 'uname':
    print(os.environ['NATIVE_GATE_TEST_OS'])
if name == 'python3':
    if args[:2] in (['-B', 'tests/check_session_entry.py'], ['-B', 'tests/check_go_stage.py']):
        os.execv(sys.executable, [sys.executable, *args])
    if args == ['--version']:
        print('Python contract stub')
    sys.exit(0)
if name == 'meson':
    if args and args[0] == os.environ.get('NATIVE_GATE_TEST_FAIL'):
        sys.exit(23)
    if args and args[0] == 'setup':
        pathlib.Path(args[1]).mkdir(parents=True, exist_ok=True)
    if args and args[0] == 'install':
        stage = pathlib.Path(args[args.index('--destdir')+1]) / 'usr/local'
        program = stage / 'bin/fvwm3'
        program.parent.mkdir(parents=True)
        program.write_text('#!/bin/sh\\nexit 0\\n')
        program.chmod(0o755)
        session = stage / 'share/xsessions/fvwm3.desktop'
        session.parent.mkdir(parents=True)
        template = pathlib.Path('contrib/xsession/fvwm3.desktop.in').read_text()
        session.write_text(template.replace('@datadir@', '/usr/local/share')
                           .replace('@bindir@', '/usr/local/bin'))
        if os.environ.get('NATIVE_GATE_TEST_FAIL') == 'picker':
            session.write_text(session.read_text() + 'Hidden=true\\n')
        icon = stage / 'share/fvwm3/default-config/fvwm-x.png'
        icon.parent.mkdir(parents=True)
        icon.write_bytes(pathlib.Path('default-config/fvwm-x.png').read_bytes())
        launcher = stage / 'bin/fvwm-session'
        built = pathlib.Path(args[args.index('-C')+1]) / 'bin/FvwmPrompt/fvwm-session'
        built.parent.mkdir(parents=True, exist_ok=True)
        built.write_bytes(program.read_bytes())
        launcher.write_bytes(built.read_bytes())
        if os.environ.get('NATIVE_GATE_TEST_FAIL') == 'stale':
            launcher.write_bytes(b'#!/bin/sh\\nexit 1\\n')
        launcher.chmod(0o755)
        if '--tags' in args:
            build = pathlib.Path(args[args.index('-C')+1])
            for client in ('FvwmPrompt', 'FvwmCommand', 'fvwm-menu-xlock',
                           'fvwm-menu-directory', 'fvwm-menu-desktop',
                           'fvwm-script-ComExample', 'FvwmScript-ComExample',
                           'fvwm-menu-desktop-config.fpl'):
                data = client in ('FvwmScript-ComExample', 'fvwm-menu-desktop-config.fpl')
                folder = {'FvwmScript-ComExample': 'modules/FvwmScript',
                          'fvwm-menu-desktop-config.fpl': 'bin'}.get(client, 'bin/FvwmPrompt')
                source = build / folder / client
                source.parent.mkdir(parents=True, exist_ok=True)
                source.write_text('#!/bin/sh\\n# ' + client + '\\nexit 0\\n')
                dest = stage / ('share/fvwm3' if data or client == 'fvwm-script-ComExample'
                                else 'bin') / client
                dest.write_bytes(source.read_bytes())
                dest.chmod(0o644 if data else 0o755)
                if client == os.environ.get('NATIVE_GATE_TEST_FAIL'):
                    dest.write_bytes(source.read_bytes().replace(b'exit 0', b'exit 1'))
'''
        for name in ('uname', 'meson', 'cc', 'readelf', 'file', 'go',
                     'python3'):
            path = self.bin / name
            path.write_text(stub)
            path.chmod(0o755)

    def run_gate(self, entry='run_native_gate.sh', flags=(), succeeds=True):
        result = subprocess.run(['sh', str(ROOT / 'tests' / entry),
            *flags, str(self.build)], env=self.env, cwd=ROOT, text=True,
            capture_output=True)
        if succeeds:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
        return [json.loads(line) for line in self.log.read_text().splitlines()]

    def setup_args(self, calls):
        return next(args for name, args in calls if name == 'meson' and
            args and args[0] == 'setup')

    def test_linux_wrapper_and_staging(self):
        calls = self.run_gate('run_on_linux.sh')
        args = self.setup_args(calls)
        self.assertIn('--buildtype=debugoptimized', args)
        self.assertIn('-Dlive-x-tests=true', args)
        self.assertIn('-Dpng-security-backport=true', args)
        self.assertFalse(any(arg.startswith('-Dgolang=') for arg in args))
        self.assertIn(['offline-env', ['local', 'off', 'off']], calls)
        self.assertIn('-Dpkg_config_path=/private/test-libs', args)
        self.assertTrue((self.build / 'install-stage/usr/local/bin/fvwm3').exists())
        self.assertIn(['python3', ['-B', 'tests/check_session_entry.py',
                                   str(self.build / 'install-stage'),
                                   '--build', str(self.build)]], calls)

    def test_session_entry_and_references(self):
        self.run_gate()
        stage = self.build / 'install-stage'
        prefix = stage / 'usr/local'
        entry = prefix / 'share/xsessions/fvwm3.desktop'
        original = entry.read_text()
        for before, after in [('Aether Desktop', 'FVWM-X'), ('FVWM3;', ''),
                              ('/usr/local/bin', '/tmp/stage/bin'),
                              ('fvwm-x.png', 'missing.png'), ('Application', 'Link')]:
            with self.subTest(before=before), self.assertRaises(ValueError):
                entry.write_text(original.replace(before, after))
                check_entry(stage)
        entry.write_text(original)
        launcher = prefix / 'bin/fvwm-session'
        launcher.chmod(0o644)
        with self.assertRaisesRegex(ValueError, 'non-executable'):
            check_entry(stage)
        launcher.chmod(0o755)
        icon = prefix / 'share/fvwm3/default-config/fvwm-x.png'
        icon.write_bytes(b'not the icon')
        with self.assertRaisesRegex(ValueError, 'icon differs'):
            check_entry(stage)
        icon.unlink()
        with self.assertRaisesRegex(ValueError, 'missing regular'):
            check_entry(stage)

    def test_stale_executable_launcher_fails_the_gate(self):
        self.env['NATIVE_GATE_TEST_FAIL'] = 'stale'
        self.run_gate(succeeds=False)
        with self.assertRaisesRegex(ValueError, 'current build'):
            check_entry(self.build / 'install-stage', self.build)

    def test_picker_restrictions_and_empty_launcher(self):
        self.run_gate()
        stage = self.build / 'install-stage'
        prefix = stage / 'usr/local'
        entry = prefix / 'share/xsessions/fvwm3.desktop'
        original = entry.read_text()
        check_entry(stage)
        for key in ('Hidden=true', 'NoDisplay=true', 'OnlyShowIn=Other;', 'NotShowIn=FVWM;',
                    'TryExec=/missing', 'DBusActivatable=true'):
            entry.write_text(original + key + '\n')
            with self.subTest(key=key):
                with self.assertRaisesRegex(ValueError, 'configured template'):
                    check_entry(stage)
                with self.assertRaisesRegex(ValueError, 'selection override'):
                    check_fields(entry.read_bytes())
        entry.write_text(original)
        (prefix / 'bin/fvwm-session').write_bytes(b'')
        with self.assertRaises(ValueError):
            check_entry(stage)

    def test_hidden_session_fails_the_gate(self):
        self.env['NATIVE_GATE_TEST_FAIL'] = 'picker'
        calls = self.run_gate(succeeds=False)
        self.assertTrue(any(name == 'python3' and 'tests/check_session_entry.py' in args
                            for name, args in calls))

    def test_go_profile_is_offline_and_stages_only_clients(self):
        calls = self.run_gate(flags=('--go-clients',))
        args = self.setup_args(calls)
        self.assertFalse(any(arg.startswith('-Dgolang=') for arg in args))
        compile_args = next(args for name, args in calls if name == 'meson'
            and args[0] == 'compile')
        self.assertIn('fvwm3:executable', compile_args)
        self.assertNotIn('fvwm3', compile_args)
        self.assertIn('fvwm-menu-desktop', compile_args)
        self.assertIn('FvwmForm', compile_args)
        self.assertTrue(all(args == ['local', 'off', 'off']
            for name, args in calls if name == 'offline-env'))
        tests = next(args for name, args in calls if name == 'meson'
            and args[0] == 'test')
        for name in ('prompt-transport', 'prompt-client', 'command-client',
                'prompt-protocol-xvfb', 'command-client-xvfb',
                'xlock-menu-contracts', 'xlock-menu', 'xlock-menu-xvfb',
                'directory-menu-contracts', 'directory-menu', 'directory-menu-xvfb',
                'script-com-example', 'script-com-example-xvfb',
                'desktop-menu', 'desktop-menu-xvfb'):
            self.assertIn(name, tests)
        install = next(args for name, args in calls if name == 'meson'
            and args[0] == 'install')
        self.assertIn('prompt-client,command-client,xlock-menu,directory-menu,script-com-example,desktop-menu', install)
        self.assertTrue(any(name == 'python3' and 'tests/test_xdg_desktop.py'
            in args and '--provider' in args for name, args in calls))
        self.assertTrue(any(name == 'go' and '-race' in args
            for name, args in calls))

    def test_go_gate_rejects_stale_helper_before_installed_tests(self):
        self.env['NATIVE_GATE_TEST_FAIL'] = 'fvwm-script-ComExample'
        calls = self.run_gate(flags=('--go-clients',), succeeds=False)
        self.assertFalse(any('tests/test_prompt_client.py' in args for _, args in calls))

    def test_all_go_stage_files_must_match(self):
        self.run_gate(flags=('--go-clients',))
        stage = self.build / 'install-stage'
        hashes = check_clients(self.build, stage)
        self.assertEqual(len(hashes), 8)
        for target in hashes:
            path = stage / target.lstrip('/')
            original = path.read_bytes()
            with self.subTest(target=target):
                path.write_bytes(original[:-1] + b'!')
                with self.assertRaisesRegex(ValueError, 'current build'):
                    check_clients(self.build, stage)
                path.write_bytes(original)
        helper = stage / 'usr/local/share/fvwm3/fvwm-script-ComExample'
        helper.chmod(0o644)
        with self.assertRaisesRegex(ValueError, 'non-executable'):
            check_clients(self.build, stage)
        helper.unlink()
        with self.assertRaisesRegex(ValueError, 'regular file'):
            check_clients(self.build, stage)
        helper.symlink_to(self.build / 'bin/FvwmPrompt/fvwm-script-ComExample')
        with self.assertRaisesRegex(ValueError, 'regular file'):
            check_clients(self.build, stage)

    def test_sanitizer_profile_does_not_stage(self):
        calls = self.run_gate(flags=('--sanitizers',))
        args = self.setup_args(calls)
        self.assertIn('--buildtype=debug', args)
        self.assertIn('-Db_sanitize=address,undefined', args)
        self.assertFalse(any(name == 'meson' and args[0] == 'install'
            for name, args in calls))

    def test_reconfigure_retains_cache_contract(self):
        private = self.build / 'meson-private'
        private.mkdir(parents=True)
        (private / 'coredata.dat').touch()
        args = self.setup_args(self.run_gate())
        self.assertIn('--reconfigure', args)
        self.assertIn('--clearcache', args)

    def test_failed_build_or_test_never_stages(self):
        for step in ('setup', 'compile', 'test'):
            with self.subTest(step=step):
                self.env['NATIVE_GATE_TEST_FAIL'] = step
                calls = self.run_gate(succeeds=False)
                self.assertFalse(any(name == 'meson' and args[0] == 'install'
                    for name, args in calls))
                self.log.unlink()

    def test_wrong_platform_refuses_before_setup(self):
        for system, entry, flags in [('OtherOS', 'run_native_gate.sh', ()),
                ('OtherOS', 'run_on_linux.sh', ()),
                ('OtherOS', 'run_native_gate.sh', ('--sanitizers',))]:
            with self.subTest(system=system, entry=entry):
                self.env['NATIVE_GATE_TEST_OS'] = system
                calls = self.run_gate(entry, flags, succeeds=False)
                self.assertFalse(any(name == 'meson' for name, _ in calls))
                self.log.unlink()


if __name__ == '__main__':
    unittest.main()
