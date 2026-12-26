#!/usr/bin/env python3
# This program is free software under the GNU General Public License,
# version 2 or (at your option) any later version.
"""Render only a provider-validated, fixed palette suggestion in a test Form."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import time

from desktop_live import connect_client
from live_x_harness import HarnessRuntime, start_display_server, wait_for_predicate
from mfl_request_live import frame, reply
from mfl_stream_live import Connection
from native_control_continuity_live import ControlView, digest
from session_x_errors import SessionXErrors
from settings_snapshot import expanded_settings


TITLE = 'Palette suggestion'
SOURCE = Path(__file__).resolve().parents[2]


def observe(rpc, token):
    deadline = time.monotonic() + 5
    while True:
        rpc.send(frame(token, resource='settings', scope='group:appearance'))
        response = rpc.record()['reply']
        assert response['id'] == token and response['version'] == 1
        if response['status'] == 'ok':
            result = expanded_settings(response['result'])
            assert result['owner'] == 'FvwmDesktop' and result['state'] == 'observed'
            return dict(provider=result['provider'], generation=result['generation'],
                        **{key: result['settings'][key]['effective']
                           for key in ('palette', 'appearance')})
        assert response['error']['code'] == 'provider_not_ready', response
        assert time.monotonic() < deadline
        time.sleep(.05)


def propose(args, runtime, env, rpc, before):
    (runtime.root / 'snapshot.json').write_text(json.dumps(before))
    subprocess.run([str(args.build / 'host.test'), '-test.run=^TestPaletteJobLive$'],
                   env=dict(env, FVWM_TEST_PALETTE_LIVE=str(runtime.root),
                            FVWM_TEST_PALETTE_WORKER=str(args.worker)),
                   timeout=8, check=True)
    proposal = json.loads((runtime.root / 'proposal.json').read_text())
    target = {key: before[key] for key in ('provider', 'generation')}
    expected = {'light': 'dune', 'dark': 'ink'}[before['appearance']]
    assert proposal == dict(operation='validate', values={'palette': expected}, **target)
    rpc.send(frame('validate', method='validate', resource='settings',
                   values=proposal['values'], **target))
    result = expanded_settings(reply(rpc, 'validate'))
    assert all(result[k] == v for k, v in target.items())
    assert result['state'] == 'validated' and result['operation'] == 'validate'
    assert result['persistence'] == 'not-attempted'
    assert result['application'] == 'not-submitted'
    row = result['settings']['palette']
    assert row['effective'] == row['saved'] == expected
    return expected


def show(control, view, core, env, build, out, mode, name):
    # Only known fixture labels and shipped theme colors enter Form commands.
    label = {'dune': 'Dune', 'ink': 'Ink'}[name]
    colors = json.loads((SOURCE / 'default-config/palettes.json').read_text())[name][mode]
    background = colors['surface']
    lines = [f'Title "{TITLE}"', 'Position 180 160', 'Colorset 70',
             'ItemColorset 71', 'Font "xft:Sans:size=13"',
             'ButtonFont "xft:Sans:size=12"', 'Line left',
             f'Text "Current   Slate      Suggested   {label}"',
             'Line left', 'Text "Preview only. Your settings are unchanged."',
             'Line right', 'Button quit "Close (Esc)" ^[', 'Command Nop']
    commands = [f'Colorset 70 fg {colors["text"]}, bg {background}',
                f'Colorset 71 fg {colors["on_accent"]}, bg {colors["accent"]}']
    commands.extend('*PaletteSuggestion: ' + line for line in lines)
    commands.append('Module FvwmForm PaletteSuggestion')
    control.send(('\n'.join(commands) + '\n').encode())
    window = view.wait(TITLE)

    def painted():
        if not view.within(window):
            return None
        info = view.pixels(window)
        count = info['colors'].get(str(int(background[1:], 16)), 0)
        return info if count > info['samples'] // 3 else None

    info = wait_for_predicate('focused palette surface', painted,
                              time.monotonic() + 5, process=core)
    capture = subprocess.run([str(build / 'bin/fvwm-desktop-capture'), str(out)],
                             env=env, capture_output=True, text=True, timeout=15, check=True)
    image = out / 'suggestion.png'
    Path(capture.stdout.strip().removeprefix('Screenshot saved: ')).replace(image)
    view.key('Escape')
    wait_for_predicate('palette dismissal', lambda: not view.named(TITLE),
                       time.monotonic() + 5, process=core)
    return dict(width=info['width'], height=info['height'], surface=background,
                escape=True, capture=digest(image))


def run(args, mode):
    out = args.artifacts_dir / mode
    out.mkdir(parents=True, exist_ok=False)
    evidence = dict(appearance=mode, status='failed')
    with HarnessRuntime(prefix='palette-') as runtime:
        core = errors = client = None
        connections = []
        try:
            _, display = start_display_server(runtime, 'Xvfb',
                ['Xvfb', '-screen', '0', '900x600x24', '-noreset'],
                'xserver.log', time.monotonic() + 10)
            user, modules = runtime.root / 'user', runtime.root / 'modules'
            user.mkdir(mode=0o700)
            modules.mkdir()
            for name in ('FvwmMFL', 'FvwmForm'):
                (modules / name).symlink_to(args.build / 'modules' / name / name)
            (modules / 'FvwmDesktop').symlink_to(args.build / 'bin/FvwmPrompt/FvwmDesktop')
            config = runtime.root / 'config'
            config.write_text(f'Read {SOURCE}/fvwm/ConfigFvwmDefaults\n'
                              f'ModulePath {modules}\nStyle * ClickToFocus, GrabFocus\n'
                              f'*FvwmDesktop: appearance {mode}\n'
                              'AddToFunc StartFunction I Module FvwmMFL\n'
                              '+ I Module FvwmDesktop\n')
            env = runtime.environment(dict(DISPLAY=display, FVWM_USERDIR=str(user),
                FVWMMFL_SOCKET_PATH=str(runtime.root),
                FVWM_DESKTOP_ROOT=str(SOURCE / 'default-config')))
            core = runtime.start('core', [str(args.build / 'fvwm3'), '-d', display,
                                 '-f', str(config)], 'core.log', env)
            endpoint = runtime.root / ('fvwm_mfl_' + display.replace(':', '_') + '.sock')
            wait_for_predicate('MFL', endpoint.exists, time.monotonic() + 12, process=core)
            for _ in range(2):
                connections.append(Connection(endpoint))
                connections[-1].record()
            control, rpc = connections
            control.send(b'set echo\n')
            control.echo('palette-ready')
            rpc.send(frame('restrict', method='set_mode', mode='read-only'))
            assert reply(rpc, 'restrict')['read_only']
            before = observe(rpc, 'before')
            assert before['palette'] == 'slate' and before['appearance'] == mode
            state = user / 'desktop-state.json'
            assert not state.exists()
            name = propose(args, runtime, env, rpc, before)
            client = connect_client(display)
            errors = SessionXErrors(client, evidence).install()
            view = ControlView(client, errors, core)
            evidence['form'] = show(control, view, core, env, args.build, out, mode, name)
            assert observe(rpc, 'after') == before and not state.exists()
            assert not errors.unexpected and core.poll() is None
            evidence.update(status='passed', current='slate', suggested=name,
                            unchanged=True, worker=digest(args.worker))
        finally:
            for channel in connections:
                channel.close()
            if errors:
                errors.close_display()
            elif client:
                client.close()
            if core:
                core.close(time.monotonic() + 5)
            for log in runtime.root.glob('*.log'):
                shutil.copy2(log, out / log.name)
            (out / 'evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')
    print(json.dumps(evidence))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for option in ('build', 'worker', 'artifacts-dir'):
        parser.add_argument('--' + option, type=Path, required=True)
    args = parser.parse_args()
    args.build, args.worker = args.build.resolve(), args.worker.resolve(strict=True)
    args.artifacts_dir = args.artifacts_dir.resolve()
    for appearance in ('dark', 'light'):
        run(args, appearance)
