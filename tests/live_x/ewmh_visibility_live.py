#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
"""Observe independent EWMH visibility in the real pager and IconMan."""
import argparse
import ctypes as C
import hashlib
import json
from pathlib import Path
import shutil
import time

from colorset_live import WindowAttributes
from geometry_transition_live import Client
from legacy_property_live import Event
from live_x_harness import HarnessRuntime, start_display_server, wait_for_predicate
from mfl_stream_live import Connection


def run(options):
    options.artifacts_dir.mkdir(parents=True, exist_ok=True)
    evidence = {'binaries': {name: hashlib.sha256(getattr(options, name).read_bytes()).hexdigest()
        for name in ('fvwm', 'mfl', 'pager', 'iconman')}, 'observations': []}
    with HarnessRuntime(prefix='fvwm-ewmh-visibility-') as runtime:
        clients, control = [], None
        try:
            display = options.display
            if display is None:
                _, display = start_display_server(runtime, 'Xvfb',
                    ['Xvfb', '-screen', '0', '800x600x24', '-noreset'],
                    'xserver.log', time.monotonic() + 10)
            target = Client(display)
            clients.append(target)
            x, d, root = target.x, target.display, target.root
            pointer, window = C.c_void_p, C.c_ulong
            signatures = {
                'XInternAtom': ([pointer, C.c_char_p, C.c_int], window),
                'XFetchName': ([pointer, window, C.POINTER(pointer)], C.c_int),
                'XGetWindowAttributes': ([pointer, window,
                    C.POINTER(WindowAttributes)], C.c_int),
                'XGetWindowProperty': ([pointer, window, window, C.c_long,
                    C.c_long, C.c_int, window, C.POINTER(window),
                    C.POINTER(C.c_int), C.POINTER(window), C.POINTER(window),
                    C.POINTER(pointer)], C.c_int),
                'XSendEvent': ([pointer, window, C.c_int, C.c_long,
                    C.POINTER(Event)], C.c_int),
                'XGetImage': ([pointer, window, C.c_int, C.c_int, C.c_uint,
                    C.c_uint, C.c_ulong, C.c_int], pointer),
                'XGetPixel': ([pointer, C.c_int, C.c_int], C.c_ulong),
                'XDestroyImage': ([pointer], C.c_int),
            }
            for name, (args, result) in signatures.items():
                function = getattr(x, name)
                function.argtypes, function.restype = args, result

            def atom(name):
                return x.XInternAtom(d, name.encode(), 0)

            def children(parent):
                returned_root, returned_parent, count = window(), window(), C.c_uint()
                values = C.POINTER(window)()
                assert x.XQueryTree(d, parent, C.byref(returned_root),
                    C.byref(returned_parent), C.byref(values), C.byref(count))
                try:
                    assert count.value <= 512, count.value
                    return [values[i] for i in range(count.value)]
                finally:
                    if values:
                        x.XFree(values)

            def descendants(parent):
                found, queue = {}, [(parent, 0)]
                while queue:
                    owner, depth = queue.pop(0)
                    assert depth <= 5 and len(found) <= 512
                    for child in children(owner):
                        found[child] = owner
                        queue.append((child, depth + 1))
                return found

            def title(value):
                name = pointer()
                if not x.XFetchName(d, value, C.byref(name)):
                    return None
                try:
                    return C.string_at(name).decode() if name.value else None
                finally:
                    if name.value:
                        x.XFree(name)

            def named(name):
                managed = property_values(root, '_NET_CLIENT_LIST', 'WINDOW')
                evidence['module_titles'] = [title(value) for value in managed]
                for value in managed:
                    if title(value) == name:
                        attrs = WindowAttributes()
                        if x.XGetWindowAttributes(d, value, C.byref(attrs)) and attrs.map_state == 2:
                            return value
                return None

            def property_values(value, name, kind):
                actual, count, after = window(), window(), window()
                fmt, data = C.c_int(), pointer()
                assert x.XGetWindowProperty(d, value, atom(name),
                    0, 64, 0, atom(kind), C.byref(actual), C.byref(fmt),
                    C.byref(count), C.byref(after), C.byref(data)) == 0
                try:
                    if not actual.value:
                        return []
                    assert actual.value == atom(kind) and fmt.value == 32 and not after.value
                    return list(C.cast(data, C.POINTER(window))[:count.value])
                finally:
                    if data.value:
                        x.XFree(data)

            def states(value):
                return property_values(value, '_NET_WM_STATE', 'ATOM')

            def send(value, action, first, second=None):
                event = Event()
                message = event.message
                message.type, message.display, message.window = 33, d, value
                message.message_type, message.format = atom('_NET_WM_STATE'), 32
                message.data[:] = [action, atom(first), atom(second) if second else 0, 1, 0]
                assert x.XSendEvent(d, root, 0, (1 << 19) | (1 << 20), C.byref(event))

            config = runtime.root / 'config'
            module_path = ':'.join(str(path) for path in dict.fromkeys(
                getattr(options, name).parent for name in ('mfl', 'pager', 'iconman')))
            config.write_text(f'ModulePath {module_path}\n'
                'DesktopSize 1 1\nDesktopName 0 FvwmPager\n'
                'Style * TileCascadePlacement\n'
                'Style FvwmPager WindowListSkip, !Title, BorderWidth 0, HandleWidth 0\n'
                'Style FvwmIconMan WindowListSkip, !Title, BorderWidth 0, HandleWidth 0\n'
                '*FvwmPager: Geometry 400x280+0+310\n'
                '*FvwmPager: NoDeskLabels\n*FvwmPager: NoMonitorLabels\n'
                '*FvwmPager: UseSkipList\n'
                '*FvwmIconMan: NumManagers 1\n'
                '*FvwmIconMan: Show class=VisibilityTarget\n'
                '*FvwmIconMan: UseWinList true\n'
                '*FvwmIconMan: ManagerGeometry 1x1+430+350\n'
                '*FvwmIconMan: ButtonGeometry 240x40\n'
                '*FvwmIconMan: Background #112233\n'
                '*FvwmIconMan: Foreground white\n'
                '*FvwmIconMan: Title VisibilityEmpty\n'
                '*FvwmIconMan: TitleButton flat white #112233\n'
                '*FvwmIconMan: PlainButton flat white #00ff00\n'
                '*FvwmIconMan: SelectButton flat white #00ff00\n'
                '*FvwmIconMan: FocusButton flat white #00ff00\n'
                '*FvwmIconMan: FocusAndSelectButton flat white #00ff00\n'
                '*FvwmIconMan: Format %t\n'
                'AddToFunc StartFunction I Module FvwmMFL\n')
            core = runtime.start('core', [str(options.fvwm), '-d', display,
                '-f', str(config), '-v', '-o', str(runtime.root / 'debug.log')],
                'core.log', runtime.environment({'FVWMMFL_SOCKET_PATH': str(runtime.root)}))
            endpoint = runtime.root / f"fvwm_mfl_{display.replace(':', '_')}.sock"
            wait_for_predicate('MFL endpoint', endpoint.exists,
                time.monotonic() + 10, process=core)
            control = Connection(endpoint)
            control.record()
            control.send(b'set echo\nModule FvwmPager 0 0\nModule FvwmIconMan\n')
            control.echo('visibility-modules-started')
            pager = wait_for_predicate('mapped pager', lambda: named('FvwmPager'),
                time.monotonic() + 10, process=core)
            iconman = wait_for_predicate('mapped IconMan', lambda: named('VisibilityEmpty'),
                time.monotonic() + 10, process=core)
            before = descendants(pager)
            # IconMan needs resource, class, icon and title before it
            # considers the record complete. Publish them before mapping.
            target.window = x.XCreateSimpleWindow(d, root, 50, 50, 200, 120, 0, 0, 0)
            x.XStoreName(d, target.window, b'VisibilityTarget')
            x.XSetIconName.argtypes = [pointer, window, C.c_char_p]
            x.XSetIconName(d, target.window, b'VisibilityTarget')
            x.XChangeProperty.argtypes = [pointer, window, window, window,
                C.c_int, C.c_int, C.c_char_p, C.c_int]
            names = b'visibility\0VisibilityTarget\0'
            x.XChangeProperty(d, target.window, atom('WM_CLASS'), atom('STRING'),
                8, 0, names, len(names))
            x.XMapWindow(d, target.window)
            x.XSync(d, 0)
            wait_for_predicate('managed target', lambda: target.frame(),
                time.monotonic() + 5, process=core)

            def miniature():
                created = set(descendants(pager)) - set(before)
                assert len(created) <= 2, created
                return next(iter(created)) if len(created) == 1 else None

            mini = wait_for_predicate('target pager miniature', miniature,
                time.monotonic() + 5, process=core)
            witness = Client(display)
            clients.append(witness)
            witness.create()
            wait_for_predicate('managed witness', lambda: witness.frame(),
                time.monotonic() + 5, process=core)

            def appearance():
                parents = descendants(pager)
                assert mini in parents
                px, py, pw, ph = target.geometry(mini)
                _, _, parent_width, parent_height = target.geometry(parents[mini])
                in_pager = px < parent_width and py < parent_height and px + pw > 0 and py + ph > 0
                attrs = WindowAttributes()
                assert x.XGetWindowAttributes(d, iconman, C.byref(attrs))
                green = 0
                if attrs.map_state == 2:
                    assert 0 < attrs.width <= 512 and 0 < attrs.height <= 256
                    image = x.XGetImage(d, iconman, 0, 0, attrs.width, attrs.height,
                        C.c_ulong(-1).value, 2)
                    assert image
                    try:
                        green = sum(x.XGetPixel(image, xx, yy) == 0x00ff00
                            for yy in range(0, attrs.height, 2)
                            for xx in range(0, attrs.width, 2))
                    finally:
                        x.XDestroyImage(image)
                return dict(pager=in_pager, iconman=green > 100,
                    miniature=[px, py, pw, ph], iconman_green_samples=green)

            pager_hint, taskbar_hint = '_NET_WM_STATE_SKIP_PAGER', '_NET_WM_STATE_SKIP_TASKBAR'
            sequence = [(None, None, None, True, True),
                (1, pager_hint, None, False, True),
                (0, pager_hint, None, True, True),
                (1, taskbar_hint, None, True, False),
                (0, taskbar_hint, None, True, True),
                (2, pager_hint, taskbar_hint, False, False),
                (2, taskbar_hint, pager_hint, True, True)]
            for index, (action, first, second, show_pager, show_iconman) in enumerate(sequence):
                if action is not None:
                    send(target.window, action, first, second)
                    send(witness.window, index % 2, taskbar_hint)
                    x.XSync(d, 0)
                    wait_for_predicate('ordered state witness', lambda:
                        (atom(taskbar_hint) in states(witness.window)) == bool(index % 2),
                        time.monotonic() + 5, process=core)

                def settled():
                    observed = appearance()
                    evidence['pending_observation'] = dict(
                        request=[action, first, second],
                        expected=dict(pager=show_pager, iconman=show_iconman),
                        **observed)
                    return observed if (observed['pager'], observed['iconman']) == (
                        show_pager, show_iconman) else None

                observed = wait_for_predicate(f'consumer visibility {index}', settled,
                    time.monotonic() + 5, process=core)
                evidence['observations'].append(dict(request=[action, first, second],
                    expected=dict(pager=show_pager, iconman=show_iconman), **observed))
                evidence.pop('pending_observation', None)
            evidence['outcome'] = 'pass'
        except BaseException as error:
            evidence['outcome'], evidence['error'] = 'fail', str(error)
            raise
        finally:
            if control:
                control.close()
            for client in reversed(clients):
                client.close()
            for path in runtime.root.iterdir():
                if path.is_file():
                    shutil.copy2(path, options.artifacts_dir / path.name)
            (options.artifacts_dir / 'results.json').write_text(json.dumps(evidence, indent=2) + '\n')
    print('Independent pager and IconMan visibility passed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('fvwm', 'mfl', 'pager', 'iconman', 'artifacts-dir'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--display')
    options = parser.parse_args()
    for name in ('fvwm', 'mfl', 'pager', 'iconman', 'artifacts_dir'):
        setattr(options, name, getattr(options, name).resolve())
    run(options)
