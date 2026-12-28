#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
"""Independently observe advertised atoms and basic EWMH publication contracts."""
import argparse
import ctypes as C
import hashlib
import json
from pathlib import Path
import re
import shutil
import time

from colorset_live import WindowAttributes
from geometry_transition_live import Client, Pointer
from legacy_property_live import Event
from live_x_harness import HarnessRuntime, start_display_server, wait_for_predicate
from mfl_stream_live import Connection


def window_snapshot(connection, window):
    connection.echo('snapshot-start')
    connection.send(b'Send_WindowList\nEcho snapshot-end\n')
    result = {}
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        event = connection.record()
        if event.get('echo', {}).get('message') == 'snapshot-end':
            return result
        for key in ('configure_window', 'window_name', 'icon_name'):
            item = event.get(key)
            if item and int(item['window'], 16) == window:
                result[key] = item
    raise AssertionError('missing window list barrier')


def check_window_types(client, atom, prop, core, evidence, connection):
    prefix = '_NET_WM_WINDOW_TYPE_'
    roles = {'NORMAL', 'DIALOG', 'DESKTOP', 'DOCK', 'MENU', 'TOOLBAR',
        'NOTIFICATION'}
    assert {prefix + role for role in roles} == {
        name for name in evidence['advertisement']['names'] if name.startswith(prefix)}
    x, d = client.x, client.display
    x.XChangeProperty.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong,
        C.c_ulong, C.c_int, C.c_int, C.c_void_p, C.c_int]
    x.XGetWindowAttributes.argtypes = [C.c_void_p, C.c_ulong,
        C.POINTER(WindowAttributes)]
    rows = evidence['window_types'] = []
    role_ids = {'DESKTOP': 1, 'DIALOG': 2, 'DOCK': 3, 'MENU': 4,
        'NORMAL': 5, 'TOOLBAR': 6}
    connection.send(b'set configure_window\nset window_name\nset icon_name\n')

    def listed():
        return window in (prop(client.root, '_NET_CLIENT_LIST', 'WINDOW',
            32, optional=True) or [])

    for hints, kind, role in [
            (['NORMAL', 'DOCK'], 'ATOM', 'NORMAL'),
            (['DIALOG', 'TOOLBAR'], 'ATOM', 'DIALOG'),
            (['UNKNOWN', 'DOCK', 'NORMAL'], 'ATOM', 'DOCK'),
            (['MENU'], 'ATOM', 'MENU'), (['TOOLBAR'], 'ATOM', 'TOOLBAR'),
            (['DESKTOP'], 'ATOM', 'DESKTOP'),
            (['NOTIFICATION', 'NORMAL'], 'ATOM', 'NOTIFICATION'),
            (['DOCK'], 'CARDINAL', 'NORMAL')]:
        window = x.XCreateSimpleWindow(d, client.root, 40, 40, 120, 80, 0, 0, 0)
        try:
            values = (C.c_ulong * len(hints))(*(atom(prefix + h) for h in hints))
            x.XChangeProperty(d, window, atom('_NET_WM_WINDOW_TYPE'), atom(kind),
                32, 0, C.byref(values), len(hints))
            pid = {'NORMAL': [123], 'MENU': [123, 456], 'DOCK': [42]}.get(role)
            if pid:
                data = (C.c_ulong * len(pid))(*pid)
                x.XChangeProperty(d, window, atom('_NET_WM_PID'),
                    atom('CARDINAL'), 32, 0, C.byref(data), len(pid))
            x.XMapWindow(d, window)
            x.XSync(d, 0)
            attrs = WindowAttributes()
            wait_for_predicate('visible ' + role, lambda:
                x.XGetWindowAttributes(d, window, C.byref(attrs)) and
                attrs.map_state == 2, time.monotonic()+5, process=core)
            managed = role != 'NOTIFICATION'
            if managed:
                wait_for_predicate('listed ' + role, listed,
                    time.monotonic()+5, process=core)
            row = dict(hints=hints, kind=kind, expected=role, listed=listed(),
                framed=client.parent(window) != client.root)
            rows.append(row)
            assert row['listed'] == row['framed'] == managed, row
            if managed:
                snapshot = window_snapshot(connection, window)
                row['pid_hint'] = pid
                row['module_type'] = snapshot['configure_window']['ewmh']['window_type']
                states = prop(window, '_NET_WM_STATE', 'ATOM', 32, optional=True) or []
                actions = prop(window, '_NET_WM_ALLOWED_ACTIONS', 'ATOM', 32)
                row['states'] = [key for key in ('STICKY', 'SKIP_PAGER',
                    'SKIP_TASKBAR') if atom('_NET_WM_STATE_' + key) in states]
                row['actions'] = [key for key in ('MINIMIZE', 'MAXIMIZE_HORZ',
                    'MAXIMIZE_VERT') if atom('_NET_WM_ACTION_' + key) in actions]
        finally:
            x.XDestroyWindow(d, window)
            x.XSync(d, 0)
            wait_for_predicate('type removal', lambda: not listed(),
                time.monotonic()+5, process=core)
    for row in rows:
        role = row['expected']
        if role == 'NOTIFICATION':
            continue
        expected_type = role_ids[role] if row['kind'] == 'ATOM' else 0
        assert row['module_type'] == expected_type, row
        sticky = role in ('DESKTOP', 'DOCK', 'TOOLBAR')
        expected = ['STICKY'] if sticky else []
        if sticky or role == 'MENU':
            expected += ['SKIP_PAGER', 'SKIP_TASKBAR']
        assert row['states'] == expected, row
        assert row['actions'] == ([] if role in ('DESKTOP', 'DOCK') else
            ['MINIMIZE', 'MAXIMIZE_HORZ', 'MAXIMIZE_VERT']), row


def check_icon_geometry(client, atom, prop, core, evidence, connection):
    x, d = client.x, client.display
    window = x.XCreateSimpleWindow(d, client.root, 50, 50, 120, 80, 0, 0, 0)
    rows = evidence['icon_geometry'] = []
    geometry = atom('_NET_WM_ICON_GEOMETRY')
    x.XDeleteProperty.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong]
    try:
        x.XStoreName(d, window, b'geometry probe')
        connection.send(b'set iconify\n')
        connection.echo('geometry-ready')
        for index, values in enumerate(([19, 21, 34, 36], [67, 73, 20, 24],
                [11, 12, 13], [81, 83, 29, 30], None)):
            if values:
                data = (C.c_ulong * len(values))(*values)
                x.XChangeProperty(d, window, geometry, atom('CARDINAL'), 32,
                    0, C.byref(data), len(values))
            else:
                x.XDeleteProperty(d, window, geometry)
            if not index:
                x.XMapWindow(d, window)
            x.XSync(d, 0)
            wait_for_predicate('geometry client mapped', lambda:
                client.parent(window) != client.root, time.monotonic()+5,
                process=core)
            connection.send(f'WindowId {window} Iconify on\n'.encode())
            deadline = time.monotonic() + 5
            while time.monotonic() < deadline:
                event = connection.record().get('iconify')
                if event and int(event['window'], 16) == window:
                    rect = [event['icon'][key] for key in ('x', 'y', 'width', 'height')]
                    rows.append(dict(hint=values, observed=rect))
                    break
            else:
                raise AssertionError('missing iconify packet')
            connection.send(f'WindowId {window} Iconify off\n'.encode())
            connection.echo('geometry-restored')
            assert prop(window, 'WM_STATE', 'WM_STATE', 32)[0] == 1
    finally:
        x.XDestroyWindow(d, window)
        x.XSync(d, 0)
        wait_for_predicate('geometry client removed', lambda:
            window not in (prop(client.root, '_NET_CLIENT_LIST', 'WINDOW',
                32, optional=True) or []), time.monotonic()+5, process=core)
    for row in rows:
        hint = row['hint']
        expected = hint if hint and len(hint) == 4 else [0, 0, 0, 0]
        assert row['observed'] == expected, row


def check_legacy_tray(client, atom, prop, core, evidence):
    marker = '_KDE_NET_WM_SYSTEM_TRAY_WINDOW_FOR'
    tray = '_KDE_NET_SYSTEM_TRAY_WINDOWS'
    assert {marker, tray, '_KDE_NET_WM_FRAME_STRUT'} <= set(
        evidence['advertisement']['names'])
    x, d = client.x, client.display
    x.XChangeProperty.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong,
        C.c_ulong, C.c_int, C.c_int, C.c_void_p, C.c_int]
    target = C.c_ulong(client.root)
    windows, members = [], []
    rows = evidence['legacy_tray'] = []

    def snapshot(label):
        wait_for_predicate(label, lambda:
            prop(client.root, tray, 'WINDOW', 32, optional=True) == members,
            time.monotonic()+5, process=core)
        rows.append(dict(step=label, members=members.copy()))

    try:
        for kind in ('WINDOW', 'CARDINAL', 'WINDOW'):
            window = x.XCreateSimpleWindow(d, client.root, 20, 20, 40, 40, 0, 0, 0)
            windows.append(window)
            x.XChangeProperty(d, window, atom(marker), atom(kind),
                32, 0, C.byref(target), 1)
            x.XMapWindow(d, window)
            x.XSync(d, 0)
            wait_for_predicate('tray client adoption', lambda:
                window in (prop(client.root, '_NET_CLIENT_LIST', 'WINDOW',
                    32, optional=True) or []), time.monotonic()+5, process=core)
            if kind == 'WINDOW':
                members.append(window)
            snapshot('map ' + kind)
        while windows:
            window = windows.pop(0)
            x.XDestroyWindow(d, window)
            x.XSync(d, 0)
            wait_for_predicate('tray client removal', lambda:
                window not in (prop(client.root, '_NET_CLIENT_LIST', 'WINDOW',
                    32, optional=True) or []), time.monotonic()+5, process=core)
            if window in members:
                members.remove(window)
            snapshot('destroy ' + str(window))
    finally:
        for window in windows:
            x.XDestroyWindow(d, window)
        x.XSync(d, 0)


def check_allowed_actions(window, connection, atom_name, prop, evidence):
    names = {'CHANGE_DESKTOP', 'CLOSE', 'FULLSCREEN', 'MAXIMIZE_HORZ',
        'MAXIMIZE_VERT', 'MINIMIZE', 'MOVE', 'RESIZE', 'SHADE', 'STICK'}
    prefix = '_NET_WM_ACTION_'
    assert {prefix + item for item in names} == {
        key for key in evidence['advertisement']['names'] if key.startswith(prefix)}
    maximize = {'MAXIMIZE_HORZ', 'MAXIMIZE_VERT'}
    rows = evidence['allowed_actions'] = []
    for style, excluded in [
            (None, set()), ('!Closable', {'CLOSE'}), ('Closable', set()),
            ('!Iconifiable', {'MINIMIZE'}), ('Iconifiable', set()),
            ('!Maximizable', maximize | {'FULLSCREEN'}), ('Maximizable', set()),
            ('FixedPosition', {'MOVE', 'FULLSCREEN'}), ('VariablePosition', set()),
            ('FixedSize', {'RESIZE', 'FULLSCREEN'}),
            ('!AllowMaximizeFixedSize', maximize | {'RESIZE', 'FULLSCREEN'}),
            ('AllowMaximizeFixedSize', {'RESIZE', 'FULLSCREEN'}),
            ('VariableSize', set())]:
        if style:
            connection.send(f'Style "FVWM transition probe" {style}\nUpdateStyles\n'.encode())
            connection.echo('allowed-actions-' + str(len(rows)))
        actual = prop(window, '_NET_WM_ALLOWED_ACTIONS', 'ATOM', 32)
        observed = sorted(atom_name(value) for value in actual)
        expected = sorted(prefix + name for name in names - excluded)
        rows.append(dict(style=style, expected=expected, observed=observed))
    for row in rows:
        assert row['expected'] == row['observed'], row


def send_request(client, window, name, atom, values, fmt=32):
    x, d = client.x, client.display
    x.XSendEvent.argtypes = [C.c_void_p, C.c_ulong, C.c_int, C.c_long,
        C.POINTER(Event)]
    event = Event()
    msg = event.message
    msg.type, msg.display, msg.window = 33, d, window
    msg.message_type, msg.format = atom(name), fmt
    msg.data[:] = values
    assert x.XSendEvent(d, client.root, 0, (1 << 19) | (1 << 20), C.byref(event))


def check_interactive(client, witness, atom, core, connection, evidence):
    x, d, target = client.x, client.display, client.window
    pointer = Pointer(client)
    name = '_NET_WM_MOVERESIZE'
    assert name in evidence['advertisement']['names']
    rows = evidence['interactive'] = []
    x.XKeysymToKeycode.argtypes = [C.c_void_p, C.c_ulong]
    x.XKeysymToKeycode.restype = C.c_uint
    pointer.x.XTestFakeKeyEvent.argtypes = [C.c_void_p, C.c_uint,
        C.c_int, C.c_ulong]
    escape = x.XKeysymToKeycode(d, 0xff1b)
    connection.send(b'OpaqueMoveSize 0\nStyle * ResizeOutline\nUpdateStyles\n')
    connection.echo('outline-settings')
    frame = client.frame()
    for direction in (10, 9):
        before = client.geometry(frame)
        pointer.motion(before[0]+40, before[1]+40)
        px, py, _ = pointer.position()
        send_request(client, target, name, atom, [px, py, direction, 0, 1])
        x.XSync(d, 0)
        wait_for_predicate('interactive grab', pointer.grabbed,
            time.monotonic()+3, process=core)
        row = dict(direction=direction, before=before)
        rows.append(row)
        try:
            send_request(client, witness, name, atom, [0, 0, 11, 0, 1])
            pointer.motion(before[0]+before[2]+35, before[1]+before[3]+30)
            wait_for_predicate('interactive motion', lambda:
                client.geometry(frame) != before, time.monotonic()+3, process=core)
            row['during'] = client.geometry(frame)
            assert pointer.grabbed()
            send_request(client, target, name, atom, [0, 0, 11, 0, 1])
            x.XSync(d, 0)
            wait_for_predicate('client cancellation', lambda: not pointer.grabbed(),
                time.monotonic()+3, process=core)
        finally:
            if pointer.grabbed():
                for down in (1, 0):
                    assert pointer.x.XTestFakeKeyEvent(d, escape, down, 0)
                x.XSync(d, 0)
        connection.echo('after-cancel-' + str(direction))
        row['after'] = client.geometry(frame)
        assert row['after'] == before, row


def check_geometry_requests(client, windows, atom, prop, core, evidence,
                            query_tree, frame_clients):
    target, witness, sibling = windows
    root = client.root
    skip = atom('_NET_WM_STATE_SKIP_TASKBAR')
    move = '_NET_MOVERESIZE_WINDOW'
    restack = '_NET_RESTACK_WINDOW'
    rows = evidence['geometry_requests'] = []

    def skipped():
        return skip in (prop(witness, '_NET_WM_STATE', 'ATOM', 32,
            optional=True) or [])

    def ordered(name, values):
        enabled = not skipped()
        send_request(client, target, name, atom, values)
        send_request(client, witness, '_NET_WM_STATE', atom,
            [int(enabled), skip, 0, 1, 0])
        client.x.XSync(client.display, 0)
        wait_for_predicate('ordered geometry witness', lambda:
            skipped() == enabled, time.monotonic()+5, process=core)

    initial = skipped()
    for values, expected in [
            ([0x2f0a, 130, 150, 240, 135], [130, 150, 240, 135]),
            ([0x140a, 0, 0, 210, 0], [130, 150, 210, 135]),
            ([0x140b, 0, 0, 211, 0], None),
            ([0x340a, 0, 0, 212, 0], None),
            ([0x140a, 0, 0, 65537, 0], None),
            ([0x180a, 0, 0, 0, 0], None),
            ([0x110a, 65600, 0, 0, 0], None),
            ([0x120a, 0, -65500, 0, 0], None),
            ([0x180a, 0, 0, 0, -1], None),
            ([0x2f0a, 110, 120, 200, 120], [110, 120, 200, 120])]:
        ordered(move, values)
        left, _, top, _ = prop(target, '_NET_FRAME_EXTENTS', 'CARDINAL', 32)
        x, y, _, _ = client.geometry(client.frame())
        _, _, width, height = client.geometry(target)
        rows.append(dict(values=values, expected=expected or [130, 150, 210, 135],
            observed=[x+left, y+top, width, height]))

    middle = [witness, target, sibling]
    high = [witness, sibling, target]
    for values, expected in [
            ([2, sibling, 1, 0, 0], middle),
            ([3, sibling, 0, 0, 0], middle),
            ([2, sibling, 0, 0, 0], high),
            ([2, sibling, 1, 0, 0], middle),
            ([2, target, 0, 0, 0], middle),
            ([2, sibling, 5, 0, 0], middle),
            ([0, 0, 0, 0, 0], high),
            ([2, sibling, 0, 0, 0], high)]:
        ordered(restack, values)
        children = query_tree(root)[2]
        observed = [frame_clients[w] for w in children if w in frame_clients]
        published = prop(root, '_NET_CLIENT_LIST_STACKING', 'WINDOW', 32)
        rows.append(dict(values=values, expected=expected, observed=observed,
            published=published))
    assert initial == skipped()
    for row in rows:
        assert row['observed'] == row['expected'], row
        if 'published' in row:
            assert row['published'] == row['observed'], row


def check_desktops(client, witness, atom, prop, core, evidence):
    root, target = client.root, client.window
    frame = client.frame()
    x0, y0, _, _ = client.geometry(frame)
    _, _, width, height = client.geometry(root)
    geometry = '_NET_DESKTOP_GEOMETRY'
    viewport = '_NET_DESKTOP_VIEWPORT'
    count = '_NET_NUMBER_OF_DESKTOPS'
    current = '_NET_CURRENT_DESKTOP'
    desk = '_NET_WM_DESKTOP'
    rows = evidence['desktop_requests'] = []
    skip = atom('_NET_WM_STATE_SKIP_TASKBAR')

    def skipped():
        return skip in (prop(witness, '_NET_WM_STATE', 'ATOM', 32,
            optional=True) or [])

    def request(name, values, expected, fmt=32):
        window = target if name == desk else root
        enabled = not skipped()
        send_request(client, window, name, atom, values + [0]*(5-len(values)), fmt)
        send_request(client, witness, '_NET_WM_STATE', atom,
            [int(enabled), skip, 0, 1, 0])
        client.x.XSync(client.display, 0)
        wait_for_predicate('ordered desktop witness', lambda:
            skipped() == enabled, time.monotonic()+5, process=core)
        actual = [v & 0xffffffff for v in prop(window, name, 'CARDINAL', 32)]
        row = dict(name=name, values=values, format=fmt, expected=expected,
            actual=actual, position=client.geometry(frame)[:2])
        rows.append(row)
        assert actual == expected, row
        return row['position']

    initial = skipped()
    request(geometry, [width*2, height], [width*2, height])
    assert request(viewport, [width, 0], [width, 0]) == (x0-width, y0)
    for fmt in (8, 16):
        assert request(viewport, [0, 0], [width, 0], fmt) == (x0-width, y0)
    assert request(viewport, [0, 0], [0, 0]) == (x0, y0)
    request(geometry, [width, height], [width, height])
    request(count, [2], [2])
    request(current, [1], [1])
    request(current, [0], [0])
    request(desk, [1, 2], [1])
    request(desk, [0, 2], [0])
    for sticky in (-1, -2):
        request(desk, [sticky, 2], [0xffffffff])
        request(desk, [0, 2], [0])
    request(count, [1], [1])
    assert skipped() == initial


def check_desktop_limits(client, witness, atom, prop, core, evidence):
    x, d, root = client.x, client.display, client.root
    count, desk = '_NET_NUMBER_OF_DESKTOPS', '_NET_WM_DESKTOP'
    rows = evidence['desktop_limits'] = []
    skip = atom('_NET_WM_STATE_SKIP_TASKBAR')
    x.XChangeProperty.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong,
        C.c_ulong, C.c_int, C.c_int, C.c_void_p, C.c_int]

    def skipped():
        return skip in (prop(witness, '_NET_WM_STATE', 'ATOM', 32,
            optional=True) or [])

    def ordered():
        enabled = not skipped()
        send_request(client, witness, '_NET_WM_STATE', atom,
            [int(enabled), skip, 0, 1, 0])
        x.XSync(d, 0)
        wait_for_predicate('desktop limit witness', lambda:
            skipped() == enabled, time.monotonic()+5, process=core)

    def cardinal(window, name):
        value, = prop(window, name, 'CARDINAL', 32)
        return value & 0xffffffff

    initial = skipped()
    send_request(client, root, count, atom, [301, 0, 0, 0, 0])
    ordered()
    assert cardinal(root, count) == 301
    for requested, title in [(1, b'ordinary'), (255, b'ordinary'),
            (256, b'ordinary'), (300, b'ordinary'), (301, b'ordinary'),
            (1024, b'ordinary'), (1, b'explicit desk'), (1, b'ignore desk')]:
        window = x.XCreateSimpleWindow(d, root, 20, 20, 90, 60, 0, 0, 0)
        try:
            x.XStoreName(d, window, title)
            value = C.c_ulong(requested)
            x.XChangeProperty(d, window, atom(desk), atom('CARDINAL'),
                32, 0, C.byref(value), 1)
            x.XMapWindow(d, window)
            x.XSync(d, 0)
            wait_for_predicate('desktop hint adoption', lambda:
                window in prop(root, '_NET_CLIENT_LIST', 'WINDOW', 32),
                time.monotonic()+5, process=core)
            row = dict(requested=requested, title=title.decode(),
                start=cardinal(window, desk),
                start_count=cardinal(root, count))
            rows.append(row)
            assert cardinal(root, '_NET_CURRENT_DESKTOP') == 0, row
            send_request(client, window, desk, atom, [requested, 1, 0, 0, 0])
            ordered()
            row.update(moved=cardinal(window, desk), count=cardinal(root, count))
        finally:
            x.XDestroyWindow(d, window)
            x.XSync(d, 0)
            wait_for_predicate('desktop hint removal', lambda:
                window not in prop(root, '_NET_CLIENT_LIST', 'WINDOW', 32),
                time.monotonic()+5, process=core)
    # A refused move must keep the current desk, even for a sticky client.
    changes = evidence['listed_desktops'] = []
    for name, value, expected, total in [
            (desk, 1, 1, 301), (desk, 301, 1, 301),
            (desk, -1, 0xffffffff, 301), (desk, 301, 0xffffffff, 301),
            (count, 302, 0xffffffff, 302), (desk, 301, 301, 302),
            (desk, 0, 0, 302), (count, 301, 0, 301)]:
        window = root if name == count else client.window
        send_request(client, window, name, atom, [value, 0, 0, 0, 0])
        ordered()
        observed = cardinal(client.window, desk), cardinal(root, count)
        changes.append(dict(name=name, value=value, observed=observed))
        assert observed == (expected, total), changes[-1]
    send_request(client, root, count, atom, [1, 0, 0, 0, 0])
    ordered()
    assert skipped() == initial and cardinal(root, count) == 1
    for row in rows:
        assert row['start'] < row['start_count'] and row['moved'] < row['count'], row
        if row['title'] == 'explicit desk':
            assert (row['start'], row['moved']) == (2, 1), row
        elif row['title'] == 'ignore desk':
            assert (row['start'], row['moved']) == (0, 1), row
        elif row['requested'] < 301:
            assert row['start'] == row['moved'] == row['requested'], row
        else:
            assert row['start'] == row['moved'] == 0, row
            assert row['start_count'] == row['count'] == 301, row


def check_close(client, witness, atom, prop, connection, core, evidence):
    x, d = client.x, client.display
    x.XCheckTypedWindowEvent.argtypes = [C.c_void_p, C.c_ulong, C.c_int,
        C.POINTER(Event)]
    x.XSetWMProtocols.argtypes = [C.c_void_p, C.c_ulong, C.POINTER(C.c_ulong),
        C.c_int]
    delete = C.c_ulong(atom('WM_DELETE_WINDOW'))
    target = x.XCreateSimpleWindow(d, client.root, 10, 10, 90, 60, 0, 0, 0)
    rows = evidence['close_requests'] = []
    try:
        x.XStoreName(d, target, b'close probe')
        assert x.XSetWMProtocols(d, target, C.byref(delete), 1)
        x.XMapWindow(d, target)
        x.XSync(d, 0)
        wait_for_predicate('close probe adoption', lambda:
            target in prop(client.root, '_NET_CLIENT_LIST', 'WINDOW', 32),
            time.monotonic()+5, process=core)
        skip = atom('_NET_WM_STATE_SKIP_TASKBAR')

        def skipped():
            return skip in (prop(witness, '_NET_WM_STATE', 'ATOM', 32,
                optional=True) or [])

        initial = skipped()
        for fmt, style in [(8, None), (16, None), (32, '!Closable'), (32, 'Closable')]:
            if style:
                connection.send(f'Style "close probe" {style}\nUpdateStyles\n'.encode())
                connection.echo('close-' + style)
            enabled = not skipped()
            send_request(client, target, '_NET_CLOSE_WINDOW', atom,
                [0, 2, 0, 0, 0], fmt)
            send_request(client, witness, '_NET_WM_STATE', atom,
                [int(enabled), skip, 0, 1, 0])
            x.XSync(d, 0)
            wait_for_predicate('ordered close witness', lambda:
                skipped() == enabled, time.monotonic()+5, process=core)
            event = Event()
            delivered = bool(x.XCheckTypedWindowEvent(d, target, 33, C.byref(event)))
            if delivered:
                msg = event.message
                assert msg.message_type == atom('WM_PROTOCOLS') and msg.format == 32
                assert msg.data[0] == delete.value
                assert not x.XCheckTypedWindowEvent(d, target, 33, C.byref(event))
            rows.append(dict(format=fmt, style=style, delivered=delivered))
        assert skipped() == initial
        assert [r['delivered'] for r in rows] == [False, False, False, True], rows
    finally:
        x.XDestroyWindow(d, target)
        x.XSync(d, 0)
        wait_for_predicate('close probe removal', lambda:
            target not in prop(client.root, '_NET_CLIENT_LIST', 'WINDOW', 32),
            time.monotonic()+5, process=core)


def check_lists(client, expected, prop, query_tree, evidence, step):
    root = client.root
    mapping = prop(root, '_NET_CLIENT_LIST', 'WINDOW', 32)
    stack = prop(root, '_NET_CLIENT_LIST_STACKING', 'WINDOW', 32)
    frames = {client.parent(client.parent(w)): w for w in expected}
    children = query_tree(root)[2]
    actual = [frames[w] for w in children if w in frames]
    row = dict(step=step, mapping=mapping, stack=stack, actual=actual)
    evidence.setdefault('list_lifecycle', []).append(row)
    assert sorted(mapping) == sorted(stack) == sorted(expected), row
    assert stack == actual, row
    assert mapping == expected, row
    return row


def check_state_requests(client, windows, atom, property_value, core, evidence,
                         connection, query_tree):
    """Use a second window as an ordered witness for each state request."""
    x, display = client.x, client.display
    x.XSendEvent.argtypes = [C.c_void_p, C.c_ulong, C.c_int, C.c_long,
        C.POINTER(Event)]
    target, witness = windows
    above = '_NET_WM_STATE_ABOVE'
    legacy = '_NET_WM_STATE_STAYS_ON_TOP'
    skip = '_NET_WM_STATE_SKIP_TASKBAR'
    assert {above, legacy, skip} <= set(evidence['advertisement']['names'])

    def send(window, action, first, second=None):
        event = Event()
        msg = event.message
        msg.type, msg.display, msg.window = 33, display, window
        msg.message_type, msg.format = atom('_NET_WM_STATE'), 32
        msg.data[:] = [action, atom(first), atom(second) if second else 0, 1, 0]
        assert x.XSendEvent(display, client.root, 0, (1 << 19) | (1 << 20),
            C.byref(event))

    def states(window):
        return property_value(window, '_NET_WM_STATE', 'ATOM', 32,
            optional=True) or []

    def request(action, first, second, window=target):
        # Observe a later request on the same connection before sampling.
        # A paired toggle may transiently set a state then undo it.
        enabled = atom(skip) not in states(witness)
        send(window, action, first, second)
        send(witness, int(enabled), skip)
        x.XSync(display, 0)
        wait_for_predicate('ordered state witness', lambda:
            (atom(skip) in states(witness)) == enabled,
            time.monotonic() + 5, process=core)
        return states(window)

    observations = evidence['stacking_aliases'] = []
    for first, second in [(above, None), (legacy, None), (above, above),
                          (above, legacy), (legacy, above), (above, skip)]:
        for enabled in (True, False):
            current = request(2, first, second)
            seen = [key for key in (above, legacy, skip) if atom(key) in current]
            expected = ([above, legacy] + ([skip] if second == skip else [])
                if enabled else [])
            observations.append(dict(request=[first, second], expected=expected,
                observed=seen))
            assert seen == expected, observations[-1]

    pager = '_NET_WM_STATE_SKIP_PAGER'
    assert pager in evidence['advertisement']['names']
    skips = evidence['skip_visibility'] = []
    for action, first, second, wanted in [
            (1, pager, None, [pager]), (0, pager, None, []),
            (1, skip, None, [skip]), (0, skip, None, []),
            (2, pager, skip, [pager, skip]), (0, pager, skip, []),
            (2, skip, pager, [pager, skip]), (0, skip, pager, []),
            (1, pager, skip, [pager, skip]), (0, pager, None, [skip]),
            (1, pager, skip, [pager, skip]), (0, skip, None, [pager]),
            (0, pager, skip, [])]:
        current = request(action, first, second)
        seen = [name for name in (pager, skip) if atom(name) in current]
        skips.append(dict(request=[action, first, second], expected=wanted,
            observed=seen))
    assert all(row['expected'] == row['observed'] for row in skips), skips

    horizontal = '_NET_WM_STATE_MAXIMIZED_HORZ'
    alias = '_NET_WM_STATE_MAXIMIZED_HORIZ'
    vertical = '_NET_WM_STATE_MAXIMIZED_VERT'
    axes = [horizontal, alias, vertical]
    assert set(axes) <= set(evidence['advertisement']['names'])
    frame = client.frame()
    normal = client.geometry(frame)
    screen = client.geometry(client.root)
    observations = evidence['maximize_axes'] = []
    for action, first, second, expected in [
            (1, horizontal, None, 'h'), (1, horizontal, None, 'h'),
            (1, vertical, None, 'hv'), (0, alias, None, 'v'),
            (0, horizontal, None, 'v'), (2, horizontal, vertical, 'h'),
            (2, alias, horizontal, ''), (2, vertical, None, 'v'),
            (2, vertical, horizontal, 'h'), (0, horizontal, None, ''),
            (1, vertical, alias, 'hv'), (0, horizontal, vertical, '')]:
        current = request(action, first, second)
        seen = [name for name in axes if atom(name) in current]
        wanted = ([horizontal, alias] if 'h' in expected else []) + (
            [vertical] if 'v' in expected else [])
        rect = client.geometry(frame)
        goal = tuple(screen[i] if axis in expected else normal[i]
            for i, axis in enumerate('hvhv'))
        observations.append(dict(request=[action, first, second],
            expected=wanted, observed=seen, geometry=rect, goal=goal))
    for row in observations:
        assert row['observed'] == row['expected'], row
        assert row['geometry'] == row['goal'], row

    # Shading needs a title. Restore the border-only fixture afterwards.
    connection.send(b'Style "FVWM transition probe" Title\nUpdateStyles\n')
    connection.echo('state-title')
    titled = client.geometry(frame)
    observations = evidence['additional_states'] = []
    for suffix in ('BELOW', 'STICKY', 'SHADED'):
        state = '_NET_WM_STATE_' + suffix
        assert state in evidence['advertisement']['names']
        for action, expected in [(1, True), (1, True), (2, False),
                                 (2, True), (0, False), (0, False)]:
            current = request(action, state, None)
            rect = client.geometry(frame)
            observed = atom(state) in current
            observations.append(dict(state=suffix, action=action,
                expected=expected, observed=observed, geometry=rect))
            assert observed == expected, observations[-1]
            if suffix == 'BELOW':
                connection.send(f'WindowId {target} Raise\n'.encode())
                connection.echo('raise-below-' + str(len(observations)))
                stack = property_value(client.root, '_NET_CLIENT_LIST_STACKING',
                    'WINDOW', 32)
                observations[-1]['bottom_to_top'] = stack
                assert stack == ([target, witness] if expected else [witness, target])
            if suffix == 'STICKY':
                desk = property_value(target, '_NET_WM_DESKTOP', 'CARDINAL', 32)
                assert len(desk) == 1
                observations[-1]['desktop'] = desk[0] & 0xffffffff
                assert observations[-1]['desktop'] == (0xffffffff if expected else 0)
            if suffix == 'SHADED' and expected:
                assert rect[3] < titled[3], observations[-1]
            else:
                assert rect == titled, observations[-1]
    for iconic in (True, False):
        mode = 'on' if iconic else 'off'
        connection.send(f'WindowId {target} Iconify {mode}\n'.encode())
        connection.echo('inventory-iconify-' + mode)
        hidden = atom('_NET_WM_STATE_HIDDEN') in states(target)
        wm_state = property_value(target, 'WM_STATE', 'WM_STATE', 32)
        observations.append(dict(state='HIDDEN', iconic=iconic,
            observed=hidden, wm_state=wm_state[0]))
        assert hidden == iconic and wm_state[0] == (3 if iconic else 1)
    connection.send(b'Style "FVWM transition probe" !Title\nUpdateStyles\n')
    connection.echo('restore-test-style')
    assert client.geometry(frame) == normal

    modal = '_NET_WM_STATE_MODAL'
    assert modal in evidence['advertisement']['names']
    child = x.XCreateSimpleWindow(display, client.root, 40, 40, 120, 80, 0, 0, 0)
    try:
        x.XSetTransientForHint.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong]
        x.XSetTransientForHint(display, child, target)
        x.XChangeProperty.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong,
            C.c_ulong, C.c_int, C.c_int, C.c_void_p, C.c_int]
        value = C.c_ulong(atom(modal))
        x.XChangeProperty(display, child, atom('_NET_WM_STATE'), atom('ATOM'),
            32, 0, C.byref(value), 1)
        x.XMapWindow(display, child)
        x.XSync(display, 0)
        wait_for_predicate('transient adoption', lambda:
            child in property_value(client.root, '_NET_CLIENT_LIST', 'WINDOW', 32),
            time.monotonic()+5, process=core)
        for layer in (6, 2, 4):
            connection.send(f'WindowId {witness} Layer 0 {layer}\n'.encode())
            connection.echo(f'layer-{layer}')
            row = check_lists(client, [target, witness, child], property_value,
                query_tree, evidence, f'layer-{layer}')
            assert row['stack'].index(target) < row['stack'].index(child), row
            if layer != 4:
                assert row['stack'][-1 if layer == 6 else 0] == witness, row
        rows = evidence['modal'] = []
        rows.append(dict(action='initial', present=atom(modal) in states(child)))
        x.XGetInputFocus.argtypes = [C.c_void_p, C.POINTER(C.c_ulong),
            C.POINTER(C.c_int)]

        def focused():
            value, revert = C.c_ulong(), C.c_int()
            x.XGetInputFocus(display, C.byref(value), C.byref(revert))
            return value.value

        connection.send(f'WindowId {witness} Focus\n'.encode())
        connection.echo('modal-focus-witness')
        wait_for_predicate('independent focus', lambda: focused() == witness,
            time.monotonic()+5, process=core)
        for action in (0, 0, 1, 1, 2):
            rows.append(dict(action=action,
                present=atom(modal) in request(action, modal, None, child)))
            assert focused() == witness
        rows.append(dict(action='group add',
            present=atom(modal) in request(1, modal, None)))
        assert focused() == witness
        assert [row['present'] for row in rows] == [
            True, False, False, True, True, False, True], rows
        evidence['modal_focus_preserved'] = True
    finally:
        x.XDestroyWindow(display, child)
        x.XSync(display, 0)

    # A style masks both independent bits without overwriting either.
    request(1, pager, None)
    for index, (style, expected) in enumerate([
            ('WindowListSkip', [pager, skip]), ('WindowListHit', [pager])]):
        connection.send(f'Style "FVWM transition probe" {style}\nUpdateStyles\n'.encode())
        connection.echo(f'skip-style-{index}')
        current = states(target)
        seen = [name for name in (pager, skip) if atom(name) in current]
        assert seen == expected, (style, seen)
    evidence['skip_style'] = 'passed'


def restart_manager(connection, endpoint, core):
    connection.send(b'Restart\n')
    connection.expect_closed()
    connection.close()

    def reconnect():
        try:
            return Connection(endpoint)
        except (ConnectionRefusedError, FileNotFoundError):
            return None

    replacement = wait_for_predicate('replacement MFL', reconnect,
        time.monotonic() + 12, process=core)
    replacement.record()
    replacement.send(b'set echo\n')
    replacement.echo('inventory-restarted')
    return replacement


def check_maximize_controls(client, connection, endpoint, atom, prop, core,
                            evidence, query_tree, windows):
    normal = client.geometry(client.frame())
    screen = client.geometry(client.root)
    horizontal = (screen[0], normal[1], screen[2], normal[3])
    rows = evidence['maximize_controls'] = []

    def observe(label, goal, expected):
        state = prop(client.window, '_NET_WM_STATE', 'ATOM', 32,
            optional=True) or []
        axes = ''.join(key for key, name in [('h', 'HORZ'), ('v', 'VERT')]
            if atom('_NET_WM_STATE_MAXIMIZED_' + name) in state)
        geometry = client.geometry(client.frame())
        visibility = [key for key in ('PAGER', 'TASKBAR')
            if atom('_NET_WM_STATE_SKIP_' + key) in state]
        rows.append(dict(step=label, axes=axes, geometry=geometry,
            visibility=visibility))
        assert visibility == ['PAGER'], rows[-1]
        assert atom('_NET_WM_STATE_MODAL') in state, rows[-1]
        assert axes == expected and geometry == goal, rows[-1]

    for index, (args, goal, axes) in enumerate([
            ('on 100 0', horizontal, 'h'), ('on 0 100', screen, 'hv'),
            ('off', normal, ''), ('on 0 0', screen, 'hv'), ('off', normal, ''),
            ('on 100 0', horizontal, 'h'), ('fullscreen on', screen, ''),
            ('fullscreen off', horizontal, 'h')]):
        connection.send(f'WindowId {client.window} Maximize {args}\n'.encode())
        connection.echo(f'maximize-{index}')
        observe(args, goal, axes)

    x, d = client.x, client.display
    witness = windows[1]
    x.XWithdrawWindow.argtypes = [C.c_void_p, C.c_ulong, C.c_int]
    assert x.XWithdrawWindow(d, witness, 0)
    x.XSync(d, 0)
    wait_for_predicate('withdrawal from both lists', lambda: all(
        prop(client.root, key, 'WINDOW', 32) == windows[:1]
        for key in ('_NET_CLIENT_LIST', '_NET_CLIENT_LIST_STACKING')),
        time.monotonic()+5, process=core)
    check_lists(client, windows[:1], prop, query_tree, evidence, 'withdraw')
    # A newly admitted click-focus client can move to the head of the
    # focus list before FVWM publishes the client list.
    connection.send(b'Style * ClickToFocus, FPGrabFocus\nUpdateStyles\n')
    connection.echo('focus-on-remap')
    x.XMapWindow(d, witness)
    x.XSync(d, 0)
    wait_for_predicate('remap', lambda: witness in prop(client.root,
        '_NET_CLIENT_LIST', 'WINDOW', 32), time.monotonic()+5, process=core)
    def record_focus(step, target):
        def active():
            return prop(client.root, '_NET_ACTIVE_WINDOW', 'WINDOW', 32)
        wait_for_predicate(step, lambda: active() == [target],
            time.monotonic()+5, process=core)
        row = dict(step=step, expected=windows, active=active(),
            mapping=prop(client.root, '_NET_CLIENT_LIST', 'WINDOW', 32),
            stack=prop(client.root, '_NET_CLIENT_LIST_STACKING', 'WINDOW', 32))
        evidence.setdefault('focus_order', []).append(row)
        assert row['mapping'] == windows, row

    record_focus('remapped', witness)
    connection.send(f'WindowId {client.window} Focus\n'.encode())
    connection.echo('refocus-first')
    record_focus('refocused', client.window)
    connection.send(f'WindowId {client.window} Raise\n'.encode())
    connection.echo('order-before-restart')
    before = check_lists(client, windows, prop, query_tree, evidence, 'remap')
    assert before['stack'] == windows[::-1], before
    marker = '_NET_SUPPORTING_WM_CHECK'
    foreign = x.XCreateSimpleWindow(d, client.root, 0, 0, 1, 1, 0, 0, 0)
    value = C.c_ulong(foreign)
    x.XChangeProperty.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong,
        C.c_ulong, C.c_int, C.c_int, C.c_void_p, C.c_int]
    for window in (foreign, client.root):
        x.XChangeProperty(d, window, atom(marker), atom('WINDOW'), 32,
            0, C.byref(value), 1)
    # The property observer uses a different Display.
    x.XSync(d, 0)
    assert prop(client.root, marker, 'WINDOW', 32) == [foreign]
    replacement = restart_manager(connection, endpoint, core)
    try:
        owner, = prop(client.root, marker, 'WINDOW', 32)
        children = query_tree(client.root)[2]
        assert foreign in children and owner in children and owner != foreign
        assert prop(owner, marker, 'WINDOW', 32) == [owner]
        assert prop(owner, '_NET_WM_NAME', 'UTF8_STRING', 8) == b'FVWM3'
        evidence['replacement_owner'] = dict(foreign=foreign, owner=owner)
        x.XDestroyWindow(d, foreign)
        after = check_lists(client, windows, prop, query_tree, evidence, 'restart')
        assert after['stack'] == before['stack'], after
        observe('restart', horizontal, 'h')
        replacement.send(f'WindowId {client.window} Maximize off\n'.encode())
        replacement.echo('maximize-restored')
        observe('restore', normal, '')
    finally:
        replacement.close()


def run(options):
    options.artifacts_dir.mkdir(parents=True, exist_ok=True)
    evidence = {}
    with HarnessRuntime(prefix='fvwm-ewmh-inventory-') as runtime:
        connection = None
        clients = []
        try:
            display = options.display
            if display is None:
                _, display = start_display_server(runtime, 'Xvfb',
                    ['Xvfb', '-screen', '0', '800x600x24', '-noreset'],
                    'xserver.log', time.monotonic()+10)
            config = runtime.root / 'config'
            config.write_text(f'ModulePath {options.mfl.parent}\n'
                'Style * TileCascadePlacement, EWMHUseStackingOrderHints, TitleFormat title-%n, IconTitleFormat label-%i\n'
                'Style "geometry probe" NoIcon\n'
                'Style "explicit desk" StartsOnDesk 2, SkipMapping\n'
                'Style "ignore desk" EWMHIgnoreStateHints\n'
                + ('' if getattr(options, 'default_mfl', False) else
                   'AddToFunc StartFunction I Module FvwmMFL\n'))
            core = runtime.start('core', [str(options.fvwm), '-d', display,
                '-f', str(config)], 'core.log', runtime.environment({
                    'FVWMMFL_SOCKET_PATH': str(runtime.root)}))
            endpoint = runtime.root / f"fvwm_mfl_{display.replace(':', '_')}.sock"
            wait_for_predicate('EWMH endpoint', endpoint.exists,
                time.monotonic()+10, process=core)
            connection = Connection(endpoint)
            connection.record()
            connection.send(b'set echo\n')
            connection.echo('inventory-ready')
            client = Client(display)
            clients.append(client)
            x, d = client.x, client.display
            x.XInternAtom.argtypes = [C.c_void_p, C.c_char_p, C.c_int]
            x.XInternAtom.restype = C.c_ulong
            x.XGetAtomName.argtypes = [C.c_void_p, C.c_ulong]
            x.XGetAtomName.restype = C.c_void_p
            x.XGetWindowProperty.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong,
                C.c_long, C.c_long, C.c_int, C.c_ulong, C.POINTER(C.c_ulong),
                C.POINTER(C.c_int), C.POINTER(C.c_ulong), C.POINTER(C.c_ulong),
                C.POINTER(C.c_void_p)]
            x.XGetWindowProperty.restype = C.c_int
            atom = lambda name: x.XInternAtom(d, name.encode(), 0)

            def property_value(window, name, kind, fmt, optional=False):
                actual, count, after = C.c_ulong(), C.c_ulong(), C.c_ulong()
                format_ = C.c_int()
                data = C.c_void_p()
                status = x.XGetWindowProperty(d, window, atom(name), 0, 1024,
                    0, 0, C.byref(actual), C.byref(format_), C.byref(count),
                    C.byref(after), C.byref(data))
                try:
                    if optional and status == 0 and actual.value == 0:
                        return None
                    assert status == 0 and actual.value == atom(kind), name
                    assert format_.value == fmt and after.value == 0, name
                    assert count.value <= (1024 if fmt == 32 else 4096), name
                    if fmt == 32:
                        # Xlib expands protocol CARD32 to native unsigned long.
                        values = C.cast(data, C.POINTER(C.c_ulong))
                        return [values[i] for i in range(count.value)]
                    return C.string_at(data, count.value) if count.value else b''
                finally:
                    if data:
                        x.XFree(data)

            def atom_name(value):
                text = x.XGetAtomName(d, value)
                assert text
                try:
                    return C.string_at(text).decode('ascii')
                finally:
                    x.XFree(text)

            def query_tree(window):
                root, parent = C.c_ulong(), C.c_ulong()
                children, count = C.POINTER(C.c_ulong)(), C.c_uint()
                status = x.XQueryTree(d, window, C.byref(root),
                    C.byref(parent), C.byref(children), C.byref(count))
                try:
                    assert status and count.value <= 4096, (
                        window, status, count.value)
                    return root.value, parent.value, [
                        children[i] for i in range(count.value)]
                finally:
                    if children:
                        x.XFree(children)

            supported = property_value(client.root, '_NET_SUPPORTED', 'ATOM', 32)
            names = [atom_name(value) for value in supported]
            assert len(names) == len(set(names)), names
            source = options.ewmh_source.read_bytes()
            tables = re.findall(rb'ewmh_atom ewmh_atom_\w+\[\]\s*=\s*\{(.*?)\n\};',
                source, re.S)
            assert len(tables) == 9, 'review inventory parser after table changes'
            declared = [name.decode('ascii') for table in tables
                for name in re.findall(rb'ENTRY\(\s*"([^"]+)"', table)]
            icon = '_NET_WM_VISIBLE_ICON_NAME'
            if options.without_iconv:
                for omitted in ('_NET_DESKTOP_NAMES', '_NET_WM_ICON_NAME',
                                icon, '_NET_WM_VISIBLE_NAME', '_NET_WM_NAME'):
                    declared.remove(omitted)
            assert ('_NET_WM_NAME' in names) == (not options.without_iconv), names
            assert sorted(names) == sorted(declared), (names, declared)
            assert (icon in names) == (not options.without_iconv), names
            assert '_NET_WM_ICON_VISIBLE_NAME' not in names, names
            candidates = ['_NET_WM_STRUT_PARTIAL', '_NET_WM_FULLSCREEN_MONITORS',
                '_NET_WM_USER_TIME', '_NET_WM_USER_TIME_WINDOW',
                '_NET_WM_PING', '_NET_WM_SYNC_REQUEST', '_NET_REQUEST_FRAME_EXTENTS',
                '_NET_VIRTUAL_ROOTS', '_NET_WM_HANDLED_ICON', '_NET_WM_HANDLED_ICONS']
            evidence['advertisement'] = {'names': names,
                'source_sha256': hashlib.sha256(source).hexdigest(),
                'candidate_presence': {name: name in names for name in candidates}}
            present = [name for name in candidates if name in names]
            assert present == candidates[:2], present
            check = property_value(client.root, '_NET_SUPPORTING_WM_CHECK', 'WINDOW', 32)
            identity = {'root_property': check}
            evidence['supporting_wm_check'] = identity
            assert len(check) == 1 and check[0] != client.root
            root, parent, _ = query_tree(check[0])
            _, _, root_children = query_tree(client.root)
            identity.update(window=check[0], root=root, parent=parent,
                root_children=root_children)
            assert (root == parent == client.root and
                check[0] in root_children), identity
            self_check = property_value(check[0], '_NET_SUPPORTING_WM_CHECK', 'WINDOW', 32)
            identity['self_property'] = self_check
            assert self_check == check, identity
            name = property_value(check[0], '_NET_WM_NAME', 'UTF8_STRING', 8)
            identity['name_bytes'] = name.hex()
            assert name == b'FVWM3', name
            identity['name'] = name.decode('utf-8', errors='strict')
            desktop_count = property_value(client.root, '_NET_NUMBER_OF_DESKTOPS', 'CARDINAL', 32)
            current = property_value(client.root, '_NET_CURRENT_DESKTOP', 'CARDINAL', 32)
            assert len(desktop_count) == len(current) == 1
            assert 0 <= current[0] < desktop_count[0]
            viewport = property_value(client.root, '_NET_DESKTOP_VIEWPORT', 'CARDINAL', 32)
            geometry = property_value(client.root, '_NET_DESKTOP_GEOMETRY', 'CARDINAL', 32)
            work = property_value(client.root, '_NET_WORKAREA', 'CARDINAL', 32)
            viewport_matches = len(viewport) == desktop_count[0]*2
            work_matches = len(work) == desktop_count[0]*4
            geometry_positive = len(geometry) == 2 and all(value > 0 for value in geometry)
            work_positive = work_matches and all(
                work[index+2] > 0 and work[index+3] > 0
                for index in range(0, len(work), 4))
            evidence['desktop_publication'] = {'count': desktop_count[0],
                'current': current[0], 'viewport': viewport, 'geometry': geometry,
                'workarea': work, 'viewport_desktop_count_matches': viewport_matches,
                'workarea_desktop_count_matches': work_matches,
                'geometry_dimensions_positive': geometry_positive,
                'workarea_dimensions_positive': work_positive}
            findings = []
            if not viewport_matches:
                findings.append('EWMH 1.5 section 3.5: viewport count differs from desktops')
            if not geometry_positive:
                findings.append('EWMH 1.5 section 3.4: desktop geometry needs two positive dimensions')
            if not work_matches:
                findings.append('EWMH 1.5 section 3.9: workarea count differs from desktops')
            if not work_positive:
                findings.append('EWMH 1.5 section 3.9: workarea needs positive dimensions')
            evidence['required_clause_findings'] = findings
            assert not findings, evidence['desktop_publication']
            connection = restart_manager(connection, endpoint, core)
            check_lists(client, [], property_value, query_tree, evidence, 'empty restart')
            check_window_types(client, atom, property_value, core, evidence, connection)
            check_icon_geometry(client, atom, property_value, core, evidence, connection)
            check_legacy_tray(client, atom, property_value, core, evidence)
            # Publish group modality and one visibility hint before mapping.
            def initial_taskbar(window):
                x.XChangeProperty.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong,
                    C.c_ulong, C.c_int, C.c_int, C.c_void_p, C.c_int]
                hint = (C.c_ulong * 2)(atom('_NET_WM_STATE_SKIP_TASKBAR'),
                    atom('_NET_WM_STATE_MODAL'))
                x.XChangeProperty(d, window, atom('_NET_WM_STATE'), atom('ATOM'),
                    32, 0, C.byref(hint), 2)

            for index in range(3):
                if index:
                    clients.append(Client(display))
                if index:
                    clients[index].create()
                else:
                    client.window = x.XCreateSimpleWindow(
                        d, client.root, 100, 100, 200, 120, 0, 0, 0)
                    x.XStoreName(d, client.window, b'FVWM transition probe')
                    initial_taskbar(client.window)
                    x.XMapWindow(d, client.window)
                    x.XSync(d, 0)
                wait_for_predicate('mapped independent client',
                    lambda: clients[index].frame() is not None,
                    time.monotonic()+5, process=core)
            windows = [item.window for item in clients]
            if not options.without_iconv:
                x.XChangeProperty.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong,
                    C.c_ulong, C.c_int, C.c_int, C.c_char_p, C.c_int]
                title = atom('_NET_WM_NAME')
                visible = '_NET_WM_VISIBLE_NAME'
                for value in (b'one', b'two'):
                    x.XChangeProperty(d, windows[0], title, atom('UTF8_STRING'),
                        8, 0, value, len(value))
                    wait_for_predicate('formatted visible title', lambda:
                        property_value(windows[0], visible, 'UTF8_STRING', 8,
                            optional=True) == b'title-' + value,
                        time.monotonic()+5, process=core)
                x.XDeleteProperty.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong]
                x.XDeleteProperty(d, windows[0], title)
                wait_for_predicate('removed visible title', lambda:
                    property_value(windows[0], visible, 'UTF8_STRING', 8,
                        optional=True) is None,
                    time.monotonic()+5, process=core)
                restored = window_snapshot(connection, windows[0])
                for key in ('window_name', 'icon_name'):
                    assert restored[key]['name'] == 'FVWM transition probe', restored
                evidence['title_updated_and_removed'] = True
                for value in (b'first', b'second'):
                    x.XChangeProperty(d, windows[0], atom('_NET_WM_ICON_NAME'),
                        atom('UTF8_STRING'), 8, 0, value, len(value))
                    wait_for_predicate('formatted visible icon name', lambda:
                        property_value(windows[0], icon, 'UTF8_STRING', 8,
                            optional=True) == b'label-' + value,
                        time.monotonic()+5, process=core)
                evidence['visible_icon_name'] = property_value(
                    windows[0], icon, 'UTF8_STRING', 8).decode()
                icon_hint = atom('_NET_WM_ICON_NAME')
                x.XDeleteProperty(d, windows[0], icon_hint)
                wait_for_predicate('removed visible icon name', lambda:
                    property_value(windows[0], icon, 'UTF8_STRING', 8,
                        optional=True) is None,
                    time.monotonic()+5, process=core)
                def expect_icon(value):
                    def matches():
                        report = window_snapshot(connection, windows[0])
                        return report['icon_name']['name'] == value
                    wait_for_predicate('icon name ' + value, matches,
                        time.monotonic()+5, process=core)

                expect_icon('FVWM transition probe')
                x.XStoreName(d, windows[0], b'new title')
                x.XSync(d, 0)
                expect_icon('new title')
                # An explicit icon name can equal the inherited title.
                x.XChangeProperty(d, windows[0], icon_hint, atom('UTF8_STRING'),
                    8, 0, b'new title', 9)
                wait_for_predicate('explicit inherited text', lambda:
                    property_value(windows[0], icon, 'UTF8_STRING', 8,
                        optional=True) == b'label-new title',
                    time.monotonic()+5, process=core)
                x.XStoreName(d, windows[0], b'FVWM transition probe')
                x.XChangeProperty(d, windows[0], atom('WM_ICON_NAME'),
                    atom('STRING'), 8, 0, b'legacy', 6)
                x.XSync(d, 0)
                expect_icon('new title')
                x.XDeleteProperty(d, windows[0], icon_hint)
                x.XSync(d, 0)
                expect_icon('legacy')
                evidence['icon_fallback'] = ['FVWM transition probe',
                    'new title', 'legacy']
            wait_for_predicate('mapping order publication', lambda:
                property_value(client.root, '_NET_CLIENT_LIST', 'WINDOW', 32) == windows,
                time.monotonic()+5, process=core)
            initial = property_value(windows[0], '_NET_WM_STATE', 'ATOM', 32)
            assert atom('_NET_WM_STATE_SKIP_TASKBAR') in initial
            assert atom('_NET_WM_STATE_SKIP_PAGER') not in initial
            assert atom('_NET_WM_STATE_MODAL') in initial
            evidence['initial_group_modal'] = True
            evidence['initial_taskbar_only'] = True
            check_desktops(client, windows[1], atom, property_value, core, evidence)
            check_desktop_limits(client, windows[1], atom, property_value,
                core, evidence)
            check_close(client, windows[1], atom, property_value, connection,
                core, evidence)
            check_allowed_actions(windows[1], connection, atom_name,
                property_value, evidence)
            connection.send(f'WindowId {windows[0]} Raise\n'.encode())
            connection.echo('inventory-raise')
            expected = windows[1:]+windows[:1]
            wait_for_predicate('stacking publication', lambda:
                property_value(client.root, '_NET_CLIENT_LIST_STACKING', 'WINDOW', 32) == expected,
                time.monotonic()+5, process=core)
            frames = [item.frame() for item in clients]
            assert None not in frames and len(set(frames)) == len(windows), frames
            for frame in frames:
                root, parent, _ = query_tree(frame)
                assert root == parent == client.root, (frame, root, parent)
            _, _, root_children = query_tree(client.root)
            frame_clients = dict(zip(frames, windows))
            actual_order = [frame_clients[frame] for frame in root_children
                if frame in frame_clients]
            advertised_order = property_value(
                client.root, '_NET_CLIENT_LIST_STACKING', 'WINDOW', 32)
            mapping_after_raise = property_value(
                client.root, '_NET_CLIENT_LIST', 'WINDOW', 32)
            evidence['clients_and_extents'] = {'mapping_order': windows,
                'mapping_after_raise': mapping_after_raise,
                'stacking_after_raise': advertised_order,
                'queried_root_children': root_children, 'client_frames': frames,
                'queried_stacking_after_raise': actual_order}
            assert actual_order == advertised_order == expected, evidence[
                'clients_and_extents']
            assert mapping_after_raise == windows, evidence['clients_and_extents']
            x.XTranslateCoordinates.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong,
                C.c_int, C.c_int, C.POINTER(C.c_int), C.POINTER(C.c_int),
                C.POINTER(C.c_ulong)]

            def edges(item):
                frame = item.frame()
                value = property_value(item.window, '_NET_FRAME_EXTENTS', 'CARDINAL', 32)
                left, top, child = C.c_int(), C.c_int(), C.c_ulong()
                assert x.XTranslateCoordinates(d, item.window, frame, 0, 0,
                    C.byref(left), C.byref(top), C.byref(child))
                _, _, width, height = item.geometry(item.window)
                _, _, fw, fh = item.geometry(frame)
                measured = [left.value, fw-left.value-width, top.value, fh-top.value-height]
                kde = property_value(item.window, '_KDE_NET_WM_FRAME_STRUT',
                    'CARDINAL', 32)
                assert kde == value == measured, (kde, value, measured)
                return value

            check_geometry_requests(client, windows, atom, property_value,
                core, evidence, query_tree, frame_clients)
            check_interactive(client, windows[1], atom, core, connection, evidence)
            extents = [edges(item) for item in clients]
            assert extents[0][2] > extents[0][3]
            restyle = 'Style "FVWM transition probe" !Title, BorderWidth 2, HandleWidth 2\n'
            connection.send(restyle.encode())
            connection.send(b'UpdateStyles\n')
            connection.echo('inventory-restyle')
            changed = [edges(item) for item in clients]
            assert all(v == [2,2,2,2] for v in changed), changed
            evidence['clients_and_extents'].update(actual_pixel_extents=extents,
                after_restyle=changed)
            # Client destruction must remove stale IDs from both publications.
            client.x.XDestroyWindow(d, windows[0])
            client.window = None
            client.x.XSync(d, 0)
            wait_for_predicate('destroyed client removed', lambda:
                property_value(client.root, '_NET_CLIENT_LIST', 'WINDOW', 32) == windows[1:] and
                property_value(client.root, '_NET_CLIENT_LIST_STACKING', 'WINDOW', 32) == windows[1:],
                time.monotonic()+5, process=core)
            check_state_requests(clients[1], windows[1:], atom, property_value,
                core, evidence, connection, query_tree)
            connection.echo('inventory-recovered')
            evidence['client_death_and_continued_commands'] = 'passed'
            # Restart must use the same decorations for frame comparisons.
            with config.open('a') as output:
                output.write(restyle)
            check_maximize_controls(clients[1], connection, endpoint, atom,
                property_value, core, evidence, query_tree, windows[1:])
        finally:
            if connection:
                connection.close()
            for client in clients:
                client.close()
            for path in runtime.root.iterdir():
                if path.is_file():
                    shutil.copy2(path, options.artifacts_dir / path.name)
            (options.artifacts_dir / 'results.json').write_text(json.dumps(evidence, indent=2)+'\n')
    print('Independent EWMH advertisement, identity, clients and extents passed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('fvwm', 'mfl', 'ewmh-source', 'artifacts-dir'):
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--display')
    parser.add_argument('--without-iconv', action='store_true')
    options = parser.parse_args()
    for name in ('fvwm', 'mfl', 'ewmh_source', 'artifacts_dir'):
        setattr(options, name, getattr(options, name).resolve())
    run(options)
