# SPDX-License-Identifier: GPL-2.0-or-later
"""Offline desktop inventory and stage rejection cases."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import aether_package as package


class InventoryTests(unittest.TestCase):
    def test_plan(self):
        plan = package.plan()
        self.assertEqual(plan, package.plan())
        self.assertFalse(plan['qualified'])
        self.assertEqual(plan['target'], 'x86_64-aether')
        files = plan['files']
        self.assertEqual(len(files), 134)
        self.assertEqual(len([f for f in files.values() if f['kind'] == 'go']), 12)
        self.assertEqual(files['/usr/local/bin/FvwmCommand']['go_package'],
                         './cmd/fvwmcommand')
        self.assertEqual({Path(p).name for p in plan['headless_probe']},
                         {'fvwm3', 'FvwmMFL', 'FvwmCommand'})
        self.assertTrue(set(plan['headless_probe']) <= files.keys())
        self.assertFalse(any(p.endswith('.test') for p in files))
        self.assertIn('COPYING', plan['source_notices'])

    def test_go_identity(self):
        output = ('client: go1.27.2\n\tpath\tgithub.com/fvwmorg/FvwmPrompt/cmd/fvwmcommand'
                  '\n\tbuild\tGOOS=linux\n\tbuild\tGOARCH=amd64\n\tbuild\tCGO_ENABLED=0\n')
        with patch.object(package, 'tool', return_value=output):
            for system, cpu, cmd in [('aether', 'amd64', './cmd/fvwmcommand'),
                                     ('linux', 'arm64', './cmd/fvwmcommand'),
                                     ('linux', 'amd64', './cmd/other')]:
                with self.assertRaises(ValueError):
                    package.go_info(Path('client'), cmd, system, cpu)
            self.assertEqual(package.go_info(Path('client'), './cmd/fvwmcommand',
                                             'linux', 'amd64')['GOARCH'], 'amd64')

    def test_linkage(self):
        text = ('  Type: DYN (Position-Independent Executable file)\n'
                ' [Requesting program interpreter: /lib/ld-linux-x86-64.so.2]\n'
                ' 0x01 (NEEDED) Shared library: [libX11.so.6]\n')
        with patch.object(package, 'tool', return_value=text):
            self.assertEqual(package.linkage(Path('client'), 'linux')['needed'],
                             ['libX11.so.6'])
            with self.assertRaises(ValueError):
                package.linkage(Path('client'), 'aether')
        for tag in ('RPATH', 'RUNPATH'):
            with patch.object(package, 'tool', return_value=text + f' 0x02 ({tag}) [/tmp/b]'):
                with self.assertRaises(ValueError):
                    package.linkage(Path('client'), 'linux')


class StageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.info = self.root / 'meson-info'
        self.info.mkdir()
        self.stage = self.root / 'stage'
        self.stage.mkdir()
        self.plan = package.plan()
        self.write('installed', dict(enumerate(self.plan['files'])))
        self.write('machines', {'host': {'system': 'linux', 'cpu_family': 'x86_64',
                                          'endian': 'little'}})
        self.options = [{'name': k, 'value': v} for k, v in package.OPTIONS.items()]
        self.write('buildoptions', self.options)
        self.f = self.stage / 'usr/local/bin/fvwm3'
        self.f.parent.mkdir(parents=True)
        self.f.write_bytes(b'\x7fELF\x02\x01' + bytes(12) + b'\x3e\x00' + bytes(44))
        self.f.chmod(0o755)

    def write(self, name, value):
        (self.info / f'intro-{name}.json').write_text(json.dumps(value))

    def test_linux_requires_explicit_mode(self):
        with self.assertRaisesRegex(ValueError, 'aether'):
            package.inspect(self.root, self.stage, False)

    def test_metadata_and_staging_must_match(self):
        with self.assertRaisesRegex(ValueError, 'missing'):
            package.inspect(self.root, self.stage, True)
        self.write('installed', {'x': '/outside'})
        with self.assertRaisesRegex(ValueError, 'Meson'):
            package.inspect(self.root, self.stage, True)
        self.options[0]['value'] = 'unexpected'
        self.write('buildoptions', self.options)
        with self.assertRaisesRegex(ValueError, 'option'):
            package.inspect(self.root, self.stage, True)

    def test_conflicting_metadata(self):
        self.write('buildoptions', self.options + [self.options[0]])
        with self.assertRaisesRegex(ValueError, 'duplicate Meson'):
            package.inspect(self.root, self.stage, True)
        (self.info / 'intro-machines.json').write_text('{"host": {}, "host": {}}')
        with self.assertRaisesRegex(ValueError, 'duplicate Meson'):
            package.inspect(self.root, self.stage, True)

    def test_script_and_default_drift(self):
        files = self.plan['files']
        for name, message in [('/usr/local/bin/fvwm-perllib', 'interpreter'),
                              ('/usr/local/share/fvwm3/default-config/config', 'default')]:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as dest:
                path = Path(dest) / name[1:]
                path.parent.mkdir(parents=True)
                path.write_text('#!/bin/sh\n')
                path.chmod(int(files[name]['mode'], 8))
                with self.assertRaisesRegex(ValueError, message):
                    package.scan(Path(dest), {name: files[name]}, 'linux', 'x86_64')

    def test_mode_cpu_and_members(self):
        path = '/usr/local/bin/fvwm3'
        files = {path: self.plan['files'][path]}
        with patch.object(package, 'linkage', return_value={}):
            result = package.scan(self.stage, files, 'linux', 'x86_64')
            self.assertEqual(result[path]['bytes'], 64)
            with self.assertRaisesRegex(ValueError, 'ELF'):
                package.scan(self.stage, files, 'linux', 'aarch64')
            self.f.chmod(0o644)
            with self.assertRaisesRegex(ValueError, 'mode'):
                package.scan(self.stage, files, 'linux', 'x86_64')
            self.f.chmod(0o755)
            (self.stage / 'unexpected').touch()
            with self.assertRaisesRegex(ValueError, 'unexpected'):
                package.scan(self.stage, files, 'linux', 'x86_64')
            (self.stage / 'unexpected').unlink()
            self.f.unlink()
            self.f.symlink_to(self.info)
            with self.assertRaisesRegex(ValueError, 'symlink'):
                package.scan(self.stage, files, 'linux', 'x86_64')
