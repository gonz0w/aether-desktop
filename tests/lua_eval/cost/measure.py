#!/usr/bin/env python3
# This program is free software under the GNU General Public License,
# version 2 or (at your option) any later version.
"""Compare fixed palette callbacks in isolated Linux child processes."""

import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import statistics
import subprocess
import time


def timeout(signum, frame):
    raise TimeoutError("palette comparison exceeded four seconds")


def cpu_us():
    # The supervisor launches one child at a time. Only reaped children
    # contribute here, so the difference covers one complete process.
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return round((usage.ru_utime + usage.ru_stime) * 1e6)


def ticks(pid):
    fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
    return int(fields[11]) + int(fields[12])  # utime, stime


def resident(pid):
    for line in Path(f"/proc/{pid}/smaps_rollup").read_text().splitlines():
        if line.startswith("Rss:"):
            _, size, unit = line.split()
            if unit == "kB" and int(size) > 0:
                return int(size)
    raise ValueError("missing resident memory")


def sample(name):
    before = cpu_us()
    started = time.monotonic_ns()
    with subprocess.Popen(["./" + name], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, bufsize=0) as worker:
        signal.alarm(4)
        try:
            if worker.stdout.readline(16) != b"ready\n":
                raise ValueError("first result failed")
            startup = time.monotonic_ns() - started
            ready = resident(worker.pid)
            initial = ticks(worker.pid)
            time.sleep(0.25)
            idle = ticks(worker.pid) - initial
            begin = time.monotonic_ns()
            worker.stdin.write(b"\n")
            if worker.stdout.readline(16) != b"done\n":
                raise ValueError("callback batch failed")
            batch = time.monotonic_ns() - begin
            final = resident(worker.pid)
            worker.stdin.write(b"\n")
            if worker.stdout.read(1) or worker.wait() != 0:
                raise ValueError("unexpected worker exit")
            return [startup, batch, cpu_us() - before, ready, final, idle]
        finally:
            signal.alarm(0)
            if worker.poll() is None:
                worker.kill()
                worker.wait()


def main():
    signal.signal(signal.SIGALRM, timeout)
    resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
    names = ["official", "shopify"]
    inputs = names + ["official.c", "shopify.go", "palette.lua", "measure.py"]
    report = {
        "sha256": {f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
                   for f in inputs},
        "ticks_per_second": os.sysconf("SC_CLK_TCK"),
        "columns": ["startup_ns", "batch_ns", "process_cpu_us",
                    "ready_kib", "done_kib", "idle_ticks"],
    }
    for name in names:
        report[name] = {"bytes": Path(name).stat().st_size, "samples": []}
    for i in range(10):
        for name in (names if i % 2 == 0 else reversed(names)):
            report[name]["samples"].append(sample(name))
    for name in names:
        rows = report[name]["samples"]
        report[name]["median"] = list(map(statistics.median, zip(*rows)))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
