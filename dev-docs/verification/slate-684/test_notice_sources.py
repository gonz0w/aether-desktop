# SPDX-License-Identifier: GPL-2.0-or-later
"""Small controls for the #684 notice comparison."""
import hashlib
import io
from pathlib import Path
import tarfile
import tempfile
import unittest

from notice_sources import check_notice, members


class NoticeTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.path = Path(work.name) / 'input'

    def test_compare_each_copy(self):
        data = b'notice'
        pin = hashlib.sha256(data).hexdigest()
        self.path.write_bytes(data)
        check_notice(self.path, data, pin)
        with self.assertRaisesRegex(ValueError, 'source differs'):
            check_notice(self.path, b'Notice', pin)
        self.path.write_bytes(b'Notice')
        with self.assertRaisesRegex(ValueError, 'changed input'):
            check_notice(self.path, data, pin)

    def archive(self, *kinds):
        with tarfile.open(self.path, 'w') as tar:
            for kind in kinds:
                entry = tarfile.TarInfo('LICENSE')
                entry.type = kind
                if kind == tarfile.REGTYPE:
                    entry.size = 3
                else:
                    entry.linkname = 'other'
                tar.addfile(entry, io.BytesIO(b'abc'))

    def test_exact_member(self):
        self.archive(tarfile.REGTYPE)
        self.assertEqual(members(self.path, {'LICENSE'}), {'LICENSE': b'abc'})
        with self.assertRaisesRegex(ValueError, 'missing'):
            members(self.path, {'LICENSE', 'COPYING'})

    def test_duplicate_member(self):
        self.archive(tarfile.REGTYPE, tarfile.REGTYPE)
        with self.assertRaisesRegex(ValueError, 'unexpected'):
            members(self.path, {'LICENSE'})

    def test_links(self):
        for kind in (tarfile.SYMTYPE, tarfile.LNKTYPE):
            with self.subTest(kind=kind):
                self.archive(kind)
                with self.assertRaisesRegex(ValueError, 'unexpected'):
                    members(self.path, {'LICENSE'})


if __name__ == '__main__':
    unittest.main()
