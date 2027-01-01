#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Check Form receipts and shared text evidence without starting X."""
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent / "live_x"))
import form_bidi_live as driver


class ScrollEvidence(unittest.TestCase):
    def field(self, caret, script=False, text=30):
        rows = [[0] * 80 for _ in range(20)]
        for y in range(5, 12):
            rows[y][text:text+3] = [1] * 3
        if script:
            for dy in range(3):
                rows[13+dy][caret-dy] = rows[13+dy][caret+dy] = 1
        else:
            for y in range(3, 17):
                rows[y][caret-1] = 1
        return rows

    def test_caret_motion_alone_is_not_scrolling(self):
        for script in (False, True):
            with self.subTest(script=script):
                before, after = self.field(5, script), self.field(70, script)
                self.assertNotEqual(before, after)
                after[1][32] = 1  # Border repaint is not text movement either.
                with self.assertRaisesRegex(ValueError, "unchanged"):
                    driver.scroll_columns(before, after, 5, 70)

    def test_count_changed_text_columns_once(self):
        for script in (False, True):
            before, after = self.field(5, script), self.field(70, script, 42)
            self.assertEqual(driver.scroll_columns(before, after, 5, 70), 6)

    def test_refuse_resize_and_marker_inside_sample(self):
        before, after = self.field(5), self.field(70, text=42)
        for rows in (after[:-1], [row[:-1] for row in after]):
            with self.assertRaisesRegex(ValueError, "dimensions"):
                driver.scroll_columns(before, rows, 5, 70)
        for home, edge in ((18, 70), (5, 61), (70, 5)):
            with self.assertRaisesRegex(ValueError, "bracket"):
                driver.scroll_columns(before, after, home, edge)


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

    def run_module(self, code=0, change=False, alter=None):
        def exercise(args, out, evidence):
            evidence["module_exit"] = code
            if change:
                args.module.write_text("replacement")
            for name in ("rtl-left", "mixed-left", "field-home", "field-scrolled",
                         "long-scrolled"):
                path = out / (name + ".png")
                evidence["captures"].append(dict(name=path.name,
                    sha256=driver.capture(path, [[0xffffff]])))
            if alter:
                alter(path, evidence["captures"])

        with patch.object(driver, "exercise", exercise):
            driver.run(self.args)

    def test_failed_capture_checks_preserve_receipts(self):
        def link(path, rows):
            path.unlink()
            path.symlink_to(path.with_name("field-home.png"))

        changes = (lambda path, rows: path.unlink(),
                   lambda path, rows: path.write_bytes(b"changed"),
                   lambda path, rows: path.write_bytes(b""),
                   lambda path, rows: os.link(path, path.with_name("copy.png")),
                   lambda path, rows: rows.pop(),
                   lambda path, rows: rows.append(rows[0]), link)
        for alter in changes:
            with self.subTest(alter=alter), self.assertRaises((OSError, ValueError)):
                self.run_module(alter=alter)
        receipts = list(self.args.artifacts_parent.glob("run-*/evidence.json"))
        self.assertEqual(len(receipts), len(changes))
        for path in receipts:
            result = json.loads(path.read_text())
            self.assertEqual(result["status"], "failed")
            self.assertIn("error", result)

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
