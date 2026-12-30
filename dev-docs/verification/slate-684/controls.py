# SPDX-License-Identifier: GPL-2.0-or-later
"""Replay the frozen host controller with fake slots, processes and power."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
from unittest.mock import Mock, patch

import checkpoint as cp


def exercise(window, observer, bind, command, fault):
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        g = window.__globals__
        proc = Mock(returncode=0)
        proc.poll.side_effect = [None, 0]
        proc.wait.side_effect = [subprocess.TimeoutExpired('stub', 10), 0]
        released = []
        g.update(pin=cp.KIT, shared=p, j=p, slot=p/'slot', owner=p/'slot/owner.txt',
                 verify=lambda: None, check_power=lambda: True, mark=lambda s: None,
                 paused=lambda: 'stub', teardown=lambda: released.append(True))
        g['sample'] = bind(SimpleNamespace(**g), observer)
        # No real process table or command arguments enter the host fixture.
        base = f'{os.getpid()} 1 42 501 Tue Dec 29 23:35:28 2026 0 python\n'
        for pid in g['pids']:
            base += f'{pid} 1 42 501 Tue Dec 29 23:35:28 2026 0 qemu-system-aarch64\n'
        guest = f'50 {os.getpid()} 42 501 Tue Dec 29 23:35:28 2026 99 qemu-system-x86_64\n'
        busy = f'51 {os.getpid()} 42 501 Tue Dec 29 23:35:28 2026 84 python\n'
        samples = [observer.parse(base)] * 6
        samples += [observer.parse(base + guest + (busy if fault == 'cpu' else '')),
                    observer.parse(base)]
        line = ' '.join(command)
        if fault == 'disk':
            line = line.replace('native-namespace.raw', 'native-namespace.raw.other')
        with patch.object(subprocess, 'Popen', return_value=proc) as start, \
                patch.object(subprocess, 'run', return_value=SimpleNamespace(
                    returncode=0, stdout=line)), patch.object(time, 'sleep'), \
                patch.object(observer, 'snapshot', side_effect=samples):
            try:
                status = window()
            except RuntimeError as error:
                cp.check(fault and 'host observation failed' in str(error), 'unexpected rejection')
            else:
                cp.check(not fault and status == 0, 'missed failed host sample')
        rows = [json.loads(line) for line in (p/'samples.jsonl').read_text().splitlines()]
        cp.check(start.call_count == 1 and released == [True], 'sequence count')
        cp.check([r['phase'] for r in rows] == ['preflight'] * 6 + ['running'] * 2
                 and not rows[-1]['busy'], 'sample sequence')
        cp.check(rows[6]['ours'] == ([] if fault == 'disk' else [50])
                 and bool(rows[6]['busy']) == bool(fault), 'drive or CPU classification')


def main(root):
    cp.pinned(cp.HERE/'host_gate.py', cp.ADAPTER)
    cp.pinned(cp.DESKTOP/'tools/maintenance/aether_host.py', cp.OBSERVER)
    sys.path.insert(0, str(cp.DESKTOP/'tools/maintenance'))
    import aether_host
    import host_gate
    logs = root/'zig-out/iso29'
    source = logs/'window.py'
    cp.pinned(source, cp.WINDOW)
    window = runpy.run_path(str(source))['window']
    vm = root/'userland/build/iso29/private-vm'
    commands = [json.loads((vm/'install.json').read_bytes())['command']]
    for phase in ('first', 'second'):
        commands.append(json.loads((logs/phase/'command.json').read_bytes()))
        frame = json.loads((logs/phase/'vnc.json').read_bytes())
        cp.check((frame['width'], frame['height']) == (800, 600), 'framebuffer')
    for command in commands:
        for option, value in [('-smp', '1'), ('-m', '512M'), ('-nic', 'none')]:
            cp.check(command.count(option) == 1 and command[command.index(option)+1] == value,
                     'historical guest limits')
        cp.check('-netdev' not in command, 'network device')
        for fault in (None, 'disk', 'cpu'):
            exercise(window, aether_host, host_gate.bind, command, fault)
    print('PASS three retained command records, nine stub sequences, no guest')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
