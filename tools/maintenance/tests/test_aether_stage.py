# SPDX-License-Identifier: GPL-2.0-or-later
"""Compare a pinned development stage without executing its programs."""
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import aether_package as package


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()


def digest(value):
    return hashlib.sha256(value).hexdigest()


def executable(elf_type=2):
    header = bytearray(64)
    header[:6] = b'\x7fELF\x02\x01'
    header[16:18] = elf_type.to_bytes(2, 'little')
    header[18:20] = b'\x3e\x00'
    return bytes(header)


class StageComparison(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='aether-stage-')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.evidence = self.root / 'desktop-evidence'
        self.evidence.mkdir()
        self.plan = package.plan()
        self.plan_sha = digest(encoded(self.plan))
        self.manifest = {
            'schema': 'aether-desktop-development-v1',
            'desktop': {'commit': 'a' * 40, 'plan_sha256': self.plan_sha},
            'packages': [],
        }
        self.payload = {'schema': 'aether-desktop-payloads-v1', 'files': {}}
        self.add_file('desktop', 'usr/local/bin/fvwm3', 'command/fvwm3')
        self.seal()

    def add_file(self, owner, path, source, data=None, mode='0755'):
        data = executable() if data is None else data
        selected = next((p for p in self.manifest['packages'] if p['name'] == owner), None)
        if selected is None:
            selected = {'name': owner, 'version': '1', 'depends': [], 'files': []}
            self.manifest['packages'].append(selected)
        selected['files'].append({'path': path, 'input': source, 'mode': mode})
        self.payload['files'][source] = digest(data)
        target = self.root / 'stage' / owner / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        target.chmod(int(mode, 8))
        return target

    def seal(self):
        manifest = encoded(self.manifest)
        self.manifest_sha = digest(manifest)
        self.payload['manifest_sha256'] = self.manifest_sha
        payload = encoded(self.payload)
        self.payload_sha = digest(payload)
        (self.evidence / 'origins.json').write_bytes(manifest)
        (self.evidence / 'payloads.json').write_bytes(payload)

    def compare(self):
        return package.compare_stage(self.root, self.manifest_sha, self.payload_sha)

    def reject(self):
        with self.assertRaises((ValueError, OSError)):
            self.compare()

    def test_exact_paths_and_missing_go_helpers(self):
        self.add_file('go-client', 'usr/libexec/aether-development/go-command-client', 'command/client')
        self.seal()
        with patch.object(package, 'tool', side_effect=AssertionError('no program execution')):
            report = self.compare()
        self.assertFalse(report['qualified'])
        self.assertEqual(report['plan_sha256'], self.plan_sha)
        self.assertEqual(set(report['matched']), {'/usr/local/bin/fvwm3'})
        self.assertIn('/usr/local/bin/FvwmCommand', report['missing'])
        self.assertIn('/usr/libexec/aether-development/go-command-client', report['additional'])
        self.assertEqual(report['by_kind']['go'], {'planned': 12, 'matched': 0, 'missing': 12})
        self.assertEqual(set(report['matched']) | set(report['missing']), set(self.plan['files']))

    def test_one_input_may_supply_two_distinct_paths(self):
        self.add_file('desktop', 'usr/share/licenses/desktop/COPYING', 'notice/COPYING', b'notice\n', '0644')
        self.add_file('client', 'usr/share/licenses/client/COPYING', 'notice/COPYING', b'notice\n', '0644')
        self.seal()
        report = self.compare()
        self.assertEqual(len(report['additional']), 2)

    def test_independent_pins_and_bound_payload(self):
        for field in ('manifest_sha', 'payload_sha'):
            with self.subTest(field=field):
                original = getattr(self, field)
                setattr(self, field, '0' * 64)
                self.reject()
                setattr(self, field, original)
        self.payload['manifest_sha256'] = '0' * 64
        raw = encoded(self.payload)
        (self.evidence / 'payloads.json').write_bytes(raw)
        self.payload_sha = digest(raw)
        self.reject()

    def test_plan_and_source_identity_must_be_valid(self):
        for field, invalid in (('plan_sha256', '0' * 64), ('commit', '../../source')):
            with self.subTest(field=field):
                original = self.manifest['desktop'][field]
                self.manifest['desktop'][field] = invalid
                self.seal()
                self.reject()
                self.manifest['desktop'][field] = original

    def test_duplicate_receipt_keys(self):
        path = self.evidence / 'origins.json'
        raw = path.read_bytes().replace(b'"packages":', b'"packages": [], "packages":', 1)
        path.write_bytes(raw)
        self.manifest_sha = digest(raw)
        self.payload['manifest_sha256'] = self.manifest_sha
        payload = encoded(self.payload)
        (self.evidence / 'payloads.json').write_bytes(payload)
        self.payload_sha = digest(payload)
        self.reject()

    def test_duplicate_package_or_target_owner(self):
        original = list(self.manifest['packages'])
        for name in ('desktop', 'other'):
            with self.subTest(name=name):
                duplicate = dict(original[0], name=name)
                self.manifest['packages'] = original + [duplicate]
                self.seal()
                self.reject()

    def test_unsafe_path_or_input(self):
        row = self.manifest['packages'][0]['files'][0]
        for field in ('path', 'input'):
            original = row[field]
            for value in ('../escape', '/usr/bin/escape', 'usr/../escape', 'usr//escape'):
                with self.subTest(field=field, value=value):
                    row[field] = value
                    self.seal()
                    self.reject()
            row[field] = original

    def test_dependency_must_exist_and_be_acyclic(self):
        self.manifest['packages'][0]['depends'] = ['missing']
        self.seal()
        self.reject()
        self.manifest['packages'][0]['depends'] = ['desktop']
        self.seal()
        self.reject()
        self.add_file('client', 'usr/bin/client', 'command/client')
        self.manifest['packages'][0]['depends'] = ['client']
        self.manifest['packages'][1]['depends'] = ['desktop']
        self.seal()
        self.reject()

    def test_development_program_types(self):
        path = self.root / 'stage/desktop/usr/local/bin/fvwm3'
        for elf_type in (3, 1, 4):
            with self.subTest(elf_type=elf_type):
                path.write_bytes(executable(elf_type))
                self.payload['files']['command/fvwm3'] = digest(path.read_bytes())
                self.seal()
                if elf_type == 3:
                    self.assertFalse(self.compare()['qualified'])
                else:
                    with self.assertRaisesRegex(ValueError, 'ELF type'):
                        self.compare()

    def test_hash_mode_and_elf_drift(self):
        path = self.root / 'stage/desktop/usr/local/bin/fvwm3'
        original = path.read_bytes()
        path.write_bytes(original + b'drift')
        self.reject()
        path.write_bytes(original)
        path.chmod(0o644)
        self.reject()
        path.chmod(0o755)
        path.write_bytes(b'not ELF\n')
        self.payload['files']['command/fvwm3'] = digest(path.read_bytes())
        self.seal()
        self.reject()

    def test_missing_or_unlisted_payloads_and_stage_files(self):
        path = self.root / 'stage/desktop/usr/local/bin/fvwm3'
        data = path.read_bytes()
        path.unlink()
        self.reject()
        path.write_bytes(data)
        path.chmod(0o755)
        extra = path.parent / 'unexpected'
        extra.write_bytes(b'extra')
        self.reject()
        extra.unlink()
        self.payload['files']['unexpected/input'] = '0' * 64
        self.seal()
        self.reject()
        del self.payload['files']['unexpected/input']
        del self.payload['files']['command/fvwm3']
        self.seal()
        self.reject()

    def test_links_in_stage_or_evidence(self):
        path = self.root / 'stage/desktop/usr/local/bin/fvwm3'
        stored = self.root / 'real-executable'
        path.rename(stored)
        path.symlink_to(stored)
        self.reject()
        path.unlink()
        stored.rename(path)
        receipt = self.evidence / 'origins.json'
        stored = self.root / 'manifest.json'
        receipt.rename(stored)
        receipt.symlink_to(stored)
        self.reject()


class InstalledFixture(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='aether-pair-')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.candidate = self.root / 'candidate'
        self.candidate.mkdir()
        self.manifest_path = self.root / 'origins.json'
        self.payload_path = self.root / 'payloads.json'
        self.manifest = {'schema': 'aether-desktop-development-v1',
                         'launch_abi': 'aether-installed-af-unix-v1',
                         'packages': []}
        self.payload = {'schema': 'aether-desktop-payloads-v1', 'files': {}}
        self.add_file('aether-desktop', 'installed/fvwm3',
                      'usr/local/bin/fvwm3', 'stage/usr/local/bin/fvwm3')
        self.add_file('fvwm-mfl', 'installed/FvwmMFL',
                      'usr/local/libexec/fvwm3/1.1.6/FvwmMFL',
                      'stage/usr/local/libexec/fvwm3/1.1.6/FvwmMFL')
        self.add_file('aether-desktop', 'notices/aether/cJSON-LICENSE.txt',
                      'usr/share/licenses/fvwm/aether-desktop/cJSON-LICENSE.txt',
                      'cJSON-LICENSE.txt', b'cJSON notice\n')
        self.add_file('xvfb-aether', 'notices/aether/compiler-rt-LICENSE.TXT',
                      'usr/share/licenses/aether/compiler-rt-LICENSE.TXT',
                      'compiler-rt-LICENSE.TXT', b'compiler notice\n')
        self.candidate.joinpath('receipt.json').write_text('ignored build receipt')
        self.seal()

    def add_file(self, owner, source, target, local, data=None):
        selected = next((p for p in self.manifest['packages'] if p['name'] == owner), None)
        if selected is None:
            selected = {'name': owner, 'version': '1', 'depends': [], 'files': []}
            self.manifest['packages'].append(selected)
        mode = '0755' if data is None else '0644'
        data = executable() if data is None else data
        selected['files'].append({'path': target, 'input': source, 'mode': mode})
        self.payload['files'][source] = digest(data)
        path = self.candidate / local
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        path.chmod(0o755 if mode == '0755' else 0o600)

    def seal(self):
        manifest = encoded(self.manifest)
        self.manifest_sha = digest(manifest)
        self.payload['manifest_sha256'] = self.manifest_sha
        payload = encoded(self.payload)
        self.payload_sha = digest(payload)
        self.manifest_path.write_bytes(manifest)
        self.payload_path.write_bytes(payload)

    def verify(self):
        return package.verify_pair(self.candidate, self.manifest_path,
                                   self.manifest_sha, self.payload_path,
                                   self.payload_sha)

    def reject(self):
        with self.assertRaises((ValueError, OSError)):
            self.verify()


class PairVerification(InstalledFixture):
    def test_four_pinned_inputs_without_trusting_build_receipt(self):
        with patch.object(package, 'tool', side_effect=AssertionError('no execution')):
            report = self.verify()
        self.assertEqual(report['schema'], 'aether-desktop-pair-v1')
        self.assertFalse(report['qualified'])
        self.assertEqual(set(report['verified']), set(self.payload['files']))
        self.assertEqual(report['manifest_sha256'], self.manifest_sha)
        self.assertEqual(report['payload_sha256'], self.payload_sha)
        self.assertEqual(report, self.verify())

    def test_pins_launch_profile_and_payload_binding(self):
        for field in ('manifest_sha', 'payload_sha'):
            value = getattr(self, field)
            setattr(self, field, '0' * 64)
            self.reject()
            setattr(self, field, value)
        self.manifest['launch_abi'] = 'another-profile'
        self.seal()
        self.reject()
        self.manifest['launch_abi'] = 'aether-installed-af-unix-v1'
        self.seal()
        self.payload['manifest_sha256'] = '0' * 64
        raw = encoded(self.payload)
        self.payload_path.write_bytes(raw)
        self.payload_sha = digest(raw)
        self.reject()

    def test_exact_owner_input_target_and_installed_mode(self):
        owner = self.manifest['packages'][0]
        row = owner['files'][0]
        for subject, field, value in ((owner, 'name', 'other'),
                                      (row, 'input', 'installed/other'),
                                      (row, 'path', 'usr/local/bin/other'),
                                      (row, 'mode', '0644')):
            original = subject[field]
            subject[field] = value
            self.seal()
            self.reject()
            subject[field] = original

    def test_changed_missing_extra_and_misplaced_candidates(self):
        path = self.candidate / 'stage/usr/local/bin/fvwm3'
        original = path.read_bytes()
        path.write_bytes(original + b'drift')
        self.reject()
        path.write_bytes(original)
        path.chmod(0o644)
        self.reject()
        path.chmod(0o755)
        path.rename(self.candidate / 'fvwm3')
        self.reject()
        self.candidate.joinpath('fvwm3').rename(path)
        extra = path.parent / 'extra'
        extra.write_bytes(executable())
        self.reject()

    def test_installed_pair_requires_exec(self):
        path = self.candidate / 'stage/usr/local/bin/fvwm3'
        for elf_type in (1, 3, 4):
            with self.subTest(elf_type=elf_type):
                path.write_bytes(executable(elf_type))
                self.payload['files']['installed/fvwm3'] = digest(path.read_bytes())
                self.seal()
                with self.assertRaisesRegex(ValueError, 'ELF type'):
                    self.verify()

    def test_elf_and_notice_drift(self):
        path = self.candidate / 'stage/usr/local/bin/fvwm3'
        path.write_bytes(b'not ELF\n')
        self.payload['files']['installed/fvwm3'] = digest(path.read_bytes())
        self.seal()
        self.reject()
        path.write_bytes(executable())
        self.payload['files']['installed/fvwm3'] = digest(path.read_bytes())
        self.seal()
        self.candidate.joinpath('cJSON-LICENSE.txt').write_bytes(b'changed notice')
        self.reject()

    def test_links_and_oversized_input(self):
        path = self.candidate / 'cJSON-LICENSE.txt'
        stored = self.root / 'notice'
        path.rename(stored)
        path.symlink_to(stored)
        self.reject()
        path.unlink()
        stored.rename(path)
        with path.open('r+b') as stream:
            stream.truncate(128 * 1024 * 1024 + 1)
        self.reject()

    def test_cli_failure_has_no_report(self):
        args = ['aether_package.py', 'verify-pair', '--candidate', str(self.candidate),
                '--manifest', str(self.manifest_path), '--manifest-sha256', '0' * 64,
                '--payload', str(self.payload_path), '--payload-sha256', self.payload_sha]
        with patch.object(sys, 'argv', args), patch.object(
                sys, 'stdout', io.StringIO()) as output, patch.object(
                sys, 'stderr', io.StringIO()), self.assertRaises(SystemExit) as error:
            package.main()
        self.assertNotEqual(error.exception.code, 0)
        self.assertEqual(output.getvalue(), '')


class VisibleStageVerification(InstalledFixture):
    LAUNCH = 'installed/aether-visible-manager.argv'
    PROGRAMS = {
        'installed/fvwm3': ('aether-desktop', 'usr/local/bin/fvwm3'),
        'installed/FvwmMFL': ('fvwm-mfl', 'usr/local/libexec/fvwm3/1.1.6/FvwmMFL'),
        'installed/Xvfb': ('xvfb-aether', 'usr/libexec/aether/Xvfb'),
        'installed/go-command-client': ('go-command-client',
                                        'usr/libexec/aether/go-command-client'),
        'installed/aether-display': ('aether-display', 'usr/libexec/aether/aether-display'),
        'installed/aether-terminal': ('aether-terminal', 'usr/local/bin/aether-terminal'),
    }

    def setUp(self):
        super().setUp()
        self.stage_root = self.root / 'selection'
        self.evidence = self.stage_root / 'desktop-evidence'
        self.evidence.mkdir(parents=True)
        self.manifest_path = self.evidence / 'origins.json'
        self.payload_path = self.evidence / 'payloads.json'
        self.paths = {}
        locals_ = {
            'installed/fvwm3': 'stage/usr/local/bin/fvwm3',
            'installed/FvwmMFL': 'stage/usr/local/libexec/fvwm3/1.1.6/FvwmMFL',
            'notices/aether/cJSON-LICENSE.txt': 'cJSON-LICENSE.txt',
            'notices/aether/compiler-rt-LICENSE.TXT': 'compiler-rt-LICENSE.TXT',
        }
        for selected in self.manifest['packages']:
            for row in selected['files']:
                data = self.candidate.joinpath(locals_[row['input']]).read_bytes()
                self.stage_file(selected['name'], row, data)
        for source, (owner, target) in self.PROGRAMS.items():
            if source not in self.paths:
                self.add_staged(owner, source, target, executable() + source.encode())
        data = Path(package.__file__).with_name('aether-visible-manager.argv').read_bytes()
        self.add_staged('aether-desktop', self.LAUNCH,
                        'usr/local/share/fvwm3/aether-visible-manager.argv', data, '0644')
        self.seal()

    def stage_file(self, owner, row, data):
        path = self.stage_root / 'stage' / owner / row['path']
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        path.chmod(int(row['mode'], 8))
        self.paths[row['input']] = path

    def add_staged(self, owner, source, target, data, mode='0755'):
        selected = next((p for p in self.manifest['packages'] if p['name'] == owner), None)
        if selected is None:
            selected = dict(name=owner, version='1', depends=[], files=[])
            self.manifest['packages'].append(selected)
        row = dict(input=source, path=target, mode=mode)
        selected['files'].append(row)
        self.payload['files'][source] = digest(data)
        self.stage_file(owner, row, data)

    def verify(self):
        return package.verify_visible_stage(self.candidate, self.stage_root,
                                            self.manifest_sha, self.payload_sha)

    def cli(self, manifest_sha=None):
        return ['aether_package.py', 'verify-visible-stage', '--candidate',
                str(self.candidate), '--stage-root', str(self.stage_root),
                '--manifest-sha256', manifest_sha or self.manifest_sha,
                '--payload-sha256', self.payload_sha]

    def test_slate_requires_matching_manager_launch_and_rules(self):
        def check():
            return package.verify_visible_stage(self.candidate, self.stage_root,
                                                self.manifest_sha, self.payload_sha, slate=True)

        profile = package.visible_decorations()
        fragment = profile['config'].encode('ascii')
        with self.assertRaises(ValueError):
            check()
        for selected in self.manifest['packages']:
            for row in selected['files'][:]:
                if row['input'] in (self.LAUNCH, 'installed/go-command-client'):
                    selected['files'].remove(row)
                    old = self.paths.pop(row['input'])
                    old.unlink()
                    if row['input'] == 'installed/go-command-client':
                        old.parent.rmdir()
                        old.parent.parent.rmdir()
                    del self.payload['files'][row['input']]
        self.add_staged('go-command-client', 'installed/FvwmCommand',
                        'usr/local/bin/FvwmCommand', executable())
        self.add_staged('aether-desktop', 'installed/aether-slate-manager.argv',
                        'usr/local/share/fvwm3/aether-visible-manager.argv',
                        ('\n'.join(profile['argv']) + '\n').encode(), '0644')
        self.seal()
        with self.assertRaisesRegex(ValueError, 'embedded'):
            check()

        def set_manager(data):
            for path in (self.candidate / 'stage/usr/local/bin/fvwm3',
                         self.paths['installed/fvwm3']):
                path.write_bytes(data)
            self.payload['files']['installed/fvwm3'] = digest(data)
            self.seal()

        defaults = (package.ROOT / 'fvwm/ConfigFvwmDefaults').read_bytes()
        set_manager(executable() + defaults)
        with self.assertRaisesRegex(ValueError, 'embedded Slate rules'):
            check()
        set_manager(executable() + fragment + defaults)
        with self.assertRaisesRegex(ValueError, 'missing Slate'):
            check()
        name = 'installed/aether-decorations.fvwm'
        self.add_staged('aether-desktop', name, profile['path'][1:], fragment, '0644')
        self.seal()
        report = check()
        self.check_static_cli(slate=True)
        costs = self.costs('--slate').pop('package_costs')
        desktop = costs['aether-desktop']
        delta = desktop['additional_after']['aether-terminal']
        self.assertEqual(delta['packages'], ['aether-desktop'])
        self.assertEqual(delta['by_kind'], desktop['by_kind'])
        self.assertEqual(delta['file_count'], 4)
        self.assertEqual(costs['aether-desktop']['file_count'], 4)
        self.assertEqual(costs['aether-desktop']['by_kind']['configuration'],
                         len(fragment) + report['manager_argv']['bytes'])
        self.assertEqual(costs['aether-desktop']['bytes'],
                         report['staged_bytes']['by_package']['aether-desktop'])
        self.assertEqual(report['decorations']['sha256'], profile['sha256'])
        self.assertEqual(report['staged_bytes']['by_kind']['configuration'],
                         len(fragment) + report['manager_argv']['bytes'])
        self.assertEqual(report['staged_bytes']['total'],
                         sum(path.stat().st_size for path in self.paths.values()))
        for data in (b'', defaults[:-1] + b'!'):
            with self.subTest(defaults_bytes=len(data)):
                set_manager(executable() + fragment + data)
                with self.assertRaisesRegex(ValueError, 'ConfigFvwmDefaults'):
                    check()
        set_manager(executable() + fragment + defaults)
        with self.assertRaises(ValueError):
            self.verify()
        self.paths[name].write_bytes(fragment + b'Quit\n')
        self.payload['files'][name] = digest(fragment + b'Quit\n')
        self.seal()
        with self.assertRaisesRegex(ValueError, 'unexpected Slate'):
            check()
        self.paths[name].write_bytes(fragment)
        self.payload['files'][name] = digest(fragment)
        self.check_misplaced_notice('usr/local/share/fvwm3/extra.fvwm', '--slate')

    def check_misplaced_notice(self, target, *options):
        self.add_staged('aether-terminal', 'notices/aether-terminal/COPYING',
                        target, b'notice\n', '0644')
        self.seal()
        args = self.cli() + ['--package-costs', *options]
        with patch.object(sys, 'argv', args), patch.object(sys, 'stdout', io.StringIO()) as out, \
                patch.object(sys, 'stderr', io.StringIO()) as err, self.assertRaises(SystemExit):
            package.main()
        self.assertEqual(out.getvalue(), '')
        self.assertIn(target, err.getvalue())
        self.assertIn('notice destination', err.getvalue())

    def test_notice_outside_license_tree(self):
        self.check_misplaced_notice('usr/share/licenses-old/COPYING')

    def test_notice_in_program_directory(self):
        self.check_misplaced_notice('usr/local/bin/COPYING')

    STATIC = ' Type: EXEC (Executable file)\n LOAD 0x000000 0x001000\n'

    def check_static_cli(self, slate=False):
        args = self.cli() + ['--static-linkage']
        if slate:
            args.append('--slate')
        with patch.object(sys, 'argv', args), patch.object(sys, 'stdout', io.StringIO()) as out, \
                patch.object(package, 'tool', return_value=self.STATIC) as reader:
            package.main()
        report = json.loads(out.getvalue())
        self.assertFalse(report['qualified'])
        self.assertEqual(reader.call_count, 6)
        self.assertEqual({Path(c.args[0][-1]) for c in reader.call_args_list},
                         {self.paths[k] for k in report['programs']})
        for call in reader.call_args_list:
            self.assertEqual(call.args[0][:-1], ['readelf', '-W', '-h', '-l', '-d'])
        for row in report['programs'].values():
            self.assertEqual(row['linkage'], dict(load_segments=1, interpreter=None, needed=[]))

    def test_static_linkage_each_visible_program(self):
        self.check_static_cli()

    def test_static_linkage_refuses_partial_report(self):
        for bad in (' Type: EXEC\n', self.STATIC + ' INTERP 0x000100\n',
                    self.STATIC + ' DYNAMIC 0x000100\n',
                    self.STATIC + ' (NEEDED) Shared library: [libX11.so]\n',
                    self.STATIC + ' (RUNPATH) [/usr/lib]\n',
                    FileNotFoundError('readelf')):
            with self.subTest(bad=bad), patch.object(sys, 'argv', self.cli() + ['--static-linkage']), \
                    patch.object(package, 'tool', side_effect=[self.STATIC] * 5 + [bad]) as reader, \
                    patch.object(sys, 'stdout', io.StringIO()) as out, \
                    patch.object(sys, 'stderr', io.StringIO()), self.assertRaises(SystemExit):
                package.main()
            self.assertEqual(reader.call_count, 6)
            self.assertEqual(out.getvalue(), '')

    def test_static_linkage_checks_pins_before_reader(self):
        self.paths['installed/Xvfb'].write_bytes(b'changed')
        with patch.object(package, 'tool') as reader, self.assertRaisesRegex(ValueError, 'digest'):
            package.verify_visible_stage(self.candidate, self.stage_root, self.manifest_sha,
                                         self.payload_sha, static_linkage=True)
        reader.assert_not_called()

    def test_exact_visible_programs_and_pair_without_execution(self):
        with patch.object(package, 'tool', side_effect=AssertionError('no execution')), patch.object(
                package.subprocess, 'run', side_effect=AssertionError('no execution')):
            report = self.verify()
            pair = super().verify()
        self.assertEqual(report['schema'], 'aether-desktop-visible-stage-v2')
        self.assertEqual(report['manager_argv']['sha256'], package.VISIBLE_ARGV_SHA256)
        self.assertIs(report['qualified'], False)
        self.assertEqual(report['verified'], pair['verified'])
        self.assertEqual(report['manifest_sha256'], self.manifest_sha)
        self.assertEqual(report['payload_sha256'], self.payload_sha)
        self.assertIs(type(report['file_count']), int)
        self.assertEqual(report['file_count'], len(self.paths))
        expected = {source: dict(package=owner, input=source, path='/' + target,
                    mode='0755', bytes=self.paths[source].stat().st_size,
                    sha256=self.payload['files'][source])
                    for source, (owner, target) in self.PROGRAMS.items()}
        self.assertEqual(report['programs'], expected)

    def costs(self, *options):
        with patch.object(sys, 'argv', self.cli() + ['--package-costs', *options]), \
                patch.object(sys, 'stdout', io.StringIO()) as output:
            package.main()
        return json.loads(output.getvalue())

    def test_costs_count_shared_dependencies_once(self):
        packages = {p['name']: p for p in self.manifest['packages']}
        packages['go-command-client']['depends'] = ['fvwm-mfl', 'aether-display']
        packages['fvwm-mfl']['depends'] = ['aether-desktop']
        for name in ('aether-desktop', 'aether-display'):
            packages[name]['depends'] = ['xvfb-aether']
        self.manifest['packages'].reverse()
        self.seal()
        result = self.costs()
        costs = result.pop('package_costs')
        self.assertEqual(result, self.verify())
        sizes = result['staged_bytes']['by_package']
        self.assertEqual(costs.keys(), sizes.keys())
        client = costs['go-command-client']
        self.assertEqual(client['file_count'], result['file_count'] - 1)
        expected = result['staged_bytes']['by_kind'].copy()
        expected['programs'] -= sizes['aether-terminal']
        self.assertEqual(client['by_kind'], expected)
        for row in costs.values():
            self.assertEqual(sum(row['by_kind'].values()), row['bytes'])
            self.assertEqual(row['additional_after'].keys(), costs.keys())
            for base, added in row['additional_after'].items():
                owners = set(row['includes']) - set(costs[base]['includes'])
                self.assertEqual(added['packages'], sorted(owners))
                self.assertEqual(sum(added['by_kind'].values()),
                                 row['additional_bytes_after'][base])
                files = [path for owner in owners
                         for path in (self.stage_root / 'stage' / owner).rglob('*')
                         if path.is_file()]
                self.assertEqual(added['file_count'], len(files))
                self.assertEqual(sum(path.stat().st_size for path in files),
                                 row['additional_bytes_after'][base])
        self.assertEqual(client['additional_after']['fvwm-mfl']['packages'],
                         ['aether-display', 'go-command-client'])
        self.assertEqual(costs['xvfb-aether']['additional_after']['go-command-client'], {
            'packages': [], 'file_count': 0,
            'by_kind': {'programs': 0, 'configuration': 0, 'notices': 0}})
        self.assertEqual(client['depends'], ['aether-display', 'fvwm-mfl'])
        self.assertEqual(client['includes'], sorted(sizes.keys() - {'aether-terminal'}))
        self.assertEqual(client['bytes'], sum(sizes.values()) - sizes['aether-terminal'])
        self.assertEqual(client['additional_bytes_after']['fvwm-mfl'],
                         sizes['go-command-client'] + sizes['aether-display'])
        self.assertEqual(costs['xvfb-aether']['additional_bytes_after']['go-command-client'], 0)
        self.assertEqual(client['additional_bytes_after']['aether-terminal'], client['bytes'])

    def test_costs_refuse_bad_graph_or_pin_without_output(self):
        for dependencies in (['missing'], ['fvwm-mfl'], []):
            with self.subTest(dependencies=dependencies):
                owner = next(p for p in self.manifest['packages'] if p['name'] == 'fvwm-mfl')
                owner['depends'] = dependencies
                self.seal()
                args = self.cli(None if dependencies else '0' * 64) + ['--package-costs']
                with patch.object(sys, 'argv', args), patch.object(
                        sys, 'stdout', io.StringIO()) as output, patch.object(
                        sys, 'stderr', io.StringIO()), self.assertRaises(SystemExit) as error:
                    package.main()
                self.assertEqual(error.exception.code, 1)
                self.assertEqual(output.getvalue(), '')

    def test_staged_sizes_count_each_target_once(self):
        source = 'notices/aether/cJSON-LICENSE.txt'
        notice = self.paths[source].read_bytes()
        self.add_staged('fvwm-mfl', source, 'usr/share/licenses/fvwm-mfl/cJSON.txt',
                        notice, '0644')
        self.seal()
        report = self.verify()
        sizes = report['staged_bytes']
        stage = self.stage_root / 'stage'
        packages = {owner.name: sum(path.stat().st_size for path in owner.rglob('*')
                                    if path.is_file()) for owner in stage.iterdir()}
        costs = self.costs()['package_costs']
        self.assertEqual({k: v['bytes'] for k, v in costs.items()}, packages)
        self.assertEqual(sum(row['file_count'] for row in costs.values()), report['file_count'])
        for owner in ('fvwm-mfl', 'aether-desktop'):
            self.assertEqual(costs[owner]['by_kind']['notices'], len(notice))
        added = costs['fvwm-mfl']['additional_after']['aether-desktop']
        self.assertEqual(added['by_kind']['notices'], len(notice))
        self.assertEqual(added['by_kind']['configuration'], 0)
        self.assertEqual(costs['aether-terminal']['by_kind']['notices'], 0)
        self.assertEqual(sizes['by_package'], packages)
        self.assertEqual(sizes['total'], sum(packages.values()))
        self.assertEqual(sizes['by_kind'], {
            'programs': sum(self.paths[name].stat().st_size for name in self.PROGRAMS),
            'configuration': self.paths[self.LAUNCH].stat().st_size,
            'notices': 2 * len(notice) + len(b'compiler notice\n'),
        })
        self.assertEqual(sizes['total'], sum(sizes['by_kind'].values()))
        self.assertFalse(report['qualified'])

    def test_cli_success_and_bad_pin_without_report(self):
        with patch.object(sys, 'argv', self.cli()), patch.object(
                sys, 'stdout', io.StringIO()) as output:
            package.main()
        self.assertEqual(json.loads(output.getvalue()), self.verify())
        with patch.object(sys, 'argv', self.cli('0' * 64)), patch.object(
                sys, 'stdout', io.StringIO()) as output, patch.object(
                sys, 'stderr', io.StringIO()), self.assertRaises(SystemExit) as error:
            package.main()
        self.assertNotEqual(error.exception.code, 0)
        self.assertEqual(output.getvalue(), '')

    def test_resealed_launch_substitution_and_old_selection_are_rejected(self):
        path = self.paths[self.LAUNCH]
        path.write_bytes(path.read_bytes().replace(b'ClickToFocus', b'MouseFocus'))
        self.payload['files'][self.LAUNCH] = digest(path.read_bytes())
        self.seal()
        self.reject()
        path.unlink()
        path.parent.rmdir()
        path.parent.parent.rmdir()
        del self.payload['files'][self.LAUNCH]
        owner = next(p for p in self.manifest['packages'] if p['name'] == 'aether-desktop')
        owner['files'] = [f for f in owner['files'] if f['input'] != self.LAUNCH]
        self.seal()
        self.reject()

    def test_additional_notice_is_counted_and_verified(self):
        source = 'notices/aether-terminal/COPYING'
        self.add_staged('aether-terminal', source,
                        'usr/share/licenses/aether-terminal/COPYING', b'notice\n', '0644')
        self.seal()
        report = self.verify()
        self.assertEqual(report['file_count'], len(self.paths))
        self.assertEqual(set(report['programs']), set(self.PROGRAMS))
        self.paths[source].write_bytes(b'changed\n')
        self.reject()

    def test_each_program_has_exact_owner_path_input_and_mode(self):
        for source, (owner, _) in self.PROGRAMS.items():
            selected = next(p for p in self.manifest['packages'] if p['name'] == owner)
            row = next(row for row in selected['files'] if row['input'] == source)
            original = self.paths[source]
            for field in ('owner', 'path', 'input', 'mode'):
                with self.subTest(source=source, field=field):
                    subject = selected if field == 'owner' else row
                    key = 'name' if field == 'owner' else field
                    value = subject[key]
                    subject[key] = '0644' if field == 'mode' else value + '-other'
                    changed = None
                    if field == 'owner':
                        old = self.stage_root / 'stage' / owner
                        changed = old.with_name(subject[key])
                        old.rename(changed)
                    elif field == 'path':
                        changed = original.with_name(original.name + '-other')
                        original.rename(changed)
                    elif field == 'input':
                        self.payload['files'][subject[key]] = self.payload['files'].pop(value)
                    else:
                        original.chmod(0o644)
                    self.seal()
                    self.reject()
                    if changed is not None:
                        changed.rename(old if field == 'owner' else original)
                    elif field == 'input':
                        self.payload['files'][value] = self.payload['files'].pop(subject[key])
                    else:
                        original.chmod(0o755)
                    subject[key] = value
                    self.seal()

    def test_headless_pair_remains_valid_but_visible_selection_rejects_it(self):
        for source in ('installed/aether-display', 'installed/aether-terminal'):
            owner, _ = self.PROGRAMS[source]
            self.manifest['packages'] = [p for p in self.manifest['packages']
                                         if p['name'] != owner]
            del self.payload['files'][source]
            shutil.rmtree(self.stage_root / 'stage' / owner)
        self.seal()
        self.assertFalse(super().verify()['qualified'])
        self.reject()

    def test_extra_selected_or_orphan_executable_is_rejected(self):
        path = self.stage_root / 'stage/aether-terminal/usr/local/bin/unlisted'
        path.write_bytes(executable())
        path.chmod(0o755)
        self.reject()
        path.unlink()
        self.add_staged('aether-terminal', 'installed/extra',
                        'usr/local/bin/extra', executable())
        self.seal()
        self.reject()

    def test_candidate_and_each_staged_member_must_match(self):
        for name in ('stage/usr/local/bin/fvwm3', 'cJSON-LICENSE.txt'):
            path = self.candidate / name
            data = path.read_bytes()
            path.write_bytes(data + b'drift')
            self.reject()
            path.write_bytes(data)
        for source, path in self.paths.items():
            with self.subTest(source=source):
                data = path.read_bytes()
                path.write_bytes(data + b'drift')
                self.reject()
                path.write_bytes(data)

    def test_visible_program_requires_exec(self):
        source = 'installed/aether-terminal'
        for elf_type in (1, 3, 4):
            with self.subTest(elf_type=elf_type):
                data = executable(elf_type)
                self.paths[source].write_bytes(data)
                self.payload['files'][source] = digest(data)
                self.seal()
                with self.assertRaisesRegex(ValueError, 'ELF type'):
                    self.verify()

    def test_non_elf_program_even_with_matching_digest_is_rejected(self):
        source = 'installed/aether-terminal'
        self.paths[source].write_bytes(b'not ELF\n')
        self.payload['files'][source] = digest(b'not ELF\n')
        self.seal()
        self.reject()

    def test_stage_mode_link_missing_file_and_pins_are_checked(self):
        source = 'installed/aether-display'
        path = self.paths[source]
        path.chmod(0o644)
        self.reject()
        path.chmod(0o755)
        stored = self.root / 'stored-display'
        path.rename(stored)
        self.reject()
        path.symlink_to(stored)
        self.reject()
        path.unlink()
        stored.rename(path)
        for field in ('manifest_sha', 'payload_sha'):
            original = getattr(self, field)
            setattr(self, field, '0' * 64)
            self.reject()
            setattr(self, field, original)


if __name__ == '__main__':
    unittest.main()
