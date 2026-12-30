# SPDX-License-Identifier: GPL-2.0-or-later
"""Process evidence for the offline Desktop install controller on macOS."""
from dataclasses import dataclass
from datetime import datetime, timezone
import math
import os
from pathlib import Path
import subprocess


@dataclass(frozen=True)
class Process:
    pid: int
    ppid: int
    pgid: int
    uid: int
    started: str
    cpu: float
    name: str


def snapshot():
    """Collect CPU and identity together. Never collect argv or environments."""
    result = subprocess.run(
        ['ps', '-axww', '-o', 'pid=,ppid=,pgid=,uid=,lstart=,pcpu=,comm='],
        env=dict(os.environ, LC_ALL='C'), check=True, timeout=15,
        stdout=subprocess.PIPE, text=True, errors='replace')
    return parse(result.stdout)


def parse(output):
    processes = {}
    for line in output.splitlines():
        pid, parent, group, uid, day, month, date, clock, year, cpu, command = (
            line.split(None, 10))
        started = ' '.join((day, month, date, clock, year))
        row = Process(int(pid), int(parent), int(group), int(uid), started,
                      float(cpu), Path(command).name.lower())
        if (row.pid in processes or not row.name or not math.isfinite(row.cpu)
                or min(row.pid, row.ppid, row.pgid, row.uid, row.cpu) < 0):
            raise ValueError('invalid host process snapshot')
        processes[row.pid] = row
    if not processes:
        raise ValueError('empty host process snapshot')
    return processes


def ownership(processes, row, controller):
    # Only a live parent chain in this snapshot can identify our descendants.
    chain = []
    seen = set()
    relation = 'unknown'
    while row.pid not in seen and len(chain) < 16:
        seen.add(row.pid)
        chain.append(vars(row).copy())
        if row.pid == controller:
            relation = 'controller' if len(chain) == 1 else 'descendant'
            break
        if row.pid == 1:
            relation = 'outside'
            break
        if not row.ppid or row.ppid not in processes:
            break
        row = processes[row.ppid]
    return dict(relation=relation, chain=chain)


def observe(processes, controller, parked_pids, running, matches_vm):
    """Return the process fields of one sample. Caller retains all other gates."""
    if controller not in processes:
        raise ValueError('controller absent from host process snapshot')
    parked, busy, ours, owners = [], [], [], []
    for row in processes.values():
        name = row.name
        if (row.pid in parked_pids and name == 'qemu-system-aarch64'
                and row.cpu == 0):
            parked.append(row.pid)
            continue
        if running and name == 'qemu-system-x86_64':
            owner = ownership(processes, row, controller)
            if owner['relation'] == 'descendant' and matches_vm(row.pid):
                ours.append(row.pid)
                owners.append(owner)
                continue
        if (row.cpu > 80 or name.startswith((
                'qemu-system', 'vfkit', 'runner.worker', 'runner.listener',
                'virtualboxvm', 'com.apple.virtualization.virtualmachine'))
                or name in ('ninja', 'cargo', 'rustc', 'clang', 'clang++',
                            'zig', 'xcodebuild', 'cc1', 'cc1plus', 'native-sampler')):
            busy.append((row.pid, row.cpu, name))
            owners.append(ownership(processes, row, controller))
    return dict(parked=parked, busy=busy, ours=ours, owners=owners)


def sample(phase, *, parked_pids, matches_vm, check_power, held, draining, log):
    """Use as the process and host gate inside the controller's existing latch."""
    at = datetime.now(timezone.utc).isoformat()
    state = observe(snapshot(), os.getpid(), parked_pids, phase == 'running',
                    matches_vm)
    state.update(at=at, phase=phase, ac=check_power(), held=held(), drain=draining())
    log(state)
    return (set(state['parked']) == parked_pids and not state['busy']
            and state['ac'] and state['held'] and not state['drain'])
