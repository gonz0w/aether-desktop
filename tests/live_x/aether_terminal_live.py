#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
"""Exercise two managed Zsh terminals for the Aether Desktop handoff."""
import argparse
import ctypes as C
import hashlib
import json
from pathlib import Path
import platform
import re
import select
import shutil
import time

from desktop_live import connect_client
from inspector_live import NativeView
from live_x_harness import HarnessError, HarnessRuntime, start_display_server
from live_x_harness import wait_for_predicate
from mfl_stream_live import Connection
from session_x_errors import SessionXErrors


TITLES = ('Aether Terminal', 'Aether Terminal 2')
WINDOW_EVENT = re.compile(
    rb'{"window_name":{"window":"0x([0-9a-f]{1,8})",'
    rb'"name":"(Aether Terminal|Aether Terminal 2)"}}\n')


class Records:
    """Bound every record and total work on one actual MFL connection."""

    def __init__(self, connection):
        self.connection = connection
        self.count = 0
        self.wire = b''

    def next(self, deadline):
        connection = self.connection
        while b'\n' not in connection.pending:
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not select.select(
                    [connection.socket], [], [], remaining)[0]:
                raise HarnessError('MFL record deadline expired')
            block = connection.socket.recv(4096)
            if not block:
                raise HarnessError('unexpected MFL EOF')
            connection.pending += block
            if len(connection.pending) > 65536:
                raise HarnessError('MFL record exceeds fixture limit')
        self.count += 1
        if self.count > 256:
            raise HarnessError('MFL record budget exhausted')
        line, connection.pending = connection.pending.split(b'\n', 1)
        self.wire = line + b'\n'
        return json.loads(line)

    def echo(self, text):
        self.connection.send(('Echo ' + text + '\n').encode())
        deadline = time.monotonic() + 5
        while self.next(deadline).get('echo', {}).get('message') != text:
            pass


def property_words(view, window, name):
    x, display = view.x, view.d
    x.XInternAtom.argtypes = [C.c_void_p, C.c_char_p, C.c_int]
    x.XInternAtom.restype = C.c_ulong
    x.XGetWindowProperty.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong,
        C.c_long, C.c_long, C.c_int, C.c_ulong, C.POINTER(C.c_ulong),
        C.POINTER(C.c_int), C.POINTER(C.c_ulong), C.POINTER(C.c_ulong),
        C.POINTER(C.c_void_p)]
    x.XGetWindowProperty.restype = C.c_int
    atom = x.XInternAtom(display, name.encode(), 0)
    actual, count, remaining = C.c_ulong(), C.c_ulong(), C.c_ulong()
    format_, data = C.c_int(), C.c_void_p()
    try:
        status = view.errors.read(window, 20, lambda: x.XGetWindowProperty(
            display, window, atom, 0, 4096, 0, 0, C.byref(actual),
            C.byref(format_), C.byref(count), C.byref(remaining), C.byref(data)))
        if status is None or not actual.value:
            return []
        assert status == 0 and format_.value == 32 and not remaining.value
        assert count.value <= 4096
        return list(C.cast(data, C.POINTER(C.c_ulong))[:count.value])
    finally:
        if data.value:
            x.XFree(data)


def window_name(view, window):
    data = C.c_void_p()
    try:
        if view.errors.read(window, 20, lambda: view.x.XFetchName(
                view.d, window, C.byref(data))) and data.value:
            return C.string_at(data).decode('utf-8', 'strict')
        return None
    finally:
        if data.value:
            view.x.XFree(data)


def module_pid(core, module):
    """Inspect only direct children of this fixture's manager on Linux."""
    children = Path('/proc') / str(core.process.pid) / 'task'
    children = children / str(core.process.pid) / 'children'
    found = []
    for pid in children.read_text().split():
        try:
            if (Path('/proc') / pid / 'exe').resolve(strict=True) == module:
                found.append(int(pid))
        except FileNotFoundError:
            continue
    assert len(found) == 1, ('expected one default FvwmMFL', found)
    return found[0]


def visible_frame(view, window, width, height):
    """Include the FVWM decorations when checking available screen space."""
    client = view.client
    attrs = view.attributes(window)
    assert attrs and attrs.map_state == 2, 'terminal is not viewable'
    frame = client.parent(window)
    assert frame != client.root, 'unframed terminal'
    for _ in range(8):
        parent = client.parent(frame)
        if parent == client.root:
            x, y, w, h = client.geometry(frame)
            assert 0 <= x < x + w <= width and 0 <= y < y + h <= height, (
                'frame outside screen', x, y, w, h)
            return [x, y, x + w, y + h]
        frame = parent
    raise HarnessError('terminal frame ancestry exceeds fixture limit')


def type_line(view, line):
    """Send ASCII through XTest to the focused terminal's real PTY."""
    shifted = '~!@#$%^&*()_+{}|:"<>?'
    shift = view.x.XKeysymToKeycode(view.d, view.x.XStringToKeysym(b'Shift_L'))
    assert shift
    for character in line:
        assert character.isascii() and (character.isprintable() or character == '\n')
        # Printable ASCII has the same value in the Latin-1 keysym set.
        symbol = (view.x.XStringToKeysym(b'Return') if character == '\n'
                  else ord(character))
        code = view.x.XKeysymToKeycode(view.d, symbol)
        assert code, character
        use_shift = character.isupper() or character in shifted
        if use_shift:
            assert view.pointer.x.XTestFakeKeyEvent(view.d, shift, 1, 0)
        for pressed in (1, 0):
            assert view.pointer.x.XTestFakeKeyEvent(view.d, code, pressed, 0)
        if use_shift:
            assert view.pointer.x.XTestFakeKeyEvent(view.d, shift, 0, 0)
    view.x.XSync(view.d, 0)


def run(options):
    artifact = options.artifacts_dir.resolve()
    artifact.mkdir(parents=True, exist_ok=False)
    fvwm, mfl, zsh = (path.resolve(strict=True) for path in
                       (options.fvwm, options.mfl, options.zsh))
    xterm = shutil.which('xterm')
    assert xterm, 'xterm is required'
    width, height = (320, 240) if options.compact else (1280, 800)
    geometry = (('46x6+8+3', '46x6+8+123') if options.compact else
                ('60x16+40+80', '60x16+660+80'))
    evidence = {'status': 'running', 'platform': platform.platform(),
        'screen': [width, height],
        'scope': 'Linux Xvfb/XTest development; native Aether seat pending',
        'binaries': {name: {'path': str(path),
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
            for name, path in [('fvwm', fvwm), ('mfl', mfl), ('zsh', zsh)]},
        'terminals': [], 'failures': []}
    connections, errors, event_lines = [], None, []
    runtime = HarnessRuntime(prefix='fvwm-aether-terminal-')
    try:
        _, display = start_display_server(runtime, 'Xvfb',
            ['Xvfb', '-screen', '0', f'{width}x{height}x24', '-noreset',
             '-fp', 'built-ins',
             '-fbdir', str(runtime.root)],
            'xserver.log', time.monotonic() + 10)
        user = runtime.root / 'user'
        user.mkdir(mode=0o700)
        environment = runtime.environment({'DISPLAY': display,
            'HOME': str(user), 'FVWM_USERDIR': str(user),
            'FVWMMFL_SOCKET_PATH': str(runtime.root), 'LC_ALL': 'C',
            'ZDOTDIR': str(user), 'PROMPT': 'zsh%# '})
        # The caller's build must compile this module directory. Defaults
        # launch FvwmMFL before these explicit configuration commands.
        core = runtime.start('fvwm', [str(fvwm), '-d', display,
            '-c', 'ModulePath ' + str(mfl.parent),
            '-c', 'Style * TileCascadePlacement',
            '-c', 'Style * ClickToFocus'], 'fvwm.log', environment)
        endpoint = runtime.root / ('fvwm_mfl_' + display.replace(':', '_') + '.sock')
        wait_for_predicate('default MFL listener', endpoint.exists,
            time.monotonic() + 10, process=core)

        def connect():
            connection = Connection(endpoint)
            connections.append(connection)
            records = Records(connection)
            assert 'connection_profile' in records.next(time.monotonic() + 5)
            return connection, records

        commands, control = connect()
        commands.send(b'set echo\n')
        control.echo('terminal-control-ready')
        observer, events = connect()
        observer.send(b'request '
            b'{"version":1,"id":"terminal-observer","method":"set_mode",'
            b'"mode":"read-only"}\n')
        reply = events.next(time.monotonic() + 5)['reply']
        assert reply['id'] == 'terminal-observer' and reply['status'] == 'ok'
        assert reply['result']['read_only'] is True
        assert reply['result']['subscriptions'] == []
        # The Go observer subscribes only after switching to read-only.
        # Confirm the subscription on that stream before mapping clients.
        observer.send(b'set window_name\nrequest '
            b'{"version":1,"id":"subscribed","method":"query",'
            b'"resource":"connection"}\n')
        reply = events.next(time.monotonic() + 5)['reply']
        assert reply['id'] == 'subscribed' and reply['status'] == 'ok'
        assert reply['result']['read_only'] is True
        assert reply['result']['subscriptions'] == ['window_name']
        evidence['observer_read_only'] = True
        evidence['module_pid'] = module_pid(core, mfl)
        client = connect_client(display)
        errors = SessionXErrors(client, evidence).install()
        view = NativeView(client, errors, core)
        terminals = []
        for index, title in enumerate(TITLES):
            terminal = runtime.start('terminal-' + str(index + 1),
                [xterm, '-T', title, '-n', title, '-geometry',
                 geometry[index], '-fn', 'fixed',
                 '-e', str(zsh), '-f', '-i'],
                'terminal-' + str(index + 1) + '.log', environment)
            terminals.append(terminal)
        windows = {}
        deadline = time.monotonic() + 10
        while len(windows) < 2:
            assert len(event_lines) < 9, 'Go window observer budget exhausted'
            events.next(deadline)
            event_lines.append(events.wire)
            match = WINDOW_EVENT.fullmatch(events.wire)
            assert match, events.wire
            window, title = int(match[1], 16), match[2].decode()
            assert window
            previous = windows.get(title)
            assert previous is None or previous == window, events.wire
            assert all(name == title or other != window
                       for name, other in windows.items()), events.wire
            windows[title] = window
        for index, title in enumerate(TITLES):
            window = windows[title]

            def managed():
                return (window in property_words(view, client.root, '_NET_CLIENT_LIST')
                    and property_words(view, window, 'WM_STATE')[:1] == [1]
                    and window_name(view, window) == title)

            wait_for_predicate('managed ' + title, managed,
                time.monotonic() + 5, process=core)
            evidence['terminals'].append({'title': title, 'window': hex(window),
                'managed': True, 'pid': terminals[index].process.pid})

        def focus(window):
            commands.send(('WindowId ' + hex(window) + ' Focus\n' +
                           'WindowId ' + hex(window) + ' Raise\n').encode())
            control.echo('focus-' + hex(window))
            wait_for_predicate('terminal focus', lambda: view.focus() == window,
                time.monotonic() + 5, process=core)

        def shell_check(index, label):
            focus(windows[TITLES[index]])
            path = user / (label + '.txt')
            type_line(view, 'print -r -- $ZSH_VERSION $WINDOWID $TTY ' +
                label + ' | tee "$HOME/' + label + '.txt"\n')

            def output():
                content = path.read_text() if path.exists() else ''
                return content if content.endswith('\n') else None

            content = wait_for_predicate('Zsh output ' + label, output,
                time.monotonic() + 5, process=terminals[index])
            match = re.fullmatch(r'(\d+\.\d+\S*) (\d+) (/dev/pts/\d+) ' +
                                 label + r'\n', content)
            assert match and int(match[2]) == windows[TITLES[index]], content
            entry = evidence['terminals'][index]
            assert entry.setdefault('tty', match[3]) == match[3]
            shutil.copy2(path, artifact / path.name)
            return content.strip()

        for index in range(2):
            evidence['terminals'][index]['keyboard_output'] = shell_check(index,
                'shell' + str(index + 1))
        assert len({entry['tty'] for entry in evidence['terminals']}) == 2
        assert module_pid(core, mfl) == evidence['module_pid']
        frames = [visible_frame(view, windows[t], width, height) for t in TITLES]
        a, b = frames
        assert (a[2] <= b[0] or b[2] <= a[0] or
                a[3] <= b[1] or b[3] <= a[1]), ('overlapping frames', frames)
        evidence['frames'] = frames
        client.x.XSync(client.display, 0)
        shutil.copy2(runtime.root / 'Xvfb_screen0', artifact / 'terminals.xwd')
        evidence['capture'] = 'terminals.xwd'
        focus(windows[TITLES[0]])
        type_line(view, 'exit\n')
        assert terminals[0].wait_until_exit(time.monotonic() + 5) == 0
        wait_for_predicate('first terminal retired', lambda:
            windows[TITLES[0]] not in property_words(view, client.root, '_NET_CLIENT_LIST'),
            time.monotonic() + 5, process=core)
        evidence['terminals'][0]['exit'] = 0
        evidence['terminals'][1]['survivor_output'] = shell_check(1, 'survivor')
        type_line(view, 'exit\n')
        assert terminals[1].wait_until_exit(time.monotonic() + 5) == 0
        wait_for_predicate('second terminal retired', lambda:
            windows[TITLES[1]] not in property_words(view, client.root, '_NET_CLIENT_LIST'),
            time.monotonic() + 5, process=core)
        evidence['terminals'][1]['exit'] = 0
        assert module_pid(core, mfl) == evidence['module_pid']
        commands.send(b'Quit\n')
        assert core.wait_until_exit(time.monotonic() + 5) == 0
        assert not errors.unexpected, errors.unexpected
        evidence['status'] = 'passed'
    except BaseException as failure:
        evidence['status'] = 'failed'
        evidence['failures'].append(type(failure).__name__ + ': ' + str(failure))
        raise
    finally:
        try:
            for connection in connections:
                connection.close()
            if errors is not None:
                errors.close_display()
                if errors.unexpected and evidence['status'] == 'passed':
                    raise HarnessError('unexpected observer X errors during cleanup')
        except BaseException as failure:
            evidence['status'] = 'failed'
            evidence['failures'].append('observer cleanup: ' + str(failure))
            raise
        finally:
            try:
                for log in runtime.root.glob('*.log'):
                    shutil.copy2(log, artifact / log.name)
                (artifact / 'window-events.jsonl').write_bytes(b''.join(event_lines))
            finally:
                try:
                    runtime.close()
                except BaseException as failure:
                    evidence['status'] = 'failed'
                    evidence['failures'].append('process cleanup: ' + str(failure))
                    raise
                finally:
                    (artifact / 'evidence.json').write_text(
                        json.dumps(evidence, indent=2) + '\n')
    print(json.dumps(evidence))


def main():
    if not __debug__:
        raise HarnessError('terminal checks require Python assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compact', action='store_true',
                        help='use the installed Xvfb fixture size of 320x240')
    for name in ('fvwm', 'mfl', 'zsh', 'artifacts-dir'):
        parser.add_argument('--' + name, required=True, type=Path)
    run(parser.parse_args())


if __name__ == '__main__':
    main()
