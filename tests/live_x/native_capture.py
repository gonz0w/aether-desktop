# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
"""Invoke the installed/build native helper for independent review captures."""

import re
import stat
import subprocess


def completed_screenshot(directory, previous):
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
    with path.open('rb') as stream:
        if stream.read(8) != b'\x89PNG\r\n\x1a\n':
            raise RuntimeError(f'expected PNG data: {path.name}')
        stream.seek(-12, 2)
        if stream.read(12) != b'\0\0\0\0IEND\xaeB`\x82':
            return None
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
