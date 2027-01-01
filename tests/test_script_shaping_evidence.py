#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
"""Exercise Script receipt and launch boundaries without opening a display."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent / "live_x"))
import script_shaping_live as driver


class CoreFontCells(unittest.TestCase):
    def test_nonblank_distinct_cells(self):
        rows = [[0] * 48 for _ in range(23)]
        for x in (5, 12, 19):
            rows[10][x] = 0xffffff
        driver.check_core_cells(5, 23, rows)
        with self.assertRaisesRegex(ValueError, "six-pixel"):
            driver.check_core_cells(5, 41, rows)
        rows[10][19] = 0
        rows[16][17] = 0xffffff  # A caret is not glyph ink.
        with self.assertRaisesRegex(ValueError, "nonblank"):
            driver.check_core_cells(5, 23, rows)
        rows[10][17] = 0xffffff
        with self.assertRaisesRegex(ValueError, "distinct"):
            driver.check_core_cells(5, 23, rows)


class ScriptEvidence(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.args = SimpleNamespace(fvwm=root / "fvwm3", script=root / "FvwmScript",
            mfl=root / "other/FvwmMFL", artifacts_dir=root / "out",
            shaping=True, locale="C.UTF-8", font="fixed")
        self.args.mfl.parent.mkdir()
        for path in (self.args.fvwm, self.args.script, self.args.mfl):
            path.write_text(path.name)

    def receipt(self):
        path, = self.args.artifacts_dir.glob("run-*/evidence.json")
        return json.loads(path.read_text())

    def test_shadow_module_is_ignored(self):
        self.args.script.with_name("FvwmMFL").write_text("wrong module")

        def inspect(runtime, *args):
            modules = runtime.root / "modules"
            for binary in (self.args.script, self.args.mfl):
                self.assertTrue((modules / binary.name).samefile(binary))
            raise RuntimeError("stop before X")

        with patch.object(driver, "start_display_server", inspect):
            with self.assertRaisesRegex(RuntimeError, "stop before X"):
                driver.run(self.args)
        self.assertEqual(self.receipt()["status"], "failed")

    def test_missing_input(self):
        self.args.mfl.unlink()
        with self.assertRaises(FileNotFoundError):
            driver.run(self.args)
        self.assertIn("FvwmMFL", self.receipt()["error"])

    def test_optimized_python_refused_before_launch(self):
        args = self.args
        result = subprocess.run([sys.executable, "-OB", driver.__file__,
            "--fvwm", args.fvwm, "--script", args.script, "--mfl", args.mfl,
            "--artifacts-dir", args.artifacts_dir], capture_output=True, timeout=10)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("require Python assertions", self.receipt()["error"])

    def test_changed_binary(self):
        def change(args, out, evidence):
            evidence["unexpected_x_errors"] = []
            args.mfl.write_text("changed")

        with patch.object(driver, "exercise", change):
            with self.assertRaisesRegex(ValueError, "binaries changed"):
                driver.run(self.args)
        result = self.receipt()
        self.assertEqual(result["status"], "failed")
        self.assertNotEqual(result["input_sha256"], result["final_input_sha256"])

    def test_cleanup_failure_after_observations(self):
        def fail(args, out, evidence):
            evidence["keys"] = 10
            evidence["unexpected_x_errors"] = []
            raise RuntimeError("teardown failed")

        with patch.object(driver, "exercise", fail):
            with self.assertRaisesRegex(RuntimeError, "teardown failed"):
                driver.run(self.args)
        self.assertEqual(self.receipt()["status"], "failed")
        self.assertEqual(self.receipt()["keys"], 10)

    def test_late_x_error(self):
        def late(args, out, evidence):
            evidence["unexpected_x_errors"] = [(3, 15, 0, 1)]

        with patch.object(driver, "exercise", late):
            with self.assertRaisesRegex(RuntimeError, "unexpected X errors"):
                driver.run(self.args)
        self.assertEqual(self.receipt()["status"], "failed")

    def test_shaped_run_requires_mixed_captures(self):
        def incomplete(args, out, evidence):
            evidence["unexpected_x_errors"] = []
            self.captures(out, evidence, False)

        with patch.object(driver, "exercise", incomplete), self.assertRaisesRegex(
                ValueError, "capture set"):
            driver.run(self.args)
        self.assertEqual(self.receipt()["status"], "failed")

    def captures(self, out, evidence, shaped):
        names = ["selection-bcd", "long-home", "long-scrolled"]
        if shaped:
            names.extend(["rtl-left", "mixed-65361", "mixed-65363"])
        for name in names:
            path = out / (name + ".png")
            evidence["captures"].append(dict(name=path.name,
                sha256=driver.capture(path, [[0xffffff]])))

    def test_completed_legacy_run(self):
        self.args.shaping = False
        self.check_completed_run()

    def test_completed_run(self):
        self.check_completed_run()

    def check_completed_run(self):
        def complete(args, out, evidence):
            self.assertEqual(json.loads((out / "evidence.json").read_text())["status"],
                             "failed")
            evidence["unexpected_x_errors"] = []
            self.captures(out, evidence, args.shaping)

        with patch.object(driver, "exercise", complete):
            driver.run(self.args)
        result = self.receipt()
        self.assertEqual(result["status"], "passed")
        for name, path in (("fvwm3", self.args.fvwm), ("FvwmMFL", self.args.mfl),
                           ("FvwmScript", self.args.script)):
            self.assertEqual(result["input_sha256"][name],
                             hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(result["input_sha256"], result["final_input_sha256"])
        self.assertEqual(result["module_sha256"], result["input_sha256"]["FvwmScript"])
        self.assertFalse(result["limits"]["installed_or_physical_qualified"])


if __name__ == "__main__":
    unittest.main()
