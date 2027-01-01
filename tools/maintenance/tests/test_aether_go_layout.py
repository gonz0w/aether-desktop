# SPDX-License-Identifier: GPL-2.0-or-later
"""Check profile separation before invoking the desktop ELF loader."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import aether_go_layout as layout


def identity(data):
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


class DesktopLayoutTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.work = self.root / 'check'
        self.work.mkdir()
        self.wm = self.root / ('stage' + layout.MANAGER)
        self.wm.parent.mkdir(parents=True)
        self.wm.write_bytes(b'/usr/local/libexec/fvwm3/1.1.6/FvwmDesktop\0')
        self.receipt = dict(panel_manager=True, qualified=False, target='x86_64-aether',
                            process_client=layout.PANEL_CLIENT,
                            files={layout.MANAGER: identity(self.wm.read_bytes())})
        images = {}
        for name in layout.ROLES.values():
            (self.root / name).write_bytes(name.encode())
            images[name] = identity(name.encode())
        self.pins = self.root / layout.PAIR
        self.pins.parent.mkdir(parents=True)
        self.pins.write_text(json.dumps(dict(images=images)))

    def stage(self):
        (self.root / 'receipt.json').write_text(json.dumps(self.receipt))
        with patch.object(layout, 'ROOT', self.root):
            return layout.stage(self.root, self.root, self.work)

    def test_exact_roles(self):
        self.assertEqual(set(self.stage()), {'fvwm3', 'FvwmDesktop', 'fvwm-desktop-worker'})

    def test_wrong_profile(self):
        for key, value in [('panel_manager', False), ('process_client', 'other'),
                           ('qualified', True), ('target', 'other')]:
            with self.subTest(key=key), patch.dict(self.receipt, {key: value}):
                with self.assertRaisesRegex(ValueError, 'separate panel'):
                    self.stage()

    def test_unexpected_startup_module(self):
        data = self.wm.read_bytes() + b'Module FvwmMFL\0'
        self.wm.write_bytes(data)
        self.receipt['files'][layout.MANAGER] = identity(data)
        with self.assertRaisesRegex(ValueError, 'module selection'):
            self.stage()

    def test_wrong_role_bytes(self):
        (self.root / 'FvwmDesktop').write_bytes(b'fvwm-desktop-worker')
        with self.assertRaisesRegex(ValueError, 'unexpected image'):
            self.stage()

    def test_redirected_worker(self):
        worker = self.root / 'fvwm-desktop-worker'
        worker.rename(self.root / 'copy')
        worker.symlink_to('copy')
        with self.assertRaisesRegex(ValueError, 'symlink'):
            self.stage()
