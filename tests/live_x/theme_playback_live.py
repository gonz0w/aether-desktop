#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Check native focus with real Orca, Speech Dispatcher and private PulseAudio."""
import argparse
from functools import partial
from array import array
import re
import sys
from pathlib import Path
import shutil
import time

import theme_matrix_live as matrix
from live_x_harness import wait_for_predicate
from native_control_continuity_live import run, digest
from native_surface_acceptance_live import has, PALETTE, OVERVIEW, INSPECTOR


def flow(*, args, profile, runtime, view, core, environment, evidence, assistive,
         caller, probe, **kw):
    def wait(label, predicate, seconds=6):
        return wait_for_predicate(label, predicate, time.monotonic() + seconds, process=core)

    root = runtime.root
    audio = str(root / 'audio')
    sock = str(root / 'spd')
    env = dict(environment, XDG_DATA_DIRS='/usr/local/share:/usr/share',
               GSETTINGS_BACKEND='memory', XDG_RUNTIME_DIR=str(root),
               PULSE_SERVER='unix:' + audio, SPEECHD_ADDRESS='unix_socket:' + sock)
    (root / 'test.pa').write_text('load-module module-null-sink sink_name=desktop rate=22050 channels=1\n'
        'load-module module-native-protocol-unix socket=' + audio + '\n')
    server = runtime.start('pulse', ['pulseaudio', '-nF', str(root / 'test.pa'),
        '--exit-idle-time=-1', '--daemonize=no', '--use-pid-file=no',
        '--disable-shm=yes'], 'pulse.log', env)
    wait('audio', lambda: Path(audio).is_socket())
    conf = root / 'conf'
    shutil.copytree('/etc/speech-dispatcher', conf)
    with (conf / 'speechd.conf').open('a') as stream:
        stream.write('\nAudioOutputMethod "pulse"\nAddModule "espeak-ng" "sd_espeak-ng" "espeak-ng.conf"\nDefaultModule espeak-ng\n')
    spd = runtime.start('dispatcher', ['speech-dispatcher', '-s', '-t', '0',
        '-c', 'unix_socket', '-S', sock, '-P', str(root / 'pid'),
        '-C', str(conf), '-l', '5', '-L', str(root)], 'dispatch.log', env)
    wait('dispatcher', lambda: Path(sock).is_socket())
    pcm = root / 'monitor.raw'
    monitor = runtime.start('monitor', ['parec', '--raw', '--device=desktop.monitor',
        '--format=s16le', '--rate=22050', '--channels=1', '--latency-msec=30'],
        pcm.name, env)
    wait('monitor warmed', lambda: pcm.stat().st_size >= 16000)
    baseline = pcm.stat().st_size
    assert not any(pcm.read_bytes())
    log = root / 'speech.log'
    reader = runtime.start('orca', ['orca', '--debug-file', str(log),
        '--disable', 'braille', '--enable', 'speech'], 'orca.log', env)
    wait('Orca', lambda: log.exists() and "Screen reader on." in log.read_text())
    evidence['scope'] = __doc__
    for path in (__file__, matrix.__file__, matrix.CONFIG / 'palettes.json'):
        evidence['inputs'][str(path)] = digest(path)
    for path in (args.build.resolve() / 'modules/FvwmButtons/FvwmButtons',
                 '/usr/lib/speech-dispatcher-modules/sd_espeak-ng',
                 '/etc/speech-dispatcher/speechd.conf',
                 '/etc/speech-dispatcher/modules/espeak-ng.conf',
                 *(shutil.which(x) for x in ('orca', 'pulseaudio', 'parec',
                                             'speech-dispatcher'))):
        evidence['binaries'][str(path)] = digest(path)
    evidence['settings'] = matrix.verify_settings(runtime, evidence['display'], profile, wait)
    evidence['baseline'] = baseline
    records = evidence['playback'] = []

    def listen(title, offset, seconds=55):
        # Allow queued utterances to drain. Do not accept silence alone or
        # count the initial key echo as proof that a control was announced.
        with pcm.open('rb') as stream:
            stream.seek(offset)
            last = offset
            peak = voiced = 0
            deadline = time.monotonic() + seconds
            while time.monotonic() < deadline:
                assert all(p.poll() is None for p in (core, reader, monitor, spd, server))
                data = stream.read(4410)
                if not data:
                    time.sleep(.05)
                    continue
                assert stream.tell() <= 16 * 1024 * 1024
                samples = array('h', data)
                if sys.byteorder != 'little':
                    samples.byteswap()
                peak = max(peak, max(map(abs, samples)))
                count = sum(abs(s) >= 256 for s in samples)
                voiced += count
                if count:
                    last = stream.tell()
                if voiced >= 1000 and stream.tell() - last >= 44100:
                    result = dict(title=title, peak=peak, voiced=voiced,
                                  start=offset, end=stream.tell())
                    print(result, flush=True)
                    return result
        raise AssertionError((title, peak, voiced, last))

    listen('reader startup', baseline)
    probe.command('Key F9 A 4 SendToModule FvwmDesktop inspect all')
    session = 'Session and services'
    unavailable = 'Session request unavailable. Apps still run.'
    # Each step requires both real focus and a particular presentation.
    # The Session status dialog has no editable or traversable fields.
    scenarios = [
        ('SlateBar', 'F6', [('Applications', 'Applications push button.'),
                            ('1', '1 push button.'), ('2', '2 push button.')]),
        (PALETTE, 'a', [('Query', 'Query text.'), ('Matches', 'Matches.'),
                        ('Query', 'Query text.')]),
        (OVERVIEW, 'o', [('Query', 'Query text.'), ('Matches', 'Matches.')]),
        (INSPECTOR, 'F9', [('All', 'All.'), ('Settings', 'Settings.'),
                           ('Theme', 'Theme.')]),
        ('Desktop settings', 'F12', [('Slate', 'Slate.'), ('Dune', 'Dune.'),
                                     ('Grove', 'Grove.')]),
        (session, None, [(None, unavailable)])]
    for title, key, steps in scenarios:
        for index, (control, phrase) in enumerate(steps):
            offset = pcm.stat().st_size
            if index:
                view.key('Tab')
            elif key:
                view.chord(key)
            else:
                probe.command('SendToModule FvwmDesktop session-panel')
            if control:
                assistive.wait(title, lambda t: has(assistive, t[1], 'ACTIVE') and
                    [n.get_name() for n in t[2] if has(assistive, n, 'FOCUSED')] == [control])
            else:
                assistive.wait(title, lambda t: has(assistive, t[1], 'ACTIVE') and
                    any(n.get_name() == unavailable for n in t[2]))
            entry = listen(title, offset, seconds=85)
            entry.update(control=control, phrase=phrase)
            records.append(entry)
        offset = pcm.stat().st_size
        view.key('Escape')
        wait('Escape restores caller', lambda: view.focus() == caller)
        listen('Escape', offset, seconds=8)

    reader.close(time.monotonic() + 6)
    assert reader.poll() == 0
    # Both consumers buffer file output. Match the final ordered traces.
    dispatcher = root / 'speech-dispatcher.log'
    assert log.stat().st_size < 8 * 1024 * 1024
    assert dispatcher.stat().st_size < 64 * 1024 * 1024
    utterances = re.findall(r" - SPEECH OUTPUT: '(.*?)' \{", log.read_text())
    completed = []
    pending = None
    with dispatcher.open(errors='replace') as trace:
        for line in trace:
            if 'Command sent to output module: |<speak>' in line:
                pending = re.sub('<[^>]+>', '', line.split('|', 1)[1].split('|')[0])
            elif 'Event from output module while speaking: |702 END' in line and pending:
                completed.append(pending)
                pending = None
            elif 'Event from output module while speaking: |703 STOP' in line:
                pending = None
    for messages in (utterances, completed):
        position = 0
        for entry in records:
            phrase = entry['phrase']
            while position < len(messages) and phrase not in messages[position]:
                position += 1
            assert position < len(messages), (entry, messages[-6:])
            position += 1
    evidence['checks'].append('Orca and completed eSpeak NG output with private sink activity')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--build', type=Path, required=True)
    parser.add_argument('--artifacts-dir', type=Path, required=True)
    parser.add_argument('--profile', choices=matrix.PROFILES, required=True)
    parser.set_defaults(atspi=True, clipboard=False, browser_only=False,
                        desktop=None, worker=None, form=None,
                        launcher=Path('/usr/libexec/at-spi-bus-launcher'))
    args = parser.parse_args()
    run(args, args.profile, flow=flow, prepare=partial(matrix.prepare, build=args.build))
