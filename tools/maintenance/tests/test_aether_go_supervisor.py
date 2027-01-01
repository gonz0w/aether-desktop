# SPDX-License-Identifier: GPL-2.0-or-later
"""Offline controls for the status supervisor handoff."""
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import aether_go_supervisor as pair


class Supervisor(unittest.TestCase):
    def test_read_back(self):
        data = struct.pack('<8sII', b'AENFD001', 2, 3) + bytes(range(32)) + b'goabc'
        pair.verify(data, b'go', b'abc')
        for index in range(len(data)):
            bad = bytearray(data)
            bad[index] ^= 1
            with self.subTest(index=index), self.assertRaises(ValueError):
                pair.verify(bad, b'go', b'abc')
        for bad in (data[:-1], data + b'x'):
            with self.assertRaises(ValueError):
                pair.verify(bad, b'go', b'abc')

    def test_supervisor_size(self):
        for n in (0, 4097):
            data = struct.pack('<8sII', b'AENFD001', 2, n) + bytes(range(32)) + b'go' + bytes(n)
            with self.assertRaisesRegex(ValueError, 'size'):
                pair.verify(data, b'go', bytes(n))

    def test_wrong_worker_stops_before_compile(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'aether.elf').write_bytes(b'foreign')
            with self.assertRaisesRegex(ValueError, 'unexpected input'):
                pair.build(root, root, root, root)
            self.assertEqual(list(root.iterdir()), [root / 'aether.elf'])
