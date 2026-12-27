#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Remove a mixed-scale output during an opaque move and check managed frames."""
import argparse
import json
from pathlib import Path
import shutil
import time

from geometry_transition_live import Client, Pointer
from live_x_harness import (HarnessRuntime, start_xorg_dummy, wait_for_randr,
                            wait_for_predicate, run_required_xrandr)
from mfl_stream_live import Connection

def run(args):
    out = args.artifacts_dir
    out.mkdir(parents=True, exist_ok=True)
    result = dict(operations=[], status='failed')
    with HarnessRuntime(prefix='loss-') as runtime:
        conn = None
        clients = {}
        try:
            _, display = start_xorg_dummy(runtime,
                Path(__file__).resolve().with_name('xorg-dummy.conf'), time.monotonic()+10)
            wait_for_randr(runtime, display, time.monotonic()+10)

            def change(label, *argv):
                run_required_xrandr(runtime, display, list(argv), label, result['operations'])

            change('mode', '--addmode', 'DUMMY1', '1280x1024')
            change('dual', '--output', 'DUMMY0', '--mode', '1920x1080', '--pos', '0x0',
                   '--output', 'DUMMY1', '--mode', '1280x1024', '--pos', '1920x0',
                   '--fb', '3200x1080')
            config = runtime.root / 'config'
            config.write_text(f'ModulePath {args.mfl.resolve().parent}\n'
                'DesktopSize 1x1\nMonitorScale DUMMY0 1\nMonitorScale DUMMY1 1.5\n'
                'OpaqueMoveSize unlimited\nAddToFunc ProbeMove I Echo move-started\n'
                'AddToFunc ProbeMove I Move\nMouse 1 W N ProbeMove\n'
                'Style * FPAllowFocusClickFunction, FPAllowRaiseClickFunction\n'
                'Style * PositionPlacement 100p 100p, StartsOnScreen DUMMY0\n'
                'AddToFunc StartFunction I Module FvwmMFL\n')
            core = runtime.start('core', [str(args.fvwm.resolve()), '-d', display,
                '-f', str(config), '-v', '-o', str(runtime.root/'debug.log')],
                'core.log', runtime.environment({'FVWMMFL_SOCKET_PATH':str(runtime.root)}))

            def wait(description, predicate):
                return wait_for_predicate(description, predicate, time.monotonic()+8, process=core)

            endpoint = runtime.root / f"fvwm_mfl_{display.replace(':', '_')}.sock"
            wait('MFL', endpoint.exists)
            conn = Connection(endpoint)
            conn.record()
            conn.send(b'set echo\n')
            conn.echo('ready')
            def command(text):
                conn.send((text+'\n').encode())
                conn.echo('processed')

            def frame(c):
                return c.geometry(c.frame())

            def observe(label):
                values = {k: frame(c) for k,c in clients.items()}
                result[label] = values
                return values

            for name in ('neighbor','normal','maximized','fullscreen','drag'):
                c = clients[name] = Client(display)
                c.create()
                wait(name, c.frame)
                command(f'WindowId {c.window} Move {100 if name=="neighbor" else 2100}p 100p')
                if name in ('maximized', 'fullscreen'):
                    how = ' fullscreen' if name == 'fullscreen' else ''
                    command(f'WindowId {c.window} Maximize{how} on 100 100')
            before = observe('dual')
            assert all(v[0] >= 1920 for k,v in before.items() if k != 'neighbor'), before
            assert before['fullscreen'] == (1920,0,1280,1024), before
            command('MonitorScale DUMMY1 2')
            wait('larger decorations', lambda:
                 frame(clients['normal'])[2] > before['normal'][2])
            changed = observe('live_scale')
            for name in ('neighbor','maximized','fullscreen'):
                assert changed[name] == before[name], changed
            assert clients['normal'].geometry(clients['normal'].window)[2:] == (300,180)
            command('MonitorScale DUMMY1 1.5')
            wait('restore decorations', lambda: observe('scale_return') == before)
            c = clients['drag']
            command(f'WindowId {c.window} Layer 0 10')
            command(f'WindowId {c.window} Raise')
            command(f'WindowId {c.window} Focus')
            pointer = Pointer(c)
            pointer.motion(2200,180)
            pointer.button(True)
            try:
                wait('move binding', lambda: 'move-started' in
                     (runtime.root/'debug.log').read_text())
                wait('opaque move grab', pointer.grabbed)
                pointer.motion(2350,210)
                wait('drag in progress', lambda: observe('during_drag')['drag'][0] > 2180)
                change('unplug','--output','DUMMY1','--off','--fb','1920x1080')
                assert pointer.grabbed()
            finally:
                pointer.button(False)
            wait('move released', lambda: not pointer.grabbed())
            conn.echo('released')
            def visible(label):
                values = observe(label)
                return all(0 <= x < 1920 and 0 <= y < 1080 and
                           x+w <= 1920 and y+h <= 1080 for x,y,w,h in values.values())
            wait('frames recovered', lambda: visible('recovered'))
            recovered = result['recovered']
            assert recovered['neighbor'] == before['neighbor']
            assert recovered['fullscreen'] == (0,0,1920,1080)
            assert recovered['maximized'] == (0,0,1920,1080)
            for name in ('maximized','fullscreen'):
                how = ' fullscreen' if name == 'fullscreen' else ''
                command(f'WindowId {clients[name].window} Maximize{how} off')
            wait('saved geometry recovered', lambda: visible('restored'))
            for key,c in clients.items():
                assert c.geometry(c.window)[2:] == (200,120), (key,frame(c))
            change('reattach','--output','DUMMY1','--mode','1280x1024',
                   '--pos','1920x0','--fb','3200x1080')
            log = runtime.root/'debug.log'
            def committed():
                start = log.stat().st_size
                command('PrintInfo Scale')
                return 'Scale monitor name="DUMMY1" factor=1.5' in log.read_text()[start:]
            wait('committed reattachment', committed)
            command(f'WindowId {clients["normal"].window} Move 2100p 100p')
            wait('return to restored output', lambda: frame(clients['normal'])[0] >= 1920)
            observe('reattached')
            assert clients['normal'].geometry(clients['normal'].window)[2:] == (300,180)
            for c in clients.values():
                c.destroy()
            conn.echo('alive')
            conn.send(b'Quit\n')
            assert core.wait_until_exit(time.monotonic()+5) == 0
            result['status'] = 'passed'
        finally:
            if conn:
                conn.close()
            for c in clients.values():
                c.close()
            for process in reversed(runtime.processes):
                process.close(time.monotonic()+5)
            for log in runtime.root.glob('*.log'):
                shutil.copy2(log,out/log.name)
            result['children'] = {p.name:p.poll() for p in runtime.processes}
            (out/'evidence.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ['fvwm','mfl','artifacts-dir']:
        parser.add_argument('--'+name, type=Path, required=True)
    run(parser.parse_args())
