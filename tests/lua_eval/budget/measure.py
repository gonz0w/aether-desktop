#!/usr/bin/env python3
# This program is free software under the GNU General Public License,
# version 2 or (at your option) any later version.
"""Sample live Linux processes running only the embedded budget workload."""

import hashlib
import json
from pathlib import Path
import resource
import signal
import statistics
import subprocess


def timeout(signum, frame):
    raise TimeoutError("worker did not finish")


def resident(pid):
    for line in Path(f"/proc/{pid}/smaps_rollup").read_text().splitlines():
        if line.startswith("Rss:"):
            _, size, unit = line.split()
            if unit == "kB" and int(size) > 0:
                return int(size)
    raise ValueError("missing resident memory")


def sample(name, phase, retire=False):
    with subprocess.Popen(["./" + name], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as worker:
        signal.alarm(3)
        try:
            readings = []
            for marker in ("ready", phase):
                if worker.stdout.readline(64) != (marker + "\n").encode():
                    raise ValueError(f"{name}: expected {marker}")
                readings.append(resident(worker.pid))
                if retire and marker == "allocated":
                    # Exercise disposal at a known boundary, not a hard cap.
                    worker.kill()
                    if worker.wait() != -signal.SIGKILL:
                        raise ValueError("worker was not terminated")
                    return readings
                worker.stdin.write(b"\n")
                worker.stdin.flush()
            expected = f"ok:cpu:{phase}:recovered\n".encode()
            if worker.stdout.read(64) != expected or worker.wait() != 0:
                raise ValueError(f"{name}: recovery failed")
            return readings
        finally:
            signal.alarm(0)
            if worker.poll() is None:
                worker.kill()
                worker.wait()


def main():
    resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
    resource.setrlimit(resource.RLIMIT_CPU, (5, 5))
    signal.signal(signal.SIGALRM, timeout)
    files = ["budget.lua", "measure.py", "official.c", "shopify.go",
             "official", "shopify"]
    result = {"sha256": {f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
                         for f in files}}
    probes = [("official", "denied"), ("shopify", "allocated")]
    result["retired_shopify_kib"] = sample("shopify", "allocated", True)
    for name, phase in probes:
        result[name] = {"columns_kib": ["ready", phase], "samples": []}
    for i in range(5):
        for name, phase in (probes if i % 2 == 0 else reversed(probes)):
            result[name]["samples"].append(sample(name, phase))
    for name, _ in probes:
        rows = result[name]["samples"]
        result[name]["median_kib"] = list(map(statistics.median, zip(*rows)))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
