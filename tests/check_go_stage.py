# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 or any later version.
"""Match the Linux Go client install tags to the build before execution."""
import argparse
import hashlib
import json
import os
from pathlib import Path


def file_digest(path):
    if path.is_symlink() or not path.is_file() or not path.stat().st_size:
        raise ValueError(f'expected a nonempty regular file: {path}')
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(65536), b''):
            digest.update(block)
    return digest.hexdigest()


def check_clients(build, stage):
    programs = {
        'bin/FvwmPrompt', 'bin/FvwmCommand', 'bin/fvwm-menu-directory',
        'bin/fvwm-menu-xlock', 'bin/fvwm-menu-desktop',
        'share/fvwm3/fvwm-script-ComExample',
    }
    # Two of the tags also install configure-time outputs outside the Go tree.
    sources = {name: build / 'bin/FvwmPrompt' / Path(name).name for name in programs}
    sources.update({
        'share/fvwm3/FvwmScript-ComExample': build / 'modules/FvwmScript/FvwmScript-ComExample',
        'share/fvwm3/fvwm-menu-desktop-config.fpl': build / 'bin/fvwm-menu-desktop-config.fpl',
    })
    hashes = {}
    for name, source in sorted(sources.items()):
        path = stage / 'usr/local' / name
        digest = file_digest(path)
        if digest != file_digest(source):
            raise ValueError(f'{path} differs from the current build')
        if name in programs and not os.access(path, os.X_OK):
            raise ValueError(f'non-executable staged client: {path}')
        hashes['/usr/local/' + name] = digest
    return hashes


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('stage', type=Path)
    args = parser.parse_args()
    print(json.dumps({'go_stage_sha256': check_clients(args.build, args.stage)}))
