#!/usr/bin/env python3
# This program is free software under the GNU General Public License,
# version 2 or (at your option) any later version.
"""Check native menu colors and keyboard navigation on an isolated Xvfb."""
import argparse
from collections import Counter
import ctypes as C
import hashlib
import json
from pathlib import Path
import shutil
import struct
import tempfile
import time
import zlib

from desktop_live import connect_client
from inspector_live import NativeView
from live_x_harness import HarnessRuntime, start_display_server, wait_for_predicate
from lua_palette_live import observe
from mfl_stream_live import Connection
from session_x_errors import SessionXErrors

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


def pixels(view, window, width, height):
    assert 0 < width <= 800 and 0 < height <= 600
    image = view.x.XGetImage(view.d, window, 0, 0, width, height, C.c_ulong(-1).value, 2)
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
        return rows if counts(rows, index)[accent] > len(rows[0])*3 else None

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
    del result['row_colors']


def run(build, directory, palette, appearance, large=False):
    out = directory / (f'{palette}-{appearance}' + ('-large' if large else ''))
    out.mkdir(parents=True)
    result = dict(status='failed', palette=palette, appearance=appearance, large_opaque=large)
    with HarnessRuntime(prefix='theme75-') as runtime:
        core = errors = client = None
        channels = []
        try:
            _, display = start_display_server(runtime, 'Xvfb',
                ['Xvfb', '-screen', '0', '800x600x24', '-noreset', '-nolisten', 'tcp'],
                'xserver.log', time.monotonic() + 10)
            user, modules = runtime.root / 'user', runtime.root / 'modules'
            user.mkdir(mode=0o700)
            modules.mkdir()
            (modules / 'FvwmMFL').symlink_to(build / 'modules/FvwmMFL/FvwmMFL')
            (modules / 'FvwmDesktop').symlink_to(build / 'bin/FvwmPrompt/FvwmDesktop')
            config = runtime.root / 'config'
            config.write_text(menu_config(modules, palette, appearance, large))
            env = runtime.environment(dict(DISPLAY=display, FVWM_USERDIR=str(user),
                FVWMMFL_SOCKET_PATH=str(runtime.root), FVWM_DESKTOP_ROOT=str(CONFIG)))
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
            before = observe(rpc, 'before')
            assert (before['palette'], before['appearance']) == (palette, appearance)
            client = connect_client(display)
            errors = SessionXErrors(client, result).install()
            view = NativeView(client, errors, core)
            colors = json.loads((CONFIG / 'palettes.json').read_text())[palette][appearance]
            exercise(view, control, colors, out, result)
            assert observe(rpc, 'after') == before and core.poll() is None
        finally:
            for channel in channels:
                channel.close()
            if errors:
                errors.close_display()
            elif client:
                client.close()
            if core:
                core.close(time.monotonic() + 5)
            for log in runtime.root.glob('*.log'):
                shutil.copy2(log, out / log.name)
            (out / 'evidence.json').write_text(json.dumps(result, indent=2) + '\n')
    assert not errors.unexpected
    result['status'] = 'passed'
    (out / 'evidence.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)
    return result['size']


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--build', type=Path, required=True)
    parser.add_argument('--artifacts-dir', type=Path, required=True)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Python assertions must be enabled')
    args.artifacts_dir.mkdir(parents=True, exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix='menus-', dir=args.artifacts_dir.resolve()))
    print(directory, flush=True)
    build = args.build.resolve()
    run(build, directory, 'grove', 'light')
    run(build, directory, 'ink', 'light')
    normal = run(build, directory, 'slate', 'dark')
    large = run(build, directory, 'slate', 'dark', large=True)
    assert all(big > base for big, base in zip(large, normal)), (normal, large)
