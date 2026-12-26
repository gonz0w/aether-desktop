#!/usr/bin/env python3
# This program is free software under the GNU General Public License,
# version 2 or (at your option) any later version.
"""Measure the two fixed Linux probes in a disposable build directory."""

import hashlib
import json
import os
from pathlib import Path
import resource
import statistics
import subprocess
import time


def measure(name, expected):
    # One supervisor per sample keeps child accounting separate. The OS
    # high-water mark may include pre-exec pages. It is not a heap size.
    started = time.monotonic_ns()
    result = subprocess.run(['./' + name], stdin=subprocess.DEVNULL,
                            capture_output=True, timeout=3, check=True)
    elapsed = time.monotonic_ns() - started
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    if result.stdout != expected or result.stderr:
        raise ValueError('unexpected ' + name + ' result')
    return [elapsed // 1000, round((usage.ru_utime + usage.ru_stime) * 1e6),
            usage.ru_maxrss]


def sample(name, expected):
    reader, writer = os.pipe()
    pid = os.fork()
    if pid == 0:
        os.close(reader)
        try:
            row = measure(name, expected)
            os.write(writer, json.dumps(row).encode())
        finally:
            os.close(writer)
        os._exit(0)
    os.close(writer)
    with os.fdopen(reader) as stream:
        data = stream.read(256)
    _, status = os.waitpid(pid, 0)
    if status != 0:
        raise RuntimeError(name + ' probe failed')
    return json.loads(data)


def main():
    resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
    resource.setrlimit(resource.RLIMIT_CPU, (5, 5))
    probes = [('official', b'ok:coroutine\n'), ('shopify', b'ok:no-coroutine\n')]
    report = {'columns': ['wall_us', 'cpu_us', 'maxrss_kib'], 'inputs': {}}
    for filename in ['official', 'shopify', 'official.c', 'shopify.go', 'workload.lua']:
        report['inputs'][filename] = hashlib.sha256(Path(filename).read_bytes()).hexdigest()
    for name, expected in probes:
        report[name] = {'bytes': Path(name).stat().st_size,
                        'result': expected.decode().strip(), 'samples': []}
    for i in range(10):
        for name, expected in (probes if i % 2 == 0 else reversed(probes)):
            report[name]['samples'].append(sample(name, expected))
    for name, _ in probes:
        report[name]['median'] = list(map(statistics.median, zip(*report[name]['samples'])))
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
