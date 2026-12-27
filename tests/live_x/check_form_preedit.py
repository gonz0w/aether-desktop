#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 2 or any later version.
"""Compare direct Form preedit captures from the two private Xvfb profiles."""
import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageChops


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    with path.open('rb') as stream:
        data = stream.read(1024 * 1024 + 1)
    require(len(data) <= 1024 * 1024, f'oversized input {path}')
    return data


def check_contrast(image, panel):
    # Exclude Classic UI's five-pixel text margin and the insertion caret.
    left, top, right, bottom = panel
    require(right - left > 11 and bottom - top > 10, 'empty panel interior')
    interior = image.crop((left + 5, top + 5, right - 6, bottom - 5))
    colors = interior.getcolors(800 * 600)
    require(max(colors)[1] == (0, 0, 0) and
            any(rgb == (255, 255, 255) for _, rgb in colors),
            'missing black background or white glyph interior')


def check(directory, lifecycle=False):
    record = json.loads(read(directory / 'evidence.json'))
    owner = record['ownership']
    require(record['status'] == 'passed acceptance' and
            record['module_exit']['clean'] and
            record['provider_teardown_returncode'] == 0 and
            owner['launched_pid'] == owner['ready_pid'] == owner['before_stop_pid']
            and owner['selection'] and owner['after_stop_pid'] is None
            and owner['after_stop_selection'] == 0, 'ownership or teardown')
    values = record['observations']
    require(len(values) == 10 and all(v['actual'] == v['expected']
                                     for v in values), 'committed values')

    def frame(name):
        data = read(directory / (name + '.png'))
        info = record['preedit_frames'][name]
        expected = 0 if name in ('stopped', 'fallback') else owner['selection']
        require(info['selection'] == expected and
                hashlib.sha256(data).hexdigest() == info['sha256'], name)
        with Image.open(io.BytesIO(data), formats=['PNG']) as image:
            require(image.size == (800, 600) and image.mode == 'RGB', name)
            return image.copy()

    # The reset frame has no panel. With no WM, its extent on black is
    # the entire Form, including its buttons and both empty fields.
    reset = frame('restarted')
    require(frame('withdrawn').getbbox() is None, 'withdrawal left pixels')
    extent = reset.getbbox()
    require(extent and extent[:2] == (0, 0), 'unexpected Form position')
    below = (0, extent[3], 800, 600)
    pending = frame('pending')
    panel = ImageChops.difference(pending, reset).getbbox()
    require(panel and panel[1] >= extent[3], 'pending text missing or inline')
    if lifecycle:
        font = record['font_lifecycle']
        if directory.name == 'normal':
            require(font['mode'] == 'remove' and
                    font['mapped'] == 'DejaVuSansMono.ttf' and
                    font['after_unlink'] == 'DejaVuSerif.ttf', 'live removal')
        else:
            require(font['mode'] == 'fallback' and
                    font['mapped'] == 'DejaVuSerif.ttf', 'fresh fallback')
        for image in (pending, frame('revised')):
            check_contrast(image, panel)
    for name in ('unfocused', 'stopped'):
        require(not ImageChops.difference(reset, frame(name)).getbbox(), name)
    for name in ('before-restart', 'before-stop'):
        require(not ImageChops.difference(pending, frame(name)).getbbox(), name)
    require(ImageChops.difference(frame('empty'), frame('revised')).getbbox(),
            'revision indistinguishable from activation')
    for name in ('empty', 'revised'):
        image = frame(name)
        change = ImageChops.difference(pending, image).getbbox()
        require(change and change[1] >= extent[3] and
                image.crop(below).getbbox(), name)
    scrolled = frame('scrolled')
    require(scrolled.crop(below).tobytes() == pending.crop(below).tobytes()
            and scrolled.crop(extent).tobytes() != reset.crop(extent).tobytes(),
            'scrolled preedit')
    field = record['input_controls'][0]
    box = (field['x'], field['y'], field['x'] + field['width'],
           field['y'] + field['height'])
    for name in ('committed', 'scrolled-commit', 'fallback'):
        image = frame(name)
        change = ImageChops.difference(reset, image).crop(box).getbbox()
        require(change and change[2] - change[0] > 2 and
                not image.crop(below).getbbox(), name)
    require(ImageChops.difference(scrolled, frame('scrolled-commit'))
            .crop(box).getbbox(), 'scrolled field did not change')
    return panel[2] - panel[0], panel[3] - panel[1]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--lifecycle', action='store_true',
        help='require private font lifecycle and black/white preedit contrast')
    args = parser.parse_args()
    normal = check(args.directory / 'normal', args.lifecycle)
    large = check(args.directory / 'large', args.lifecycle)
    require(large[1] > normal[1], 'panel did not grow')
    print(f'Panel extents {normal} and {large}. Inspect glyphs separately.')
