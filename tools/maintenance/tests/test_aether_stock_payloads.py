# SPDX-License-Identifier: GPL-2.0-or-later
"""Host-only staging and read-back controls for the stock pair."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import aether_stock_payloads as stock


def digest(data):
    return hashlib.sha256(data).hexdigest()


class StockPayloads(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.args = SimpleNamespace(**{name: self.root / name for name in
                                    ('manager', 'pair', 'xserver', 'server_receipt', 'licenses',
                                     'x_notices', 'aether', 'musl_notice', 'go_notice', 'output')})
        self.images = {name: digest(name.encode()) for name in
                       ('fvwm3', 'FvwmDesktop', 'fvwm-desktop-worker', 'Xvfb')}
        self.pins = {'installed/FvwmMFL': 'unused', 'installed/go-command-client': 'unused'}
        for name, path in [('notices/xvfb/pkg/COPYING', self.args.x_notices / 'pkg/COPYING'),
                           ('notices/fvwm/core/COPYING', self.args.licenses / 'core/COPYING'),
                           ('notices/go-command-client/LICENSE.go', self.args.go_notice),
                           ('notices/aether/LICENSE', self.args.aether / 'LICENSE')]:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(name.encode())
            self.pins[name] = digest(path.read_bytes())
        self.notices = self.args.aether / stock.NOTICES
        self.notices.parent.mkdir(parents=True)
        self.notices.write_text(json.dumps(dict(files=self.pins)))
        reviewed = self.root / stock.STOCK
        reviewed.parent.mkdir(parents=True)
        reviewed.write_text(json.dumps(dict(images=self.images)))
        self.enterContext(patch.multiple(stock, ROOT=self.root,
                                        STOCK_PIN=digest(reviewed.read_bytes()),
                                        NOTICE_PIN=digest(self.notices.read_bytes())))

    def collect(self):
        def stage(manager, pair, tree):
            for name in self.images:
                (tree / name).write_bytes(name.encode())
            return {k: v for k, v in self.images.items() if k != 'Xvfb'}

        with patch.object(stock.layout, 'stage', side_effect=stage), \
                patch.object(stock.layout, 'stage_server', return_value=self.images['Xvfb']):
            stock.collect(self.args)

    def test_exact_payloads(self):
        self.collect()
        out = self.args.output
        receipt = json.loads((out / 'receipt.json').read_bytes())
        tree = out / 'payloads'
        self.assertEqual({p.name for p in (tree / 'installed').iterdir()}, set(self.images))
        self.assertEqual(len(receipt['files']), 8)
        self.assertIn('notices/go-desktop/LICENSE.go', receipt['files'])
        self.assertFalse(receipt['qualified'])
        self.assertEqual(receipt['bytes'], sum(stock.read_back(tree, receipt['files']).values()))
        with self.assertRaisesRegex(ValueError, 'already exists'):
            self.collect()

    def test_changed_notice_discards_stage(self):
        self.args.go_notice.write_bytes(b'wrong')
        with self.assertRaisesRegex(ValueError, 'unexpected input'):
            self.collect()
        self.assertFalse(self.args.output.exists())

    def test_changed_inventory(self):
        self.notices.write_text('{}')
        with self.assertRaisesRegex(ValueError, 'unexpected input'):
            self.collect()
        self.assertFalse(self.args.output.exists())

    def test_changed_program(self):
        self.images['fvwm3'] = digest(b'changed')
        with self.assertRaisesRegex(ValueError, 'unexpected stock programs'):
            self.collect()
        self.assertFalse(self.args.output.exists())

    def test_read_back(self):
        self.collect()
        out = self.args.output
        tree = out / 'payloads'
        files = json.loads((out / 'receipt.json').read_bytes())['files']
        (tree / 'installed/fvwm3').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'read-back differs'):
            stock.read_back(tree, files)
        (tree / 'installed/FvwmMFL').write_bytes(b'extra')
        with self.assertRaisesRegex(ValueError, 'unexpected payload file'):
            stock.read_back(tree, files)

    def test_nested_output(self):
        self.args.output = self.args.x_notices / 'out'
        with self.assertRaisesRegex(ValueError, 'outside'):
            self.collect()
