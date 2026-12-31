# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 or any later version.
"""Verify the standard /usr/local session entry inside the Linux stage."""
import configparser
import os
from pathlib import Path
import sys


def check_entry(stage):
    prefix = stage / 'usr/local'
    entry = prefix / 'share/xsessions/fvwm3.desktop'
    launcher = prefix / 'bin/fvwm-session'
    icon = prefix / 'share/fvwm3/default-config/fvwm-x.png'
    for path in (entry, launcher, icon):
        if path.is_symlink() or not path.is_file():
            raise ValueError(f'missing regular session file: {path}')
    if not os.access(launcher, os.X_OK):
        raise ValueError(f'non-executable session launcher: {launcher}')
    source = Path(__file__).resolve().parents[1]
    if icon.read_bytes() != (source / 'default-config/fvwm-x.png').read_bytes():
        raise ValueError('session icon differs from the shipped image')

    fields = configparser.ConfigParser(interpolation=None, delimiters=('=',))
    fields.optionxform = str
    fields.read_string(entry.read_text(encoding='utf-8'))
    if fields.defaults() or fields.getboolean('Desktop Entry', 'Hidden', fallback=False):
        raise ValueError('unexpected session defaults or hidden entry')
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
    check_entry(Path(sys.argv[1]))
