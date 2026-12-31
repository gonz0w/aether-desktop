#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Check fixture identity and receipt failure handling without an X server."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent / "live_x"))
import compatibility_live as driver


class Corpus(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.inputs = shutil.copytree(driver.FIXTURES, self.root / "fixtures")
        self.stage = self.root / "stage"
        self.stage.mkdir()
        self.options = SimpleNamespace(artifacts_dir=self.root / "artifacts",
            display=None, fvwm=self.root / "manager", mfl=self.root / "mfl",
            module_probe=self.root / "probe")
        for name in ("fvwm", "mfl", "module_probe"):
            getattr(self.options, name).write_text(name)
        self.options.artifacts_dir.mkdir()
        self.receipt = self.options.artifacts_dir / "evidence.json"
        self.receipt.write_text('{"status":"passed"}')

    def test_exact_bytes_and_names(self):
        driver.stage(self.inputs, self.stage)
        self.assertEqual({p.name: driver.digest(p) for p in self.stage.iterdir()},
                         driver.FROZEN)

    def test_mutation(self):
        (self.inputs / "nested config.fvwm").write_text("Echo changed")
        with self.assertRaisesRegex(ValueError, "configuration changed"):
            driver.stage(self.inputs, self.stage)

    def test_membership(self):
        extra = self.inputs / "extra.fvwm"
        extra.touch()
        with self.assertRaisesRegex(ValueError, "membership"):
            driver.stage(self.inputs, self.stage)
        extra.unlink()
        (self.inputs / "theme.fvwm").unlink()
        with self.assertRaisesRegex(ValueError, "membership"):
            driver.stage(self.inputs, self.stage)

    def test_link_substitution(self):
        target = self.inputs / "theme.fvwm"
        target.unlink()
        target.symlink_to(driver.FIXTURES / target.name)
        with self.assertRaisesRegex(ValueError, "regular"):
            driver.stage(self.inputs, self.stage)

    def test_setup_failure_supersedes_success(self):
        self.options.mfl.unlink()
        with self.assertRaises(FileNotFoundError):
            driver.run(self.options)
        self.assertEqual(json.loads(self.receipt.read_text())["status"], "incomplete")

    def test_staged_configuration_changed(self):
        def change(options, runtime, evidence, artifact):
            (runtime.root / "nested config.fvwm").write_text("Echo changed")

        with patch.object(driver, "exercise", change):
            with self.assertRaisesRegex(ValueError, "configuration changed"):
                driver.run(self.options)
        result = json.loads(self.receipt.read_text())
        self.assertEqual(result["status"], "incomplete")
        self.assertNotEqual(result["final_configuration_sha256"], driver.FROZEN)

    def test_staged_configuration_replaced_by_link(self):
        def replace(options, runtime, evidence, artifact):
            path = runtime.root / "pipe config.fvwm"
            path.unlink()
            path.symlink_to(driver.FIXTURES / path.name)

        with patch.object(driver, "exercise", replace):
            with self.assertRaisesRegex(ValueError, "regular"):
                driver.run(self.options)
        self.assertEqual(json.loads(self.receipt.read_text())["status"], "incomplete")

    def test_staged_configuration_removed(self):
        def remove(options, runtime, evidence, artifact):
            (runtime.root / "theme.fvwm").unlink()

        with patch.object(driver, "exercise", remove):
            with self.assertRaisesRegex(ValueError, "regular"):
                driver.run(self.options)
        self.assertEqual(json.loads(self.receipt.read_text())["status"], "incomplete")

    def test_unchanged_staged_configuration(self):
        with patch.object(driver, "exercise"), patch("builtins.print"):
            driver.run(self.options)
        result = json.loads(self.receipt.read_text())
        self.assertEqual(result["status"], "passed")
        self.assertEqual(result["final_configuration_sha256"], driver.FROZEN)
        self.assertFalse(result["installed_qualified"])

    def test_module_changed(self):
        def change(options, runtime, evidence, artifact):
            self.assertEqual((runtime.root / "module-fd-probe").resolve(),
                             options.module_probe.resolve())
            options.module_probe.write_text("replacement")
        with patch.object(driver, "exercise", change):
            with self.assertRaisesRegex(ValueError, "inputs changed"):
                driver.run(self.options)
        result = json.loads(self.receipt.read_text())
        self.assertEqual(result["status"], "incomplete")
        self.assertFalse(result["installed_qualified"])
        self.assertEqual(result["configuration_sha256"], driver.FROZEN)

    def test_teardown_failure_supersedes_success(self):
        original = driver.HarnessRuntime.close

        def fail(runtime):
            original(runtime)
            raise RuntimeError("failed teardown")

        with patch.object(driver, "exercise"), patch.object(
                driver.HarnessRuntime, "close", fail):
            with self.assertRaisesRegex(RuntimeError, "failed teardown"):
                driver.run(self.options)
        self.assertEqual(json.loads(self.receipt.read_text())["status"], "incomplete")


if __name__ == "__main__":
    unittest.main()
