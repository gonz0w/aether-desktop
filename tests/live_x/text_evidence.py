# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Record one Form or Script text exercise, including its teardown."""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import stat
import tempfile


ROOT = Path(__file__).resolve().parents[2]


def scroll_columns(before, after, home, edge):
    """Count changed interior columns between the two long-field carets."""
    height, width = len(before), len(before[0])
    if len(after) != height or any(len(row) != width for row in (*before, *after)):
        raise ValueError("long field changed dimensions")
    # These HEAD ... TAIL fixtures start and finish near opposite edges.
    # Keep the five-pixel Script V and Form's vertical stroke outside the
    # sampled middle half, even if the cursor moves without any scrolling.
    start, stop = width // 4, 3 * width // 4
    if home + 2 >= start or edge - 2 < stop:
        raise ValueError("long field carets do not bracket the sample")
    changed = sum(any(before[y][x] != after[y][x] for y in range(3, height - 3))
                  for x in range(start, stop))
    if not changed:
        raise ValueError("long field unchanged away from carets")
    return changed


def attempt(parent):
    parent.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix="run-", dir=parent))


def hashes(paths):
    return {name: hashlib.sha256(path.read_bytes()).hexdigest()
            for name, path in paths.items()}


def check_captures(out, records, expected):
    if len(records) != len(expected) or {r["name"] for r in records} != expected:
        raise ValueError("unexpected or incomplete text capture set")
    for row in records:
        path = out / row["name"]
        info = path.lstat()
        # The largest Form frame is 1200 x 900 with three bytes per pixel.
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or not 0 < info.st_size <= 4 * 1024 * 1024):
            raise ValueError(f"invalid text capture: {path.name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"text capture changed: {path.name}")


@contextmanager
def text_receipt(out, evidence, binaries, module, sources, expected_captures):
    receipt = out / "evidence.json"
    evidence["status"] = "failed"
    receipt.write_text(json.dumps(evidence) + "\n")
    try:
        if not __debug__:
            raise RuntimeError("live text checks require Python assertions")
        evidence["input_sha256"] = hashes(binaries)
        evidence["module_sha256"] = evidence["input_sha256"][module]
        evidence["source_sha256"] = hashes({
            name: ROOT / name for name in (*sources, "tests/live_x/text_evidence.py",
                "libs/shaped_run.c", "libs/shaped_xft.c", "libs/shaped_xft.h")})
        # Drivers finish their runtime context and check exit conditions here.
        yield
        evidence["final_input_sha256"] = hashes(binaries)
        if evidence["final_input_sha256"] != evidence["input_sha256"]:
            raise ValueError(f"{module} test binaries changed during the run")
        check_captures(out, evidence["captures"], expected_captures)
        evidence["status"] = "passed"
    except BaseException as error:
        evidence["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        receipt.write_text(json.dumps(evidence, indent=2) + "\n")
