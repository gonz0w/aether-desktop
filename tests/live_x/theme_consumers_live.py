#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Observe Picom output and Orca presentations on a private Linux desktop."""
import argparse
from collections import Counter
import ctypes as C
from functools import partial
from pathlib import Path
import re
import shutil
import time

import theme_matrix_live as matrix
from live_x_harness import wait_for_predicate
from native_control_continuity_live import run, mapped_root_windows, digest
from native_surface_acceptance_live import has
from theme_menu_live import capture, pixels, ratio


def flow(*, args, profile, runtime, view, core, environment, evidence, assistive,
         caller, **kw):
    def wait(label, predicate, seconds=6):
        return wait_for_predicate(label, predicate, time.monotonic() + seconds, process=core)

    out = args.artifacts_dir.resolve() / profile
    evidence['scope'] = __doc__
    evidence['inputs'][__file__] = digest(__file__)
    for path in (matrix.__file__, matrix.CONFIG / 'palettes.json'):
        evidence['inputs'][str(path)] = digest(path)
    for binary in (args.build.resolve() / 'modules/FvwmButtons/FvwmButtons',
                   shutil.which('orca'), shutil.which('picom')):
        evidence['binaries'][str(binary)] = digest(binary)
    settings = matrix.verify_settings(runtime, evidence['display'], profile, wait)
    evidence['settings'] = settings
    env = dict(environment, XDG_DATA_DIRS='/usr/local/share:/usr/share',
               GSETTINGS_BACKEND='memory', XDG_RUNTIME_DIR=str(runtime.root))
    log = runtime.root / 'speech.log'
    reader = runtime.start('orca', ['orca', '--debug-file', str(log),
        '--disable', 'braille', '--enable', 'speech'], 'orca.log', env)
    comp = runtime.start('picom', ['picom', '--config', '/dev/null',
        '--backend', 'xrender'], 'picom.log', env)
    wait('Orca speech startup', lambda: log.exists() and
         "SPEECH OUTPUT: 'Screen reader on.'" in log.read_text())
    x, d = view.x, view.d
    x.XInternAtom.argtypes = [C.c_void_p, C.c_char_p, C.c_int]
    x.XInternAtom.restype = C.c_ulong
    x.XGetSelectionOwner.argtypes = [C.c_void_p, C.c_ulong]
    x.XGetSelectionOwner.restype = C.c_ulong
    atom = x.XInternAtom(d, b'_NET_WM_CM_S0', 0)
    owner = wait('Picom owns screen', lambda: x.XGetSelectionOwner(d, atom))
    # A key echo or the AT-SPI event itself is not a spoken control name.
    def active_event(value):
        return ("object:state-changed:active for [frame: 'SlateBar'] in "
                f"[application: 'SlateBar'] ({value}, 0,)")

    expected_prompts = []
    assert not has(assistive, assistive.wait('SlateBar')[1], 'ACTIVE')
    for key, name in [('F6', 'Applications'), ('Tab', '1'), ('Tab', '2'),
                      ('BackTab', '1'), ('BackTab', 'Applications')]:
        if key == 'F6':
            view.chord(key)
        elif key == 'BackTab':
            view.chord('Tab', 'Shift_L')
        else:
            view.key(key)
        assistive.wait('SlateBar', lambda t: has(assistive, t[1], 'ACTIVE') and
            [n.get_name() for n in t[2] if has(assistive, n, 'FOCUSED')] == [name])
        expected_prompts.append(name + ' push button.')
        # Pace input so the reader can present focus before the next key.
        # Orca buffers file writes. Verify actual output after clean shutdown.
        time.sleep(0.4)
    view.key('Escape')
    wait('caller focus', lambda: view.focus() == caller)
    assistive.wait('SlateBar', lambda t: not has(assistive, t[1], 'ACTIVE') and
                   not any(has(assistive, n, 'FOCUSED') for n in t[2]))
    root = view.client.root
    colors = matrix.colors(profile)
    # The shipped launcher is centered. Observe the actual backdrop first.
    def center():
        return pixels(view, root, 8, 8, left=716, top=596)

    backdrop = center()
    bg = backdrop[0][0]
    assert all(p == bg for row in backdrop for p in row)
    before = mapped_root_windows(view)
    view.chord('space')
    menu, = wait('launcher opens', lambda: mapped_root_windows(view) - before)
    a = view.attributes(menu)
    assert a.save_under and a.x < 716 and a.y < 596
    assert 724 < a.x + a.width <= 1440 and 604 < a.y + a.height <= 1200
    view.key('Home')

    def presented():
        rows = pixels(view, root, a.width, a.height, left=a.x, top=a.y)
        selected = [row for row in rows if row.count(colors['accent']) > a.width // 2]
        if len(selected) < 12 or sum(row[5:-5].count(colors['on_accent'])
                                     for row in selected) < 12:
            return None
        if rows == pixels(view, menu, a.width, a.height):
            return rows
        return None

    rows = wait('Picom presents launcher including highlighted text', presented)
    assert comp.poll() is None and x.XGetSelectionOwner(d, atom) == owner
    counts = Counter(p for row in rows for p in row)
    field, count = counts.most_common(1)[0]
    assert count > a.width * a.height // 2 and counts[colors['text']] >= 12
    alpha = settings['opacity_percent'] / 100
    surface = colors['surface']
    evidence['picom'] = dict(background=f'{bg:06x}', surface=f'{surface:06x}',
        field=f'{field:06x}', size=[a.width, a.height],
        contrast=ratio(colors['text'], field), sha256=capture(out / 'launcher.png', rows))
    assert evidence['picom']['contrast'] >= 4.5
    for shift in (0, 8, 16):
        expected = alpha * (surface >> shift & 255) + (1 - alpha) * (bg >> shift & 255)
        assert abs((field >> shift & 255) - expected) <= (2 if alpha < 1 else 0)
    view.key('Escape')
    wait('launcher closes and backdrop returns', lambda:
         menu not in mapped_root_windows(view) and center() == backdrop)
    assert reader.poll() is None and comp.poll() is None
    reader.close(time.monotonic() + 5)
    assert reader.poll() == 0 and log.stat().st_size < 4 * 1024 * 1024
    trace = log.read_text()
    start = trace.index(active_event(1))
    end = trace.index(active_event(0), start)
    spoken = re.findall(r" - SPEECH OUTPUT: '([^']+ push button\.)'", trace[start:end])
    evidence['orca'] = spoken
    assert spoken == expected_prompts, spoken
    evidence['checks'].append('Orca button speech, frame activation and Escape')
    evidence['checks'].append('composited launcher matches drawable and restores backdrop')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--build', type=Path, required=True)
    parser.add_argument('--artifacts-dir', type=Path, required=True)
    parser.add_argument('--profile', choices=matrix.PROFILES, required=True)
    parser.set_defaults(atspi=True, clipboard=False, browser_only=False, desktop=None, worker=None,
                        form=None, launcher=Path('/usr/libexec/at-spi-bus-launcher'))
    args = parser.parse_args()
    run(args, args.profile, flow=flow, prepare=partial(matrix.prepare, build=args.build))
