# SPDX-License-Identifier: GPL-2.0-or-later
"""Check the proposed decoration fragment without changing installed inputs."""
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


class VisibleDecorations(unittest.TestCase):
    def test_bounded_stock_controls_and_unchanged_visible_launch(self):
        original = package.visible_manager_argv()
        with patch.object(package.subprocess, 'run',
                          side_effect=AssertionError('no execution')):
            result = package.visible_decorations()
        self.assertEqual(result, package.visible_decorations())
        self.assertFalse(result['qualified'])
        self.assertEqual(result['schema'], 'aether-desktop-visible-decorations-v1')
        self.assertEqual(result['path'],
                         '/usr/local/share/fvwm3/aether-decorations.fvwm')
        self.assertEqual(result['mode'], '0644')
        self.assertEqual(result['argv'], original + ['-c', 'Read ' + result['path']])
        self.assertEqual(package.visible_manager_argv(), original)
        self.assertEqual(result['argv_sha256'], hashlib.sha256(
            ('\n'.join(result['argv']) + '\n').encode('ascii')).hexdigest())
        config = result['config']
        self.assertTrue(config.endswith('\n'))
        self.assertEqual(result['bytes'], len(config.encode('ascii')))
        self.assertEqual(result['sha256'], hashlib.sha256(
            config.encode('ascii')).hexdigest())
        self.assertIn('TitleStyle LeftJustified Height 28 -- Flat\n', config)
        self.assertIn('Style * BorderColorset 3, HilightBorderColorset 4\n', config)
        self.assertEqual([line for line in config.splitlines()
                          if line.startswith('Colorset ')],
                         [line for line in (package.ROOT / 'default-config/config')
                          .read_text().splitlines()
                          if line.startswith(tuple(f'Colorset {n} ' for n in range(1, 5)))])
        for command in ('Mouse 1 1 A Menu SlateWindow', 'Mouse 1 2 A Close',
                        'Mouse 1 4 A Maximize', 'Mouse 1 6 A Iconify',
                        'Mouse 1 T A SlateMove', 'Mouse 1 FS A SlateResize',
                        'Mouse 3 T A Menu SlateWindow', 'Silent Key F4 A M Close'):
            self.assertIn(command + '\n', config)
        for label, command in [('Move', 'Move'), ('Resize', 'Resize'),
                               ('Minimize / restore', 'Iconify'),
                               ('Maximize / restore', 'Maximize'),
                               ('Shade / unshade', 'WindowShade'), ('Close', 'Close')]:
            self.assertIn('+ "$[gt.' + label + ']" ' + command + '\n', config)
        for forbidden in ('Module', 'Read ', 'Exec', 'PipeRead', 'FVWM_USERDIR',
                          'StartFunction', 'slate_font', '!Icon', 'SlateSendDesk',
                          ' Stick', 'MinOverlapPlacement', 'ImagePath'):
            self.assertNotIn(forbidden, config)
        for source, identity in result['sources'].items():
            self.assertEqual(identity, package.file_identity(package.ROOT / source))
        limits = result['launch_limits']
        self.assertEqual(limits['record_bytes'], 512)
        self.assertEqual(limits['argv_capacity'], 20)
        self.assertEqual(limits['environment_capacity'], 10)
        self.assertEqual(limits['string_capacity'], 384)
        self.assertEqual(limits['argument_count'], 9)
        strings = result['argv'] + ['DISPLAY=:0', 'FVWM_USERDIR=/tmp/f',
                                   'FVWMMFL_SOCKET_PATH=/tmp/f']
        self.assertEqual(limits['string_bytes'],
                         sum(len(s.encode('ascii')) + 1 for s in strings))
        self.assertLessEqual(limits['string_bytes'], limits['string_capacity'])

    def test_packed_record_limits_and_reserved_bytes(self):
        proposal = package.visible_decorations()
        raw, used = package.pack_visible_launch(proposal['argv'])
        self.assertEqual(len(raw), 512)
        self.assertEqual(used, 231)
        self.assertEqual(raw[:8], bytes.fromhex('0900 0300 e700 0100'))
        self.assertEqual(raw[76:128], bytes(52))
        self.assertEqual(raw[128 + used:], bytes(384 - used))
        self.assertEqual(hashlib.sha256(raw).hexdigest(), proposal['record_sha256'])
        self.assertEqual(package.pack_visible_launch(['x'] * 20)[1], 98)
        self.assertEqual(package.pack_visible_launch(['x' * 159] * 2 + ['12345'])[1], 384)
        for args in ([], [''], ['x'] * 21, ['x' * 160], ['x\0y'],
                     ['x' * 159] * 2 + ['123456']):
            with self.subTest(args=args), self.assertRaises(ValueError):
                package.pack_visible_launch(args)

    def test_source_drift_cannot_add_change_or_remove_selected_commands(self):
        for source, before, after in [
                ('config', 'Colorset 2 fg #e5edf0', 'Colorset 2 fg #ffffff'),
                ('desktop.fvwm', 'TitleStyle LeftJustified', 'TitleStyle Centered'),
                ('desktop.fvwm', 'Mouse 1 2 A Close', 'Mouse 1 2 A Delete'),
                ('desktop.fvwm', '+ M Move', '+ M Exec unexpected'),
                ('desktop.fvwm', 'BorderStyle Simple -- NoInset Flat\n', ''),
                ('desktop.fvwm', 'ButtonStyle All Simple -- Flat\n',
                 'ButtonStyle All Simple -- Flat\nButtonStyle 8 Vector 1 0x0@1\n')]:
            with self.subTest(source=source, change=before), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / 'default-config').mkdir()
                for name in ('config', 'desktop.fvwm'):
                    data = (package.ROOT / 'default-config' / name).read_text()
                    (root / 'default-config' / name).write_text(
                        data.replace(before, after) if name == source else data)
                with patch.object(package, 'ROOT', root), self.assertRaisesRegex(
                        ValueError, 'Slate decoration subset|Slate declaration'):
                    package.visible_decorations()

    def test_unselected_comments_do_not_change_the_fragment(self):
        original = package.visible_decorations()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'default-config').mkdir()
            for name in ('config', 'desktop.fvwm'):
                data = (package.ROOT / 'default-config' / name).read_text()
                (root / 'default-config' / name).write_text('# unrelated note\n' + data)
            with patch.object(package, 'ROOT', root), patch.object(
                    package, 'visible_manager_argv', return_value=original['argv'][:-2]):
                changed = package.visible_decorations()
        self.assertEqual(changed['config'], original['config'])
        self.assertEqual(changed['sha256'], original['sha256'])
        self.assertNotEqual(changed['sources'], original['sources'])

    def test_source_must_be_bounded_regular_lf_text(self):
        original = (package.ROOT / 'default-config/config').read_bytes()
        for data in (original + b'#' * 65536, original.replace(b'\n', b'\r\n'),
                     original.rstrip(b'\n'), original.replace(b'#a8b6be', b'\xff')):
            with self.subTest(size=len(data)), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / 'default-config').mkdir()
                (root / 'default-config/config').write_bytes(data)
                with patch.object(package, 'ROOT', root), self.assertRaises(ValueError):
                    package.visible_decorations()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'default-config').mkdir()
            (root / 'config').write_bytes(original)
            (root / 'default-config/config').symlink_to(root / 'config')
            with patch.object(package, 'ROOT', root), self.assertRaises(ValueError):
                package.visible_decorations()

    def test_cli_emits_the_same_report_and_no_files(self):
        with patch.object(sys, 'argv', ['aether_package.py', 'visible-decorations']), \
                patch.object(sys, 'stdout', io.StringIO()) as output:
            package.main()
        self.assertEqual(json.loads(output.getvalue()), package.visible_decorations())

    def test_cli_failure_has_no_report(self):
        with patch.object(sys, 'argv', ['aether_package.py', 'visible-decorations']), \
                patch.object(package, 'visible_decorations', side_effect=ValueError('drift')), \
                patch.object(sys, 'stdout', io.StringIO()) as output, \
                patch.object(sys, 'stderr', io.StringIO()), self.assertRaises(SystemExit) as error:
            package.main()
        self.assertNotEqual(error.exception.code, 0)
        self.assertEqual(output.getvalue(), '')


if __name__ == '__main__':
    unittest.main()
