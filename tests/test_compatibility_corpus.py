#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Check fixture identity and receipt failure handling without an X server."""
import json
from pathlib import Path
import shutil
import socket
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

    def observations(self):
        return {
            "read_piperead_order": list(driver.ORDER),
            "theme_reload_order": list(driver.ORDER),
            "descriptor_reports": {
                phase: {"read-fds.txt": "0", "pipe-fds.txt": "0"}
                for phase in ("read_piperead_order", "theme_reload_order")},
            "read_piperead_descriptors_not_inherited": "passed",
            "initial_frame_size": [206, 150],
            "reload_preserved_geometry": True,
            "function_order": ["compat-function-begin", "compat-function-end"],
            "resized_client": [280, 160],
            "theme_and_function_geometry": [120, 90, 286, 190],
            "mouse_binding": "compat-binding",
            "key_binding": "compat-binding",
            "server_generated_mouse_and_key_bindings": "passed",
            "themed_menu_popup_and_dismissal": "passed",
        }

    def test_no_observations_cannot_pass(self):
        with patch.object(driver, "exercise"), patch("builtins.print"):
            with self.assertRaisesRegex(ValueError, "observation"):
                driver.run(self.options)
        self.assertEqual(json.loads(self.receipt.read_text())["status"], "incomplete")

    def test_partial_or_wrong_observations(self):
        for name in self.observations():
            data = self.observations()
            del data[name]
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                driver.check_observations(data)
        for name, value in [
                ("theme_reload_order", driver.ORDER[::-1]),
                ("function_order", driver.FUNCTION_ORDER[::-1]),
                ("reload_preserved_geometry", 1),
                ("initial_frame_size", [206, 151]),
                ("resized_client", [280, 159]),
                ("key_binding", "different"),
                ("themed_menu_popup_and_dismissal", "failed")]:
            data = self.observations()
            data[name] = value
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                driver.check_observations(data)
        data = self.observations()
        data["descriptor_reports"]["theme_reload_order"]["pipe-fds.txt"] = "4"
        with self.assertRaisesRegex(ValueError, "descriptor_reports"):
            driver.check_observations(data)

    def test_descriptor_bytes(self):
        report = self.root / "report"
        report.write_bytes(b"0\n")
        self.assertEqual(driver.descriptor_report(report), "0")
        link = self.root / "link"
        link.symlink_to(report)
        with self.assertRaisesRegex(ValueError, "regular"):
            driver.descriptor_report(link)
        for raw in (b"", b"0", b" 0\n", b"0\r\n", b"0\n\n", b"1\n", b"0\n" * 100):
            report.write_bytes(raw)
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                driver.descriptor_report(report)

    def test_ordered_stream(self):
        begin, end = driver.FUNCTION_ORDER
        for messages in ([begin, end], [end, begin, end], [begin, begin, end],
                         [begin, "extra", end], ["compat-mouse-done", "compat-binding"]):
            client, peer = socket.socketpair()
            with self.subTest(messages=messages), client, peer:
                client.settimeout(1)
                connection = driver.Connection.__new__(driver.Connection)
                connection.socket = client
                connection.pending = b""
                for message in messages:
                    peer.sendall(b"{}\n" + json.dumps(
                        {"echo": {"message": message}}).encode() + b"\n")
                observed = []
                if messages == [begin, end]:
                    driver.expect_sequence(connection, driver.FUNCTION_ORDER, observed)
                    self.assertEqual(observed, messages)
                elif messages[0] == "compat-mouse-done":
                    with self.assertRaisesRegex(ValueError, "compat-binding"):
                        driver.binding_echo(connection, "mouse")
                else:
                    with self.assertRaises(ValueError):
                        driver.expect_sequence(connection, driver.FUNCTION_ORDER, observed)
                    self.assertEqual(observed, messages[:2 if messages[0] == begin else 1])

    def test_record_limit(self):
        records = iter([{}] * 256 + [{"echo": {"message": "late"}}])
        connection = SimpleNamespace(record=lambda: next(records))
        with self.assertRaisesRegex(TimeoutError, "late"):
            driver.expect_sequence(connection, ["late"], [])

    def test_binding_boundary(self):
        def echo(message):
            return json.dumps({"echo": {"message": message}}).encode() + b"\n"

        for duplicate in (True, False):
            client, peer = socket.socketpair()
            with self.subTest(duplicate=duplicate), client, peer:
                client.settimeout(1)
                peer.settimeout(1)
                connection = driver.Connection.__new__(driver.Connection)
                connection.socket = client
                connection.pending = b""
                binding = echo("compat-binding")
                peer.sendall(binding * (2 if duplicate else 1) + b"{}\n" +
                             echo("compat-mouse-done"))
                if duplicate:
                    with self.assertRaisesRegex(ValueError, "compat-mouse-done"):
                        driver.binding_echo(connection, "mouse")
                    continue
                for action in ("mouse", "key"):
                    if action == "key":
                        peer.sendall(binding + echo("compat-key-done"))
                    self.assertEqual(driver.binding_echo(connection, action),
                                     "compat-binding")
                    expected = f"Echo compat-{action}-done\n".encode()
                    self.assertEqual(peer.recv(len(expected), socket.MSG_WAITALL), expected)
                self.assertEqual(connection.pending, b"")

    def test_unchanged_staged_configuration(self):
        def complete(options, runtime, evidence, artifact):
            evidence.update(self.observations())
        with patch.object(driver, "exercise", complete), patch("builtins.print"):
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
