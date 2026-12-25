# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Exercise Meson's target selection without an OS toolchain or guest."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(shutil.which('meson'), 'Meson is required')
class PlatformScopeTests(unittest.TestCase):
    def check_target(self, system, cpu, role):
        text = (Path(__file__).resolve().parents[3] / 'meson.build').read_text()
        start = text.index('host = host_machine.system()')
        end = text.index('add_project_arguments(', start)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'meson.build').write_text(
                "project('target-check')\n" + text[start:end] +
                "message(platform_role)\n")
            cross = root / 'target.ini'
            cross.write_text(
                f"[host_machine]\nsystem = '{system}'\ncpu_family = '{cpu}'\n"
                f"cpu = '{cpu}'\nendian = 'little'\n")
            result = subprocess.run(
                ['meson', 'setup', 'build', '--cross-file', str(cross)],
                cwd=root, text=True, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, timeout=30)
            if role:
                self.assertEqual(result.returncode, 0, result.stdout)
                self.assertIn('Message: ' + role, result.stdout)
            else:
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertIn('Select x86_64 Aether', result.stdout)

    def test_production(self):
        self.check_target('aether', 'x86_64', 'Production target')

    def test_linux_is_for_testing(self):
        self.check_target('linux', 'aarch64', 'Testing only')

    def test_wrong_architecture(self):
        self.check_target('aether', 'aarch64', None)

    def test_retired_system(self):
        self.check_target('freebsd', 'x86_64', None)
