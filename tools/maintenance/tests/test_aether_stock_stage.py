# SPDX-License-Identifier: GPL-2.0-or-later
"""Check the host-only stock package projection without running any images."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import aether_stock_stage as stage


class StockStage(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.bundle = self.root / 'bundle'
        self.evidence = self.root / 'desktop-evidence'
        self.manager = self.root / 'stage/stock-manager/usr/local/bin/fvwm3'
        hashes = {}
        for name in ('fvwm3', 'FvwmDesktop', 'fvwm-desktop-worker', 'Xvfb', 'LICENSE'):
            key = 'notices/go-desktop/LICENSE' if name == 'LICENSE' else 'installed/' + name
            data = b'\x7fELF\x02\x01' + bytes(10) + b'\x02\0>\0' + bytes(44) + name.encode()
            path = self.bundle / 'payloads' / key
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            hashes[key] = hashlib.sha256(data).hexdigest()
        receipt = stage.encode(dict(files=hashes))
        (self.bundle / 'receipt.json').write_bytes(receipt)
        pin = patch.object(stage, 'BUNDLE_PIN', hashlib.sha256(receipt).hexdigest())
        pin.start()
        self.addCleanup(pin.stop)
        stage.prepare(self.bundle, self.evidence)
        self.packages = json.loads((self.evidence / 'origins.json').read_bytes())['packages']
        for package in self.packages:
            for item in package['files']:
                dest = self.root / 'stage' / package['name'] / item['path']
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes((self.bundle / 'payloads' / item['input']).read_bytes())
                dest.chmod(int(item['mode'], 8))

    def test_projection(self):
        self.assertEqual(stage.verify(self.bundle, self.root)['programs'], 4)
        deps = {p['name']: p['depends'] for p in self.packages}
        self.assertEqual(deps['stock-panel'], ['stock-notices', 'stock-worker'])
        self.assertEqual(deps['stock-manager'], ['stock-notices', 'stock-xserver', 'stock-panel'])
        directory = 'usr/local/libexec/fvwm3/1.1.6/'
        for owner, name in [('stock-panel', 'FvwmDesktop'), ('stock-worker', 'fvwm-desktop-worker')]:
            self.assertTrue((self.root / 'stage' / owner / directory / name).is_file())

    def test_changed_mode(self):
        self.manager.chmod(0o644)
        with self.assertRaisesRegex(ValueError, 'wrong mode'):
            stage.verify(self.bundle, self.root)

    def test_changed_program(self):
        self.manager.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'digest mismatch'):
            stage.verify(self.bundle, self.root)

    def test_wrong_owner(self):
        self.manager.rename(self.root / 'stage/stock-panel/fvwm3')
        with self.assertRaisesRegex(ValueError, 'unexpected member'):
            stage.verify(self.bundle, self.root)

    def test_changed_records(self):
        for path in (self.evidence / 'origins.json', self.evidence / 'payloads.json',
                     self.bundle / 'receipt.json'):
            original = path.read_bytes()
            path.write_bytes(original + b' ')
            with self.assertRaisesRegex(ValueError, 'unexpected input'):
                stage.verify(self.bundle, self.root)
            path.write_bytes(original)

    def test_output_boundaries(self):
        for path in (self.evidence, self.bundle / 'records'):
            with self.assertRaises(ValueError):
                stage.prepare(self.bundle, path)
