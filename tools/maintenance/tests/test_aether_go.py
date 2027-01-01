# SPDX-License-Identifier: GPL-2.0-or-later
"""Offline controls for the ordinary Desktop Go image."""
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import aether_go as native

SYMBOLS = '2034d0 16 D runtime.tlsInit\n2010c0 45 T _aether_start\n'
CODE = """TEXT _aether_start(SB)
CMPQ SP, $0x800c000
MOVL $0x1009e, AX
INT $0x81
CALL main.main(SB)
TEXT runtime.write1.abi0(SB)
MOVL $0x10001, AX
INT $0x81
TEXT runtime.exit.abi0(SB)
MOVL $0x100e7, AX
INT $0x81
TEXT runtime.memequal(SB)
TEXT aether/desktopstart.Request(SB)
TEXT aether/desktopstart.Recognize(SB)
TEXT main.exchange(SB)
CALL aether/desktopstart.Request(SB)
CALL aether/desktopstart.Recognize(SB)
TEXT main.main(SB)
CALL main.exchange(SB)
TEXT go:textfipsstart(SB)
INT $0x3
TEXT go:textfipsend(SB)
INT $0x3
"""


class NativeGo(unittest.TestCase):
    def test_ordinary_entry(self):
        self.assertEqual(native.inspect_image(SYMBOLS, CODE), (0x2034d0, 0x2010c0))
        for name in ('runtime.tlsInit', '_aether_start'):
            with self.assertRaisesRegex(ValueError, 'TLS'):
                native.inspect_image(SYMBOLS.replace(name, 'other'), CODE)

    def test_stream_is_separate(self):
        stream = CODE.replace('0x10001', '0x21001').replace(
            'TEXT aether/desktopstart.Request(SB)', '').replace(
            'CALL aether/desktopstart.Request(SB)', """CALL runtime.Receive(SB)
CALL runtime.Yield(SB)
CALL main.reply(SB)""").replace('TEXT go:textfipsstart(SB)', """TEXT main.reply(SB)
CALL runtime.Send(SB)
TEXT runtime.Send(SB)
CALL runtime.write1.abi0(SB)
TEXT runtime.Receive(SB)
CALL runtime.read1.abi0(SB)
TEXT runtime.Yield(SB)
CALL runtime.yield.abi0(SB)
TEXT runtime.read1.abi0(SB)
MOVL $0x21000, AX
INT $0x81
TEXT runtime.yield.abi0(SB)
MOVL $0x1fffe, AX
INT $0x81
TEXT go:textfipsstart(SB)""")
        self.assertEqual(native.inspect_image(SYMBOLS, stream, True), (0x2034d0, 0x2010c0))
        with self.assertRaises(ValueError):
            native.inspect_image(SYMBOLS, stream)
        for change in ('0x21000', '0x21001', '0x1fffe', 'CALL runtime.Send(SB)',
                       'CALL runtime.Yield(SB)', 'CALL runtime.Receive(SB)'):
            with self.subTest(change=change), self.assertRaises(ValueError):
                native.inspect_image(SYMBOLS, stream.replace(change, '0x10001'), True)

    def test_closed_call_set(self):
        for bad in ('TEXT extra(SB)', 'SYSCALL', 'CALL runtime.morestack(SB)',
                    'SUBQ $0x2000, SP', 'INT $0x81'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                native.inspect_image(SYMBOLS, CODE + bad)
        for instruction in ('MOVL $0x10001, AX', 'CALL main.exchange(SB)',
                            'CALL aether/desktopstart.Recognize(SB)'):
            with self.subTest(instruction=instruction), self.assertRaisesRegex(ValueError, 'missing'):
                native.inspect_image(SYMBOLS, CODE.replace(instruction, '') + instruction)

    def test_unpinned_inputs_never_run_or_publish(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            file = root / 'os/kernel/native_elf.zig'
            file.parent.mkdir(parents=True)
            file.write_text('different')
            args = ['build', '--aether', str(root / 'os'), '--sdk', 'absent',
                    '--output', str(root / 'out')]
            errors = io.StringIO()
            with patch.object(sys, 'argv', args), patch.object(sys, 'stderr', errors), \
                    patch.object(native, 'source_file', return_value=file), \
                    patch.object(native, 'build') as build, self.assertRaises(SystemExit):
                native.main()
            self.assertIn('unexpected Aether runtime', errors.getvalue())
            build.assert_not_called()
            self.assertEqual(list(root.iterdir()), [root / 'os'])
