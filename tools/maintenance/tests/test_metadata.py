# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Check the metadata installed for FVWM modules against native definitions."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ROOT
import generate


class MetadataTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='fvwm metadata ')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_protocol_generation_matches_known_wire_values(self):
        values = generate.constants((ROOT / 'libs/Module.h').read_text())
        self.assertEqual(values['MX_VISIBLE_ICON_NAME'], 0x80000002)
        self.assertEqual(values['MX_REPLY'], 0x80000400)
        self.assertEqual(values['HEADER_SIZE'], 4)
        self.assertEqual(values['RESPONSE_UNLOCK'], 'NOP UNLOCK')
        self.assertEqual(values['MX_PROPERTY_CHANGE_BACKGROUND'], 1)
        for expression in ('__import__("os").system("false")', '1 << 100000', '-1', '1 / 0'):
            with self.assertRaises(ValueError):
                generate.integer(expression, {})

    def test_metadata_matches_committed_modules_and_current_version(self):
        for name in ('first', 'second'):
            generate.metadata(ROOT, self.root / name, 0)
        for name in ('Constants.pm', 'Commands.pm'):
            first = self.root / 'first' / name
            self.assertEqual(first.read_bytes(), (self.root / 'second' / name).read_bytes())
        self.assertIn("$VERS = '" + (ROOT / '.current-version').read_text().strip() + "';",
                      (self.root / 'first/Commands.pm').read_text())
        entries = json.loads((self.root / 'first/commands.json').read_text())
        catalog = ROOT / 'bin/FvwmPrompt/internal/commandmeta/commands.json'
        self.assertEqual(entries, json.loads(catalog.read_text()))
        by_name = {entry['name']: entry for entry in entries}
        self.assertEqual(by_name['Send_Launcher']['window'], 0)
        self.assertIn('#', by_name)
        self.assertIn('*', by_name)
        self.assertEqual(by_name['Move']['window'], 1)
        self.assertEqual(by_name['Move']['cursor'], 'MOVE')
        for name in ('Constants.pm', 'Commands.pm'):
            text = (self.root / 'first' / name).read_text()
            self.assertIn('use strict;', text)
            self.assertIn('use warnings;', text)
            self.assertIn('=head1 NAME', text)
            self.assertEqual((self.root / 'first' / name).read_bytes(),
                             (ROOT / 'perllib/FVWM' / name).read_bytes())

    @unittest.skipUnless(shutil.which('perl'), 'Perl syntax check requires Perl')
    def test_committed_perl_syntax(self):
        for name in ('Constants.pm', 'Commands.pm'):
            path = ROOT / 'perllib/FVWM' / name
            result = subprocess.run(['perl', '-c', str(path)], capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_metadata_refuses_incomplete_extended_mask(self):
        source_root = self.root / 'source'
        (source_root / 'libs').mkdir(parents=True)
        header = (ROOT / 'libs/Module.h').read_text()
        (source_root / 'libs/Module.h').write_text(
            header.replace('0x00000ffe', '0x0000001f'))
        with self.assertRaisesRegex(ValueError, 'named events'):
            generate.metadata(source_root, self.root / 'output', 0)
        self.assertFalse((self.root / 'output').exists())


if __name__ == '__main__':
    unittest.main()
