#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Compare workspace changes with and without upstream Picom on private Xorg."""
import argparse
import ctypes as C
import hashlib
import json
import os
from pathlib import Path
import shutil
import statistics
import time

from geometry_transition_live import Client, Pointer
from live_x_harness import (HarnessRuntime, start_xorg_dummy, wait_for_randr,
                            wait_for_predicate, run_required_xrandr)
from mfl_stream_live import Connection


def usage(process):
    proc = Path('/proc') / str(process.process.pid)
    fields = (proc/'stat').read_text().rsplit(')', 1)[1].split()
    return ((int(fields[11])+int(fields[12]))*1000/os.sysconf('SC_CLK_TCK'),
            int(fields[21])*os.sysconf('SC_PAGE_SIZE')//1024)


def profile(direction, duration):
    base = 'backend = "xrender"; vsync = false; fading = false;\n'
    if not direction:
        return base
    return base + f'''animations = (
    {{ triggers = ["show"]; preset = "slide-in";
       direction = "{direction}"; duration = {duration}; }},
    {{ triggers = ["hide"]; preset = "slide-out";
       direction = "{direction}"; duration = {duration}; }}
);
'''


def run(args):
    out = args.artifacts_dir.resolve()
    out.mkdir(parents=True, exist_ok=True)
    build = args.build.resolve()
    picom = args.picom.resolve()
    core_path = build/'fvwm3'
    panel = build/'modules/FvwmButtons/FvwmButtons'
    mfl = build/'modules/FvwmMFL/FvwmMFL'
    result = dict(status='failed', operations=[], cases=[], sha256={
        p.name:hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (Path(__file__), core_path, panel, mfl, picom)})
    with HarnessRuntime(prefix='workspace-effects-') as runtime:
        clients = []
        conn = None
        try:
            server, display = start_xorg_dummy(runtime, Path(__file__).with_name(
                'xorg-dummy.conf').resolve(), time.monotonic()+10)
            wait_for_randr(runtime, display, time.monotonic()+10)
            for label, argv in [('mode',['--addmode','DUMMY1','1280x1024']),
                                ('dual',['--output','DUMMY0','--mode','1920x1080',
                                '--pos','0x0','--output','DUMMY1','--mode','1280x1024',
                                '--pos','1920x0','--fb','3200x1080'])]:
                run_required_xrandr(runtime, display, argv, label, result['operations'])
            config = runtime.root/'config'
            config.write_text(f'''ModulePath {mfl.parent}:{panel.parent}
DesktopConfiguration global
DesktopSize 2x1
Style * NoTitle, NoHandles, BorderWidth 0, ClickToFocus, PositionPlacement 100p 100p
Style EffectsPanel Sticky, StaysOnTop, UsePPosition, UseUSPosition
*EffectsPanel: Geometry 240x40+0+0
*EffectsPanel: Rows 1
*EffectsPanel: Columns 1
*EffectsPanel: Back #305070
*EffectsPanel: (Title Panel, Action Echo panel-pressed)
AddToFunc StartFunction I Module FvwmMFL
+ I Module FvwmButtons EffectsPanel
''')
            env = runtime.environment({'DISPLAY':display,'FVWMMFL_SOCKET_PATH':str(runtime.root)})
            debug = runtime.root/'debug.log'
            wm = runtime.start('wm',[str(core_path),'-d',display,'-f',str(config),
                '-v','-o',str(debug)],'wm.log',env)

            def wait(label, predicate):
                return wait_for_predicate(label, predicate, time.monotonic()+5, process=wm)

            endpoint = runtime.root / f"fvwm_mfl_{display.replace(':', '_')}.sock"
            wait('MFL',endpoint.exists)
            conn = Connection(endpoint)
            conn.record()
            conn.send(b'set echo\n')
            conn.echo('ready')

            def command(text):
                conn.send((text+'\n').encode())
                conn.echo('done')

            def make(color, left, action=''):
                c = Client(display)
                clients.append(c)
                c.create()
                wait('managed client',c.frame)
                c.x.XSetWindowBackground.argtypes = [C.c_void_p,C.c_ulong,C.c_ulong]
                c.x.XClearWindow.argtypes = [C.c_void_p,C.c_ulong]
                c.x.XSetWindowBackground(c.display,c.window,color)
                c.x.XClearWindow(c.display,c.window)
                c.x.XSync(c.display,0)
                command(f'WindowId {c.window} Move {left}p 200p')
                if action:
                    command(f'WindowId {c.window} {action}')
                return c

            red, blue, green, yellow = 0xd44231, 0x3377dd, 0x119944, 0xddbb00
            for left in (300,2200):
                make(red,left)
                make(blue,left,'MoveToDesk 0 1')
                output = 'DUMMY0' if left < 1920 else 'DUMMY1'
                make(green,left,f'MoveToPage screen {output} 1 0')
            sticky = make(yellow,800,'Stick on')
            pointer = Pointer(sticky)
            command(f'Key F8 A N WindowId {sticky.window} Focus')
            pointer.x.XTestFakeKeyEvent.argtypes = [C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
            sticky.x.XKeysymToKeycode.argtypes = [C.c_void_p,C.c_ulong]
            key = sticky.x.XKeysymToKeycode(sticky.display,0xffc5)
            assert key
            x,d = sticky.x,sticky.display
            ptr,word = C.c_void_p,C.c_ulong
            for name,restype,types in [
                ('XGetImage',ptr,[ptr,word,C.c_int,C.c_int,C.c_uint,C.c_uint,word,C.c_int]),
                ('XGetPixel',word,[ptr,C.c_int,C.c_int]),
                ('XDestroyImage',C.c_int,[ptr]),
                ('XInternAtom',word,[ptr,C.c_char_p,C.c_int]),
                ('XGetSelectionOwner',word,[ptr,word]),
                ('XGetInputFocus',C.c_int,[ptr,C.POINTER(word),C.POINTER(C.c_int)])]:
                fn = getattr(x,name)
                fn.restype, fn.argtypes = restype, types
            selection = x.XInternAtom(d,b'_NET_WM_CM_S0',0)

            def owner():
                return x.XGetSelectionOwner(d,selection)

            def pixels(y, points):
                image = x.XGetImage(d,sticky.root,0,y,max(points)+1,1,~0,2)
                assert image
                try:
                    return [x.XGetPixel(image,p,0) for p in points]
                finally:
                    x.XDestroyImage(image)

            def sample():
                values = pixels(255,[200,320,400,480,600,900,2100,2220,2300,2380,2500])
                result['last'] = values
                return values

            def desk_visible(color):
                values = sample()
                return all(values[i] == color for i in (1,2,3,7,8,9))

            def settled(color):
                return desk_visible(color) and result['last'][5] == yellow

            def click(px,py):
                pointer.motion(px,py)
                pointer.button(True)
                pointer.button(False)

            def focused():
                w = word()
                x.XGetInputFocus(d,C.byref(w),C.byref(C.c_int()))
                result['last_focus'] = [w.value,sticky.window]
                return w.value == sticky.window

            wait('both red clients and sticky',lambda: settled(red))
            panel_pixel = pixels(15,[20])
            result['panel'] = panel_pixel
            assert not owner()
            for label,direction,duration in [('absent',None,0),('motion-off',None,0),
                    ('slide-left','left',0.18),('slide-right','right',0.12),('recovered',None,0)]:
                comp = None
                case = dict(label=label,duration=duration,changes=[])
                result['cases'].append(case)
                if label not in ('absent','recovered'):
                    path = runtime.root/(label+'.conf')
                    path.write_text(profile(direction,duration))
                    comp = runtime.start(label,[str(picom),'--config',str(path)],label+'.log',env)
                    case['owner'] = wait('compositor acquisition',owner)
                    assert comp.poll() is None
                wait('initial composition',lambda: settled(red))
                processes = [wm,server]+([comp] if comp else [])
                idle = [usage(p) for p in processes]
                time.sleep(.35)
                start = [usage(p) for p in processes]
                begin = time.monotonic()
                for text,color in [('GotoDesk 0 1',blue),('GotoDesk 0 0',red),
                                   ('GotoPage 1 0',green),('GotoPage 0 0',red)]:
                    row = dict(command=text, samples=[])
                    case['changes'].append(row)
                    t = time.monotonic()
                    command(text)
                    row['ack_ms'] = round((time.monotonic()-t)*1000,2)
                    for _ in range(42):
                        values = sample()
                        row['samples'].append([round((time.monotonic()-t)*1000,2),values])
                        # A transient lost anchor disqualifies this profile.
                        # Keep measuring the rest of the comparison.
                        if values[5] != yellow:
                            row.setdefault('sticky_misses',[]).append(len(row['samples']))
                        if pixels(15,[20]) != panel_pixel:
                            row.setdefault('panel_misses',[]).append(len(row['samples']))
                        time.sleep(.006)
                    row['frames'] = [c.geometry(c.frame()) for c in clients]
                    # A failed prototype still needs input and exit recovery
                    # measurements. Never waive the ordinary desktop checks.
                    wait(text,lambda: desk_visible(color) if direction else settled(color))
                    row['final_sticky'] = result['last'][5] == yellow
                    row['final_panel'] = pixels(15,[20]) == panel_pixel
                    if not direction:
                        assert row['final_panel'] and row['final_sticky']
                    row['left_right_differences'] = sum(
                        v[:5] != v[6:] for _,v in row['samples'])
                    row['outside_hits'] = sum(
                        any(v[k] in (red,blue,green) for k in (0,4,6,10))
                        for _,v in row['samples'])
                    row['anchor_loss'] = bool(row.get('sticky_misses') or row.get('panel_misses')
                                              or not row['final_panel'] or not row['final_sticky'])
                times = []
                for turn in range(12):
                    t = time.monotonic()
                    command(f'GotoDesk 0 {1-turn%2}')
                    times.append(round((time.monotonic()-t)*1000,2))
                    time.sleep(.015)
                wait('rapid desk result',lambda: desk_visible(red) if direction else settled(red))
                case['rapid_sticky'] = result['last'][5] == yellow
                case['ack_ms'] = times
                case['median_ms'] = statistics.median(times)
                clicks = []
                for _ in range(3):
                    command(f'WindowId {clients[0].window} Focus')
                    assert not focused()
                    command('GotoDesk 0 1')
                    t = time.monotonic()
                    for down in (True,False):
                        assert pointer.x.XTestFakeKeyEvent(d,key,down,0)
                    x.XSync(d,0)
                    deadline = t+1
                    while not focused():
                        assert time.monotonic() < deadline, 'F8 focus deadline'
                        time.sleep(.0005)
                    clicks.append(round((time.monotonic()-t)*1000,2))
                    command('GotoDesk 0 0')
                wait('input desk result',lambda: desk_visible(red) if direction else settled(red))
                case['input_sticky'] = result['last'][5] == yellow
                case['focus_ms'] = clicks
                n = debug.read_text().count('panel-pressed')
                command('Next (EffectsPanel) Focus')
                click(110,20)
                wait('panel action',lambda: debug.read_text().count('panel-pressed')>n)
                case['panel_action'] = True
                case['active_ms'] = round((time.monotonic()-begin)*1000,2)
                case['resources'] = {}
                for p,a,b in zip(processes,idle,start):
                    cpu,rss = usage(p)
                    case['resources'][p.name] = dict(idle_cpu_ms=b[0]-a[0],active_cpu_ms=cpu-b[0],rss_kib=rss)
                if comp:
                    assert comp.poll() is None and owner() == case['owner']
                    command('GotoDesk 0 1')
                    comp.close(time.monotonic()+3)
                    wait('compositor exit',lambda: not owner())
                    wait('desk after exit',lambda: settled(blue))
                    command('GotoDesk 0 0')
                    wait('unassisted return',lambda: settled(red))
                    case['exit'] = comp.poll()
                assert not owner()
            for c in clients:
                c.destroy()
            conn.send(b'Quit\n')
            assert wm.wait_until_exit(time.monotonic()+5) == 0
            result['status'] = 'completed'
            result['anchor_loss_profiles'] = [
                case['label'] for case in result['cases']
                if any(row['anchor_loss'] for row in case['changes'])
                or not case['rapid_sticky'] or not case['input_sticky']]
        finally:
            if conn:
                conn.close()
            for c in clients:
                c.close()
            for p in reversed(runtime.processes):
                p.close(time.monotonic()+4)
            for log in runtime.root.glob('*.log'):
                shutil.copy2(log,out/log.name)
            (out/'result.json').write_text(json.dumps(result)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('build','artifacts-dir','picom'):
        parser.add_argument('--'+name,type=Path,required=True)
    run(parser.parse_args())
