# SPDX-License-Identifier: GPL-2.0-or-later
"""Offline controls for the #684 static dependency check."""
from pathlib import Path
import unittest

from static_closure import check_imports, ordered_flags


class ClosureTests(unittest.TestCase):
    records = {
        'consumer': {'archive': '/usr/lib/libC.a', 'requires_private': ['png']},
        'png': {'archive': '/usr/lib/libpng16.a', 'requires_private': ['z']},
        'z': {'archive': '/usr/lib/libz.a', 'requires_private': []},
        'headers': {'requires_private': []},
    }

    def order(self, flags, package='consumer'):
        return ordered_flags(package, self.records, Path('/sdk/lib'), flags.split())

    def test_transitive(self):
        self.assertEqual(self.order('-L/sdk/lib -lC -lpng16 -lz'),
                         ['consumer', 'png', 'z'])

    def test_header_only(self):
        self.assertEqual(self.order('', 'headers'), [])
        with self.assertRaises(ValueError):
            self.order('-L/sdk/lib -lz', 'headers')

    def test_invalid_link_lines(self):
        for flags in ('', '-L/usr/lib -lC -lpng16 -lz', '-L/sdk/lib -lC -lpng16',
                      '-L/sdk/lib -lC -lpng16 -lz -lz', '-L/sdk/lib -lC -lz -lpng16',
                      '-L/sdk/lib -lpng16 -lC -lz', '-L/sdk/lib -lC -lpng16 -lz -lm'):
            with self.subTest(flags=flags), self.assertRaises(ValueError):
                self.order(flags)

    def test_external_imports(self):
        self.assertEqual(check_imports({'malloc'}, {'inflate'}), 1)
        with self.assertRaisesRegex(ValueError, 'inflate'):
            check_imports({'inflate', 'malloc'}, {'inflate'})
