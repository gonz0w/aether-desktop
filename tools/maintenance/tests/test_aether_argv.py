# SPDX-License-Identifier: GPL-2.0-or-later
"""Check the Desktop visible manager launch without executing a program."""
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import aether_package as package


ARGV = [
    '/usr/local/bin/fvwm3', '-d', ':0', '-c',
    'ModulePath /usr/local/libexec/fvwm3/1.1.6', '-c',
    'Style * TileCascadePlacement, ClickToFocus',
]
ARGV_TEXT = ('\n'.join(ARGV) + '\n').encode('ascii')
ARGV_SHA256 = '9e2e8466b558568a0f395e4d14405dd39a2040bcd3f61f0a446ceb9d86dc872a'


def record_bytes():
    """Use fixed wire offsets independent of the production packer."""
    record = bytearray(512)
    record[:8] = bytes.fromhex('0700 0300 b000 0100')
    record[16:30] = bytes.fromhex('0000 1500 1800 1b00 1e00 4800 4b00')
    record[56:62] = bytes.fromhex('7600 8100 9500')
    record[128:304] = (
        b'/usr/local/bin/fvwm3\0-d\0:0\0-c\0'
        b'ModulePath /usr/local/libexec/fvwm3/1.1.6\0-c\0'
        b'Style * TileCascadePlacement, ClickToFocus\0'
        b'DISPLAY=:0\0FVWM_USERDIR=/tmp/f\0FVWMMFL_SOCKET_PATH=/tmp/f\0')
    return bytes(record)


class VisibleArguments(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='aether-visible-argv-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.record = self.root / 'manager-arguments.bin'
        self.data = record_bytes()
        self.record.write_bytes(self.data)

    def verify(self):
        return package.verify_visible_argv(self.record)

    def reject(self, data):
        self.record.write_bytes(data)
        with self.assertRaises((ValueError, OSError)):
            self.verify()

    def cli(self):
        return ['aether_package.py', 'verify-visible-argv', '--record',
                str(self.record)]

    def test_slate_requires_explicit_profile_and_exact_padding(self):
        with self.assertRaises(ValueError):
            package.verify_visible_argv(self.record, slate=True)
        packed, _ = package.pack_visible_launch(package.visible_decorations()['argv'])
        self.reject(packed)
        result = package.verify_visible_argv(self.record, slate=True)
        self.assertEqual(result['record_sha256'],
                         '02251d9d6d192fb26e8d6c2e958aa108ad5b6f3b33cdc94ac597d10e47cf6fa5')
        self.record.write_bytes(packed[:-1] + b'X')
        with self.assertRaises(ValueError):
            package.verify_visible_argv(self.record, slate=True)

    def test_exact_record_and_literal_arguments_without_execution(self):
        self.assertEqual(len(ARGV_TEXT), 118)
        self.assertEqual(hashlib.sha256(ARGV_TEXT).hexdigest(), ARGV_SHA256)
        artifact = Path(package.__file__).with_name('aether-visible-manager.argv')
        self.assertEqual(artifact.read_bytes(), ARGV_TEXT)
        self.assertEqual(len(self.data), 512)
        with patch.object(package.subprocess, 'run',
                          side_effect=AssertionError('no execution')):
            report = self.verify()
        self.assertEqual(report['schema'], 'aether-desktop-visible-argv-v1')
        self.assertIs(report['qualified'], False)
        self.assertEqual(report['argv'], ARGV)
        self.assertEqual(report['argv_sha256'], ARGV_SHA256)
        self.assertEqual(report['record_sha256'],
                         hashlib.sha256(self.data).hexdigest())

    def test_header_offsets_and_padding_must_match(self):
        # Include both halves of the counts, offsets and version fields,
        # unused table entries, the reserved header and trailing bytes.
        for offset in (0, 1, 2, 3, 4, 5, 6, 7, 8, 15, 16, 17, 18, 29,
                       30, 55, 56, 57, 60, 61, 62, 127, 304, 511):
            with self.subTest(offset=offset):
                changed = bytearray(self.data)
                changed[offset] ^= 1
                self.reject(changed)

    def test_every_argument_and_environment_string_must_match(self):
        # These offsets name the first byte of each string, including
        # the second -c and its complete literal FVWM style command.
        for offset in (0, 21, 24, 27, 30, 72, 75, 118, 129, 149):
            with self.subTest(string_offset=offset):
                changed = bytearray(self.data)
                changed[128 + offset] ^= 1
                self.reject(changed)
        for offset in (20, 23, 26, 29, 71, 74, 117, 128, 148, 175):
            with self.subTest(terminator_offset=offset):
                changed = bytearray(self.data)
                changed[128 + offset] = ord(' ')
                self.reject(changed)

    def test_missing_or_extra_bytes_are_rejected(self):
        for data in (b'', self.data[:128], self.data[:-1], self.data + b'\0'):
            with self.subTest(size=len(data)):
                self.reject(data)

    def test_headless_layout_is_not_the_visible_launch(self):
        changed = bytearray(512)
        changed[:8] = bytes.fromhex('0500 0300 8200 0100')
        changed[16:26] = bytes.fromhex('0000 1500 1800 1b00 1e00')
        changed[56:62] = bytes.fromhex('4800 5300 6700')
        changed[128:258] = (
            b'/usr/local/bin/fvwm3\0-d\0:0\0-c\0'
            b'ModulePath /usr/local/libexec/fvwm3/1.1.6\0'
            b'DISPLAY=:0\0FVWM_USERDIR=/tmp/f\0FVWMMFL_SOCKET_PATH=/tmp/f\0')
        self.reject(changed)

    def test_links_and_non_files_are_rejected(self):
        stored = self.root / 'stored-record'
        self.record.rename(stored)
        self.record.symlink_to(stored)
        with self.assertRaises((ValueError, OSError)):
            self.verify()
        self.record.unlink()
        os.link(stored, self.record)
        with self.assertRaises((ValueError, OSError)):
            self.verify()
        self.record.unlink()
        self.record.mkdir()
        with self.assertRaises((ValueError, OSError)):
            self.verify()

    def test_cli_prints_the_verification_report(self):
        with patch.object(sys, 'argv', self.cli()), patch.object(
                sys, 'stdout', io.StringIO()) as output:
            package.main()
        self.assertEqual(json.loads(output.getvalue()), self.verify())

    def test_cli_failure_has_no_report(self):
        self.record.write_bytes(self.data + b'extra')
        with patch.object(sys, 'argv', self.cli()), patch.object(
                sys, 'stdout', io.StringIO()) as output, patch.object(
                sys, 'stderr', io.StringIO()), self.assertRaises(SystemExit) as error:
            package.main()
        self.assertNotEqual(error.exception.code, 0)
        self.assertEqual(output.getvalue(), '')


if __name__ == '__main__':
    unittest.main()
