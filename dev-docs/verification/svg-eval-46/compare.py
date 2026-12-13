# This program is free software. You can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 2 of the License, or
# (at your option) any later version.
"""Linux-only offline #46 fixture. Run in a fresh private directory."""

import gzip
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import statistics
import struct
import tempfile
import time
import zlib


def digest(data):
    return hashlib.sha256(data).hexdigest()


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data)))


def corpus():
    # The relative fixture has an opaque blue sibling and an absent control.
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(b"\0\0\0\xff")) + chunk(b"IEND", b""))
    with open("blue.png", "xb") as f:
        f.write(png)
    start = ('<svg xmlns="http://www.w3.org/2000/svg" '
             'xmlns:xlink="http://www.w3.org/1999/xlink" '
             'width="64" height="32" viewBox="0 0 64 32">')
    box = '<rect width="32" height="32" fill="red"'
    solid = box + '/>'
    image = '<image width="32" height="32" xlink:href="blue.png"/>'
    bodies = {
        "solid": solid,
        "alpha": box + ' opacity="0.5"/>',
        "gradient": ('<defs><linearGradient id="g"><stop stop-color="red"/>'
                     '<stop offset="1" stop-color="blue"/></linearGradient>'
                     '</defs><rect width="64" height="32" fill="url(#g)"/>'),
        "filter": ('<defs><filter id="f"><feOffset dx="12" dy="0"/>'
                   '</filter></defs>' + box + ' filter="url(#f)"/>'),
        "text": '<text x="2" y="23" font-family="DejaVu Sans" '
                'font-size="20">Fvwm</text>',
        "relative": image,
        "missing": image.replace("blue.png", "missing.png"),
    }
    for name, body in bodies.items():
        yield name, (start + body + "</svg>").encode(), "", 4, 0, 0
    raw = (start + solid + "</svg>").encode()
    yield "svgz", gzip.compress(raw, mtime=0), "", 4, 0, 0
    yield "scale125", raw, "", 5, 0, 0
    yield "scale200", raw, "", 8, 0, 0
    yield "square", raw, "", 4, 64, 64
    yield "mirror", raw, ":-64x32:", 4, 0, 0
    yield "rotate", raw, ":@90:", 4, 0, 0
    yield "malformed", b"incomplete", "", 4, 0, 0
    yield "oversize", raw, "", 4, 32769, 1


def timeout(*_):
    raise TimeoutError("worker timeout")


def measure(binary, path, args, data):
    # No shell or X server. Measure a fresh child with file-backed stdio.
    argv = ["./" + binary, "--stdio", path, *map(str, args)]
    with tempfile.TemporaryFile() as src, tempfile.TemporaryFile() as dst:
        src.write(data)
        src.seek(0)
        redirects = [(os.POSIX_SPAWN_DUP2, src.fileno(), 0),
                     (os.POSIX_SPAWN_DUP2, dst.fileno(), 1)]
        start = time.monotonic_ns()
        pid = os.posix_spawn(argv[0], argv, os.environ, file_actions=redirects)
        signal.alarm(5)
        try:
            _, status, usage = os.wait4(pid, 0)
        except TimeoutError:
            os.kill(pid, signal.SIGKILL)
            os.waitpid(pid, 0)
            raise
        finally:
            signal.alarm(0)
        elapsed = (time.monotonic_ns() - start) // 1000
        cpu = round((usage.ru_utime + usage.ru_stime) * 1_000_000)
        dst.seek(0)
        output = dst.read(1024 * 1024)
    code = os.waitstatus_to_exitcode(status)
    if code not in (0, 1, 2) or (code and output):
        raise ValueError((argv, code, len(output)))
    result = {"exit": code}
    if code == 0:
        magic, abi, w, h = struct.unpack("<4sIII", output[:16])
        if (magic, abi) != (b"FSVG", 257) or not (0 < w <= 128 and 0 < h <= 128):
            raise ValueError("invalid frame header")
        pixels = output[16:]
        if len(pixels) != 4 * w * h:
            raise ValueError("invalid payload size")
        result.update(size=[w, h], visible=sum(a > 0 for a in pixels[3::4]),
                      argb_sha256=digest(pixels))
    return result, output[16:], (elapsed, cpu, usage.ru_maxrss)


def run():
    if os.getuid() == 0 or not __debug__:
        raise RuntimeError("run unprivileged with assertions enabled")
    signal.signal(signal.SIGALRM, timeout)
    for key, cap in [(resource.RLIMIT_AS, 1 << 30), (resource.RLIMIT_FSIZE, 1 << 20),
                     (resource.RLIMIT_CORE, 0)]:
        resource.setrlimit(key, (cap, cap))
    names = ["reference", "candidate"]
    results = {}
    for name, data, opts, q, w, h in corpus():
        path = opts + str(Path("sample.svgz" if name == "svgz" else "sample.svg").absolute())
        samples = {key: [] for key in names}
        record = {"input_sha256": digest(data), "args": [opts, q, w, h]}
        frames = {}
        for trial in range(6):
            for key in (names if trial % 2 == 0 else names[::-1]):
                meta, pixels, costs = measure(key, path, [q, w, h], data)
                if trial == 0:
                    record[key] = meta
                    frames[key] = pixels
                elif record[key] != meta:
                    raise ValueError((name, key, "unstable output"))
                samples[key].append(costs)
        for key in names:
            record[key]["first"] = samples[key][0]
            record[key]["repeat_min_median_max"] = [
                [min(v), statistics.median(v), max(v)]
                for v in zip(*samples[key][1:])]
        if all(record[key]["exit"] == 0 for key in names):
            if record["reference"]["size"] == record["candidate"]["size"]:
                a, b = (frames[k] for k in names)
                record["different_pixels"] = sum(
                    a[i:i+4] != b[i:i+4] for i in range(0, len(a), 4))
        results[name] = record
        print(name, record["reference"]["exit"], record["candidate"]["exit"],
              record.get("different_pixels"), flush=True)
    with open("samples.json", "x") as f:
        json.dump(dict(metrics=["elapsed_us", "cpu_us", "maxrss_KiB"],
                       binaries={k: digest(Path(k).read_bytes()) for k in names},
                       blue_png=digest(Path("blue.png").read_bytes()),
                       cases=results), f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    run()
