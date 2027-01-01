# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 or any later version.
"""Verify the standard /usr/local session entry inside the Linux stage."""
import argparse
import configparser
import hashlib
import os
from pathlib import Path


def launcher_digest(path):
    if path.is_symlink() or not path.is_file() or not path.stat().st_size:
        raise ValueError(f'missing or empty session launcher: {path}')
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(65536), b''):
            digest.update(block)
    return digest.hexdigest()


def check_entry(stage, build=None):
    prefix = stage / 'usr/local'
    entry = prefix / 'share/xsessions/fvwm3.desktop'
    launcher = prefix / 'bin/fvwm-session'
    icon = prefix / 'share/fvwm3/default-config/fvwm-x.png'
    for path in (entry, launcher, icon):
        if path.is_symlink() or not path.is_file():
            raise ValueError(f'missing regular session file: {path}')
    if not os.access(launcher, os.X_OK):
        raise ValueError(f'non-executable session launcher: {launcher}')
    digest = launcher_digest(launcher)
    if build is not None and launcher_digest(build / 'bin/FvwmPrompt/fvwm-session') != digest:
        raise ValueError('staged session launcher differs from the current build')
    source = Path(__file__).resolve().parents[1]
    if icon.read_bytes() != (source / 'default-config/fvwm-x.png').read_bytes():
        raise ValueError('session icon differs from the shipped image')

    template = (source / 'contrib/xsession/fvwm3.desktop.in').read_bytes()
    configured = template.replace(b'@datadir@', b'/usr/local/share').replace(
        b'@bindir@', b'/usr/local/bin')
    if entry.stat().st_size != len(configured) or entry.read_bytes() != configured:
        raise ValueError('session entry differs from the configured template')
    check_fields(configured)


def check_fields(configured):
    """Keep the session contract independent of changes to the template."""
    fields = configparser.ConfigParser(interpolation=None, delimiters=('=',))
    fields.optionxform = str
    fields.read_string(configured.decode('utf-8'))
    if fields.defaults():
        raise ValueError('unexpected session defaults')
    for key in ('Hidden', 'NoDisplay', 'DBusActivatable'):
        if fields.getboolean('Desktop Entry', key, fallback=False):
            raise ValueError(f'unexpected session selection override: {key}')
    for key in ('OnlyShowIn', 'NotShowIn', 'TryExec'):
        if fields.has_option('Desktop Entry', key):
            raise ValueError(f'unexpected session selection override: {key}')
    expected = {
        'Name': 'Aether Desktop',
        'Type': 'Application',
        'DesktopNames': 'FVWM3;FVWM;',
        'Exec': '/usr/local/bin/fvwm-session',
        'Icon': '/usr/local/share/fvwm3/default-config/fvwm-x.png',
    }
    for key, value in expected.items():
        if fields.get('Desktop Entry', key, fallback=None) != value:
            raise ValueError(f'unexpected session entry {key}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=Path)
    parser.add_argument('--build', type=Path, help='compare the staged Go launcher with this build')
    args = parser.parse_args()
    check_entry(args.stage, args.build)
