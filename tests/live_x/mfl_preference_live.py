#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Exercise saved preview through MFL, a real Form and the owned root pixmap."""
import argparse
import ctypes as C
import json
from pathlib import Path
import re
import shutil
import subprocess
import time

from geometry_transition_live import Client
from live_x_harness import HarnessRuntime, start_display_server, wait_for_predicate
from mfl_request_live import frame, reply
from mfl_stream_live import Connection
from selection_live import Event
from settings_preview_live import PreviewWitness


def save_form(client, window):
    x = client.x
    x.XKeysymToKeycode.argtypes = [C.c_void_p, C.c_ulong]
    x.XKeysymToKeycode.restype = C.c_ubyte
    event = Event()
    event.key.type, event.key.display = 2, client.display
    event.key.window, event.key.root, event.key.same_screen = window, client.root, 1
    event.key.keycode = x.XKeysymToKeycode(client.display, 0xff0d)  # Return
    assert event.key.keycode
    x.XSendEvent.argtypes = [C.c_void_p, C.c_ulong, C.c_int, C.c_long, C.POINTER(Event)]
    assert x.XSendEvent(client.display, window, 0, 1, C.byref(event))
    x.XSync(client.display, 0)


def exercise(args, runtime, display, core, root, state, evidence):
    endpoint = runtime.root / f"fvwm_mfl_{display.replace(':', '_')}.sock"

    def wait(name, predicate):
        return wait_for_predicate(name, predicate, time.monotonic() + 10, process=core)

    def form():
        tree = subprocess.check_output(['xwininfo', '-display', display, '-root',
            '-tree'], text=True, timeout=3)
        match = re.search(r'(0x[0-9a-f]+) "Preview palette"', tree)
        return int(match[1], 16) if match else None

    wait('MFL socket', endpoint.exists)
    client = Client(display)
    witness = PreviewWitness(client)
    peers = []
    serial = 0

    def connect():
        peer = Connection(endpoint)
        peers.append(peer)
        peer.socket.settimeout(6)
        peer.record()
        return peer

    def rpc(resource, method='query', error=None, **fields):
        nonlocal serial
        serial += 1
        token = 'preference-' + str(serial)
        peer.send(frame(token, resource=resource, method=method, **fields))
        result = reply(peer, token, 'error' if error else 'ok')
        if error:
            assert result == error, result
        return result

    try:
        peer = connect()
        assert rpc('capabilities')['saved_preference_preview']
        wait('desktop ready', lambda: rpc('provider')['lifecycle'] == 'ready')
        provider = rpc('provider')
        assert 'palette' in provider['saved_preference_preview']['keys']
        identity = provider['provider']
        peer.send(b'Module FvwmBacker\n')
        wait('owned root', lambda: rpc('appearance')['complete_bundle_preview']['root_owned'])
        original = witness.root_state()
        evidence['original'] = original
        assert not state.exists()
        for decision in ('cancel', 'save'):
            started = rpc('settings', 'action', operation='preview', provider=identity,
                generation=provider['generation'], values={'palette': 'ink'})
            record = started['operation']
            assert record['state'] == 'accepted' and started['disconnect'] == 'continue'
            target = dict(provider=identity, target=record['id'])
            if decision == 'cancel':
                peer.close()
                peers.remove(peer)
                peer = connect()

            def observed(expected):
                current = rpc('operations', **target)['operation']
                evidence[decision] = current
                assert current['target'] == 'settings-preview'
                assert set(current['result']) == {'key', 'decision', 'recovery', 'persistence'}
                assert current['result']['key'] == 'palette'
                if current['state'] == expected:
                    return current
                assert current['state'] in ('accepted', 'running'), current

            active = wait('active preview', lambda: observed('running'))
            assert active['result']['decision'] == 'native'
            window = wait('native palette decision', form)
            changed = witness.root_state()
            evidence[decision + '_image'] = changed
            assert changed['image']['pixels_sha256'] != original['image']['pixels_sha256']
            assert not state.exists()
            if decision == 'cancel':
                rpc('operations', 'action', operation='cancel', **target,
                    generation=record['generation'], error='stale_generation')
                # Neither source PNG can be reopened during restoration.
                images = root / 'wallpapers'
                hidden = images.rename(root / 'withdrawn')
                try:
                    cancelling = rpc('operations', 'action', operation='cancel', **target,
                        generation=active['generation'])['operation']
                    assert cancelling['cancel_requested']
                    done = wait('restoration', lambda: observed('cancelled'))
                    assert done['result']['recovery'] == 'restored'
                    assert done['result']['persistence'] == 'not-attempted'
                    assert witness.root_state() == original and not state.exists()
                finally:
                    hidden.rename(images)
                wait('decision retired', lambda: not form())
                assert rpc('provider')['generation'] == provider['generation']
            else:
                save_form(client, window)
                done = wait('native Save', lambda: observed('completed'))
                assert done['result']['persistence'] == 'committed'
                assert done['result']['recovery'] == 'kept'
                assert witness.root_state() == changed
                assert json.loads(state.read_text())['palette'] == 'ink'
                assert rpc('provider')['generation'] != provider['generation']
        evidence['status'] = 'passed'
    finally:
        for peer in peers:
            peer.close()
        client.close()


def run(args):
    args.artifacts_dir.mkdir(exist_ok=True, parents=True)
    evidence = {'status': 'running'}
    with HarnessRuntime(prefix='fvwm-pref-') as runtime:
        _, display = start_display_server(runtime, 'Xvfb',
            ['Xvfb', '-screen', '0', '1024x768x24', '-noreset'],
            'xserver.log', time.monotonic() + 10)
        source = Path(__file__).resolve().parents[2]
        root = shutil.copytree(source / 'default-config', runtime.root / 'desktop')
        user, modules = runtime.root / 'user', runtime.root / 'modules'
        user.mkdir(mode=0o700)
        modules.mkdir()
        for name, path in [('FvwmDesktop', args.desktop), ('FvwmMFL', args.mfl),
                           ('FvwmBacker', args.backer), ('FvwmForm', args.form)]:
            (modules / name).symlink_to(path.resolve(strict=True))
        config = runtime.root / 'config'
        config.write_text(f"Read {source / 'fvwm/ConfigFvwmDefaults'}\n"
            f"ModulePath {modules}\nDefaultFont fixed\n"
            "*FvwmDesktop: appearance dark\n"
            "*FvwmBacker: CoreOwnedPixmap\n"
            "*FvwmBacker: Command (Desk *, Page * *) Colorset 20\n"
            "AddToFunc StartFunction I Module FvwmMFL\n+ I Module FvwmDesktop\n")
        env = runtime.environment({'HOME': str(runtime.root), 'FVWM_USERDIR': str(user),
            'FVWM_DESKTOP_ROOT': str(root), 'FVWMMFL_SOCKET_PATH': str(runtime.root),
            'FVWM_IMAGE_SVG_WORKER': str(args.worker.resolve()),
            'FVWM_IMAGE_EFFECT_WORKER': str(args.worker.resolve())})
        core = runtime.start('core', [str(args.fvwm), '-d', display, '-f', str(config),
            '-v', '-o', str(runtime.root / 'debug.log')], 'core.log', env)
        try:
            exercise(args, runtime, display, core, root, user / 'desktop-state.json', evidence)
        finally:
            core.close(time.monotonic() + 5)
            for log in runtime.root.glob('*.log'):
                shutil.copy2(log, args.artifacts_dir / log.name)
            (args.artifacts_dir / 'evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('fvwm', 'mfl', 'desktop', 'backer', 'form', 'worker', 'artifacts-dir'):
        parser.add_argument('--' + name, type=Path, required=True)
    run(parser.parse_args())
