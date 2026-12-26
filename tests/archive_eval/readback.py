# This program is free software under the GNU General Public License,
# version 2 or (at your option) any later version.
"""Independent readback of the Go adapter's four known-good fixtures."""

import hashlib
import io
import json
import sys
import tarfile
import zipfile


def record(name, size, body):
    if len(body) != size:
        raise ValueError("wrong body length")
    return dict(name=name, size=size, sha256=hashlib.sha256(body).hexdigest())


def readback(kind, source):
    if kind == "ustar":
        with tarfile.open(fileobj=source, mode="r:") as archive:
            for item in archive:
                if not item.isreg() or item.size > 1 << 20:
                    raise ValueError("unexpected tar member")
                with archive.extractfile(item) as stream:
                    yield record(item.name, item.size, stream.read(item.size + 1))
    elif kind == "zip":
        with zipfile.ZipFile(source) as archive:
            for item in archive.infolist():
                if item.compress_type != zipfile.ZIP_STORED or item.file_size > 1 << 20:
                    raise ValueError("unexpected zip member")
                yield record(item.filename, item.file_size, archive.read(item))
    else:
        raise ValueError("unknown format")


if __name__ == "__main__":
    data = sys.stdin.buffer.read((8 << 20) + 1)
    if len(data) > 8 << 20:
        raise ValueError("oversized fixture")
    json.dump(list(readback(sys.argv[1], io.BytesIO(data))), sys.stdout)
