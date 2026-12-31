# SPDX-License-Identifier: GPL-2.0-or-later
"""Portable controls for the pinned desktop client SDK build."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import aether_clients as clients
from aether_xlib import stage_xlib_data


class ClientTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_overlay_hash_covers_real_tree(self):
        base = self.root / 'base'
        header = base / 'sysroot/usr/include/event.h'
        header.parent.mkdir(parents=True)
        header.write_bytes(b'original')
        inventory = {'sysroot/usr/include/event.h': clients.file_identity(header)}
        digest = hashlib.sha256(json.dumps(inventory, sort_keys=True).encode()).hexdigest()
        with patch.object(clients, 'OVERLAY', digest):
            clients.copy_overlay(base, self.root / 'copy')
            self.assertEqual((self.root / 'copy/sysroot/usr/include/event.h').read_bytes(),
                             b'original')
            header.write_bytes(b'replaced')
            (base / 'receipt.json').write_text(json.dumps({'files': {
                'sysroot/usr/include/event.h': clients.file_identity(header)}}))
            with self.assertRaisesRegex(ValueError, 'overlay'):
                clients.copy_overlay(base, self.root / 'bad')
            header.write_bytes(b'original')
            extra = header.with_name('extra.h')
            extra.write_bytes(b'host')
            with self.assertRaisesRegex(ValueError, 'overlay'):
                clients.copy_overlay(base, self.root / 'bad')
            extra.unlink()
            extra.symlink_to(header)
            with self.assertRaisesRegex(ValueError, 'entry'):
                clients.copy_overlay(base, self.root / 'bad')
        self.assertFalse((self.root / 'bad').exists())

    def test_recipe_rejected_before_execution(self):
        (self.root / 'build.py').write_text('raise RuntimeError()')
        run = Mock()
        with self.assertRaisesRegex(ValueError, 'build.py'):
            clients.build_xcb(self.root, self.root, self.root, self.root / 'scratch',
                              self.root / 'usr', run)
        run.assert_not_called()

    def test_client_archive_pins(self):
        for name in clients.SOURCES:
            (self.root / name).write_bytes(b'wrong')
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'archive'):
                clients.deps.unpack(self.root, name, self.root, clients.SOURCES)

    def test_static_metadata_closure(self):
        clients.deps.pkg_config(self.root, desktop=True)
        clients.client_metadata(self.root)
        pc = self.root / 'pkgconfig'
        closure = set()

        def visit(package):
            if package in closure:
                return
            closure.add(package)
            text = (pc / (package + '.pc')).read_text()
            self.assertNotIn(str(self.root), text)
            for line in text.splitlines():
                if line.startswith('Requires.private:'):
                    for dep in line.split()[1:]:
                        visit(dep)

        for name in ('xt', 'xft', 'xcursor', 'xrandr'):
            visit(name)
        self.assertEqual(closure, set('xt sm ice xtrans x11 xcb xau xft fontconfig '
                                      'expat freetype2 libpng zlib xcursor xfixes '
                                      'xrandr xrender xext'.split()))
        self.assertNotIn('-lxtrans', (pc / 'xtrans.pc').read_text())
        (pc / 'libevent.pc').unlink()
        with self.assertRaisesRegex(ValueError, 'libevent'):
            clients.client_metadata(self.root)

    def locale_source(self):
        src = self.root / 'src'
        (src / 'xcms').mkdir(parents=True)
        (src / 'XErrorDB').touch()
        (src / 'xcms/Xcms.txt').touch()
        nls = self.root / 'nls'
        (nls / 'C').mkdir(parents=True)
        (nls / 'C/XI18N_OBJS').touch()
        (nls / 'C/Compose.pre').write_bytes(b'XCOMM test\nXHASH \xff\n')
        (nls / 'locale.dir.pre').write_bytes(b'C/XLC_LOCALE:\tC\n')

        (nls / 'C/XLC_LOCALE.pre').write_bytes(b'locale data\n')
        (nls / 'compose.dir.pre').write_bytes(b'C/Compose:\tC\n')
        (nls / 'locale.alias.pre').write_bytes(b'POSIX:\tC\nlegacy\xff:\tC\n')
        return nls

    def stage_locale(self):
        def fake_cpp(args):
            self.assertIn('-nostdinc', args)
            args[-1].write_bytes(args[-3].read_bytes())

        stage_xlib_data(self.root, self.root / 'usr', 'clang', fake_cpp)

    def test_locale_data_keeps_legacy_bytes_and_both_lookup_formats(self):
        self.locale_source()
        self.stage_locale()
        data = self.root / 'usr/share/X11/locale'
        self.assertEqual((data / 'C/Compose').read_bytes(), b'# test\n# \xff\n')
        self.assertEqual((data / 'locale.dir').read_bytes(),
                         b'C/XLC_LOCALE\tC\nC/XLC_LOCALE:\tC\n')
        self.assertIn(b'legacy\xff:\tC\n', (data / 'locale.alias').read_bytes())

    def test_missing_locale_database(self):
        (self.locale_source() / 'C/XLC_LOCALE.pre').unlink()
        with self.assertRaisesRegex(ValueError, 'XLC_LOCALE'):
            self.stage_locale()

    def test_compose_include_uses_staged_path(self):
        nls = self.locale_source()
        (nls / 'C/Compose.pre').write_bytes(b'include "X11_LOCALEDATADIR/utf8/Compose"\n')
        with self.assertRaisesRegex(ValueError, 'utf8/Compose'):
            self.stage_locale()

    def test_compose_empty_placeholder_and_include(self):
        nls = self.locale_source()
        (nls / 'C/Compose.pre').write_bytes(b'include "X11_LOCALEDATADIR/utf8/Compose"\n')
        (nls / 'utf8').mkdir()
        (nls / 'utf8/XI18N_OBJS').touch()
        (nls / 'utf8/Compose.pre').touch()
        self.stage_locale()

    def test_unresolved_compose_include(self):
        (self.locale_source() / 'C/Compose.pre').write_bytes(b'include "/tmp/other/Compose"\n')
        with self.assertRaisesRegex(ValueError, 'include'):
            self.stage_locale()

    def test_invalid_lookup_path(self):
        (self.locale_source() / 'compose.dir.pre').write_bytes(b'../Compose:\tC\n')
        with self.assertRaisesRegex(ValueError, 'Compose'):
            self.stage_locale()

    def test_missing_alias_separator(self):
        (self.locale_source() / 'locale.alias.pre').write_bytes(b'POSIX\tC\n')
        with self.assertRaisesRegex(ValueError, 'locale.alias'):
            self.stage_locale()

    def test_compose_include_cycle(self):
        nls = self.locale_source()
        (nls / 'C/Compose.pre').write_bytes(b'include "X11_LOCALEDATADIR/C/Compose"\n')
        with self.assertRaisesRegex(ValueError, 'cycle'):
            self.stage_locale()

    def test_empty_indexed_locale_database(self):
        (self.locale_source() / 'C/XLC_LOCALE.pre').write_bytes(b'')
        with self.assertRaisesRegex(ValueError, 'empty locale database'):
            self.stage_locale()

    def test_locale_name_case_must_match_target(self):
        nls = self.locale_source()
        (nls / 'locale.dir.pre').write_bytes(b'c/XLC_LOCALE:\tC\n')
        with self.assertRaisesRegex(ValueError, 'XLC_LOCALE'):
            self.stage_locale()
