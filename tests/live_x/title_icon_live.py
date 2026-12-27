#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Compare real FvwmButtons glyphs to paired plain titles on a private display."""
import argparse
from functools import partial
from pathlib import Path
import time

import theme_matrix_live as matrix
from log_echo import echo_messages
from live_x_harness import wait_for_predicate
from native_control_continuity_live import run, digest
from native_surface_acceptance_live import has
from theme_menu_live import capture, pixels

SIZES = {'slate-dark-compact-opaque': 16, 'dune-light-comfortable-opaque': 22,
         'ink-dark-comfortable-high': 32}


def flow(*, args, profile, runtime, view, core, evidence, assistive, probe, **kw):
    def wait(label, predicate, seconds=6):
        return wait_for_predicate(label, predicate, time.monotonic() + seconds, process=core)

    out = args.artifacts_dir.resolve() / profile
    evidence['scope'] = __doc__
    evidence['inputs'][__file__] = digest(__file__)
    module = args.build.resolve() / 'modules/FvwmButtons/FvwmButtons'
    evidence['binaries'][str(module)] = digest(module)
    evidence['settings'] = matrix.verify_settings(runtime, evidence['display'], profile, wait)
    colors = matrix.colors(profile)
    size = SIZES[profile]
    name = 'TitleIcons'
    cases = [('Back', 'arrow-left:DejaVu Sans'), ('Café', 'arrow-right:DejaVu Sans'),
             ('Αρχική', 'arrow-up:DejaVu Sans'), ('Настройки', 'settings:DejaVu Sans'),
             ('Disabled', 'scissors:DejaVu Sans'), ('No family', 'settings:Missing Family'),
             ('No glyph', 'folder:DejaVu Sans'), ('Bad name', 'unknown:DejaVu Sans'),
             ('Next', 'arrow-right:DejaVu Sans Mono')]
    width, height = 300, size * 2
    lines = [f'Rows {len(cases)}', 'Columns 2',
             f'Geometry {2*width}x{len(cases)*height}+120+120', 'Frame 0',
             'Padding 0 0', f'Font xft:DejaVu Sans:pixelsize={size}',
             'Colorset 80', 'DisabledColorset 81', 'KeyboardNavigation 1']
    for y, (title, token) in enumerate(cases):
        for x in range(2):
            glyph = f'GlyphIcon "{token}", ' if x else ''
            state = 'Disabled, ' if title == 'Disabled' else ''
            lines.append(f'(1x1+{x}+{y}, Id test{x}{y}, {glyph}{state}'
                         f'Title "{title}", Action "Echo icon{x}{y}")')
    evidence['configuration'] = lines
    probe.command('Colorset 80 fg #{text:06x}, bg #{surface:06x}'.format(**colors),
                  'Colorset 81 fg #{muted:06x}, bg #{surface:06x}'.format(**colors),
                  *(f'*{name}: {line}' for line in lines), f'Module FvwmButtons {name}')
    window = view.wait(name)
    tree = assistive.wait(name)
    nodes = tree[2]
    expected = [title for title, token in cases for _ in range(2)]
    assert [n.get_name() for n in nodes] == expected
    assert all(n.get_role() == assistive.Atspi.Role.PUSH_BUTTON for n in nodes)
    assert [i for i, n in enumerate(nodes) if not has(assistive, n, 'ENABLED')] == [8, 9]
    evidence['names'] = expected
    a = view.attributes(window)
    assert (a.width, a.height) == (2*width, len(cases)*height)

    def picture():
        return pixels(view, window, a.width, a.height)

    def pair(rows, index):
        band = rows[index*height:(index+1)*height]
        return [r[:width] for r in band], [r[width:] for r in band]

    def ink(cell):
        # Exclude the focus outline and disabled badge. Preserve position,
        # color and antialiasing for every remaining glyph pixel.
        return {(x, y): p for y, row in enumerate(cell) if 3 <= y < height-3
                for x, p in enumerate(row) if 4 <= x < width-26 and p != colors['surface']}

    def ready():
        rows = picture()
        return rows if all(ink(cell) for i in range(len(cases))
                           for cell in pair(rows, i)) else None

    rows = wait('all titles painted', ready)
    evidence['normal'] = capture(out / 'buttons.png', rows)
    results = evidence['glyph_pixels'] = []
    for i, (title, token) in enumerate(cases):
        plain, decorated = pair(rows, i)
        if i in (5, 6, 7):
            assert plain == decorated, title
            results.append(0)
            continue
        left, right = ink(plain), ink(decorated)
        shift = max(x for x, y in right) - max(x for x, y in left)
        assert 0 < shift < size, (title, shift)
        translated = {(x+shift, y): p for (x, y), p in left.items()}
        assert translated.items() <= right.items(), title
        extra = right.keys() - translated.keys()
        assert len(extra) >= 6 and max(x for x, y in extra) < min(x for x, y in translated)
        results.append(len(extra))
    evidence['checks'].append('unchanged labels beside distinct ink and three exact fallbacks')

    # A ChangeButton update too wide for the cell gets the ordinary title
    # truncation path. Restoring the shorter label restores the glyph.
    for text in ('W'*24, 'Back'):
        probe.command(*(f'SendToModule {name} ChangeButton test{x}0 Title "{text}"'
                        for x in range(2)))
        wait('title update', lambda: all(n.get_name() == text for n in nodes[:2]))

        def changed():
            current = pair(picture(), 0)
            if text == 'Back':
                return current == pair(rows, 0)
            return current[0] == current[1] and len(ink(current[0])) > len(ink(pair(rows, 0)[0]))

        wait('width fallback and restoration', changed)
    evidence['checks'].append('constrained title and restoration')
    assert assistive.Atspi.Component.grab_focus(nodes[1])
    wait('decorated button focus', lambda: has(assistive, nodes[1], 'FOCUSED'))
    focused = wait('focus outline', lambda: (image if
        (image := picture()) != rows else None))
    evidence['focus'] = capture(out / 'focus.png', focused)
    assert ink(pair(focused, 0)[1]) == ink(pair(rows, 0)[1])
    view.key('Return')
    log = core.log_path.with_name('core-debug.log')
    wait('original action', lambda: 'icon10' in echo_messages(log.read_text()))
    view.key('Tab')
    wait('next command', lambda: has(assistive, nodes[2], 'FOCUSED'))
    assert echo_messages(log.read_text()).count('icon10') == 1
    evidence['checks'].append('AT-SPI names, disabled pair, keyboard action and traversal')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--build', type=Path, required=True)
    parser.add_argument('--artifacts-dir', type=Path, required=True)
    parser.add_argument('--profile', choices=SIZES, required=True)
    parser.set_defaults(atspi=True, clipboard=False, browser_only=False,
                        desktop=None, worker=None, form=None,
                        launcher=Path('/usr/libexec/at-spi-bus-launcher'))
    args = parser.parse_args()
    run(args, args.profile, flow=flow, prepare=partial(matrix.prepare, build=args.build))
