# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Sample the packaged Linux locker's windows on a private Xorg dummy."""

import ctypes as C
import hashlib
from pathlib import Path
import time

from live_x_harness import (run_required_xrandr, start_xorg_dummy,
    wait_for_authoritative_state, wait_for_predicate, wait_for_randr)


def start_outputs(runtime):
    config = Path(__file__).resolve().with_name('xorg-dummy.conf')
    _, display = start_xorg_dummy(runtime, config, time.monotonic() + 10)
    wait_for_randr(runtime, display, time.monotonic() + 6)
    setup = dict(operations=[], samples=[], inputs={str(path):
        hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (config, Path(__file__).resolve())})
    run_required_xrandr(runtime, display, ['--addmode', 'DUMMY1', '1280x1024'],
        'second-mode', setup['operations'])
    run_required_xrandr(runtime, display, ['--output', 'DUMMY0', '--primary',
        '--mode', '1920x1080', '--pos', '0x0', '--fb', '1920x1080'],
        'single', setup['operations'])
    return display, setup


def mapped_child(s, parent, title):
    # The Composite overlay does not appear in the root's ordinary tree.
    for window in s.children(parent):
        name = C.c_void_p()
        try:
            if not s.errors.read(window, 20, lambda:
                    s.x.XFetchName(s.d, window, C.byref(name))):
                continue
            if not name.value or C.string_at(name) != title:
                continue
        finally:
            if name.value:
                s.x.XFree(name)
        attrs = s.attrs(window)
        if attrs and attrs.map_state == 2:
            return window


def sample_windows(s, overlay, width):
    sample = {}
    parent = overlay
    for role in ('overlay', 'background', 'saver'):
        if role != 'overlay':
            parent = mapped_child(s, parent, role.encode())
        attrs = s.attrs(parent) if parent else None
        if not attrs or attrs.map_state != 2:
            return None
        rect = [attrs.x, attrs.y, attrs.width, attrs.height]
        if rect != [0, 0, width, 1080]:
            return None
        sample[role] = dict(window=parent, rect=rect)
    return sample


def exercise_outputs(s, check_locker):
    # Borrow a reference only while the verified provider is live. The
    # overlay itself is not evidence that a locker or saver is present.
    composite = C.CDLL('libXcomposite.so.1')
    get = composite.XCompositeGetOverlayWindow
    release = composite.XCompositeReleaseOverlayWindow
    get.argtypes = release.argtypes = [C.c_void_p, C.c_ulong]
    get.restype, release.restype = C.c_ulong, None
    version = composite.XCompositeQueryVersion
    version.argtypes = [C.c_void_p, C.POINTER(C.c_int), C.POINTER(C.c_int)]
    major, minor = C.c_int(), C.c_int()
    assert version(s.d, C.byref(major), C.byref(minor))
    assert (major.value, minor.value) >= (0, 3)
    evidence = s.evidence['topology']
    overlay = get(s.d, s.client.root)
    assert overlay
    try:
        def sample(label, dual, primary, args):
            if args:
                run_required_xrandr(s.runtime, s.display, args, label,
                    evidence['operations'])
            width = 3200 if dual else 1920
            expected = {'DUMMY0': (0, 0, 1920, 1080)}
            if dual:
                expected['DUMMY1'] = (1920, 0, 1280, 1024)

            def matches(state):
                monitors = state['monitors']
                return (state['root']['width'] == width and
                    state['root']['height'] == 1080 and
                    {key: (m['x'], m['y'], m['width'], m['height'])
                        for key, m in monitors.items()} == expected and
                    {key for key, m in monitors.items() if m['primary']} == {primary})

            state = wait_for_authoritative_state(s.runtime, s.display,
                label, matches, time.monotonic() + 6, label)
            windows = wait_for_predicate(label + ' mapped locker windows',
                lambda: sample_windows(s, overlay, width),
                time.monotonic() + 5, process=s.process)
            locker = check_locker()
            evidence['samples'].append(dict(label=label, root=state['root'],
                monitors=state['monitors'], windows=windows, locker=locker,
                grabs='AlreadyGrabbed for keyboard and pointer'))

        sample('initial', False, 'DUMMY0', [])
        sample('extend', True, 'DUMMY0', ['--output', 'DUMMY1',
            '--mode', '1280x1024', '--pos', '1920x0', '--fb', '3200x1080'])
        sample('switch-primary', True, 'DUMMY1', ['--output', 'DUMMY1', '--primary'])
        sample('remove-primary', False, 'DUMMY0', ['--output', 'DUMMY1',
            '--off', '--output', 'DUMMY0', '--primary', '--fb', '1920x1080'])
    finally:
        release(s.d, s.client.root)
        s.x.XSync(s.d, 0)
