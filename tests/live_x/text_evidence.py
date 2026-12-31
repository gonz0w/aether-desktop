# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Record one Form or Script text exercise, including its teardown."""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import tempfile


ROOT = Path(__file__).resolve().parents[2]


def attempt(parent):
    parent.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix="run-", dir=parent))


def hashes(paths):
    return {name: hashlib.sha256(path.read_bytes()).hexdigest()
            for name, path in paths.items()}


@contextmanager
def text_receipt(out, evidence, binaries, module, sources):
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
        evidence["status"] = "passed"
    except BaseException as error:
        evidence["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        receipt.write_text(json.dumps(evidence, indent=2) + "\n")
