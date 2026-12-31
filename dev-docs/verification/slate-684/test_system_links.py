# SPDX-License-Identifier: GPL-2.0-or-later
"""Check trace accounting without invoking the cross toolchain."""
from pathlib import Path
import unittest

from system_links import member_count


class TraceTests(unittest.TestCase):
    archive = Path('sdk/libpng16.a')

    def test_only_primary(self):
        trace = 'sdk/libpng16.a(b.o)\nsdk/libz.a(c.o)\nsdk/libpng16.a(a.o)'
        self.assertEqual(member_count(trace, self.archive, ['a.o', 'b.o']), 2)

    def test_multiplicity(self):
        line = 'sdk/libpng16.a(a.o)\n'
        self.assertEqual(member_count(line * 2, self.archive, ['a.o', 'a.o']), 2)
        for names in ([], ['a.o'], ['a.o', 'b.o'], ['a.o'] * 3):
            with self.subTest(names=names), self.assertRaises(ValueError):
                member_count(line * 2, self.archive, names)

    def test_missing_primary(self):
        for trace in ('', 'other/libpng16.a(a.o)', 'sdk/libpng16.a(a.o'):
            with self.subTest(trace=trace), self.assertRaises(ValueError):
                member_count(trace, self.archive, ['a.o'])
