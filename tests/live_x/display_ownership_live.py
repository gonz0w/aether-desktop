#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.

"""Check overlapping owned X servers and independent teardown."""

import argparse
import json
from pathlib import Path
import shutil
import time

from geometry_transition_live import Client
from live_x_harness import HarnessRuntime, start_display_server


def run(artifact):
    artifact.mkdir(parents=True, exist_ok=True)
    runtimes = [HarnessRuntime(prefix="fvwm-display-owner-") for _ in range(2)]
    displays = []
    evidence = {}
    try:
        for index in range(3):
            runtime = runtimes[0 if index < 2 else 1]
            server, display = start_display_server(
                runtime, "Xvfb", ["Xvfb", "-screen", "0", "80x60x24", "-noreset"],
                "server-" + str(index) + ".log", time.monotonic() + 10)
            assert display not in [entry["display"] for entry in displays]
            client = Client(display)
            client.close()
            displays.append({"display": display, "pid": server.process.pid})
        evidence["three_independent_overlapping_displays"] = "passed"
        for log in runtimes[0].root.glob("*.log"):
            shutil.copy2(log, artifact / ("0-" + log.name))
        runtimes[0].close()
        client = Client(displays[2]["display"])
        client.close()
        evidence["other_runtime_survives_owned_teardown"] = "passed"
    finally:
        for index, runtime in enumerate(runtimes):
            for log in runtime.root.glob("*.log"):
                shutil.copy2(log, artifact / (str(index) + "-" + log.name))
            runtime.close()
        (artifact / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n")
        (artifact / "display-identities.json").write_text(json.dumps(displays, indent=2) + "\n")
    print(json.dumps(evidence))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifacts-dir", type=Path, required=True)
    run(parser.parse_args().artifacts_dir.resolve())
