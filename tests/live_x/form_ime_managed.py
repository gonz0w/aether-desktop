# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 2 or any later version.
"""Managed Form and independent AT-SPI observations on a private display."""
import ctypes as C
import hashlib
import os
from pathlib import Path
import time

from colorset_live import WindowAttributes
from live_x_harness import wait_for_predicate
from mfl_stream_live import Connection


def start_manager(runtime, build, display, evidence):
    manager = build.resolve() / 'fvwm3'
    module = manager.parent / 'modules/FvwmMFL/FvwmMFL'
    for path in (manager, module, Path(__file__)):
        evidence[path.name + '_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
    config = runtime.root / 'manager.conf'
    config.write_text(f'ModulePath {module.parent}\n'
                      'Style * TileCascadePlacement, ClickToFocus, FPFocusByProgram\n'
                      'AddToFunc StartFunction I Module FvwmMFL\n')
    core = runtime.start('manager', [str(manager), '-d', display, '-f',
        str(config)], 'manager.log', runtime.environment({
            'HOME': str(runtime.root), 'FVWM_USERDIR': str(runtime.root),
            'FVWMMFL_SOCKET_PATH': str(runtime.root)}))
    endpoint = runtime.root / ('fvwm_mfl_' + display.replace(':', '_') + '.sock')
    wait_for_predicate('manager endpoint', endpoint.exists,
                       time.monotonic() + 10, process=core)
    client = Connection(endpoint)
    try:
        client.record()
        client.send(b'set echo\n')
        client.echo('managed-ready')
    finally:
        client.close()
    return core


def client_window(x, d):
    """The sole normal client must appear in FVWM's EWMH client list."""
    W, P = C.c_ulong, C.c_void_p
    x.XGetWindowProperty.argtypes = [P, W, W, C.c_long, C.c_long, C.c_int, W,
        C.POINTER(W), C.POINTER(C.c_int), C.POINTER(W), C.POINTER(W),
        C.POINTER(P)]
    x.XGetWindowProperty.restype = C.c_int
    actual, count, after, fmt, data = W(), W(), W(), C.c_int(), P()
    atom = x.XInternAtom(d, b'_NET_CLIENT_LIST', 0)
    status = x.XGetWindowProperty(d, x.XDefaultRootWindow(d), atom, 0, 2,
        0, 33, C.byref(actual), C.byref(fmt), C.byref(count), C.byref(after),
        C.byref(data))
    try:
        if status or not count.value:
            return None
        if (actual.value, fmt.value, count.value, after.value) != (33, 32, 1, 0):
            raise RuntimeError('unexpected managed client list')
        return C.cast(data, C.POINTER(W))[0]
    finally:
        if data:
            x.XFree(data)


def tree(x, d, window):
    W = C.c_ulong
    root, parent, children, count = W(), W(), C.POINTER(W)(), C.c_uint()
    if not x.XQueryTree(d, window, C.byref(root), C.byref(parent),
                        C.byref(children), C.byref(count)):
        raise RuntimeError('cannot inspect private X tree')
    try:
        if count.value > 256:
            raise RuntimeError('too many fixture windows')
        return parent.value, list(children[:count.value]) if count.value else []
    finally:
        if children:
            x.XFree(children)


def focus_sink(x, d):
    # Identify Scr.NoFocusWin before Fcitx starts (fvwm/fvwm3.c).
    for xid in tree(x, d, x.XDefaultRootWindow(d))[1]:
        a = WindowAttributes()
        if (x.XGetWindowAttributes(d, xid, C.byref(a)) and
                a.override_redirect and a.window_class == 1 and
                (a.x, a.y, a.width, a.height) == (-10, -10, 10, 10)):
            return xid
    raise RuntimeError('missing manager focus sink')


def scene(x, d, window, sink):
    root = x.XDefaultRootWindow(d)
    frame = window
    for _ in range(8):
        parent, _ = tree(x, d, frame)
        if parent == root:
            break
        frame = parent
    if parent != root or frame == window or client_window(x, d) != window:
        raise RuntimeError('Form is not reparented and managed')
    panels = []
    bounds = None
    for xid in tree(x, d, root)[1]:
        a = WindowAttributes()
        if not x.XGetWindowAttributes(d, xid, C.byref(a)):
            raise RuntimeError('cannot inspect root child')
        if a.map_state != 2 or a.window_class != 1:
            continue
        rect = [a.x, a.y, a.x + a.width, a.y + a.height]
        if xid == frame:
            bounds = rect
        elif xid != sink and a.override_redirect and min(a.width, a.height) > 8:
            panels.append(rect)
    if not bounds:
        raise RuntimeError('missing visible Form frame')
    return dict(client=window, frame=frame, bounds=bounds, panels=panels)


class Reader:
    def __init__(self, runtime, environment):
        self.previous = dict(os.environ)
        self.api = None
        self.runtime = runtime
        self.environment = environment

    def start(self):
        launcher = self.runtime.start('accessibility',
            ['/usr/libexec/at-spi-bus-launcher', '--launch-immediately',
             '--a11y=1', '--screen-reader=1'], 'accessibility.log', self.environment)
        os.environ.update(self.environment)
        import gi
        gi.require_version('Atspi', '2.0')
        from gi.repository import Atspi, GLib, Gio
        self.glib = GLib
        bus = Gio.DBusConnection.new_for_address_sync(
            self.environment['DBUS_SESSION_BUS_ADDRESS'],
            Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT |
            Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION, None, None)

        def enabled():
            try:
                return bus.call_sync('org.a11y.Bus', '/org/a11y/bus',
                    'org.freedesktop.DBus.Properties', 'Get',
                    GLib.Variant('(ss)', ('org.a11y.Status', 'IsEnabled')),
                    None, Gio.DBusCallFlags.NO_AUTO_START, 1000, None).unpack()[0]
            except GLib.Error:
                return False

        try:
            wait_for_predicate('assistive bus', enabled,
                               time.monotonic() + 5, process=launcher)
        finally:
            bus.close_sync(None)
        if Atspi.init() != 0:
            raise RuntimeError('AT-SPI initialization failed')
        self.api = Atspi
        self.desktop = Atspi.get_desktop(0)

    def close(self):
        try:
            if self.api is not None:
                self.api.exit()
        finally:
            os.environ.clear()
            os.environ.update(self.previous)

    def fields(self):
        context = self.glib.MainContext.default()
        for _ in range(32):
            if not context.pending():
                break
            context.iteration(False)
        api = self.api
        for index in range(min(16, self.desktop.get_child_count())):
            app = self.desktop.get_child_at_index(index)
            if app is None or app.get_name() != 'FormImeIsolation':
                continue
            app.set_cache_mask(api.Cache.NONE)
            dialog = app.get_child_at_index(0)
            if dialog is None or dialog.get_role() != api.Role.DIALOG:
                continue
            result = {}
            for i in range(min(16, dialog.get_child_count())):
                field = dialog.get_child_at_index(i)
                if field is None or field.get_role() != api.Role.TEXT:
                    continue
                result[field.get_name()] = dict(
                    text=api.Text.get_text(field, 0, -1),
                    caret=api.Text.get_caret_offset(field),
                    focused=field.get_state_set().contains(api.StateType.FOCUSED))
            if len(result) == 2:
                return result
        return None


def verify_managed(record, directory):
    """Replay the independent X geometry, pixels and AT-SPI samples."""
    import io
    from PIL import Image
    from check_form_preedit import read, require, check_contrast
    managed = record['managed']
    fields = managed['fields']
    labels = ('First', 'Second')
    require(len(managed['values']) == len(record['observations']) == 10,
            'missing AT-SPI observations')
    for sample, value in zip(managed['values'], record['observations']):
        require([sample[label]['text'] for label in labels] ==
                value['expected'] == value['actual'], value['case'])
    for action in ('keyboard', 'pointer'):
        sample = managed['transitions'][action]
        require(sample['Second'] == dict(text='', caret=0, focused=True)
                and not sample['First']['focused'], action)
    for name in ('pending', 'revised', 'restarted', 'stopped'):
        require(fields[name]['First'] == dict(text='', caret=0, focused=True)
                and not fields[name]['Second']['focused'], name)
    require(fields['committed']['First']['text'] == '가' and
            fields['committed']['Second']['focused'], 'Return focus')
    require(fields['fallback']['First'] == dict(text='z', caret=1, focused=True),
            'fallback text and caret')
    require(not any(f['focused'] for f in fields['unfocused'].values()),
            'focus loss')
    require(fields['scrolled']['First'] == dict(
        text='abcdefghijklmnopqrstuvwx', caret=24, focused=True), 'scrolled caret')
    pending = {'pending', 'revised', 'before-restart', 'before-stop', 'scrolled'}
    names = pending | {'empty', 'committed', 'restarted', 'unfocused',
                       'scrolled-commit', 'stopped', 'fallback'}
    require(names == managed['scenes'].keys() == fields.keys(),
            'incomplete managed scenes')
    require(record['preedit_frames'].keys() == names | {'withdrawn'},
            'incomplete managed images')
    for name, info in record['preedit_frames'].items():
        require(hashlib.sha256(read(directory / (name + '.png'))).hexdigest()
                == info['sha256'], name)
    require(managed['position'] in ('Position 80 75', 'Position -28 -76'),
            'unknown position profile')
    for name, scene_data in managed['scenes'].items():
        require(scene_data['frame'] != scene_data['client'], 'unmanaged client')
        x, y, end_x, end_y = scene_data['bounds']
        require(0 <= x < end_x <= 800 and 0 <= y < end_y <= 600, 'frame bounds')
        if managed['position'] == 'Position 80 75':
            require((x, y) == (80, 75), 'near-edge offsets')
        else:
            require((end_x, end_y) == (773, 525), 'far-edge offsets')
        if name == 'empty':
            continue  # The input method can show a transient layout indicator.
        panels = scene_data['panels']
        require(len(panels) == int(name in pending), f'{name} panels: {panels}')
        if not panels:
            continue
        left, top, right, bottom = panels[0]
        require(0 <= left < right <= 800 and 0 <= top < bottom <= 600,
                'panel outside display')
        require(left >= end_x or right <= x or top >= end_y or bottom <= y,
                'panel covers Form')
        data = read(directory / (name + '.png'))
        with Image.open(io.BytesIO(data), formats=['PNG']) as image:
            require(image.size == (800, 600) and image.mode == 'RGB', name)
            check_contrast(image, panels[0])


if __name__ == '__main__':
    import argparse
    import json
    from check_form_preedit import read, require

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    directory = parser.parse_args().directory
    record = json.loads(read(directory / 'evidence.json'))
    require(record['status'] == 'passed acceptance' and
            all(code == 0 for code in record['process_status_after_cleanup'].values()),
            'unclean managed run')
    verify_managed(record, directory)
    print('Managed placement, AT-SPI and captured panel checks passed')
