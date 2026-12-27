#!/usr/bin/env python3
# This program is free software under the GNU General Public License,
# version 2 or (at your option) any later version.
"""Check native menu and appearance editor interaction on isolated Xvfb."""
import argparse
from collections import Counter
import ctypes as C
import hashlib
import json
from pathlib import Path
import shlex
import shutil
import sys
import struct
import tempfile
import time
import zlib

from desktop_live import connect_client
from native_bindings_live import desktop_bindings
from native_control_continuity_live import ControlView
from geometry_transition_live import XEvent
from live_x_harness import HarnessRuntime, start_display_server, wait_for_predicate
from lua_palette_live import observe
from mfl_stream_live import Connection
from mfl_request_live import frame as request_frame, reply
from session_x_errors import SessionXErrors
from settings_snapshot import expanded_settings

SOURCE = Path(__file__).resolve().parents[2]
CONFIG = SOURCE / 'default-config'


def menu_config(modules, palette, appearance, large):
    font, = (line for line in (CONFIG / 'config').read_text().splitlines()
             if line.startswith('InfoStoreAdd slate_font '))
    desktop = (CONFIG / 'desktop.fvwm').read_text().replace('\\\n', ' ')
    style, = (line for line in desktop.splitlines() if line.startswith('MenuStyle * FVWM,'))
    override = ('MenuStyle * Font "xft:Sans:size=20:antialias=True"\n'
                '*FvwmDesktop: transparency false') if large else ''
    return f'''Read {SOURCE}/fvwm/ConfigFvwmDefaults
ModulePath {modules}
{font}
{style}
*FvwmDesktop: palette {palette}
*FvwmDesktop: appearance {appearance}
{override}
AddToMenu RoleTest "Open folder" Echo role-first
+ Greyed "Paste unavailable"
+ "View properties" Echo role-last
Key F9 A N Menu RoleTest
AddToFunc StartFunction I Module FvwmMFL
+ I Module FvwmDesktop
'''


def pixels(view, window, width, height, *, left=0, top=0):
    assert 0 < width <= 1440 and 0 < height <= 1800
    assert width * height <= 1280 * 900
    image = view.x.XGetImage(view.d, window, left, top, width, height, C.c_ulong(-1).value, 2)
    assert image
    try:
        return [[view.x.XGetPixel(image, x, y) for x in range(width)]
                for y in range(height)]
    finally:
        view.x.XDestroyImage(image)


def capture(path, rows):
    # Encode the observed 24-bit drawable directly, without resampling.
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data))

    header = struct.pack('>IIBBBBB', len(rows[0]), len(rows), 8, 2, 0, 0, 0)
    body = b''.join(b'\0' + b''.join(p.to_bytes(3, 'big') for p in row) for row in rows)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header) + chunk(b'IDAT', zlib.compress(body)) + chunk(b'IEND', b'')
    path.write_bytes(png)
    return hashlib.sha256(png).hexdigest()


def ratio(a, b):
    def luminance(pixel):
        def linear(v):
            return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
        return sum(w * linear(c / 255) for w, c in zip((.2126, .7152, .0722), pixel.to_bytes(3, 'big')))
    low, high = sorted((luminance(a), luminance(b)))
    return (high + .05) / (low + .05)


def pointer_targets(view, control, open_menu, closed, wait, first, last, accent, result):
    # Probe opposite corners of a centered 24-unit square on both actions.
    # Alternate rows so a stale highlight cannot confirm the next hit.
    side = result['scale_quarters'] * 6
    bands = []
    for rows in (first, last):
        fill = [y for y, row in enumerate(rows) if row.count(accent) > len(row) // 2]
        assert fill and max(fill) - min(fill) + 1 >= side, fill
        bands.append((min(fill), max(fill)))
    result['highlight_bands'] = bands
    menu = open_menu()
    window, width, height = menu
    a = view.attributes(window)
    assert a and (width, height) == tuple(result['size']) and width >= side
    x = a.x + (width - side) // 2
    for offset in (0, side - 1):
        for index in (1, 0):
            top, bottom = bands[index]
            y = a.y + (top + bottom + 1 - side) // 2
            view.pointer.motion(x + offset, y + offset)

            def selected():
                rows = pixels(view, *menu)
                return all(rows[i].count(accent) > width // 2 for i in (top, bottom))

            wait('pointer highlight', selected)
    view.pointer.button(True)
    view.pointer.button(False)
    control.expect_echo('role-first')
    closed()
    result['pointer_square_px'] = side


def menu_gestures(view, control, open_menu, closed, wait, colors, out, result):
    """Exercise real pointer grabs rather than inferring hits from geometry."""
    accent, active, muted = (int(colors[k][1:], 16) for k in ('accent', 'on_accent', 'muted'))
    gestures = result['gestures'] = {}

    def move(index):
        w, width, height = menu
        a = view.attributes(w)
        assert a and 0 <= a.x <= result['screen'][0] - width
        assert 0 <= a.y <= result['screen'][1] - height
        view.pointer.motion(a.x + width // 2, a.y + (2 * index + 1) * height // 6)

    def painted(index):
        rows = pixels(view, *menu)
        h = len(rows)
        sample = Counter(p for row in rows[h*index//3+3:h*(index+1)//3-3] for p in row[3:-3])
        if index == 1:
            if sample[muted] and not any(row.count(accent) > menu[1] // 2 for row in rows):
                return rows
        elif sample.most_common(1)[0][0] == accent and sample[active]:
            return rows

    def record(name, index):
        rows = wait(name, lambda: painted(index))
        gestures[name] = capture(out / (name + '.png'), rows)

    def fence():
        control.send(b'Echo gesture-complete\n')
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            message = control.record().get('echo', {}).get('message')
            assert message not in ('role-first', 'role-last'), message
            if message == 'gesture-complete':
                return
        raise AssertionError('gesture fence missing')

    menu = open_menu()
    move(0)
    record('hover', 0)
    view.pointer.button(True)
    try:
        record('held', 0)
        move(1)
        record('unavailable', 1)
        move(2)
        record('drag', 2)
    finally:
        view.pointer.button(False)
    control.expect_echo('role-last')
    closed()
    fence()

    menu = open_menu()
    move(0)
    wait('first row before disabled click', lambda: painted(0))
    move(1)
    wait('disabled row', lambda: painted(1))
    view.pointer.button(True)
    view.pointer.button(False)
    closed()
    fence()

    menu = open_menu()
    move(2)
    wait('reopened hover', lambda: painted(2))
    view.key('Home')
    record('keyboard', 0)
    view.key('Escape')
    closed()
    fence()


def exercise(view, control, colors, out, result):
    def wait(label, predicate):
        return wait_for_predicate(label, predicate, time.monotonic() + 5, process=view.core)

    def menus():
        found = []
        for window in view.children(view.client.root):
            a = view.attributes(window)
            if a and a.map_state == 2 and a.save_under and a.width > 20:
                found.append((window, a.width, a.height))
        return found

    def open_menu():
        view.pointer.motion(300, 250)
        view.key('F9')
        menu, = wait('menu mapped', menus)
        wait('menu grab', view.pointer.grabbed)
        return menu

    def closed():
        wait('menu dismissed', lambda: not menus() and not view.pointer.grabbed())

    def counts(rows, index):
        # Three single-line labels using identical spacing. Exclude borders.
        h = len(rows)
        return Counter(p for row in rows[h*index//3+3:h*(index+1)//3-3] for p in row[3:-3])

    def selected(index):
        rows = pixels(view, *menu)
        result['row_colors'] = [counts(rows, i).most_common(3) for i in range(3)]
        # X can expose the selection fill before drawing its text.
        selected_row = counts(rows, index)
        if selected_row[accent] > len(rows[0]) * 3 and selected_row[active]:
            return rows
        return None

    accent, muted, normal, active = (int(colors[k][1:], 16)
                                    for k in ('accent', 'muted', 'text', 'on_accent'))
    assert pixels(view, view.client.root, 1, 1) == [[0]]
    menu = open_menu()
    view.key('Home')
    first = wait('first selection', lambda: selected(0))
    result['first'] = capture(out / 'first.png', first)
    view.key('Down')
    last = wait('skip greyed row', lambda: selected(2))
    result['last'] = capture(out / 'last.png', last)
    view.key('Return')
    control.expect_echo('role-last')
    closed()
    open_menu()
    view.key('Escape')
    closed()
    control.echo('after-escape')
    result['keyboard'] = 'Home, Down, Return, reopen, Escape'
    result['size'] = menu[1:]
    for key, index, fg in [('normal', 0, normal), ('disabled', 1, muted), ('selected', 2, active)]:
        histogram = counts(last, index)
        bg = histogram.most_common(1)[0][0]
        result[key] = dict(background=f'#{bg:06x}', foreground=f'#{fg:06x}',
                           solid=histogram[fg], contrast=ratio(fg, bg))
        assert histogram[fg] and ratio(fg, bg) >= 4.5, (key, result, histogram.most_common(8))
    assert result['selected']['background'] == colors['accent']
    assert result['normal']['background'] == result['disabled']['background']
    assert ratio(accent, int(result['normal']['background'][1:], 16)) >= 3
    if result['large_opaque']:
        assert result['normal']['background'] == colors['surface']
    else:
        expected = bytes.fromhex(colors['surface'][1:])
        actual = bytes.fromhex(result['normal']['background'][1:])
        assert all(abs(a - e * .94) <= 2 for a, e in zip(actual, expected)), result
    if 'scale_quarters' in result:
        pointer_targets(view, control, open_menu, closed, wait, first, last, accent, result)
    if 'screen' in result:
        menu_gestures(view, control, open_menu, closed, wait, colors, out, result)
    del result['row_colors']


def editor_config(modules, palette, appearance, contrast):
    font, = (line for line in (CONFIG / 'config').read_text().splitlines()
             if line.startswith('InfoStoreAdd slate_font '))
    defaults = [line for line in (CONFIG / 'desktop.fvwm').read_text().splitlines()
                if line.startswith(('Style * ', 'Style Slate*Form ', '*FvwmFormDefault: '))]
    assert any(line.startswith('*FvwmFormDefault: Font ') for line in defaults)
    if contrast in ('saved', 'launcher'):
        desktop = (CONFIG / 'desktop.fvwm').read_text().replace('\\\n', ' ')
        options = [line for line in desktop.splitlines()
                   if line.startswith(('MenuStyle * FVWM,', 'CopyMenuStyle * SlateLauncherStyle',
                                       'MenuStyle SlateLauncherStyle ItemFormat'))]
        assert len(options) == 3
        if contrast == 'launcher':
            commands = [line for line in desktop.splitlines() if line in (
                'DestroyFunc SlateLauncher', 'AddToFunc SlateLauncher',
                '+ I Menu SlateLauncherMenu Monitor c c', 'Silent Key Space A 4 SlateLauncher')]
            assert len(commands) == 4
            options.extend([*commands, f'*FvwmDesktop: palette {palette}',
                            f'*FvwmDesktop: appearance {appearance}'])
        options.extend(line for line in desktop.splitlines() if line.startswith('*FvwmBacker:'))
        options.append('AddToFunc StartFunction I Module FvwmBacker')
    else:
        options = [f'*FvwmDesktop: palette {palette}', f'*FvwmDesktop: appearance {appearance}',
                   f'*FvwmDesktop: contrast {contrast}']
    return '\n'.join([f'Read {SOURCE}/fvwm/ConfigFvwmDefaults', f'ModulePath {modules}',
                      font, *defaults, *options,
                      'Key F9 A N SendToModule FvwmDesktop edit-settings group:appearance',
                      'AddToFunc StartFunction I Module FvwmMFL',
                      '+ I Module FvwmDesktop', ''])


def exercise_editor(view, colors, out, result):
    title = 'Desktop settings'
    bg, fg = (int(colors[k][1:], 16) for k in ('raised', 'text'))
    if result['contrast'] == 'high':
        bg, fg = (0, 0xffffff) if result['appearance'] == 'dark' else (0xffffff, 0)

    def wait(label, predicate):
        return wait_for_predicate(label, predicate, time.monotonic() + 8, process=view.core)

    def focused():
        window = view.named(title)
        return window if window and view.within(window) else None

    def painted(window):
        attrs = view.attributes(window)
        assert attrs and attrs.depth == 24
        rows = pixels(view, window, attrs.width, attrs.height)
        counts = Counter(p for row in rows for p in row)
        result['size'] = [attrs.width, attrs.height]
        result['solid'] = [counts[bg], counts[fg]]
        if counts[bg] > attrs.width * attrs.height // 3 and counts[fg] >= 50:
            return rows
        return None

    view.key('F9')
    editor = wait('focus appearance editor', focused)
    initial = wait('paint appearance editor', lambda: painted(editor))
    result['initial'] = capture(out / 'initial.png', initial)
    # A replacement Form can reuse its predecessor's XID. Observe the
    # server's destruction event before accepting the next focused Form.
    event = XEvent()
    view.x.XCheckTypedWindowEvent.argtypes = [C.c_void_p, C.c_ulong, C.c_int,
                                              C.POINTER(XEvent)]
    view.x.XSelectInput(view.d, editor, 1 << 17)  # StructureNotifyMask
    view.x.XSync(view.d, 0)
    view.key('F2')
    wait('original editor destroyed', lambda: view.x.XCheckTypedWindowEvent(
        view.d, editor, 17, C.byref(event)))  # DestroyNotify
    draft = wait('focus defaults draft', focused)
    result['reused_xid'] = draft == editor
    wait('paint defaults draft', lambda: painted(draft))
    view.key('Escape')
    wait('cancel defaults', lambda: not view.named(title) and view.focus() != draft)
    view.key('F9')
    reopened = wait('reopen appearance editor', focused)
    again = wait('paint reopened editor', lambda: painted(reopened))
    result['reopened'] = capture(out / 'reopened.png', again)
    view.key('Escape')
    wait('close appearance editor', lambda: not view.named(title))
    result.update(keyboard='F9, F2, Escape, F9, Escape', background=f'#{bg:06x}',
                  foreground=f'#{fg:06x}', ratio=ratio(fg, bg))
    assert result['ratio'] >= 4.5


def saved_preferences(view, rpc, state, out, result):
    title = 'Desktop settings'
    preview = 'Preview palette'
    palette = json.loads((CONFIG / 'palettes.json').read_text())
    shots = result['captures'] = {}

    def wait(label, predicate):
        return wait_for_predicate(label, predicate, time.monotonic() + 8, process=view.core)

    def focus(name):
        def ready():
            w = view.named(name)
            return w if w and view.within(w) else None
        return wait('focus ' + name, ready)

    def frame(window):
        a = view.attributes(window)
        assert a and a.depth == 24
        return pixels(view, window, a.width, a.height)

    def record(window, name, theme):
        colors = palette[theme]['light']
        bg, fg = (int(colors[k][1:], 16) for k in ('raised', 'text'))

        def painted():
            rows = frame(window)
            counts = Counter(p for row in rows for p in row)
            if counts[bg] > len(rows) * len(rows[0]) // 3 and counts[fg] >= 50:
                return rows
            return None

        try:
            rows = wait('paint ' + name, painted)
        except Exception:
            capture(out / (name + '-failed.png'), frame(window))
            raise
        shots[name] = capture(out / (name + '.png'), rows)
        result['size'] = [len(rows[0]), len(rows)]

    def choose(window, index):
        # FvwmForm gives each radio choice its own square X child.
        choices = []
        for child in view.children(window):
            a = view.attributes(child)
            if a and a.width == a.height:
                choices.append((a.y, a.x, child))
        assert len(choices) == 11, choices
        child = sorted(choices)[index][2]
        before = frame(child)
        x, y, under = C.c_int(), C.c_int(), C.c_ulong()
        view.x.XTranslateCoordinates.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong,
            C.c_int, C.c_int, C.POINTER(C.c_int), C.POINTER(C.c_int), C.POINTER(C.c_ulong)]
        assert view.x.XTranslateCoordinates(view.d, child, view.client.root,
            len(before[0]) // 2, len(before) // 2, C.byref(x), C.byref(y), C.byref(under))
        view.pointer.motion(x.value, y.value)
        view.pointer.button(True)
        view.pointer.button(False)
        wait('choice repainted', lambda: frame(child) != before)

    def effective(name, theme):
        seen = observe(rpc, name)
        assert (seen['palette'], seen['appearance']) == (theme, 'light'), seen
        result[name] = [theme, 'light']
        return seen

    def ready():
        rpc.send(request_frame('resources', resource='appearance'))
        bundle = reply(rpc, 'resources')['complete_bundle_preview']
        result['root_owned'] = bundle['root_owned']
        result['slot_available'] = bundle['slot_available']
        return bundle['root_owned'] and bundle['slot_available']

    assert not state.exists()
    view.key('F9')
    editor = focus(title)
    choose(editor, 1)  # Dune
    choose(editor, 4)  # Light
    assert not state.exists()
    view.key('F3')
    wait('Apply closed', lambda: state.exists() and not view.named(title))
    original = state.read_bytes()
    result['applied_sha256'] = hashlib.sha256(original).hexdigest()
    saved = json.loads(original)
    assert (saved['palette'], saved['appearance']) == ('dune', 'light')
    applied = effective('applied', 'dune')
    view.key('F9')
    editor = focus(title)
    record(editor, 'applied', 'dune')
    choose(editor, 2)  # Grove
    choose(editor, 5)  # Dark
    record(editor, 'draft', 'dune')

    for action, key, theme in [('cancel', 'Escape', 'dune'), ('save', 'Return', 'grove')]:
        assert state.read_bytes() == original
        wait('owned background and free lease', ready)
        view.key('F5')
        wait('preview chooser', view.pointer.grabbed)
        view.key('Home')
        view.key('Return')
        try:
            dialog = focus(preview)
        except Exception:
            for name in (preview, 'Aether Desktop', title):
                window = view.named(name)
                if window:
                    capture(out / (name + '.png'), frame(window))
            raise
        record(dialog, 'preview-' + action, 'grove')
        assert state.read_bytes() == original
        assert not ready() and not result['slot_available']
        view.key(key)
        wait('preview closed', lambda: not view.named(preview))
        editor = focus(title)
        record(editor, action, theme)
        wait('lease released', ready)
        seen = effective(action, theme)
        if action == 'cancel':
            assert state.read_bytes() == original and seen == applied
        else:
            assert seen['generation'] != applied['generation']
            assert json.loads(state.read_bytes()) == dict(saved, palette='grove')

    kept = state.read_bytes()
    result['saved_sha256'] = hashlib.sha256(kept).hexdigest()
    view.key('Escape')
    wait('discard unsaved draft', lambda: not view.named(title))
    view.key('F9')
    record(focus(title), 'reopened', 'grove')
    view.key('Escape')
    wait('editor closed', lambda: not view.named(title))
    assert state.read_bytes() == kept and effective('reopened', 'grove') == seen


def launcher_settings(rpc, result):
    for group, key in [('desktop', 'launcher_density'), ('effects', 'transparency')]:
        rpc.send(request_frame(group, resource='settings', scope='group:' + group))
        settings = expanded_settings(reply(rpc, group))['settings']
        assert settings[key]['effective'] == result[key], settings[key]
    rpc.send(request_frame('styles', resource='menu-styles', limit=16))
    style, = (s for s in reply(rpc, 'styles')['menu_styles'] if s['name'] == 'SlateLauncherStyle')
    result['opacity_percent'] = style['opacity_percent']
    assert result['opacity_percent'] == (94 if result['transparency'] else 100)


def measure_launcher(rows, colors, result):
    width = len(rows[0])
    session, system, appearance = result['appearance_positions']
    pitch = system - appearance
    assert session - system == pitch and pitch >= 24
    result['pitch'] = pitch
    result['size'] = [width, len(rows)]
    fill, active, text = (int(colors[k][1:], 16) for k in ('accent', 'on_accent', 'text'))
    selected = Counter(p for row in rows[appearance:system] for p in row)
    ordinary = Counter(p for row in rows[system:session] for p in row)
    bg = ordinary.most_common(1)[0][0]
    assert selected.most_common(1)[0][0] == fill and selected[active] and ordinary[text]
    result['background'] = f'#{bg:06x}'
    result['normal_ratio'] = ratio(text, bg)
    result['selected_ratio'] = ratio(active, fill)
    result['fill_ratio'] = ratio(fill, bg)
    assert min(result['normal_ratio'], result['selected_ratio']) >= 4.5
    assert result['fill_ratio'] >= 3
    alpha = result['opacity_percent'] / 100
    for shift in (0, 8, 16):
        surface = int(colors['surface'][1:], 16) >> shift & 255
        root = int(result['root'][1:], 16) >> shift & 255
        expected = surface * alpha + root * (1 - alpha)
        assert abs((bg >> shift & 255) - expected) <= (2 if alpha < 1 else 0), result


def launcher(view, colors, state, out, result):
    def wait(label, predicate):
        return wait_for_predicate(label, predicate, time.monotonic() + 8, process=view.core)

    def mapped(exclude=None):
        for w in view.children(view.client.root):
            if w != exclude:
                a = view.attributes(w)
                if a and a.map_state == 2 and a.save_under and a.width > 20:
                    return w, a.width, a.height
        return None

    def select(menu, name, steps):
        # Count up from the end so application discovery cannot shift the route.
        accent = int(colors['accent'][1:], 16)

        def highlight():
            # Read the launcher's blank left padding between keys. Decoding
            # the entire image here can let delayed submenus cover the parent.
            width = 8 if name == 'appearance' else menu[1]
            rows = pixels(view, menu[0], width, menu[2])
            fill = [y for y, row in enumerate(rows) if row.count(accent) > width // 2]
            # A centered popup can already highlight a row under the pointer.
            # Wait for End to reach the bottom before counting upward.
            if len(fill) >= 4 and (max(fill) >= menu[2] - 6 if previous is None
                                   else max(fill) < previous):
                return min(fill), rows
            return None

        previous = None
        for key in ['End'] + ['Up'] * steps:
            view.key(key)
            try:
                previous, rows = wait(name + ' highlight ' + key, highlight)
            except Exception:
                capture(out / (name + '-failed.png'), pixels(view, *menu))
                raise
            result.setdefault(name + '_positions', []).append(previous)
        if name == 'appearance':
            rows = pixels(view, *menu)
        result.setdefault('captures', {})[name] = capture(out / (name + '.png'), rows)
        if 'launcher_density' in result:
            # None of the eight normal palettes use black. An obscured
            # XGetImage region can otherwise pass a majority-color check.
            assert not any(0 in row for row in rows), result
        return rows

    assert not state.exists()
    view.pointer.motion(30, 30)
    view.chord('space')
    main = wait('launcher mapped', mapped)
    wait('launcher grab', view.pointer.grabbed)
    rows = select(main, 'appearance', 2)
    if 'launcher_density' in result:
        measure_launcher(rows, colors, result)
        view.key('Escape')
        wait('launcher cancelled', lambda: not mapped() and not view.pointer.grabbed())
        assert not state.exists()
        return
    view.key('Right')
    submenu = wait('appearance mapped', lambda: mapped(main[0]))
    select(submenu, 'edit', 5)
    view.key('Return')
    wait('launcher dismissed', lambda: not mapped() and not view.pointer.grabbed())
    title = 'Desktop settings'
    editor = wait('editor opened', lambda: view.named(title))
    wait('editor focused', lambda: view.within(editor))

    def painted():
        a = view.attributes(editor)
        rows = pixels(view, editor, a.width, a.height)
        counts = Counter(p for row in rows for p in row)
        bg, fg = (int(colors[k][1:], 16) for k in ('raised', 'text'))
        if counts[bg] > a.width * a.height // 3 and counts[fg] >= 100:
            return rows
        return None

    rows = wait('editor painted', painted)
    result['size'] = [len(rows[0]), len(rows)]
    result['captures']['editor'] = capture(out / 'editor.png', rows)
    view.key('Escape')
    wait('editor dismissed', lambda: not view.named(title))
    view.chord('space')
    wait('launcher reopened', mapped)
    wait('launcher grabbed again', view.pointer.grabbed)
    view.key('Escape')
    wait('launcher cancelled', lambda: not mapped() and not view.pointer.grabbed())
    assert not state.exists()


def populated_launcher(view, colors, gate, out, result, names, markers=None):
    from native_bindings_live import menu_rows

    def wait(label, predicate):
        return wait_for_predicate(label, predicate, time.monotonic() + 6, process=view.core)

    def mapped(exclude=None):
        for w in view.children(view.client.root):
            if w != exclude:
                a = view.attributes(w)
                if a and a.map_state == 2 and a.save_under and a.width > 20:
                    return w, a.width, a.height

    # Check discovery order and page membership before exercising the menus.
    root = 'SlateLauncherMenu'
    pages = [root] if len(names) == 20 else ['SlateApps0', 'SlateApps1']
    if pages != [root]:
        links = [c for c in menu_rows(gate, root) if ' Popup SlateApps' in c]
        assert links == [f'AddToMenu {root} "{names[i * 20]} ..." Popup {page}'
                         for i, page in enumerate(pages)], links
    actions = [c for page in pages for c in menu_rows(gate, page) if ' launch-bound ' in c]
    assert len(actions) == len(names), actions
    for i, (action, name) in enumerate(zip(actions, names)):
        prefix = f'AddToMenu {pages[i // 20]} "{name}" SendToModule FvwmDesktop launch-bound '
        assert action.startswith(prefix), action
        assert action.endswith(f' {i}'), action

    result['entries'] = len(names)
    if markers is not None:
        import theme_short_launcher as short
        short.exercise(view, colors, out, result, markers, pixels, capture, ratio)
        result['size'] = result['frames']['flat' if len(names) == 20 else 'first']['size']
        return
    result['pages'] = []
    accent, active, text = (int(colors[k][1:], 16) for k in ('accent', 'on_accent', 'text'))
    for index, page in enumerate(pages):
        view.pointer.motion(30, 30)
        view.chord('space')
        main = wait('populated launcher', mapped)
        wait('launcher grabbed', view.pointer.grabbed)
        view.key('Home')
        menu = main
        if page != root:
            if index:
                view.key('Down')
            view.key('Right')
            menu = wait(page, lambda: mapped(main[0]))
            view.key('End')

        def highlighted():
            # Submenu glyphs can start inside the first eight columns.
            # Measure the whole row and retain that same frame for review.
            rows = pixels(view, *menu)
            band = [y for y, row in enumerate(rows) if row.count(accent) > menu[1] // 2]
            if not band:
                return None
            top, bottom = band[0], band[-1]
            # Letters can cover most of a scanline inside the selection.
            # Use its outside edges and wait for the text in this frame.
            if page == root:
                if top >= menu[2] // 10:
                    return None
            elif bottom < menu[2] - 6:
                return None
            if any(active in row for row in rows[top:bottom + 1]):
                return (top, bottom), rows

        (top, bottom), rows = wait('application highlight', highlighted)
        digest = capture(out / (page + '.png'), rows)
        selected = Counter(p for row in rows[top:bottom + 1] for p in row)
        assert selected.most_common(1)[0][0] == accent and selected[active]
        height = bottom - top + 1
        assert height >= 6 * result['scale_quarters'], height
        # Distinguish the full page from the last single entry.
        if page != root:
            assert (menu[2] > 20 * height) == (index == 0)
        normal = rows[bottom + 1:] if page == root else rows[:top]
        bg = Counter(p for row in normal for p in row).most_common(1)[0][0]
        sample = dict(menu=page, size=menu[1:], band=[top, bottom],
                      selected_ratio=ratio(active, accent), fill_ratio=ratio(accent, bg),
                      sha256=digest)
        assert sample['selected_ratio'] >= 4.5 and sample['fill_ratio'] >= 3, sample
        if index == 0:
            assert any(text in row for row in normal)
            sample['normal_ratio'] = ratio(text, bg)
            assert sample['normal_ratio'] >= 4.5
            result['size'] = menu[1:]
        result['pages'].append(sample)
        view.key('Escape')
        wait('application list dismissed', lambda: not mapped() and not view.pointer.grabbed())


def early_launcher(view, control, gate, out, result):
    def wait(label, predicate):
        return wait_for_predicate(label, predicate, time.monotonic() + 6, process=view.core)

    def menus():
        found = []
        for w in view.children(view.client.root):
            a = view.attributes(w)
            if a and a.map_state == 2 and a.save_under and a.width > 20:
                found.append((w, a.width, a.height))
        return found

    (gate / 'watching').touch()
    control.expect_echo('launcher-before-session')
    view.pointer.motion(30, 30)
    view.chord('space')
    menu, = wait('early launcher', menus)
    wait('early grab', view.pointer.grabbed)
    view.key('End')

    def selected():
        # Slate dark. Sample the left padding to avoid the popup timer.
        strip = pixels(view, menu[0], 8, menu[2])
        return strip[-5].count(0x63b7bb) > 4

    wait('early last row', selected)
    result['early'] = capture(out / 'early.png', pixels(view, *menu))
    result['early_size'] = menu[1:]
    (gate / 'release').touch()
    view.key('Right')
    def child():
        return next((m for m in menus() if m[0] != menu[0]), None)
    submenu = wait('early submenu', child)
    result['submenu'] = capture(out / 'submenu.png', pixels(view, *submenu))
    view.key('Escape')
    wait('early launcher dismissed', lambda: not menus() and not view.pointer.grabbed())


def run(build, directory, palette, appearance, large=False, editor=None, quarters=None,
        profile=None, startup=False, entries=0, language=None, dimensions=None):
    if quarters:
        directory = directory / f'q{quarters}'
        directory.mkdir(parents=True, exist_ok=True)
    if profile:
        density, transparent = profile
        directory = directory / (density + ('-tinted' if transparent else '-opaque'))
        directory.mkdir(exist_ok=True)
    out = directory / (f'{palette}-{appearance}' + ('-large' if large else ''))
    out.mkdir(parents=True)
    result = dict(status='failed', palette=palette, appearance=appearance, large_opaque=large)
    screen = '1280x900x24' if editor else '800x600x24'
    if language:
        import theme_short_launcher as short
        dimensions = dimensions or short.SCREEN
        result['language'] = language
    if dimensions:
        screen = '%dx%dx24' % dimensions
        result['screen'] = dimensions
    elif entries:
        screen = '2560x1800x24'
    with HarnessRuntime(prefix='theme75-') as runtime:
        core = errors = client = None
        gate = runtime.root / 'gate'
        channels = []
        try:
            _, display = start_display_server(runtime, 'Xvfb',
                ['Xvfb', '-screen', '0', screen, '-noreset', '-nolisten', 'tcp'],
                'xserver.log', time.monotonic() + 10)
            user, modules = runtime.root / 'user', runtime.root / 'modules'
            user.mkdir(mode=0o700)
            modules.mkdir()
            (modules / 'FvwmMFL').symlink_to(build / 'modules/FvwmMFL/FvwmMFL')
            desktop = build / 'bin/FvwmPrompt/FvwmDesktop'
            if startup or entries:
                gate.mkdir()
                script = modules / 'FvwmDesktop'
                # Set XDG language only for the controller and worker.
                locale = (f'export LC_ALL={language}.UTF-8 LANGUAGE={language}\n'
                          if language else '')
                script.write_text('#!/bin/sh\n' + locale + 'exec ' + shlex.join([
                    sys.executable, str(Path(__file__).resolve()), '--proxy' if startup else '--record',
                    str(desktop), str(gate)]) + ' "$@"\n')
                script.chmod(0o700)
            else:
                (modules / 'FvwmDesktop').symlink_to(desktop)
            config = runtime.root / 'config'
            scale = ''
            if quarters:
                factor = f'{quarters / 4:g}'
                scale = f'MonitorScaleFallback {factor}\nMonitorScale "screen" {factor}\n'
            if editor:
                (modules / 'FvwmForm').symlink_to(build / 'modules/FvwmForm/FvwmForm')
                if editor in ('saved', 'launcher'):
                    (modules / 'FvwmBacker').symlink_to(build / 'modules/FvwmBacker/FvwmBacker')
                body = scale + editor_config(modules, palette, appearance, editor)
                if language and entries == 20:
                    body += 'Key F8 A N Menu SlateSession Monitor c c\n'
                if startup:
                    shipped = (CONFIG / 'desktop.fvwm').read_text()
                    body += shipped[shipped.index('DestroyMenu SlateLauncherMenu'):
                                    shipped.index('DestroyMenu SlateWindow')]
                if profile:
                    result.update(launcher_density=density, transparency=transparent)
                    body += (f'*FvwmDesktop: launcher_density {density}\n'
                             f'*FvwmDesktop: transparency {str(transparent).lower()}\n')
                config.write_text(body)
                if editor == 'saved':
                    result = dict(status='failed', task='saved preferences')
                elif editor == 'launcher':
                    result['task'] = 'launcher'
                else:
                    result['contrast'] = editor
            else:
                config.write_text(scale + menu_config(modules, palette, appearance, large))
            env = runtime.environment(dict(DISPLAY=display, FVWM_USERDIR=str(user),
                FVWMMFL_SOCKET_PATH=str(runtime.root), FVWM_DESKTOP_ROOT=str(CONFIG)))
            if editor == 'launcher':
                data = runtime.root / ('populated-data' if entries else 'empty-data')
                data.mkdir()
                if entries:
                    apps = data / 'applications'
                    apps.mkdir()
                    marker = runtime.root / 'unexpected-launch'
                    if language:
                        names = short.applications(apps, marker, entries, language)
                    else:
                        names = [f'Studio {i:02d} – Project notes' for i in range(1, entries + 1)]
                        for i in reversed(range(entries)):
                            (apps / f'app-{i}.desktop').write_text(
                                '[Desktop Entry]\nType=Application\nName=' + names[i] +
                                '\nExec=/usr/bin/touch ' + str(marker) + '\n')
                env.update(XDG_DATA_HOME=str(data), XDG_DATA_DIRS=str(data))
            if editor in ('saved', 'launcher'):
                # Solid backgrounds also use the private image worker.
                env['FVWM_IMAGE_SVG_WORKER'] = str(build / 'bin/fvwm-image-svg-worker')
            core = runtime.start('core', [str(build / 'fvwm3'), '-d', display,
                                 '-f', str(config)], 'core.log', env)
            endpoint = runtime.root / ('fvwm_mfl_' + display.replace(':', '_') + '.sock')
            wait_for_predicate('MFL', endpoint.exists, time.monotonic() + 12, process=core)
            for _ in range(2):
                channels.append(Connection(endpoint))
                channels[-1].record()
            control, rpc = channels
            control.send(b'set echo\n')
            control.echo('theme-ready')
            if quarters:
                rpc.send(request_frame('scale', resource='workspaces'))
                monitor, = reply(rpc, 'scale')['monitors']
                result['scale_quarters'] = monitor['scale_quarters']
                assert result['scale_quarters'] == quarters, monitor
            client = connect_client(display)
            errors = SessionXErrors(client, result).install()
            view = ControlView(client, errors, core)
            if startup:
                early_launcher(view, control, gate, out, result)
            before = observe(rpc, 'before')
            if editor != 'saved':
                assert (before['palette'], before['appearance']) == (palette, appearance)
            colors = json.loads((CONFIG / 'palettes.json').read_text())[palette][appearance]
            if editor == 'saved':
                saved_preferences(view, rpc, user / 'desktop-state.json', out, result)
            elif editor == 'launcher':
                # Menu publication spans multiple commands. Wait for the
                # controller's ordered diagnostic behind the final rows.
                def published():
                    bindings = desktop_bindings(control, 'theme-bindings')
                    return all(b['known'] and not b['lost'] and b['menus']
                               and not b['policy']['in_flight'] and not b['policy']['pending']
                               for b in (bindings['apps'], bindings['settings']))

                wait_for_predicate('launcher publication', published,
                                   time.monotonic() + 10, process=core)
                if profile:
                    launcher_settings(rpc, result)

                    def owned():
                        rpc.send(request_frame('root', resource='appearance'))
                        return reply(rpc, 'root')['complete_bundle_preview']['root_owned']

                    wait_for_predicate('solid root', owned, time.monotonic() + 8, process=core)
                    root = pixels(view, client.root, 1, 1)[0][0]
                    result['root'] = f'#{root:06x}'
                    assert result['root'] == colors['background'], result
                if entries:
                    populated_launcher(view, colors, gate, out, result, names,
                                       marker if language else None)
                    assert language or not marker.exists()
                    assert not (user / 'desktop-state.json').exists()
                else:
                    launcher(view, colors, user / 'desktop-state.json', out, result)
                if startup:
                    # While discovery completes the previous menu includes
                    # one extra disabled pending row above the fixed entries.
                    end, system, _ = result['appearance_positions']
                    row = end - system
                    # The disabled line has slightly less padding than a
                    # selectable row. Compare the extra height to its pitch.
                    extra = result['early_size'][1] - (end + row + 1)
                    assert abs(extra - row) <= 2, result
            elif editor:
                assert not (user / 'desktop-state.json').exists()
                exercise_editor(view, colors, out, result)
                assert not (user / 'desktop-state.json').exists()
            else:
                exercise(view, control, colors, out, result)
            if editor != 'saved':
                assert observe(rpc, 'after') == before
            assert core.poll() is None
        finally:
            for channel in channels:
                channel.close()
            if errors:
                errors.close_display()
            elif client:
                client.close()
            if core:
                core.close(time.monotonic() + 5)
            if startup:
                for log in gate.glob('*.jsonl'):
                    shutil.copy2(log, out / log.name)
            for log in runtime.root.glob('*.log'):
                shutil.copy2(log, out / log.name)
            (out / 'evidence.json').write_text(json.dumps(result, indent=2) + '\n')
    assert not errors.unexpected
    result['status'] = 'passed'
    (out / 'evidence.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)
    return result['size']


if __name__ == '__main__':
    if sys.argv[1:2] in (['--proxy'], ['--record']):
        from native_module_proxy import module_proxy
        raise SystemExit(module_proxy(sys.argv[2], sys.argv[3], sys.argv[4:],
                                      pause_launcher=sys.argv[1] == '--proxy'))
    parser = argparse.ArgumentParser()
    parser.add_argument('--gestures', action='store_true')
    parser.add_argument('--scripts', choices=('rtl', 'cjk'))
    parser.add_argument('--short', action='store_true')
    parser.add_argument('--populated', action='store_true')
    parser.add_argument('--startup', action='store_true')
    parser.add_argument('--build', type=Path, required=True)
    parser.add_argument('--artifacts-dir', type=Path, required=True)
    parser.add_argument('--density', action='store_true')
    parser.add_argument('--scales', action='store_true')
    parser.add_argument('--launcher', action='store_true')
    parser.add_argument('--saved', action='store_true')
    parser.add_argument('--editor', action='store_true')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Python assertions must be enabled')
    args.artifacts_dir.mkdir(parents=True, exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix='menus-', dir=args.artifacts_dir.resolve()))
    print(directory, flush=True)
    build = args.build.resolve()
    if args.gestures or args.scripts:
        import theme_short_launcher as short
        languages = ('ar', 'he') if args.scripts == 'rtl' else ('zh_CN', 'zh_TW')
        if args.scripts:
            short.require_fonts(languages)
        for i, palette in enumerate(('slate', 'dune', 'grove', 'ink')):
            for j, appearance in enumerate(('light', 'dark')):
                widths = []
                for quarters in (4, 5, 6, 8):
                    if args.gestures:
                        run(build, directory, palette, appearance, quarters=quarters,
                            dimensions=(640, 480))
                    else:
                        size = run(build, directory, palette, appearance, editor='launcher',
                                   entries=21, quarters=quarters, language=languages[(i + j) % 2],
                                   dimensions=(800, 600))
                        widths.append(size[0])
                if args.scripts:
                    # The first page is dominated by the localized label.
                    # Growing only its numeric prefix leaves the page too narrow.
                    assert widths[-1] * 2 >= widths[0] * 3, widths
        raise SystemExit(0)
    if args.short:
        import theme_short_launcher as short
        languages = list(short.LABELS)
        assert len(languages) == 8
        for i, palette in enumerate(('slate', 'dune', 'grove', 'ink')):
            for j, appearance in enumerate(('light', 'dark')):
                index = 2 * i + j
                for quarters in (4, 5, 6, 8):
                    for entries, target in ((20, directory / 'flat'), (21, directory)):
                        run(build, target, palette, appearance, editor='launcher',
                            entries=entries, quarters=quarters, language=languages[index])
        raise SystemExit(0)
    if args.populated:
        run(build, directory / 'flat', 'slate', 'dark', editor='launcher', entries=20, quarters=4)
        for palette in ('slate', 'dune', 'grove', 'ink'):
            for appearance in ('light', 'dark'):
                previous = (0, 0)
                for quarters in (4, 5, 6, 8):
                    size = run(build, directory, palette, appearance, editor='launcher',
                               entries=21, quarters=quarters)
                    assert all(a < b for a, b in zip(previous, size)), (previous, size)
                    previous = size
        raise SystemExit(0)
    if args.startup:
        run(build, directory, 'slate', 'dark', editor='launcher', startup=True)
        raise SystemExit(0)
    if args.density:
        for palette in ('slate', 'dune', 'grove', 'ink'):
            for appearance in ('light', 'dark'):
                for transparent in (False, True):
                    heights = []
                    for density in ('compact', 'comfortable'):
                        size = run(build, directory, palette, appearance, editor='launcher',
                                   profile=(density, transparent))
                        heights.append(size[1])
                    assert heights[0] < heights[1], heights
        raise SystemExit(0)
    if args.scales:
        for palette in ('slate', 'dune', 'grove', 'ink'):
            for appearance in ('light', 'dark'):
                previous = (0, 0)
                for quarters in (4, 5, 6, 8):
                    size = run(build, directory, palette, appearance, quarters=quarters)
                    assert all(a < b for a, b in zip(previous, size)), (previous, size)
                    previous = size
        raise SystemExit(0)
    if args.launcher:
        run(build, directory, 'slate', 'dark', editor='launcher')
        raise SystemExit(0)
    if args.saved:
        run(build, directory, 'dune', 'light', editor='saved')
        raise SystemExit(0)
    if args.editor:
        run(build, directory, 'dune', 'light', editor='normal')
        run(build, directory, 'slate', 'dark', editor='normal')
        run(build, directory, 'ink', 'light', editor='high')
        raise SystemExit(0)
    run(build, directory, 'grove', 'light')
    run(build, directory, 'ink', 'light')
    normal = run(build, directory, 'slate', 'dark')
    large = run(build, directory, 'slate', 'dark', large=True)
    assert all(big > base for big, base in zip(large, normal)), (normal, large)
