# SPDX-License-Identifier: GPL-2.0-or-later
"""Offline controls for the Aether dependency overlay."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import aether_c_deps as deps


class DependencyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_source_pin_before_extraction(self):
        name = next(iter(deps.SOURCES))
        (self.root / name).write_bytes(b'wrong source')
        with patch.object(deps.tarfile, 'open') as archive:
            with self.assertRaisesRegex(ValueError, name):
                deps.unpack(self.root, name, self.root)
            archive.assert_not_called()

    def test_reject_ordinary_sysroot(self):
        (self.root / 'SHA256SUMS').write_text('not the SDK')
        with self.assertRaisesRegex(ValueError, 'SHA256SUMS'):
            deps.sdk_tools(self.root)

    def test_sdk_refuses_extra_or_replaced_headers(self):
        stage = self.root / 'stage/usr/include'
        stage.mkdir(parents=True)
        pin = hashlib.sha256(b'header').hexdigest()
        manifest = f'{pin}  stage/usr/include/stdio.h\n'.encode()
        (self.root / 'SHA256SUMS').write_bytes(manifest)
        header = stage / 'stdio.h'
        header.write_bytes(b'header')
        with patch.object(deps, 'SDK', hashlib.sha256(manifest).hexdigest()):
            extra = stage / 'extra.h'
            extra.write_bytes(b'unlisted')
            with self.assertRaisesRegex(ValueError, 'stage contents'):
                deps.sdk_tools(self.root)
            extra.unlink()
            header.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'stdio.h'):
                deps.sdk_tools(self.root)

    def test_bad_tool_or_header(self):
        path = self.root / 'file'
        path.write_bytes(b'original')
        pin = hashlib.sha256(b'original').hexdigest()
        deps.verify(path, pin)
        path.write_bytes(b'modified')
        with self.assertRaisesRegex(ValueError, 'file'):
            deps.verify(path, pin)

    def test_static_link_controls(self):
        elf = (' Type: EXEC (Executable file)\n Machine: Advanced Micro Devices X86-64\n'
               ' TLS 0x001000\nThere are no relocations in this file.\n')
        symbols = '\n'.join('0000 T ' + n for n in deps.REQUIRED_SYMBOLS)
        deps.check_link(elf, symbols + '\n      U _DYNAMIC')
        for bad in [elf + ' INTERP ', elf + ' (NEEDED)', elf.replace('EXEC', 'DYN'),
                    elf.replace('TLS', 'LOAD'), elf.replace('no relocations', 'relocations'),
                    elf.replace('X86-64', 'AArch64')]:
            with self.assertRaises(ValueError):
                deps.check_link(bad, symbols)
        with self.assertRaises(ValueError):
            deps.check_link(elf, symbols + '\n      U unexpected')
        with self.assertRaises(ValueError):
            deps.check_link(elf, symbols.replace(' T image_png_decode', ' U image_png_decode'))

    def test_pkg_config(self):
        lib = self.root / 'usr/lib'
        lib.mkdir(parents=True)
        deps.pkg_config(lib)
        text = (lib / 'pkgconfig/freetype2.pc').read_text()
        self.assertIn('Requires.private: libpng zlib', text)
        self.assertIn('prefix=/usr\n', text)
        self.assertNotIn(str(self.root), text)
