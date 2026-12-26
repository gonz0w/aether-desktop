# This program is free software under the GNU General Public License,
# version 2 or (at your option) any later version.
"""Inspect only the fixed outputs of the adjacent native probe."""

import io
import subprocess
import tarfile
import zipfile


def output(kind):
    data = subprocess.check_output(["./formats", kind], timeout=4)
    if not 0 < len(data) <= 4096:
        raise ValueError("unexpected encoded size")
    return data


def check(name, body):
    if name != "data/bytes.bin" or body != bytes([0, 1, 127, 128, 255]):
        raise ValueError("unexpected member")


def main():
    data = output("ustar")
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as reader:
        entry, = reader.getmembers()
        if (not entry.isreg() or entry.size != 5 or len(data) != 2048
                or data[257:265] != b"ustar\x0000" or any(data[517:])):
            raise ValueError("unexpected USTAR format")
        with reader.extractfile(entry) as stream:
            check(entry.name, stream.read(6))
        print("USTAR bytes", len(data))

    data = output("zip")
    with zipfile.ZipFile(io.BytesIO(data)) as reader:
        entry, = reader.infolist()
        if (entry.compress_type != zipfile.ZIP_STORED or entry.file_size != 5
                or entry.compress_size != 5 or entry.header_offset != 0):
            raise ValueError("unexpected ZIP format")
        check(entry.filename, reader.read(entry))
        print("ZIP bytes", len(data), "flags", entry.flag_bits,
              "local extra", int.from_bytes(data[28:30], "little"),
              "central extra", len(entry.extra))


if __name__ == "__main__":
    main()
