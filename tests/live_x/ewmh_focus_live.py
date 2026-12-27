#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Observe ICCCM focus models, EWMH activation and window-state lifecycle."""
import argparse
import ctypes as C
import hashlib
import json
from pathlib import Path
import shutil
import time
import traceback

from geometry_transition_live import Client
from live_x_harness import HarnessRuntime, start_display_server, wait_for_predicate
from mfl_stream_live import Connection


class WMHints(C.Structure):
    _fields_ = [('flags', C.c_long), ('input', C.c_int),
        ('initial_state', C.c_int), ('icon_pixmap', C.c_ulong),
        ('icon_window', C.c_ulong), ('icon_x', C.c_int), ('icon_y', C.c_int),
        ('icon_mask', C.c_ulong), ('window_group', C.c_ulong)]


class Message(C.Structure):
    _fields_ = [('type', C.c_int), ('serial', C.c_ulong),
        ('send_event', C.c_int), ('display', C.c_void_p),
        ('window', C.c_ulong), ('message_type', C.c_ulong),
        ('format', C.c_int), ('data', C.c_long * 5)]


class Property(C.Structure):
    _fields_ = [('type', C.c_int), ('serial', C.c_ulong),
        ('send_event', C.c_int), ('display', C.c_void_p),
        ('window', C.c_ulong), ('atom', C.c_ulong),
        ('time', C.c_ulong), ('state', C.c_int)]


class Event(C.Union):
    _fields_ = [('message', Message), ('property', Property),
               ('pad', C.c_long * 24)]


def run(args):
    args.artifacts_dir.mkdir(parents=True, exist_ok=True)
    evidence = dict(status='running', models=[], lifecycle=[], failures=[],
                    limits=['private Linux X server'])
    source = Path(__file__).resolve().parents[2]
    evidence['sha256'] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in [Path(__file__), args.fvwm, args.mfl,
                  source / 'fvwm/focus.c', source / 'fvwm/ewmh_events.c']}
    with HarnessRuntime(prefix='fvwm-ewmh-focus-') as runtime:
        clients, connection, core = [], None, None
        try:
            _, display = start_display_server(runtime, 'Xvfb',
                ['Xvfb', '-screen', '0', '1024x768x24', '-noreset'],
                'xserver.log', time.monotonic() + 10)
            config = runtime.root / 'config'
            config.write_text(f'ModulePath {args.mfl.parent}\n'
                'Style * TileCascadePlacement, ClickToFocus, !FPGrabFocus, '
                '!FPGrabFocusTransient, !FPLenient, FPFocusByProgram\n'
                'AddToFunc EWMHActivateWindowFunc I Iconify off\n'
                '+ I Focus\n+ I Raise\n'
                'AddToFunc StartFunction I Module FvwmMFL\n')
            core = runtime.start('core', [str(args.fvwm), '-d', display,
                '-f', str(config)], 'core.log', runtime.environment({
                    'HOME': str(runtime.root), 'FVWM_USERDIR': str(runtime.root),
                    'FVWMMFL_SOCKET_PATH': str(runtime.root)}))
            endpoint = runtime.root / ('fvwm_mfl_' + display.replace(':', '_') + '.sock')
            wait_for_predicate('focus endpoint', endpoint.exists,
                               time.monotonic() + 10, process=core)
            connection = Connection(endpoint)
            connection.record()
            connection.send(b'set echo\n')
            connection.echo('focus-ready')
            observer = Client(display)
            clients.append(observer)
            x, d = observer.x, observer.display
            signatures = {
                'XInternAtom': ([C.c_void_p, C.c_char_p, C.c_int], C.c_ulong),
                'XChangeProperty': ([C.c_void_p, C.c_ulong, C.c_ulong, C.c_ulong,
                    C.c_int, C.c_int, C.c_void_p, C.c_int], C.c_int),
                'XGetWindowProperty': ([C.c_void_p, C.c_ulong, C.c_ulong,
                    C.c_long, C.c_long, C.c_int, C.c_ulong, C.POINTER(C.c_ulong),
                    C.POINTER(C.c_int), C.POINTER(C.c_ulong), C.POINTER(C.c_ulong),
                    C.POINTER(C.c_void_p)], C.c_int),
                'XSetWMHints': ([C.c_void_p, C.c_ulong, C.POINTER(WMHints)], C.c_int),
                'XSetWMProtocols': ([C.c_void_p, C.c_ulong, C.POINTER(C.c_ulong),
                    C.c_int], C.c_int),
                'XSendEvent': ([C.c_void_p, C.c_ulong, C.c_int, C.c_long,
                    C.POINTER(Event)], C.c_int),
                'XCheckTypedWindowEvent': ([C.c_void_p, C.c_ulong, C.c_int,
                    C.POINTER(Event)], C.c_int),
                'XGetInputFocus': ([C.c_void_p, C.POINTER(C.c_ulong),
                    C.POINTER(C.c_int)], C.c_int),
                'XSetInputFocus': ([C.c_void_p, C.c_ulong, C.c_int, C.c_ulong], C.c_int),
                'XIconifyWindow': ([C.c_void_p, C.c_ulong, C.c_int], C.c_int),
                'XWithdrawWindow': ([C.c_void_p, C.c_ulong, C.c_int], C.c_int),
            }
            for name, (arguments, result) in signatures.items():
                getattr(x, name).argtypes, getattr(x, name).restype = arguments, result
            atom = lambda name: x.XInternAtom(d, name.encode(), 0)

            def wait(label, predicate):
                return wait_for_predicate(label, predicate,
                    time.monotonic() + 5, process=core)

            def command(text):
                connection.send((text + '\n').encode())
                connection.echo('focus-command')

            def prop(window, name, kind):
                actual, count, after = C.c_ulong(), C.c_ulong(), C.c_ulong()
                fmt, data = C.c_int(), C.c_void_p()
                status = x.XGetWindowProperty(d, window, atom(name), 0, 4096,
                    0, 0, C.byref(actual), C.byref(fmt), C.byref(count),
                    C.byref(after), C.byref(data))
                try:
                    assert status == 0 and after.value == 0, (name, status)
                    if actual.value == 0:
                        return None
                    assert actual.value == atom(kind) and fmt.value == 32, name
                    assert count.value <= 4096
                    values = C.cast(data, C.POINTER(C.c_ulong))
                    return [values[i] & 0xffffffff for i in range(count.value)]
                finally:
                    if data:
                        x.XFree(data)

            def focus():
                window, revert = C.c_ulong(), C.c_int()
                x.XGetInputFocus(d, C.byref(window), C.byref(revert))
                return window.value

            def active():
                value = prop(observer.root, '_NET_ACTIVE_WINDOW', 'WINDOW')
                assert value is not None and len(value) == 1, value
                return value[0]

            def state(window, expected):
                def observed():
                    value = prop(window, 'WM_STATE', 'WM_STATE')
                    if expected == 0:
                        return {'property': value} if value is None or (len(value) == 2 and value[0] == 0) else None
                    return value if value and len(value) == 2 and value[0] == expected else None
                value = wait('WM_STATE ' + str(expected), observed)
                evidence['lifecycle'].append(dict(window=window, expected=expected, observed=value))
                return value

            def messages(window):
                found, event = [], Event()
                while x.XCheckTypedWindowEvent(d, window, 33, C.byref(event)):
                    message = event.message
                    if message.message_type == atom('WM_PROTOCOLS'):
                        assert message.format == 32
                        if message.data[0] == atom('WM_TAKE_FOCUS'):
                            found.append(message.data[1] & 0xffffffff)
                return found

            def timestamp(window):
                event = Event()
                while x.XCheckTypedWindowEvent(d, window, 28, C.byref(event)):
                    pass
                value = C.c_ulong(1)
                marker = atom('_DESKTOP_FOCUS_PROBE_TIME')
                x.XChangeProperty(d, window, marker, atom('CARDINAL'), 32, 0,
                                  C.byref(value), 1)
                x.XSync(d, 0)
                def observed():
                    while x.XCheckTypedWindowEvent(d, window, 28, C.byref(event)):
                        if event.property.atom == marker:
                            return event.property.time
                    return None
                return wait('server property timestamp', observed)

            def request(window, time_, source_id=2, fmt=32):
                event = Event()
                event.message = Message(type=33, display=d, window=window,
                    message_type=atom('_NET_ACTIVE_WINDOW'), format=fmt,
                    data=(C.c_long * 5)(source_id, time_, active(), 0, 0))
                assert x.XSendEvent(d, observer.root, 0,
                    (1 << 20) | (1 << 19), C.byref(event))
                x.XSync(d, 0)

            def create(name, accepts, take):
                target = x.XCreateSimpleWindow(d, observer.root,
                    100, 100, 180, 100, 0, 0, 0)
                assert target
                x.XStoreName(d, target, name.encode())
                x.XSelectInput(d, target, (1 << 17) | (1 << 22) | (1 << 21))
                hint = WMHints(flags=1, input=accepts)
                x.XSetWMHints(d, target, C.byref(hint))
                if take:
                    protocols = (C.c_ulong * 1)(atom('WM_TAKE_FOCUS'))
                    x.XSetWMProtocols(d, target, protocols, 1)
                x.XMapWindow(d, target)
                x.XSync(d, 0)
                state(target, 1)
                return target

            sentinel = create('Focus sentinel', True, False)
            windows = [sentinel]
            for name, accepts, take in [('passive', True, False),
                    ('locally-active', True, True), ('globally-active', False, True),
                    ('no-input', False, False)]:
                window = create(name, accepts, take)
                windows.append(window)
                request(sentinel, timestamp(sentinel))
                wait('sentinel focus', lambda: focus() == sentinel and active() == sentinel)
                messages(window)
                stamp = timestamp(window)
                request(window, stamp, source_id=1 if accepts else 2)
                received = []
                if take:
                    def offered():
                        received.extend(messages(window))
                        return received or None
                    wait('WM_TAKE_FOCUS ' + name, offered)
                    assert all(t != 0 and ((t-stamp) & 0xffffffff) < 0x80000000
                               for t in received), (name, stamp, received)
                    before_reply = focus()
                    if not accepts:
                        assert before_reply != window
                    # The active client honors the real server timestamp in
                    # the offer and takes focus itself, as the protocol asks.
                    x.XSetInputFocus(d, window, 1, received[-1])
                    x.XSync(d, 0)
                if accepts or take:
                    wait('activated ' + name, lambda: focus() == window and active() == window)
                else:
                    # Negative observations require a bounded quiet interval.
                    deadline = time.monotonic() + 0.25
                    while time.monotonic() < deadline:
                        assert focus() != window and active() != window
                        received.extend(messages(window))
                        time.sleep(0.01)
                    assert not received
                if not take:
                    assert not messages(window)
                evidence['models'].append(dict(name=name, input=accepts,
                    take_focus=take, request_time=stamp, offers=received,
                    input_focus=focus(), active_window=active()))

            # Refused requests cannot focus a different, live passive client.
            request(sentinel, 0, 0)
            wait('legacy activation', lambda: active() == sentinel and focus() == sentinel)
            target = windows[1]
            request(target, timestamp(target), 3)
            request(target, timestamp(target), 1, 16)
            command('Nop')
            deadline = time.monotonic() + 0.2
            while time.monotonic() < deadline:
                assert active() == sentinel and focus() == sentinel
                time.sleep(0.01)
            evidence['invalid_activation_retained'] = True
            # A valid but older timestamp is distinct from CurrentTime.
            older = evidence['models'][0]['request_time']
            history = evidence['older_activation'] = []
            for source_id in (1, 2):
                newer = timestamp(sentinel)
                assert 0 < ((newer - older) & 0xffffffff) < 0x80000000
                request(sentinel, newer, 2)
                wait('newer sentinel', lambda:
                     active() == sentinel and focus() == sentinel)
                request(target, older, source_id)
                if source_id == 1:
                    command('Nop')
                    deadline = time.monotonic() + 0.2
                    while time.monotonic() < deadline:
                        assert active() == sentinel and focus() == sentinel
                        time.sleep(0.01)
                else:
                    wait('older pager activation', lambda:
                         active() == target and focus() == target)
                history.append(dict(source=source_id, older=older, newer=newer,
                    active=active(), focus=focus()))
            request(sentinel, 0, 1)
            wait('zero-time application recovery', lambda:
                 active() == sentinel and focus() == sentinel)
            assert x.XIconifyWindow(d, target, 0)
            x.XSync(d, 0)
            iconic = state(target, 3)
            assert iconic[1]
            # The ICCCM icon XID belongs to a live server window.
            assert observer.geometry(iconic[1])[2] > 0
            evidence['icon_geometry'] = observer.geometry(iconic[1])
            x.XMapWindow(d, target)
            x.XSync(d, 0)
            state(target, 1)
            assert x.XWithdrawWindow(d, target, 0)
            x.XSync(d, 0)
            state(target, 0)
            wait('withdrawn client removed', lambda:
                 target not in (prop(observer.root, '_NET_CLIENT_LIST', 'WINDOW') or []))
            x.XMapWindow(d, target)
            x.XSync(d, 0)
            state(target, 1)
            wait('remapped client published', lambda:
                 target in prop(observer.root, '_NET_CLIENT_LIST', 'WINDOW'))
            request(target, timestamp(target))
            wait('remapped focus', lambda: focus() == target and active() == target)
            dead = target
            x.XDestroyWindow(d, target)
            windows.remove(target)
            x.XSync(d, 0)
            wait('destroyed client removed', lambda:
                 dead not in prop(observer.root, '_NET_CLIENT_LIST', 'WINDOW'))
            request(dead, timestamp(sentinel))
            request(sentinel, timestamp(sentinel))
            wait('activation after dead request', lambda:
                 focus() == sentinel and active() == sentinel)
            evidence['dead_request_recovery'] = True
            connection.send(b'Restart\n')
            connection.expect_closed()
            connection.close()
            connection = None

            def reconnect():
                try:
                    return Connection(endpoint)
                except (ConnectionRefusedError, FileNotFoundError):
                    return None

            connection = wait_for_predicate('replacement MFL', reconnect,
                time.monotonic()+12, process=core)
            connection.record()
            connection.send(b'set echo\n')
            connection.echo('restarted')
            wait('restart adoption', lambda: set(windows) ==
                set(prop(observer.root, '_NET_CLIENT_LIST', 'WINDOW') or []))
            for window in windows:
                state(window, 1)
            evidence['restart_adopted'] = windows.copy()
            for window in windows:
                x.XDestroyWindow(d, window)
            x.XSync(d, 0)
            command('Nop')
            connection.send(b'Quit\n')
            assert core.wait_until_exit(time.monotonic() + 5) == 0
            evidence['status'] = 'passed'
        except BaseException as failure:
            evidence['failures'].append(dict(type=type(failure).__name__,
                message=str(failure), traceback=traceback.format_exc()))
            evidence['status'] = 'failed'
            raise
        finally:
            if connection:
                connection.close()
            for client in clients:
                client.close()
            for process in reversed(runtime.processes):
                process.close(time.monotonic() + 5)
            for path in runtime.root.iterdir():
                if path.is_file() and (path.suffix == '.log' or path.name == 'config'):
                    shutil.copy2(path, args.artifacts_dir / path.name)
            evidence['children_after_cleanup'] = {p.name: p.poll() for p in runtime.processes}
            (args.artifacts_dir / 'evidence.json').write_text(
                json.dumps(evidence, indent=2) + '\n')
    print('ICCCM focus and lifecycle passed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ['fvwm', 'mfl', 'artifacts-dir']:
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    args.fvwm, args.mfl = args.fvwm.resolve(), args.mfl.resolve()
    run(args)
