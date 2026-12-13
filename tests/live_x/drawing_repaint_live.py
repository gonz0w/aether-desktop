#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
"""Compare two native drawing builds on a private Linux Xorg dummy server."""
import argparse
import ctypes as C
import hashlib
import json
from pathlib import Path
import shutil
import time

from geometry_transition_live import Client
from inspector_live import NativeView
from live_x_harness import HarnessRuntime, run_required_xrandr, wait_for_predicate
from mfl_stream_live import Connection
from native_layout_live import owned_module_pid, process_sample
from session_x_errors import SessionXErrors
from settings_preview_live import XImagePrefix
from workspace_placement_mixed_live import output_setup, server_state, start_display


SETTINGS = {
    'FvwmForm': ['Title "PaintForm"', 'Position 100 100', 'UIScale monitor',
        'Colorset 20', 'Font "xft:Sans:size=12"', 'Line left',
        'Label title 24 "Redraw label"', 'Line left', 'List picks 24 3',
        'ListViewport 12 1', 'ListItem off "entry" file'],
    'FvwmButtons': ['Geometry 220x44+710+100', 'Rows 1', 'Frame 0',
        'Colorset 20', 'Font "xft:Sans:size=12"',
        '(Title "Redraw title", Action Nop)'],
}


def raster(view, window, width, height):
    assert 0 < width <= 1000 and 0 < height <= 256
    image = view.x.XGetImage(view.d, window, 0, 0, width, height,
        C.c_ulong(-1).value, 2)
    assert image
    try:
        header = C.cast(image, C.POINTER(XImagePrefix)).contents
        assert header.data and header.depth == 24 and header.bits_per_pixel == 32
        assert header.bytes_per_line == width * 4 and header.height == height
        return C.string_at(header.data, width * height * 4)
    finally:
        view.x.XDestroyImage(image)


def scale_status(connection, atom, quarters, row):
    token = 's' + str(time.monotonic_ns())
    connection.send(f'SendToModule PaintForm UIScaleStatus {token}\n'.encode())
    deadline = time.monotonic() + 3
    while time.monotonic() < deadline:
        reply = connection.record().get('echo', {}).get('message', '')
        if reply.startswith(f'FVWM_FORM_UI_SCALE {token} '):
            row['scale'] = reply
            fields = reply.split()
            return (len(fields) == 15 and fields[2:4] == ['1', 'ready'] and
                fields[4:6] == [str(quarters)] * 2 and
                fields[6] == fields[7] and int(fields[6], 16) > 0 and
                fields[8:10] == [str(atom)] * 2)
    raise AssertionError('missing Form scale reply')


def measure(view, windows, pids, row):
    def counters():
        samples = {name: process_sample(pid) for name, pid in pids.items()}
        for sample in samples.values():
            assert sample['rss_kib'] and sample['high_water_kib']
        return samples

    def clear(window, expose):
        view.x.XClearArea(view.d, window, 0, 0, 0, 0, expose)
        view.x.XSync(view.d, 0)

    crops, painted, blank = {}, {}, {}
    row['windows'] = {}
    for name, window in windows.items():
        a = view.attributes(window)
        assert a and a.map_state == 2
        # Only the label belongs to the Form parent. Exclude the list child.
        height = a.height
        if name == 'FvwmForm':
            child, = view.children(window)
            height = view.attributes(child).y
        crops[name] = (window, a.width, height)
        painted[name] = raster(view, *crops[name])
        clear(window, 0)
        blank[name] = raster(view, *crops[name])
        ink = sum(a != b for a, b in zip(painted[name], blank[name]))
        assert ink >= 30, (name, ink)
        row['windows'][name] = dict(size=[a.width, a.height], crop_height=height,
            changed_bytes=ink, sha256=hashlib.sha256(painted[name]).hexdigest(),
            redraw_ns=[])

    # A normal repaint loop would restore the missing glyphs without Expose.
    row['before_idle'] = counters()
    start = time.monotonic_ns()
    time.sleep(0.5)
    row['idle_ns'] = time.monotonic_ns() - start
    row['after_idle'] = counters()
    for name in windows:
        assert raster(view, *crops[name]) == blank[name], name
    row['quiet_crops'] = True
    for name, window in windows.items():
        for i in range(11):
            if i:
                clear(window, 0)
                assert raster(view, *crops[name]) == blank[name]
            start = time.monotonic_ns()
            clear(window, 1)
            while raster(view, *crops[name]) != painted[name]:
                assert time.monotonic_ns() - start < 1_000_000_000, name
            row['windows'][name]['redraw_ns'].append(time.monotonic_ns() - start)
    row['after_redraw'] = counters()


def exercise(view, connection, runtime, display, modules, result):
    x, d = view.x, view.d
    x.XClearArea.argtypes = [C.c_void_p, C.c_ulong, C.c_int, C.c_int,
        C.c_uint, C.c_uint, C.c_int]
    x.XTranslateCoordinates.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong,
        C.c_int, C.c_int, C.POINTER(C.c_int), C.POINTER(C.c_int),
        C.POINTER(C.c_ulong)]
    x.XInternAtom.argtypes = [C.c_void_p, C.c_char_p, C.c_int]
    x.XInternAtom.restype = C.c_ulong

    def command(text):
        connection.send((text + '\n').encode())
        connection.echo('paint-' + str(time.monotonic_ns()))

    def placed(window, left):
        rx, ry, child = C.c_int(), C.c_int(), C.c_ulong()
        assert x.XTranslateCoordinates(d, window, view.client.root, 0, 0,
            C.byref(rx), C.byref(ry), C.byref(child))
        a = view.attributes(window)
        if a and left <= rx.value < left + 60 and 100 <= ry.value < 180:
            assert rx.value + a.width <= (1920 if left < 1920 else 3200)
            assert ry.value + a.height <= 1024
            return [rx.value, ry.value]

    windows = {}
    pids = {'core': view.core.process.pid}
    for name, lines in SETTINGS.items():
        alias = name.replace('Fvwm', 'Paint')
        for line in lines:
            command(f'*{alias}: {line}')
        command(f'Module {name} {alias}')
        windows[name] = view.wait(alias)
        pid = owned_module_pid(pids['core'], name, alias)
        assert pid and Path(f'/proc/{pid}/exe').samefile(modules / name)
        pids[name] = pid

    for quarters, output, origin in [(4, 'DUMMY0', 0), (8, 'DUMMY1', 1920),
            (5, 'DUMMY1', 1920)]:
        row = dict(quarters=quarters, output=output, positions={})
        result['steps'].append(row)
        if quarters == 5:
            run_required_xrandr(runtime, display, output_setup(271, 217),
                'quarter-step', result['operations'])
            server_state(runtime, display, 'quarter', 'DUMMY0', 271)
        atom = x.XInternAtom(d, output.encode(), 1)
        assert atom
        for name, offset in zip(windows, (100, 710)):
            left = origin + offset
            window = windows[name]
            command(f'WindowId {window} Move {left}p 100p')
            row['positions'][name] = wait_for_predicate('window placement',
                lambda: placed(window, left), time.monotonic() + 3, process=view.core)
        wait_for_predicate('adopted Form scale',
            lambda: scale_status(connection, atom, quarters, row),
            time.monotonic() + 4, process=view.core)
        time.sleep(0.15)
        # The WM can resize managed windows on a scale transition.
        # Recheck containment and separation after Form adopts its scale.
        for name, offset in zip(windows, (100, 710)):
            position = placed(windows[name], origin + offset)
            assert position, name
            row['positions'][name] = position
        assert (row['positions']['FvwmForm'][0] +
            view.attributes(windows['FvwmForm']).width <= row['positions']['FvwmButtons'][0])
        measure(view, windows, pids, row)
        if quarters == 4:
            assert row['windows']['FvwmButtons']['size'] == [220, 44]


def run(build, modules, config, out):
    out.mkdir()
    result = dict(source_sha256={}, steps=[], variant=modules.name)
    with HarnessRuntime(prefix='fvwm-repaint-') as runtime:
        observer = connection = None
        try:
            display = start_display(runtime, result, config)
            rc = runtime.root / 'config'
            rc.write_text(f'ModulePath {modules}:{build}/modules/FvwmMFL\n'
                'Style * TileCascadePlacement\nColorset 20 fg white, bg black\n'
                'AddToFunc StartFunction I Module FvwmMFL\n')
            core = runtime.start('core', [str(build / 'tests/fvwm-image-colorset-fixture'),
                '-d', display, '-f', str(rc), '-v', '-o', str(runtime.root / 'debug.log')],
                'core.log', runtime.environment({'FVWMMFL_SOCKET_PATH': str(runtime.root)}))
            endpoint = runtime.root / f"fvwm_mfl_{display.replace(':', '_')}.sock"
            wait_for_predicate('MFL', endpoint.exists, time.monotonic() + 5, process=core)
            connection = Connection(endpoint)
            connection.record()
            connection.send(b'set echo\n')
            connection.echo('paint-ready')
            client = Client(display)
            observer = SessionXErrors(client, result).install()
            exercise(NativeView(client, observer, core), connection, runtime,
                display, modules, result)
            assert core.poll() is None
            assert 'X error' not in (runtime.root / 'debug.log').read_text()
            observer.close_display()
            assert not observer.unexpected
            result['passed'] = True
        finally:
            if observer:
                observer.close_display()
            if connection:
                connection.close()
            for path in runtime.root.glob('*.log'):
                shutil.copy2(path, out / path.name)
            (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('assertions required')
    parser = argparse.ArgumentParser()
    for argument in ('build', 'variants', 'config', 'out'):
        parser.add_argument(argument, type=Path)
    args = parser.parse_args()
    args.out.mkdir()
    for index, variant in enumerate(('control', 'candidate', 'candidate',
            'control', 'control', 'candidate'), 1):
        run(args.build.resolve(), args.variants.resolve() / variant,
            args.config.resolve(), args.out / f'{index}-{variant}')
