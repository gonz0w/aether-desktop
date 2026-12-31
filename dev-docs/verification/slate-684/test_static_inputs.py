# SPDX-License-Identifier: GPL-2.0-or-later
"""Host controls for the #684 comparison, without a target SDK."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from static_inputs import definitions, file_identity, matches, pinned, source_archive


class InputTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.build = self.root / 'build'
        self.build.mkdir()
        self.path = self.build / 'source'
        self.path.write_bytes(b'original')
        self.expected = file_identity(self.path)

    def test_same_size_change(self):
        self.path.write_bytes(b'modified')
        with self.assertRaisesRegex(ValueError, 'changed input'):
            pinned(self.path, self.expected)

    def test_missing_source(self):
        with self.assertRaises(FileNotFoundError):
            source_archive(self.build, self.build / 'missing', self.expected)

    def test_shared_source_only(self):
        alias = self.build / 'alias'
        alias.symlink_to(self.path)
        self.assertEqual(source_archive(self.build, alias, self.expected), self.expected)
        with self.assertRaisesRegex(ValueError, 'regular file'):
            pinned(alias, self.expected)

    def test_alias_outside_build(self):
        outside = self.path.rename(self.root / 'copy')
        self.path.symlink_to(outside)
        with self.assertRaisesRegex(ValueError, 'outside build'):
            source_archive(self.build, self.path, self.expected)

    @patch('static_inputs.subprocess.run')
    def test_text_only(self, run):
        run.return_value.stderr = ''
        run.return_value.stdout = 'foo.o:\nbar T 0 1\nweak W 0 2\nobj D 0 3\n'
        self.assertEqual(definitions('nm', self.path), {'bar'})
        run.return_value.stdout = 'foo.o:\n'
        with self.assertRaisesRegex(ValueError, 'no external text'):
            definitions('nm', self.path)

    def test_exclude_shared_names(self):
        self.assertEqual(matches({'a': {'one', 'both'}, 'b': {'both'}},
                                 {'wm': {'one', 'both'}, 'mfl': {'both'}}),
                         {'a': {'wm': 1, 'mfl': 0}, 'b': {'wm': 0, 'mfl': 0}})


if __name__ == '__main__':
    unittest.main()
