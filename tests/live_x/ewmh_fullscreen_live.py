#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Drive EWMH fullscreen through a separate X client on private dummy outputs."""
import argparse
import ctypes as C
import json
from pathlib import Path
import shutil
import time

from geometry_transition_live import Client
from live_x_harness import (HarnessRuntime, start_xorg_dummy, wait_for_randr,
                            wait_for_predicate, run_required_xrandr)
from manager_handoff_live import Event
from mfl_stream_live import Connection

HINT = '_NET_WM_FULLSCREEN_MONITORS'
STATE = '_NET_WM_STATE'


class Screen(C.Structure):
    _fields_ = [('index', C.c_int), ('x', C.c_short), ('y', C.c_short),
                ('width', C.c_short), ('height', C.c_short)]


def run(args):
    out = args.artifacts_dir
    out.mkdir(parents=True, exist_ok=True)
    result = dict(operations=[], observations=[], status='running')
    with HarnessRuntime(prefix='fullscreen-') as runtime:
        conn = client = None
        try:
            _, display = start_xorg_dummy(runtime,
                Path(__file__).resolve().with_name('xorg-dummy.conf'), time.monotonic()+10)
            wait_for_randr(runtime, display, time.monotonic()+10)

            def change(label, *argv):
                run_required_xrandr(runtime, display, list(argv), label, result['operations'])

            change('mode', '--addmode', 'DUMMY1', '1280x1024')
            change('dual', '--output', 'DUMMY0', '--mode', '1920x1080', '--pos', '0x0',
                   '--output', 'DUMMY1', '--mode', '1280x1024', '--pos', '1920x0',
                   '--primary', '--fb', '3200x1080')
            config = runtime.root / 'config'
            config.write_text(f'ModulePath {args.mfl.resolve().parent}\n'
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
            client = Client(display)
            x, d = client.x, client.display
            ptr, word, integer = C.c_void_p, C.c_ulong, C.c_int
            x.XInternAtom.argtypes = [ptr,C.c_char_p,integer]
            x.XInternAtom.restype = word
            x.XGetWindowProperty.argtypes = [ptr,word,word,C.c_long,C.c_long,integer,word,
                C.POINTER(word),C.POINTER(integer),C.POINTER(word),C.POINTER(word),C.POINTER(ptr)]
            x.XSendEvent.argtypes = [ptr,word,integer,C.c_long,C.POINTER(Event)]
            x.XTranslateCoordinates.argtypes = [ptr,word,word,integer,integer,
                C.POINTER(integer),C.POINTER(integer),C.POINTER(word)]
            atom = lambda name: x.XInternAtom(d, name.encode(), 0)
            full = atom('_NET_WM_STATE_FULLSCREEN')
            lib = C.CDLL('libXinerama.so.1')
            lib.XineramaQueryScreens.argtypes = [ptr,C.POINTER(integer)]
            lib.XineramaQueryScreens.restype = C.POINTER(Screen)
            count = integer()
            screens = lib.XineramaQueryScreens(d,C.byref(count))
            try:
                assert screens and count.value == 2
                indexes = {screens[i].x:screens[i].index for i in range(2)}
                result['xinerama'] = indexes
                left, right = indexes[0], indexes[1920]
            finally:
                if screens:
                    x.XFree(screens)

            def prop(name, window=None):
                actual, size, count, after, data = word(),integer(),word(),word(),ptr()
                try:
                    assert not x.XGetWindowProperty(d, window or client.window, atom(name),
                        0,4096,0,0,C.byref(actual),C.byref(size),C.byref(count),
                        C.byref(after),C.byref(data))
                    if not actual.value:
                        return None
                    assert actual.value == atom('CARDINAL' if name == HINT else 'ATOM')
                    assert size.value == 32 and after.value == 0 and count.value <= 4096
                    return list(C.cast(data,C.POINTER(word))[:count.value])
                finally:
                    if data:
                        x.XFree(data)

            def send(name, fields, fmt=32, window=None):
                event = Event()
                msg = event.message
                msg.type, msg.window = 33, window or client.window
                msg.message_type, msg.format = atom(name), fmt
                for i, value in enumerate(fields):
                    msg.data[i] = value
                assert x.XSendEvent(d,client.root,0,(1<<19)|(1<<20),C.byref(event))
                x.XSync(d,0)

            def observe():
                a,b,child = integer(),integer(),word()
                assert x.XTranslateCoordinates(d,client.window,client.root,0,0,
                    C.byref(a),C.byref(b),C.byref(child))
                geom = [a.value,b.value,*client.geometry(client.window)[2:]]
                result['last'] = [geom,prop(HINT),full in (prop(STATE) or [])]
                return result['last']

            def expect(label, geom, hint, active):
                wait(label, lambda: observe() == [geom,hint,active])
                result['observations'].append([label,*result['last']])

            assert prop('_NET_SUPPORTED',client.root).count(atom(HINT)) == 1
            client.create()
            wait('frame',client.frame)
            conn.echo('mapped')
            normal = observe()[0]
            both = [left,left,left,right]
            span = [0,0,3200,1080]
            single = [1920,0,1280,1024]
            send(HINT,both+[1])
            expect('selection without entry', normal,both,False)
            send(STATE,[1,full,0,1])
            expect('span',span,both,True)
            for fields,fmt in [(both+[3],32),([2,left,left,right,1],32),
                               ([left,left,right,left,2],32),([-1,left,left,right,1],32),
                               ([left]*4+[1],16)]:
                send(HINT,fields,fmt)
            send(STATE,[3,full,0,1])
            send(STATE,[0,full,0,3])
            send(STATE,[0,full,0,1],16)
            conn.echo('invalid')
            expect('invalid requests retained',span,both,True)
            send(HINT,[right]*4+[2])
            expect('retarget',single,[right]*4,True)
            send(STATE,[1,full,0,1])
            send(HINT,both+[0])
            expect('repeat add and legacy source',span,both,True)
            send(STATE,[0,full,0,1])
            expect('restore',normal,both,False)
            conn.send(f'WindowId {client.window} Maximize on 75 70\n'.encode())
            conn.echo('maximized')
            maximized = observe()[0]
            assert maximized != normal
            send(STATE,[1,full,0,1])
            expect('maximized entry',span,both,True)
            send(STATE,[1,full,0,1])
            send(STATE,[0,full,0,1])
            expect('maximized restore',maximized,both,False)
            conn.send(f'WindowId {client.window} Maximize off\n'.encode())
            conn.echo('normal')
            expect('leave maximize',normal,both,False)
            send(STATE,[2,full,full,1])
            expect('single toggle for repeated atom',span,both,True)
            change('remove','--output','DUMMY1','--off','--fb','1920x1080')
            expect('changed topology',[0,0,1920,1080],None,True)
            send(STATE,[0,full,0,1])
            expect('restore after unplug',normal,None,False)
            old = client.window
            client.destroy()
            send(HINT,[0]*5,window=old)
            conn.echo('alive')
            conn.send(b'Quit\n')
            assert core.wait_until_exit(time.monotonic()+5) == 0
            result['status'] = 'passed'
        finally:
            if conn:
                conn.close()
            if client:
                client.close()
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
