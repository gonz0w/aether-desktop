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

    def server(self, *, display=False, modified=False, mismatch=False, drift=False, checks=None):
        server = self.root / 'Xvfb.elf'
        server.write_bytes(b'visible' if modified else b'ordinary')
        expected = identity(b'ordinary')
        record = dict(display_service=display, five_worker_server=False,
                      launch_abi='aether-installed-af-unix-v1', compile_failures=[],
                      runtime=dict(profile='desktop-runtime-v1'), outputs={'Xvfb.elf': expected})
        record['checks'] = ([dict(command=['ld.lld', '--wrap=sysconf'], status=0)]
                            if checks is None else checks)
        receipt = self.root / 'server.json'
        receipt.write_text(json.dumps(record))
        digest = identity(receipt.read_bytes())['sha256']
        if drift:
            receipt.write_text('{}')
        images = self.stage()
        pins = json.loads(self.pins.read_bytes())
        pins['desktop_loader'] = dict(images=images)
        self.pins.write_text(json.dumps(pins))
        if mismatch:
            images['fvwm3'] = 'other'
        with patch.object(layout, 'ROOT', self.root), patch.object(layout, 'SERVER', expected), \
                patch.object(layout, 'SERVER_RECEIPT', digest):
            return layout.stage_server(server, receipt, self.work, images)

    def test_ordinary_server(self):
        self.assertEqual(self.server(), identity(b'ordinary')['sha256'])
        self.assertEqual((self.work / 'Xvfb').read_bytes(), b'ordinary')

    def test_missing_installed_listener_support(self):
        for checks in ([], [dict(command=['ld.lld'], status=0)],
                       [dict(command=['ld.lld', '--wrap=sysconf'], status=1)]):
            with self.subTest(checks=checks), self.assertRaisesRegex(ValueError, 'descriptor limit'):
                self.server(checks=checks)

    def test_display_service_requires_seat(self):
        with self.assertRaisesRegex(ValueError, 'ordinary installed'):
            self.server(display=True)

    def test_changed_receipt(self):
        with self.assertRaisesRegex(ValueError, 'unexpected input'):
            self.server(drift=True)

    def test_substituted_server(self):
        with self.assertRaisesRegex(ValueError, 'unexpected image'):
            self.server(modified=True)

    def test_substituted_manager(self):
        with self.assertRaisesRegex(ValueError, 'unexpected Desktop images'):
            self.server(mismatch=True)

    def test_incomplete_inputs(self):
        for keyword in ('server', 'receipt'):
            with self.assertRaisesRegex(ValueError, 'used together'):
                layout.check(self.root, self.root, self.root, self.work, **{keyword: self.root})

    def test_measurement_requires_same_roles_and_bounded_link(self):
        names = {'manager': 'fvwm3', 'panel': 'FvwmDesktop',
                 'worker': 'fvwm-desktop-worker', 'xserver': 'Xvfb'}
        images = {name: identity(name.encode())['sha256'] for name in names.values()}
        for name in names.values():
            (self.work / name).write_bytes(name.encode())
        record = dict(entry='stock-pair', native_executed=False, code_budget=65536,
                      code_bytes=62000, runtime_bytes=4080,
                      stack=dict(entry_stack_bytes=11992, usable_stack_bytes=65528, status='pass'),
                      installed={key: identity(name.encode()) for key, name in names.items()})
        path = self.root / 'measurement.json'

        def verify():
            path.write_text(json.dumps(record))
            return layout.check_measurement(path, images, self.work)

        self.assertEqual(verify()['code_bytes'], 62000)
        for key, value in [('entry', 'joint'), ('native_executed', True),
                           ('code_bytes', 65537), ('runtime_bytes', 4097),
                           ('stack', dict(record['stack'], entry_stack_bytes=65529)),
                           ('stack', dict(record['stack'], status='blocked'))]:
            with self.subTest(key=key), patch.dict(record, {key: value}), self.assertRaises(ValueError):
                verify()
        for name in names.values():
            with self.subTest(name=name), patch.dict(images, {name: 'stale'}), \
                    self.assertRaisesRegex(ValueError, 'selection differs'):
                verify()
