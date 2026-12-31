#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Check Form evidence without starting X or running the module."""
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent / "live_x"))
import form_bidi_live as driver


class FormEvidence(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.args = SimpleNamespace(module=root / "FvwmForm", artifacts_dir=None,
            artifacts_parent=root / "out", locale="C.UTF-8", font="fixed",
            foreground="white", background="black")
        self.args.module.write_text("fixture")
        limit = patch.object(driver.resource, "setrlimit")
        limit.start()
        self.addCleanup(limit.stop)

    def run_module(self, code=0, change=False):
        def exercise(args, out, evidence):
            evidence["module_exit"] = code
            if change:
                args.module.write_text("replacement")

        with patch.object(driver, "exercise", exercise):
            driver.run(self.args)

    def test_failed_attempt_survives_next_run(self):
        with self.assertRaisesRegex(RuntimeError, "exit cleanly"):
            self.run_module(1)
        self.run_module()
        results = [json.loads(path.read_text()) for path in
                   self.args.artifacts_parent.glob("run-*/evidence.json")]
        self.assertCountEqual([(r["status"], r["module_exit"]) for r in results],
                              [("failed", 1), ("passed", 0)])
        for result in results:
            self.assertEqual(result["module_sha256"], result["input_sha256"]["FvwmForm"])
            self.assertFalse(result["limits"]["installed_or_physical_qualified"])

    def test_changed_module(self):
        with self.assertRaisesRegex(ValueError, "binaries changed"):
            self.run_module(change=True)
        receipt, = self.args.artifacts_parent.glob("run-*/evidence.json")
        result = json.loads(receipt.read_text())
        self.assertEqual(result["status"], "failed")
        self.assertNotEqual(result["input_sha256"], result["final_input_sha256"])

    def test_manual_path_must_be_fresh(self):
        self.args.artifacts_dir = self.args.artifacts_parent
        self.run_module()
        path = self.args.artifacts_dir / "evidence.json"
        saved = path.read_bytes()
        with self.assertRaises(FileExistsError):
            self.run_module()
        self.assertEqual(path.read_bytes(), saved)


if __name__ == "__main__":
    unittest.main()
