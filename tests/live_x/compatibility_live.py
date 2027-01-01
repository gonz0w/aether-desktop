#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.

"""Exercise FVWM themes, Read/PipeRead ordering, functions and real bindings."""

import argparse
import ctypes as C
import hashlib
import json
from pathlib import Path
import shutil
import time

from geometry_transition_live import Client, Pointer
from mfl_stream_live import Connection
from live_x_harness import HarnessRuntime, start_display_server, wait_for_predicate


FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "compat"
FROZEN = {
    "theme.fvwm": "4e17dba89c5c5822c57b9775e4c1d88e2d344682ddde68df68f395302323cd33",
    "nested config.fvwm": "d0bc81a562c38e65ce4907749ddaf3c03fd384a4ef9dcf409c1951449e7f8798",
    "pipe config.fvwm": "8f30fec898c92fa6e59f3af2d391fd8d70ffe3d35e054f4404de7fc40d56158c",
}
FUNCTION_ORDER = ["compat-function-begin", "compat-function-end"]
ORDER = ["compat-read-begin", "compat-nested-begin", "compat-nested-end",
         "compat-pipe-begin", "compat-pipe-end", "compat-read-end",
         "compat-read-return"]


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for data in iter(lambda: stream.read(65536), b""):
            result.update(data)
    return result.hexdigest()


def regular_configuration(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"expected regular configuration {path.name}")
    return path


def stage(fixtures, root):
    if {path.name for path in fixtures.iterdir()} != set(FROZEN):
        raise ValueError("configuration corpus membership changed")
    for name, expected in FROZEN.items():
        target = root / name
        shutil.copyfile(regular_configuration(fixtures / name), target)
        if digest(target) != expected:
            raise ValueError(f"configuration changed: {name}")


def inputs(options):
    return {name: digest(path) for name, path in (
        ("manager", options.fvwm), ("FvwmMFL", options.mfl),
        ("module-fd-probe", options.module_probe), ("driver", Path(__file__)))}


def check_observations(evidence):
    phases = ("read_piperead_order", "theme_reload_order")
    expected = {
        **{phase: ORDER for phase in phases},
        "descriptor_reports": {
            phase: {"read-fds.txt": "0", "pipe-fds.txt": "0"} for phase in phases},
        "read_piperead_descriptors_not_inherited": "passed",
        "initial_frame_size": [206, 150],
        "reload_preserved_geometry": True,
        "function_order": FUNCTION_ORDER,
        "resized_client": [280, 160],
        "theme_and_function_geometry": [120, 90, 286, 190],
        "mouse_binding": "compat-binding",
        "key_binding": "compat-binding",
        "server_generated_mouse_and_key_bindings": "passed",
        "themed_menu_popup_and_dismissal": "passed",
    }
    for name, value in expected.items():
        actual = evidence.get(name)
        if type(actual) is not type(value) or actual != value:
            raise ValueError(f"missing or incorrect observation {name}: {actual!r}")


def expect_sequence(connection, expected, observed):
    deadline = time.monotonic() + 5
    for _ in range(256):
        if time.monotonic() >= deadline:
            break
        record = connection.record()
        if "echo" not in record:
            continue
        message = record["echo"].get("message")
        wanted = expected[len(observed)]
        observed.append(message)
        if message != wanted:
            raise ValueError(f"expected {wanted}, got {message!r}")
        if len(observed) == len(expected):
            return
    raise TimeoutError(f"missing {expected[len(observed)]}")


def echo_marker(connection, marker):
    connection.send(f"Echo {marker}\n".encode())
    expect_sequence(connection, [marker], [])


def binding_echo(connection, action):
    # Both bindings emit the same text. Finish the current action's echo
    # stream before injecting the next one, rejecting any queued duplicate.
    expect_sequence(connection, ["compat-binding"], [])
    echo_marker(connection, f"compat-{action}-done")
    return "compat-binding"


def descriptor_report(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"expected regular report {path.name}")
    with path.open("rb") as stream:
        raw = stream.read(17)
    if raw != b"0\n":
        raise ValueError(f"unexpected descriptor report {path.name}: {raw!r}")
    return "0"


def run(options):
    artifact = options.artifacts_dir.resolve()
    artifact.mkdir(parents=True, exist_ok=True)
    receipt = artifact / "evidence.json"
    evidence = {"status": "incomplete", "installed_qualified": False,
                "display_source": "provided" if options.display else "Xvfb"}
    # Supersede an old success even if setup or teardown is interrupted.
    receipt.write_text(json.dumps(evidence) + "\n")
    try:
        if not __debug__:
            raise RuntimeError("the live X oracles require Python assertions")
        evidence["input_sha256"] = inputs(options)
        with HarnessRuntime(prefix="fvwm-compat-") as runtime:
            stage(FIXTURES, runtime.root)
            evidence["configuration_sha256"] = FROZEN
            # Resolve both configured names in a private module directory.
            # A different probe in the MFL directory must never shadow ours.
            for name, binary in (("FvwmMFL", options.mfl),
                                 ("module-fd-probe", options.module_probe)):
                (runtime.root / name).symlink_to(binary.resolve(strict=True))
            exercise(options, runtime, evidence, artifact)
            # The runtime removes the staged files on context exit.
            final = {name: digest(regular_configuration(runtime.root / name))
                     for name in FROZEN}
            evidence["final_configuration_sha256"] = final
            if final != FROZEN:
                raise ValueError("configuration changed during the exercise")
        evidence["final_input_sha256"] = inputs(options)
        if evidence["final_input_sha256"] != evidence["input_sha256"]:
            raise ValueError("compatibility inputs changed during the run")
        check_observations(evidence)
        evidence["status"] = "passed"
    except BaseException as error:
        evidence["error"] = repr(error)
        raise
    finally:
        receipt.write_text(json.dumps(evidence, indent=2) + "\n")
    print(json.dumps(evidence))


def exercise(options, runtime, evidence, artifact):
    client = connection = None
    try:
        display = options.display
        if display is None:
            _, display = start_display_server(
                runtime, "Xvfb", ["Xvfb", "-screen", "0", "800x600x24", "-noreset"],
                "xserver.log", time.monotonic() + 10)
        log = runtime.root / "core.log"
        process = runtime.start(
            "fvwm", [str(options.fvwm.resolve(strict=True)), "-d", display, "-v", "-o", str(log),
                     "-c", f"ModulePath {runtime.root}",
                     "-c", "AddToFunc StartFunction I Module FvwmMFL"],
            "fvwm.log", runtime.environment({
                "FVWMMFL_SOCKET_PATH": str(runtime.root),
                "FVWM_COMPAT_ROOT": str(runtime.root)}))
        endpoint = runtime.root / f"fvwm_mfl_{display.replace(':', '_')}.sock"
        wait_for_predicate("MFL endpoint", endpoint.exists,
                           time.monotonic() + 10, process=process)
        connection = Connection(endpoint)
        connection.record()
        connection.send(b"set echo\n")
        connection.echo("compat-ready")

        def load_theme(key):
            for name in ("read-fds.txt", "pipe-fds.txt"):
                (runtime.root / name).unlink(missing_ok=True)
            connection.send(f'Read "{runtime.root}/theme.fvwm"\n'.encode())
            connection.send(b"Echo compat-read-return\n")
            observed = []
            reports = {}
            evidence.setdefault("descriptor_reports", {})[key] = reports
            evidence[key] = observed
            expect_sequence(connection, ORDER, observed)
            for name in ("read-fds.txt", "pipe-fds.txt"):
                report = runtime.root / name
                wait_for_predicate("config module descriptor report",
                                   lambda: report.exists() and report.stat().st_size > 0,
                                   time.monotonic() + 5, process=process)
                reports[name] = descriptor_report(report)

        load_theme("read_piperead_order")
        client = Client(display)
        client.create()
        wait_for_predicate("themed frame", lambda: client.frame() is not None,
                           time.monotonic() + 5, process=process)
        frame = client.frame()

        def initial_size():
            size = client.geometry(frame)[2:]
            evidence["initial_frame_size"] = list(size)
            return size == (206, 150)

        wait_for_predicate("theme extents", initial_size,
                           time.monotonic() + 5, process=process)
        connection.send(f"WindowId {client.window} CompatResize\n".encode())
        evidence["function_order"] = []
        expect_sequence(connection, FUNCTION_ORDER, evidence["function_order"])

        def resized():
            size = client.geometry(client.window)[2:]
            geometry = client.geometry(frame)
            evidence["resized_client"] = list(size)
            evidence["theme_and_function_geometry"] = list(geometry)
            return size == (280, 160) and geometry == (120, 90, 286, 190)

        wait_for_predicate("complex function geometry", resized,
                           time.monotonic() + 5, process=process)
        before = tuple(evidence["theme_and_function_geometry"])
        load_theme("theme_reload_order")
        echo_marker(connection, "compat-reload-applied")
        wait_for_predicate("theme reload geometry",
                           lambda: client.geometry(frame) == before,
                           time.monotonic() + 5, process=process)
        evidence["reload_preserved_geometry"] = True

        pointer = Pointer(client)
        pointer.motion(10, 10)
        pointer.button(True)
        pointer.button(False)
        evidence["mouse_binding"] = binding_echo(connection, "mouse")
        client.x.XStringToKeysym.argtypes = [C.c_char_p]
        client.x.XStringToKeysym.restype = C.c_ulong
        client.x.XKeysymToKeycode.argtypes = [C.c_void_p, C.c_ulong]
        client.x.XKeysymToKeycode.restype = C.c_ubyte
        pointer.x.XTestFakeKeyEvent.argtypes = [C.c_void_p, C.c_uint,
                                                C.c_int, C.c_ulong]
        pointer.x.XTestFakeKeyEvent.restype = C.c_int
        def key(name):
            code = client.x.XKeysymToKeycode(
                client.display, client.x.XStringToKeysym(name))
            assert code != 0
            for pressed in (1, 0):
                assert pointer.x.XTestFakeKeyEvent(client.display, code, pressed, 0)
            client.x.XSync(client.display, 0)

        key(b"F8")
        evidence["key_binding"] = binding_echo(connection, "key")
        connection.send(b"Popup CompatMenu\n")
        wait_for_predicate("menu pointer grab", pointer.grabbed,
                           time.monotonic() + 5, process=process)
        key(b"Escape")
        wait_for_predicate("menu pointer release", lambda: not pointer.grabbed(),
                           time.monotonic() + 5, process=process)
        echo_marker(connection, "compat-final")
        evidence["themed_menu_popup_and_dismissal"] = "passed"
        evidence["server_generated_mouse_and_key_bindings"] = "passed"
        evidence["read_piperead_descriptors_not_inherited"] = "passed"
    finally:
        if connection is not None:
            connection.close()
        if client is not None:
            client.close()
        for log in runtime.root.glob("*.log"):
            shutil.copy2(log, artifact / log.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("fvwm", "mfl", "module-probe", "artifacts-dir"):
        parser.add_argument(f"--{name}", required=True, type=Path)
    parser.add_argument("--display")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
