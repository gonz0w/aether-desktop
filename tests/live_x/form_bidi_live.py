#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Observe visual Form navigation, pointer hits and scrolling on private Xvfb."""
import argparse
import base64
import ctypes as C
import os
from pathlib import Path
import resource
import shutil
import time

from colorset_live import WindowAttributes
from form_ime_isolation_live import FormPipe, find_frame, xlib
from live_x_harness import HarnessRuntime, start_display_server, wait_for_predicate
from script_transport_live import packet
from selection_live import Event
from text_evidence import attempt, scroll_columns, text_receipt
from theme_menu_live import capture


VALUES = ['אבג', 'abc אבג xyz', 'HEAD ' + 'abcdefghij ' * 16 + 'אבג TAIL']


def run(args):
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    if args.artifacts_dir is None:
        out = attempt(args.artifacts_parent.resolve())
    else:
        out = args.artifacts_dir.resolve()
        out.mkdir(parents=True, exist_ok=False)
    evidence = dict(font=args.font, locale=args.locale,
        foreground=args.foreground, background=args.background,
        operations=[], samples=[], captures=[],
        limits=dict(keys=512, width=1200, height=900,
                    installed_or_physical_qualified=False))
    sources = ('tests/live_x/form_bidi_live.py', 'modules/FvwmForm/FvwmForm.c',
               'modules/FvwmForm/ReadXServer.c', 'modules/FvwmForm/form_shaping.c')
    captures = {'rtl-left.png', 'mixed-left.png', 'field-home.png',
                'field-scrolled.png', 'long-scrolled.png'}
    with text_receipt(out, evidence, {'FvwmForm': args.module}, 'FvwmForm', sources,
                      captures):
        exercise(args, out, evidence)
        if evidence.get('module_exit') != 0:
            raise RuntimeError('Form did not exit cleanly')


def exercise(args, out, evidence):
    with HarnessRuntime(prefix='fvwm-form-bidi-') as runtime:
        process = connection = None
        descriptors = []
        try:
            _, display = start_display_server(runtime, 'Xvfb',
                ['Xvfb', '-screen', '0', '1200x900x24', '-noreset'],
                'xserver.log', time.monotonic()+10)
            environment = runtime.environment(dict(DISPLAY=display,
                LC_ALL=args.locale, LANG=args.locale, XMODIFIERS='@im=none'))
            x, xt, connection = xlib(display)
            incoming, producer = os.pipe()
            consumer, outgoing = os.pipe()
            descriptors = [incoming, producer, consumer, outgoing]
            process = runtime.start('form', [str(args.module.resolve()),
                str(outgoing), str(incoming), '/dev/null', '0', '0',
                'FormBidi'], 'form.log', environment=environment,
                pass_fds=(incoming, outgoing))
            for fd in (incoming, outgoing):
                os.close(fd)
                descriptors.remove(fd)
            transport = FormPipe(consumer)
            transport.receive(lambda: any('Send_ConfigInfo' in c
                                         for c in transport.commands))
            os.write(producer, packet(1 << 18, (0, 0, 0),
                                     '*FvwmFormDefaultRead y'))
            os.write(producer, packet(1 << 19))
            transport.receive(lambda: sum('Send_ConfigInfo' in c
                                          for c in transport.commands) >= 2)
            config = ['Position 0', 'InputFont '+args.font,
                'Fore '+args.foreground, 'Back '+args.background,
                'ItemFore '+args.foreground, 'ItemBack '+args.background]
            for i, value in enumerate(VALUES):
                config += ['Line left', 'InputHex t%d 24 x%s' %
                           (i, value.encode().hex())]
            config += ['Line left', 'Button restart "Reset" F10',
                'Button continue "Observe" F12', 'Command Nop bidi-values '+
                ' '.join('x$(t%d:Base64)' % i for i in range(len(VALUES)))]
            for line in config:
                os.write(producer, packet(1 << 18, (0, 0, 0), '*FormBidi'+line))
            os.write(producer, packet(1 << 19))
            transport.receive(lambda: 'NOP FINISHED STARTUP' in transport.commands)
            shown = wait_for_predicate('bidi Form frame', lambda:
                find_frame(x, connection, 'FormBidi'),
                time.monotonic()+5, process=process)
            a = WindowAttributes()
            wait_for_predicate('mapped bidi Form', lambda:
                x.XGetWindowAttributes(connection, shown, C.byref(a)) and
                a.map_state == 2, time.monotonic()+5, process=process)
            x.XSetInputFocus(connection, shown, 1, 0)
            x.XSync(connection, 0)
            P, W = C.c_void_p, C.c_ulong
            rr, parent, count = W(), W(), C.c_uint()
            children = C.POINTER(W)()
            assert x.XQueryTree(connection, shown, C.byref(rr), C.byref(parent),
                                C.byref(children), C.byref(count))
            try:
                controls = list(children[:count.value])
            finally:
                if children:
                    x.XFree(children)
            assert len(controls) == len(VALUES)+2, controls
            fields = controls[:len(VALUES)]
            x.XGetImage.argtypes = [P, W, C.c_int, C.c_int, C.c_uint,
                                   C.c_uint, W, C.c_int]
            x.XGetImage.restype = P
            x.XGetPixel.argtypes = [P, C.c_int, C.c_int]
            x.XGetPixel.restype = W
            x.XDestroyImage.argtypes = [P]
            x.XSendEvent.argtypes = [P, W, C.c_int, C.c_long, C.POINTER(Event)]
            x.XClearArea.argtypes = [P, W, C.c_int, C.c_int, C.c_uint,
                                    C.c_uint, C.c_int]
            key_count = 0

            def key(symbol, control=False):
                nonlocal key_count
                key_count += 1
                assert key_count <= evidence['limits']['keys']
                code = x.XKeysymToKeycode(connection, symbol)
                modifier = x.XKeysymToKeycode(connection, 0xffe3)
                assert code and modifier
                if control:
                    assert xt.XTestFakeKeyEvent(connection, modifier, 1, 0)
                for down in (1, 0):
                    assert xt.XTestFakeKeyEvent(connection, code, down, 0)
                if control:
                    assert xt.XTestFakeKeyEvent(connection, modifier, 0, 0)
                x.XSync(connection, 0)

            def observe(expected, label):
                prefix = 'Nop bidi-values '
                previous = sum(c.startswith(prefix) for c in transport.commands)
                key(0xffc9)
                transport.receive(lambda: sum(c.startswith(prefix)
                    for c in transport.commands) > previous)
                raw = [c for c in transport.commands if c.startswith(prefix)][-1]
                actual = [base64.urlsafe_b64decode(v[1:]+'===').decode()
                          for v in raw[len(prefix):].split()]
                row = dict(label=label, expected=[v.encode().hex() for v in expected],
                           actual=[v.encode().hex() for v in actual])
                evidence['operations'].append(row)
                assert actual == expected, row

            def reset(index):
                key(0xffc7)
                for _ in range(index):
                    key(0xff09)
                observe(VALUES, 'reset-%d' % index)

            def raster(target):
                previous, changed = None, time.monotonic()

                def sample():
                    nonlocal previous, changed
                    a = WindowAttributes()
                    assert x.XGetWindowAttributes(connection, target, C.byref(a))
                    assert a.map_state == 2 and 0 < a.width <= 1200 and 0 < a.height <= 900
                    image = x.XGetImage(connection, target, 0, 0, a.width, a.height,
                                        W(-1).value, 2)
                    assert image
                    try:
                        rows = [[x.XGetPixel(image, px, py) for px in range(a.width)]
                                for py in range(a.height)]
                    finally:
                        x.XDestroyImage(image)
                    if rows != previous:
                        previous, changed = rows, time.monotonic()
                    return rows if time.monotonic()-changed >= .08 else None

                return wait_for_predicate('stable bidi pixels', sample,
                                           time.monotonic()+3, process=process)

            def caret(target, label):
                rows = raster(target)
                width, height = len(rows[0]), len(rows)
                background = rows[2][2]
                scanline, columns = next((y, [px for px in range(3, width-2)
                    if rows[y][px] != background]) for y in range(2, height-2)
                    if any(rows[y][px] != background for px in range(3, width-2)))
                assert len(columns) == 1, (label, scanline, columns)
                result = columns[0]+1
                evidence['samples'].append(dict(label=label, caret_x=result,
                    scanline=scanline, width=width, height=height))
                return result, rows

            def screenshot(label, rows=None):
                path = out/(label+'.png')
                evidence['captures'].append(dict(name=path.name,
                    sha256=capture(path, raster(shown) if rows is None else rows)))

            def marker(index, offset, label):
                key(ord('x'))
                expected = list(VALUES)
                expected[index] = VALUES[index][:offset]+'x'+VALUES[index][offset:]
                observe(expected, label)

            def logical(index, offset):
                reset(index)
                key(0xff50)
                for _ in range(offset):
                    key(ord('f'), control=True)

            observe(VALUES, 'initial-original-bytes')
            reset(0)
            key(0xff50)
            home, _ = caret(fields[0], 'rtl-home')
            key(0xff51)
            left, _ = caret(fields[0], 'rtl-left')
            assert left < home
            screenshot('rtl-left')
            marker(0, 1, 'rtl-Home-Left')
            reset(0)
            key(0xff57)
            end, _ = caret(fields[0], 'rtl-end')
            key(0xff53)
            right, _ = caret(fields[0], 'rtl-right')
            assert right > end
            marker(0, 2, 'rtl-End-Right')
            logical(1, 5)
            initial, _ = caret(fields[1], 'mixed-logical-five')
            key(0xff51)
            moved, _ = caret(fields[1], 'mixed-visual-left')
            assert moved < initial
            screenshot('mixed-left')
            marker(1, 6, 'mixed-visual-left')
            logical(1, 5)
            key(ord('b'), control=True)
            marker(1, 4, 'mixed-logical-backward')
            logical(1, 5)
            key(0xff53)
            moved, _ = caret(fields[1], 'mixed-visual-right')
            assert moved > initial
            # The strong caret on the right of the embedded RTL run
            # belongs to the following LTR space, after all three letters.
            marker(1, 7, 'mixed-visual-right')

            for index, offset in ((1, 5), (2, len(VALUES[2])-3)):
                if index == 1:
                    logical(index, offset)
                else:
                    reset(index)
                    key(0xff50)
                    home_x, home_rows = caret(fields[index], 'long-home')
                    screenshot('field-home', home_rows)
                    key(0xff57)
                    for _ in range(3):
                        key(ord('b'), control=True)
                edge, rows = caret(fields[index], 'pointer-%d-before' % index)
                if index == 2:
                    screenshot('field-scrolled', rows)
                    evidence['scroll_changed_columns'] = scroll_columns(
                        home_rows, rows, home_x, edge)
                    screenshot('long-scrolled')
                event = Event()
                event.button.type, event.button.display = 4, connection
                event.button.window, event.button.root = fields[index], rr.value
                event.button.same_screen, event.button.button = 1, 1
                event.button.x, event.button.y = edge, 5
                assert x.XSendEvent(connection, fields[index], 0, 1 << 2, C.byref(event))
                x.XSync(connection, 0)
                after, _ = caret(fields[index], 'pointer-%d-after' % index)
                assert after == edge, (index, edge, after)
                marker(index, offset, 'pointer-insertion-%d' % index)

            logical(1, 5)
            edge, before = caret(fields[1], 'expose-before')
            scanline = evidence['samples'][-1]['scanline']
            assert before[scanline][edge-1] != before[2][2]
            x.XClearArea(connection, fields[1], edge-1, scanline, 1, 1, 1)
            x.XSync(connection, 0)
            wait_for_predicate('complete bidi field after partial expose',
                lambda: raster(fields[1]) == before, time.monotonic()+3,
                process=process)
            observe(VALUES, 'expose-preserves-bytes')
            evidence['keys'] = key_count
        finally:
            if connection:
                x.XCloseDisplay(connection)
            if process:
                process.close(time.monotonic()+3)
                evidence['module_exit'] = process.poll()
            for child in runtime.processes:
                if child.log_path.exists():
                    shutil.copyfile(child.log_path, out/child.log_path.name)
            for fd in descriptors:
                os.close(fd)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--module', type=Path, required=True)
    output = parser.add_mutually_exclusive_group(required=True)
    output.add_argument('--artifacts-dir', type=Path)
    output.add_argument('--artifacts-parent', type=Path)
    parser.add_argument('--locale', default='C.UTF-8')
    parser.add_argument('--font', default='xft:DejaVu Sans:pixelsize=16')
    parser.add_argument('--foreground', default='black')
    parser.add_argument('--background', default='white')
    run(parser.parse_args())
