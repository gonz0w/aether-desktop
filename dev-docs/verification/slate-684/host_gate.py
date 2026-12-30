# SPDX-License-Identifier: GPL-2.0-or-later
"""Process sample adapter only. No acquisition, launch or retry entry point."""
import json
import subprocess


def bind(window, observer):
    disk = 'if=none,id=work,format=raw,cache=writeback,file=' + str(
        window.vm / 'native-namespace.raw')

    def matches_vm(pid):
        # Require the complete work drive, not merely a shared path prefix.
        result = subprocess.run(
            ['ps', '-ww', '-p', str(pid), '-o', 'command='],
            capture_output=True, text=True, timeout=5)
        return result.returncode == 0 and disk in result.stdout.split()

    def append(state):
        with (window.j / 'samples.jsonl').open('a') as log:
            print(json.dumps(state), file=log)

    def sample(phase):
        return observer.sample(
            phase, parked_pids=window.pids, matches_vm=matches_vm,
            check_power=window.check_power, held=window.own,
            draining=lambda: (window.shared / 'DRAINING').exists(), log=append)

    return sample
