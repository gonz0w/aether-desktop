# SPDX-License-Identifier: GPL-2.0-or-later
"""Offline desktop inventory and stage rejection cases."""
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import aether_package as package


class InventoryTests(unittest.TestCase):
    def test_slate_selection(self):
        plan = package.plan()
        slate = package.slate_plan()
        self.assertEqual(slate, package.slate_plan())
        self.assertFalse(slate['qualified'])
        self.assertEqual(slate['source_notices'], plan['source_notices'])
        files = slate['files']
        self.assertEqual(len(files), 20)
        defaults = files['/usr/local/share/fvwm3/ConfigFvwmDefaults']
        source = 'fvwm/ConfigFvwmDefaults'
        self.assertEqual(defaults, dict(kind='config', mode='0644', source=source,
                                        **package.file_identity(package.ROOT / source)))
        self.assertEqual(slate['manager'], plan['headless_probe'][0])
        self.assertEqual(files[slate['worker']]['go_package'], './cmd/fvwmdesktopworker')
        go = {p for p, entry in plan['files'].items() if entry['kind'] == 'go'}
        self.assertEqual({Path(p).name for p in go.intersection(files)},
                         {'FvwmDesktop', 'fvwm-desktop-worker'})
        self.assertEqual(go.difference(files), set(slate['excluded_go']))
        for path, entry in plan['files'].items():
            if entry['kind'] == 'defaults':
                data = files[path]
                source = package.ROOT / data['source']
                self.assertEqual(path, '/usr/local/share/fvwm3/' + data['source'])
                self.assertEqual(data, dict(entry, source=data['source'],
                                            **package.file_identity(source)))

    def test_stock_data_stage(self):
        plan = package.slate_plan()
        pin = hashlib.sha256(package.render(plan).encode()).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'data'
            args = ['inventory', 'stage-slate-data', '--output', str(out),
                    '--plan-sha256', pin]
            with patch.object(sys, 'argv', args), patch.object(
                    sys, 'stdout', io.StringIO()) as output:
                package.main()
            receipt = json.loads(output.getvalue())
            self.assertEqual(json.loads((out / 'receipt.json').read_bytes()), receipt)
            self.assertEqual(receipt['plan_sha256'], pin)
            self.assertFalse(receipt['qualified'])
            stage = out / 'stage'
            files = {'/' + str(p.relative_to(stage)): p for p in stage.rglob('*')
                     if p.is_file()}
            self.assertEqual(len(files), 13)
            for directory in [stage, *stage.rglob('*')]:
                if directory.is_dir():
                    self.assertEqual(directory.stat().st_mode & 0o7777, 0o755)
            self.assertEqual(receipt['files'], {
                n: e for n, e in plan['files'].items() if 'source' in e})
            self.assertEqual(files.keys(), receipt['files'].keys())
            for name, path in files.items():
                source = package.ROOT / plan['files'][name]['source']
                self.assertEqual(path.read_bytes(), source.read_bytes())
                self.assertEqual(path.stat().st_mode & 0o7777, 0o644)
            with self.assertRaisesRegex(ValueError, 'already exists'):
                package.stage_slate_data(out, pin)

    def test_stock_data_rejects_drift_without_publishing(self):
        plan = package.slate_plan()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'data'
            with self.assertRaisesRegex(ValueError, 'plan'):
                package.stage_slate_data(out, '0' * 64)
            self.assertFalse(out.exists())
            plan['files']['/usr/local/share/fvwm3/ConfigFvwmDefaults']['sha256'] = '0' * 64
            pin = hashlib.sha256(package.render(plan).encode()).hexdigest()
            with patch.object(package, 'slate_plan', return_value=plan), self.assertRaisesRegex(
                    ValueError, 'changed'):
                package.stage_slate_data(out, pin)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_slate_stock_startup(self):
        slate = package.slate_plan()
        modules = slate['module_instances']
        self.assertEqual(modules[0], {'path': package.plan()['headless_probe'][1],
                                      'args': []})
        config = (package.ROOT / 'default-config/desktop.fvwm').read_text()
        panel = config.split('AddToFunc SlatePanel\n')[1].split('\nStyle ')[0]
        startup = config.split('AddToFunc StartFunction\n')[1]
        expanded = startup.replace('+ I SlatePanel\n', panel + '\n')
        commands = [line.split()[3:] for line in expanded.splitlines()
                    if line.startswith('+ I Module ')]
        self.assertEqual(commands, [[Path(m['path']).name] + m['args']
                                    for m in modules[1:]])
        self.assertEqual(commands[-2:], [['FvwmEvent', 'SlateTopology'],
                                         ['FvwmEvent', 'SlateWorkspaces']])
        for module in modules:
            self.assertIn(module['path'], slate['files'])

    def test_slate_requires_go_classification(self):
        inventory = package.plan()
        with patch.object(package, 'plan', return_value=inventory):
            inventory['files']['/usr/local/bin/new-helper'] = {'kind': 'go'}
            with self.assertRaisesRegex(ValueError, 'unclassified'):
                package.slate_plan()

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

    def test_static_linkage_rejects_loader_and_shared_dependencies(self):
        with patch.object(package, 'tool', return_value=' Type: DYN (Shared object file)\n'):
            with self.assertRaises(ValueError):
                package.linkage(Path('client'), 'aether', static=True)
        text = ' Type: EXEC (Executable file)\n'
        with patch.object(package, 'tool', return_value=text):
            self.assertEqual(package.linkage(Path('client'), 'aether', static=True),
                             {'interpreter': None, 'needed': []})
        for extra in (' INTERP 0x000040\n', ' INTERP\n [Requesting program interpreter: ]\n',
                      ' [Requesting program interpreter: /lib/aether-loader]\n',
                      ' (NEEDED) Shared library: [libX11.so]\n',
                      ' (NEEDED) malformed\n'):
            with self.subTest(extra=extra), patch.object(package, 'tool',
                                                        return_value=text + extra):
                with self.assertRaises(ValueError):
                    package.linkage(Path('client'), 'aether', static=True)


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
        self.dependencies = [
            {'name': spec.split()[0], 'version': '2.1.12-stable'}
            for spec in self.plan['target_development']]
        self.write('dependencies', self.dependencies)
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

    def test_full_stage_go_identity(self):
        files = {k: v for k, v in self.plan['files'].items() if v['kind'] == 'go'}
        self.assertEqual(len(files), 12)
        self.assertTrue(files.keys().isdisjoint(package.runtime_files(self.plan)))
        stage = self.root / 'clients'
        outputs = self.root / 'bin/FvwmPrompt'
        outputs.mkdir(parents=True)
        for name in files:
            path = stage / name[1:]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(self.f.read_bytes() + path.name.encode())
            path.chmod(0o755)
            (outputs / path.name).write_bytes(path.read_bytes())

        def reader(command):
            if command[0] == 'readelf':
                return 'Type: EXEC\n'
            name = '/' + Path(command[-1]).relative_to(stage).as_posix()
            module = package.GO_MODULE + files[name]['go_package'][1:]
            return (f'client: go1.27.2\n\tpath\t{module}\n'
                    '\tbuild\tGOOS=linux\n\tbuild\tGOARCH=amd64\n')

        def scan():
            with patch.object(package, 'tool', side_effect=reader):
                return package.scan(stage, files, 'linux', 'x86_64', build=self.root)

        result = scan()
        self.assertEqual(result.keys(), files.keys())
        for name in files:
            with self.subTest(name=name):
                self.assertEqual(result[name]['go']['GOARCH'], 'amd64')
                self.assertEqual(result[name]['needed'], [])
                path = stage / name[1:]
                original = path.read_bytes()
                path.write_bytes(original[:-1] + b'!')
                with self.assertRaisesRegex(ValueError, 'differs from'):
                    scan()
                path.write_bytes(original)
        output = outputs / 'fvwm-session'
        output.unlink()
        with self.assertRaisesRegex(ValueError, 'missing source'):
            scan()
        output.symlink_to(stage / 'usr/local/bin/fvwm-session')
        with self.assertRaisesRegex(ValueError, 'symlink'):
            scan()

    def test_staged_manual_identity(self):
        files = {k: v for k, v in self.plan['files'].items()
                 if v['kind'] == 'manual'}
        self.assertEqual(len(files), 34)
        self.assertTrue(files.keys().isdisjoint(package.runtime_files(self.plan)))
        stage = self.root / 'manuals'
        doc = self.root / 'doc'
        doc.mkdir()
        for name in files:
            output = doc / Path(name).name
            output.write_text(name)
            page = stage / name[1:]
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_bytes(output.read_bytes())
            page.chmod(0o644)

        def scan():
            return package.scan(stage, files, 'linux', 'x86_64', build=self.root)

        self.assertEqual(scan().keys(), files.keys())
        output = doc / 'fvwm3commands.1'
        page = stage / 'usr/local/share/man/man1/fvwm3commands.1'
        page.write_bytes((doc / 'FvwmAnimate.1').read_bytes())
        with self.assertRaisesRegex(ValueError, 'differs from'):
            scan()
        page.write_bytes(output.read_bytes())
        output.unlink()
        with self.assertRaisesRegex(ValueError, 'missing source'):
            scan()
        output.symlink_to(page)
        with self.assertRaisesRegex(ValueError, 'symlink'):
            scan()

    def test_compatibility_file_drift(self):
        configured = {
            'fvwm-perllib': ('bin/fvwm-perllib', b'#!/usr/bin/perl'),
            'FvwmPerl': ('modules/FvwmPerl/FvwmPerl', b'#!/usr/bin/perl -w'),
            'FvwmTalk': ('modules/FvwmForm/FvwmTalk', b'#!/bin/sh'),
            'Module.pm': ('perllib/Module.pm', b'package FVWM::Module;'),
        }
        files = {k: v for k, v in self.plan['files'].items()
                 if v['kind'] in ('perl', 'shell', 'perl-data')}
        self.assertEqual(len(files), 20)
        stage = self.root / 'compat'
        for name, row in files.items():
            leaf = Path(name).name
            if leaf in configured:
                relative, header = configured[leaf]
                source = self.root / relative
                source.parent.mkdir(parents=True, exist_ok=True)
                source.write_bytes(header + b'\n# configured\n')
            elif leaf == 'fvwm-menu-desktop-config.fpl':
                source = package.ROOT / 'bin/fvwm-menu-desktop-config.fpl.in'
            else:
                source = package.ROOT / name.split('/share/fvwm3/')[1]
            path = stage / name[1:]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(source.read_bytes())
            path.chmod(int(row['mode'], 8))

        def scan():
            return package.scan(stage, files, 'linux', 'x86_64', build=self.root)

        self.assertEqual(scan().keys(), files.keys())
        for name in files:
            with self.subTest(name=name):
                path = stage / name[1:]
                original = path.read_bytes()
                path.write_bytes(original[:-1] + b'!')
                with self.assertRaisesRegex(ValueError, 'differs from'):
                    scan()
                path.write_bytes(original)
        module = self.root / 'perllib/Module.pm'
        module.unlink()
        with self.assertRaisesRegex(ValueError, 'missing source'):
            scan()
        module.symlink_to(stage / 'usr/local/share/fvwm3/perllib/FVWM/Module.pm')
        with self.assertRaisesRegex(ValueError, 'symlink'):
            scan()

    def test_configuration_and_launcher_drift(self):
        files = self.plan['files']
        for name, row in files.items():
            if row['kind'] not in ('config', 'entry'):
                continue
            with self.subTest(name=name), tempfile.TemporaryDirectory() as dest:
                path = Path(dest) / name[1:]
                path.parent.mkdir(parents=True)
                path.write_text('Exec=/tmp/changed\n')
                path.chmod(0o644)
                with self.assertRaisesRegex(ValueError, 'differs from shipped'):
                    package.scan(Path(dest), {name: row}, 'aether', 'x86_64')

    def test_configured_session_and_helper(self):
        templates = {
            '/usr/local/share/xsessions/fvwm3.desktop': (
                'contrib/xsession/fvwm3.desktop.in',
                {'@bindir@': '/usr/local/bin', '@datadir@': '/usr/local/share'}),
            '/usr/local/share/fvwm3/FvwmScript-ComExample': (
                'modules/FvwmScript/Scripts/FvwmScript-ComExample.in',
                {'@COM_HELPER@': '/usr/local/share/fvwm3/fvwm-script-ComExample'}),
        }
        for name, (source, values) in templates.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as dest:
                path = Path(dest) / name[1:]
                path.parent.mkdir(parents=True)
                content = (package.ROOT / source).read_text()
                for key, value in values.items():
                    content = content.replace(key, value)
                path.write_text(content)
                path.chmod(0o644)
                files = {name: self.plan['files'][name]}
                package.scan(Path(dest), files, 'aether', 'x86_64')
                path.write_text(content.replace('/usr/local/', '/usr/other/'))
                with self.assertRaisesRegex(ValueError, 'differs from shipped'):
                    package.scan(Path(dest), files, 'linux', 'x86_64')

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

    def test_runtime_stage_and_selectors(self):
        selectors = package.c_targets(self.plan)
        self.assertEqual(len(set(selectors)), 24)
        self.assertIn('fvwm3:executable', selectors)
        self.assertTrue(all(s.endswith(':executable') for s in selectors))
        runtime = package.runtime_files(self.plan)
        self.assertEqual(len(runtime), 16)
        self.assertEqual(set(self.plan['headless_probe']) - runtime.keys(),
                         {'/usr/local/bin/FvwmCommand'})
        self.assertEqual({v['kind'] for v in runtime.values()}, {'c', 'perl'})
        with patch.object(package, 'scan', return_value={}) as scan:
            receipt = package.inspect(self.root, self.stage, True, runtime_only=True)
            self.assertTrue(receipt['observed']['runtime_only'])
            self.assertEqual(scan.call_args.args[1], runtime)
            self.assertFalse(receipt['qualified'])

    def test_required_c_dependencies(self):
        versions = package.c_versions(self.dependencies)
        self.assertEqual(len(versions), 14)
        self.assertEqual(versions['libevent'], '2.1.12-stable')
        for rows in (self.dependencies[:-1], self.dependencies * 2,
                     [dict(d, version='unknown') for d in self.dependencies]):
            with self.assertRaises(ValueError):
                package.c_versions(rows)
        for name in ('libpng', 'xrandr', 'libevent'):
            with self.assertRaisesRegex(ValueError, name):
                package.c_versions([dict(d, version='1.0') if d['name'] == name
                                    else d for d in self.dependencies])

    def test_sysroot_needs_explicit_directories(self):
        for root, dirs in [(None, ['/lib']), (self.root, [])]:
            with self.assertRaisesRegex(ValueError, 'together'):
                package.inspect(self.root, self.stage, True, sysroot=root, libdirs=dirs)

    def measurement_metadata(self):
        self.write('machines', {'host': {'system': 'aether', 'cpu_family': 'x86_64',
                                       'endian': 'little'}})
        self.options = [dict(row, value=False) if row['name'] == 'mandoc' else row
                        for row in self.options]
        self.options += [{'name': 'default_library', 'value': 'static'},
                         {'name': 'prefer_static', 'value': True}]
        self.write('buildoptions', self.options)
        self.destinations = {p: row for p, row in self.plan['files'].items()
                             if row['kind'] != 'manual'}
        self.write('installed', dict(enumerate(self.destinations)))
        for name, row in package.runtime_files(self.plan).items():
            path = self.stage / name.lstrip('/')
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(self.f.read_bytes() if row['kind'] == 'c'
                             else b'#!/usr/bin/perl\n')
            path.chmod(int(row['mode'], 8))

        (self.root / 'bin').mkdir()
        (self.root / 'bin/fvwm-perllib').write_bytes(b'#!/usr/bin/perl\n')

    def test_measurement_runtime_exact_files_and_observed_options(self):
        before = package.render(package.plan())
        self.measurement_metadata()
        with patch.object(package, 'tool', return_value=' Type: EXEC\n'):
            receipt = package.inspect(self.root, self.stage, False, measurement_runtime=True)
        self.assertFalse(receipt['qualified'])
        self.assertTrue(receipt['observed']['runtime_only'])
        self.assertTrue(receipt['observed']['measurement_runtime'])
        built = self.root / 'bin/fvwm-perllib'
        built.write_bytes(b'#!/usr/bin/perl\n# different build\n')
        with patch.object(package, 'tool', return_value=' Type: EXEC\n'):
            with self.assertRaisesRegex(ValueError, 'differs from'):
                package.inspect(self.root, self.stage, False, measurement_runtime=True)
        self.assertFalse(receipt['options']['mandoc'])
        self.assertTrue(receipt['options']['prefer_static'])
        self.assertEqual(receipt['options']['default_library'], 'static')
        self.assertEqual(set(receipt['files']), set(package.runtime_files(self.plan)))
        self.assertEqual(len(receipt['observed']['c_versions']), 14)
        self.assertEqual(len(self.destinations), 100)
        self.assertEqual(package.render(package.plan()), before)
        for runtime_only in (False, True):
            with self.assertRaisesRegex(ValueError, 'mandoc'):
                package.inspect(self.root, self.stage, False, runtime_only=runtime_only)

    def test_measurement_profile_options_metadata_and_dependencies_stay_strict(self):
        self.measurement_metadata()
        for name, value in (('mandoc', True), ('default_library', 'shared'),
                            ('prefer_static', False), ('png', 'disabled')):
            index = next(i for i, row in enumerate(self.options) if row['name'] == name)
            previous = self.options[index]['value']
            self.options[index]['value'] = value
            self.write('buildoptions', self.options)
            with self.subTest(option=name), self.assertRaisesRegex(ValueError, name):
                package.inspect(self.root, self.stage, False, measurement_runtime=True)
            self.options[index]['value'] = previous
        self.write('buildoptions', self.options)
        self.write('installed', dict(enumerate(self.plan['files'])))
        with self.assertRaisesRegex(ValueError, 'destinations'):
            package.inspect(self.root, self.stage, False, measurement_runtime=True)
        self.write('installed', dict(enumerate(self.destinations)))
        self.write('dependencies', self.dependencies[:-1])
        with self.assertRaisesRegex(ValueError, 'dependencies'):
            package.inspect(self.root, self.stage, False, measurement_runtime=True)

    def test_measurement_runtime_requires_aether_and_exclusive_mode(self):
        self.measurement_metadata()
        for linux, runtime_only in ((True, False), (False, True)):
            with self.assertRaises(ValueError):
                package.inspect(self.root, self.stage, linux, runtime_only=runtime_only,
                                measurement_runtime=True)
        self.write('machines', {'host': {'system': 'aether', 'cpu_family': 'aarch64',
                                       'endian': 'little'}})
        with self.assertRaises(ValueError):
            package.inspect(self.root, self.stage, False, measurement_runtime=True)
        args = ['aether_package.py', 'inspect', '--build', str(self.root),
                '--destdir', str(self.stage), '--runtime-only', '--measurement-runtime']
        with patch.object(sys, 'argv', args), patch.object(sys, 'stderr', io.StringIO()), \
                self.assertRaises(SystemExit) as error:
            package.main()
        self.assertEqual(error.exception.code, 2)

    def test_measurement_scan_rejects_shared_files_and_missing_runtime_member(self):
        self.measurement_metadata()
        with patch.object(package, 'tool', return_value=' Type: EXEC\n INTERP\n'):
            with self.assertRaises(ValueError):
                package.inspect(self.root, self.stage, False, measurement_runtime=True)
        self.f.unlink()
        with self.assertRaisesRegex(ValueError, 'missing'):
            package.inspect(self.root, self.stage, False, measurement_runtime=True)


class LibraryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.lib = self.root / 'lib'
        self.lib.mkdir()
        self.files = {'/bin/wm': {'interpreter': '/lib/loader', 'needed': ['one.so']}}
        self.header = b'\x7fELF\x02\x01' + bytes(12) + b'\x3e\x00' + bytes(44)
        for name in ('loader', 'one.so', 'two.so'):
            (self.lib / name).write_bytes(self.header)
        self.deps = {'one.so': ['two.so'], 'two.so': ['one.so'], 'loader': []}

    def reader(self, argv):
        name = Path(argv[-1]).name
        return ' Type: DYN (Shared object file)\n' + ''.join(
            f' (NEEDED) Shared library: [{lib}]\n' for lib in self.deps[name])

    def audit(self, dirs=('/lib',)):
        with patch.object(package, 'tool', side_effect=self.reader):
            return package.libraries(self.files, 'linux', 'x86_64', self.root, dirs)

    def test_indirect_dependency_cycle_and_search_order(self):
        first = self.root / 'first'
        first.mkdir()
        (first / 'two.so').write_bytes(self.header + b'extra')
        libs = self.audit(('/first', '/lib'))
        self.assertEqual(set(libs), {'/lib/loader', 'one.so', 'two.so'})
        self.assertEqual(libs['two.so']['path'], '/first/two.so')
        self.assertEqual(libs['two.so']['bytes'], 69)
        (self.lib / 'two.so').unlink()
        with self.assertRaisesRegex(ValueError, 'two.so'):
            self.audit()

    def test_loader_and_machine(self):
        loader = self.lib / 'loader'
        loader.write_bytes(bytes(64))
        with self.assertRaisesRegex(ValueError, 'ELF'):
            self.audit()
        loader.unlink()
        with self.assertRaisesRegex(ValueError, 'loader'):
            self.audit()

    def test_wrong_shared_object(self):
        for extra in ('(SONAME) Library soname: [other.so]', '(FLAGS_1) Flags: PIE',
                      '(NEEDED) Shared library: [../outside]', '(NEEDED) invalid'):
            with self.subTest(extra=extra), patch.object(
                    package, 'tool', return_value='Type: DYN\n' + extra):
                with self.assertRaises(ValueError):
                    package.linkage(self.lib / 'one.so', 'linux', library='one.so')

    def test_target_only(self):
        for d in ('../lib', '/lib/../lib', 'lib', '//lib'):
            with self.assertRaises(ValueError):
                self.audit((d,))
        with self.assertRaises(ValueError):
            package.libraries({}, 'aether', 'x86_64', Path('/'), ['/lib'])
        (self.lib / 'one.so').unlink()
        (self.lib / 'one.so').symlink_to(Path(__file__).resolve())
        with self.assertRaisesRegex(ValueError, 'outside'):
            self.audit()
