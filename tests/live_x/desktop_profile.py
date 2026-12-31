#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
"""Private Form font profile for the Settings interaction fixture."""

import re
import shutil


def enlarged_settings(source, scratch):
    """Double only the three Form fonts in a fresh harness-owned copy."""
    config = (source / 'config').read_text()
    desktop = (source / 'desktop.fvwm').read_text()
    base = re.findall(r'^[ \t]*InfoStoreAdd\s+slate_font\b.*$', config, re.I | re.M)
    if base != ['InfoStoreAdd slate_font "xft:Sans:size=10:antialias=True"']:
        raise ValueError('expected one 10 pt Slate font')
    for role in ('Font', 'InputFont', 'ButtonFont'):
        pattern = rf'^[ \t]*\*FvwmFormDefault:\s*{role}\b.*$'
        directive = '*FvwmFormDefault: ' + role
        if re.findall(pattern, desktop, re.I | re.M) != [
                directive + ' "$[infostore.slate_font]"']:
            raise ValueError('expected one Slate font reference for ' + directive)
        desktop = re.sub(pattern, directive + ' "xft:Sans:size=20:antialias=True"',
                         desktop, flags=re.I | re.M)

    profile = shutil.copytree(source, scratch / 'default-config')
    (profile / 'desktop.fvwm').write_text(desktop)
    return profile
