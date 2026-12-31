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
import aether_fontconfig


class DependencyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_source_pin_before_extraction(self):
        with patch.object(deps.tarfile, 'open') as archive:
            for name in deps.SOURCES | deps.DESKTOP_SOURCES:
                (self.root / name).write_bytes(b'wrong source')
                with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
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
        deps.check_link(elf, symbols + '\n      U _DYNAMIC', size=deps.APPLICATION_BYTES)
        with self.assertRaisesRegex(ValueError, 'file limit'):
            deps.check_link(elf, symbols, size=deps.APPLICATION_BYTES + 1)
        for bad in [elf + ' INTERP ', elf + ' (NEEDED)', elf.replace('EXEC', 'DYN'),
                    elf.replace('TLS', 'LOAD'), elf.replace('no relocations', 'relocations'),
                    elf.replace('X86-64', 'AArch64')]:
            with self.assertRaises(ValueError):
                deps.check_link(bad, symbols, size=1024)
        with self.assertRaises(ValueError):
            deps.check_link(elf, symbols + '\n      U unexpected', size=1024)
        with self.assertRaises(ValueError):
            deps.check_link(elf, symbols.replace(' T image_png_decode', ' U image_png_decode'),
                            size=1024)

    def test_pkg_config(self):
        lib = self.root / 'usr/lib'
        lib.mkdir(parents=True)
        deps.pkg_config(lib)
        text = (lib / 'pkgconfig/freetype2.pc').read_text()
        self.assertIn('Requires.private: libpng zlib', text)
        self.assertIn('prefix=/usr\n', text)
        self.assertNotIn(str(self.root), text)
        self.assertEqual(sorted(p.stem for p in (lib / 'pkgconfig').glob('*.pc')),
                         ['freetype2', 'libpng', 'zlib'])

    def test_desktop_pkg_config(self):
        deps.pkg_config(self.root, desktop=True)
        pc = self.root / 'pkgconfig'
        for name, link, requires in [('libevent', 'event', ''), ('expat', 'expat', ''),
                                     ('fontconfig', 'fontconfig', 'freetype2 expat')]:
            text = (pc / (name + '.pc')).read_text()
            self.assertIn('Requires.private: ' + requires + '\n', text)
            self.assertIn('Libs: -L${libdir} -l' + link + '\n', text)
            self.assertNotIn(str(self.root), text)

    def test_desktop_link_providers(self):
        elf = ('Type: EXEC\nMachine: X86-64\n TLS 0x1000\n'
               'There are no relocations in this file.\n')
        for required, provider in [(deps.EVENT_SYMBOLS, 'evconnlistener_new'),
                                   (deps.FONT_SYMBOLS, 'XML_ParserCreate'),
                                   (deps.FONT_SYMBOLS, 'FT_Init_FreeType')]:
            symbols = '\n'.join('0000 T ' + n for n in required)
            deps.check_link(elf, symbols, required, size=1024)
            with self.assertRaisesRegex(ValueError, provider):
                deps.check_link(elf, symbols.replace(' T ' + provider, ' t ' + provider),
                                required, size=1024)

    def test_event_target_features(self):
        include = self.root / 'include'
        include.mkdir()
        archives = {}

        def capture(name, files, *flags):
            archives[name] = {p.name for p in files}

        deps.build_event(self.root, include, capture)
        self.assertTrue({'poll.c', 'select.c', 'signal.c'} <= archives['libevent.a'])
        config = (include / 'event2/event-config.h').read_text()
        for capability in ('HAVE_POLL', 'HAVE_SELECT', 'HAVE_SYS_UN_H',
                           'DISABLE_THREAD_SUPPORT'):
            self.assertIn('#define EVENT__' + capability + ' 1\n', config)
        self.assertNotIn('HAVE_EPOLL', config)
        self.assertFalse((include / 'evconfig-private.h').exists())

    def font_template(self):
        public = self.root / 'fontconfig'
        public.mkdir()
        (public / 'fontconfig.h.in').write_text('@CACHE_VERSION@')
        (self.root / 'src').mkdir()
        (self.root / 'src/fcstdint.h.in').write_text('#include <stdint.h>\n')
        (self.root / 'fonts.dtd').write_text('DTD')
        template = self.root / 'fonts.conf.in'
        template.write_text("""<fontconfig>
@FC_DEFAULT_FONTS@
@FC_FONTPATH@
<dir prefix="xdg">fonts</dir>
<dir>~/.fonts</dir>
<include ignore_missing="yes">@CONFIGDIR@</include>
<cachedir>@FC_CACHEDIR@</cachedir>
<cachedir prefix="xdg">fontconfig</cachedir>
<cachedir>~/.fontconfig</cachedir>
</fontconfig>""")
        return template

    def test_font_templates_use_guest_paths(self):
        template = self.font_template()
        public = self.root / 'fontconfig'
        out = self.root / 'sysroot'
        aether_fontconfig.configure(self.root, out)
        self.assertEqual((public / 'fontconfig.h').read_text(), '12')
        fonts = (out / 'etc/fonts/fonts.conf').read_text()
        self.assertIn('<dir>/usr/share/fonts</dir>', fonts)
        self.assertIn('<cachedir>/var/cache/fontconfig</cachedir>', fonts)
        self.assertIn('/etc/fonts/conf.d</include>', fonts)
        self.assertNotIn(str(self.root), fonts)
        template.write_text('@UNKNOWN_FIELD@')
        with self.assertRaisesRegex(ValueError, 'unresolved'):
            aether_fontconfig.configure(self.root, self.root / 'bad')

    def test_font_template_rejects_path_drift_before_staging(self):
        template = self.font_template()
        original = template.read_text()
        for index, (before, after) in enumerate([
                ('</fontconfig>', ''),
                ('@FC_FONTPATH@', '<dir>/opt/homebrew/share/fonts</dir>'),
                ('@FC_DEFAULT_FONTS@', ''),
                ('<cachedir>@FC_CACHEDIR@</cachedir>\n'
                 '<cachedir prefix="xdg">fontconfig</cachedir>',
                 '<cachedir prefix="xdg">fontconfig</cachedir>\n'
                 '<cachedir>@FC_CACHEDIR@</cachedir>'),
                ('@FC_DEFAULT_FONTS@', '<config>@FC_DEFAULT_FONTS@</config>'),
                ('prefix="xdg"', 'prefix="relative"'),
                ('ignore_missing="yes"', 'ignore_missing="no"'),
                ('@CONFIGDIR@', '/tmp/conf.d'),
                ('@FC_CACHEDIR@', '/tmp/cache'),
                ('~/.fontconfig', '~/.fonts'),
                ('@FC_FONTPATH@', '<cache>/tmp/cache</cache>'),
                ('@FC_FONTPATH@', '<reset-dirs/>'),
                ('@FC_FONTPATH@', '<remap-dir as-path="/x">/y</remap-dir>'),
        ]):
            with self.subTest(before=before, after=after):
                template.write_text(original.replace(before, after))
                out = self.root / str(index)
                with self.assertRaisesRegex(ValueError, 'fonts.conf'):
                    aether_fontconfig.configure(self.root, out)
                self.assertFalse((out / 'etc/fonts/fonts.conf').exists())
