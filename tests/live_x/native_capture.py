# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
"""Invoke the installed/build native helper for independent review captures."""

import re
import stat
import struct
import subprocess
import zlib


# Match capture_policy.h. Allow room for RGB, row filters and PNG framing.
MAX_PIXELS = 16 * 1024 * 1024
MAX_FILE = 5 * MAX_PIXELS
SIGNATURE = b'\x89PNG\r\n\x1a\n'
END = b'\0\0\0\0IEND\xaeB`\x82'


def capture_rows(data, expected=None):
    """Validate the native writer's non-interlaced RGB8 stream."""
    if len(data) > MAX_FILE or not data.startswith(SIGNATURE) or not data.endswith(END):
        raise RuntimeError('expected complete PNG data')
    offset = len(SIGNATURE)
    stop = len(data) - len(END)
    dimensions = None
    compressed = bytearray()
    chunks = 0
    while offset < stop:
        chunks += 1
        if chunks > 65536 or stop - offset < 12:
            raise RuntimeError('invalid PNG chunk count or framing')
        length, kind = struct.unpack_from('!I4s', data, offset)
        end = offset + 8 + length
        if end + 4 > stop:
            raise RuntimeError('invalid PNG chunk length')
        crc, = struct.unpack_from('!I', data, end)
        if zlib.crc32(data[offset + 4:end]) != crc:
            raise RuntimeError('invalid PNG chunk CRC')
        if dimensions is None:
            if kind != b'IHDR' or length != 13:
                raise RuntimeError('expected PNG header')
            width, height, fmt = struct.unpack_from('!II5s', data, offset + 8)
            dimensions = width, height
            if not 0 < width * height <= MAX_PIXELS or (expected and dimensions != expected):
                raise RuntimeError(f'unexpected screenshot dimensions: {dimensions}')
            if fmt != bytes((8, 2, 0, 0, 0)):
                raise RuntimeError('expected non-interlaced RGB8 screenshot')
        elif kind == b'IDAT':
            compressed.extend(data[offset + 8:end])
        else:
            raise RuntimeError(f'unexpected screenshot chunk: {kind!r}')
        offset = end + 4
    if dimensions is None or not compressed:
        raise RuntimeError('missing screenshot pixels')
    width, height = dimensions
    stride = 1 + width * 3
    size = stride * height
    decoder = zlib.decompressobj()
    try:
        rows = decoder.decompress(compressed, size + 1)
    except zlib.error as error:
        raise RuntimeError('invalid screenshot compression') from error
    if len(rows) != size or not decoder.eof or decoder.unused_data:
        raise RuntimeError('incomplete or excess screenshot data')
    if any(mode > 4 for mode in rows[::stride]):
        raise RuntimeError('invalid screenshot row filter')
    return dimensions, rows


def completed_screenshot(directory, previous, expected=None):
    """Return the one new, completed capture in a private test home."""
    created = set(directory.glob('*.png')) - previous
    if not created:
        return None
    if len(created) != 1:
        raise RuntimeError('multiple new screenshots for one request')
    path, = created
    if not re.fullmatch(r'Aether-Desktop-[0-9]{8}-[0-9]{6}-[A-Za-z0-9]{6}\.png',
                        path.name):
        raise RuntimeError(f'unexpected screenshot name: {path.name}')
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600:
        raise RuntimeError(f'expected a private screenshot: {path.name}')
    if info.st_size < 33:
        return None
    if info.st_size > MAX_FILE:
        raise RuntimeError('oversized screenshot')
    with path.open('rb') as stream:
        if stream.read(8) != SIGNATURE:
            raise RuntimeError(f'expected PNG data: {path.name}')
        # The writer can finish between lstat and open. Inspect one prefix.
        stream.seek(info.st_size - len(END))
        if stream.read(len(END)) != END:
            return None
        stream.seek(0)
        capture_rows(stream.read(info.st_size), expected)
    return path


class NativeCapture:
    def __init__(self, executable):
        self.executable = str(executable)

    def screenshot(self, directory):
        result = subprocess.run([self.executable, str(directory)], text=True,
            capture_output=True, timeout=35)
        if result.returncode != 0 or not result.stdout.startswith('Screenshot saved: '):
            raise RuntimeError(result.stderr or 'Native capture failed')
        return result.stdout.rstrip('\n')
