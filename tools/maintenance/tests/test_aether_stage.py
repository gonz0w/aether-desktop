# SPDX-License-Identifier: GPL-2.0-or-later
"""Compare a pinned development stage without executing its programs."""
import hashlib
import json
from pathlib import Path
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


def executable():
    header = bytearray(64)
    header[:6] = b'\x7fELF\x02\x01'
    header[16:20] = b'\x02\x00\x3e\x00'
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


if __name__ == '__main__':
    unittest.main()
