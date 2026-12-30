# SPDX-License-Identifier: GPL-2.0-or-later
"""Exercise the host guard without reserving a slot or launching a guest."""
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import aether_host as host


def process(pid, parent, cpu, name):
    return (f'{pid} {parent} 42 501 Tue Dec 29 23:35:28 2026 {cpu} '
            f'/private/path/{name}\n')


BASE = (process(1, 0, 0, 'launchd') + process(10, 1, 1, 'Python')
        + process(20, 1, 0, 'qemu-system-aarch64'))


class HostTest(unittest.TestCase):
    def gate(self, extra='', phase='running', power=True, held=True, drain=False,
             match=True, base=BASE):
        log = []
        with patch.object(host, 'snapshot', return_value=host.parse(base + extra)), \
                patch.object(os, 'getpid', return_value=10):
            passed = host.sample(
                phase, parked_pids={20}, matches_vm=lambda pid: match,
                check_power=lambda: power, held=lambda: held, draining=lambda: drain,
                log=log.append)
        self.assertEqual(len(log), 1)
        self.assertNotIn('/private', json.dumps(log))
        self.last = log[0]
        return passed

    def test_busy_driver_still_rejects(self):
        self.assertFalse(self.gate(process(11, 10, 84, 'Python')))
        owner, = self.last['owners']
        self.assertEqual(owner['relation'], 'descendant')
        self.assertEqual([p['pid'] for p in owner['chain']], [11, 10])
        row = owner['chain'][0]
        self.assertEqual((row['uid'], row['pgid'], row['ppid']), (501, 42, 10))
        self.assertEqual(row['started'], 'Tue Dec 29 23:35:28 2026')

    def test_same_pid_in_new_sample_does_not_inherit_relation(self):
        self.assertFalse(self.gate(process(11, 10, 84, 'Python')))
        self.assertFalse(self.gate(process(11, 1, 125.7, 'Codex (Aperitif Renderer)')))
        self.assertEqual(self.last['busy'], [(11, 125.7, 'codex (aperitif renderer)')])
        self.assertEqual(self.last['owners'][0]['relation'], 'outside')

    def test_unresolved_chains(self):
        for parent in (99, 11):
            self.assertFalse(self.gate(process(11, parent, 99, 'helper.test')))
            self.assertEqual(self.last['owners'][0]['relation'], 'unknown')

    def test_vm_requires_lineage_and_existing_match(self):
        vm = process(12, 11, 99, 'qemu-system-x86_64')
        own = process(11, 10, 1, 'Python') + vm
        self.assertTrue(self.gate(own))
        self.assertEqual(self.last['ours'], [12])
        self.assertFalse(self.gate(own, phase='preflight'))
        self.assertFalse(self.gate(own, match=False))
        self.assertFalse(self.gate(process(11, 1, 0, 'Python') + vm))
        self.assertFalse(self.gate(vm))

    def test_original_gates(self):
        self.assertTrue(self.gate(process(12, 1, 80, 'Python')))
        self.assertFalse(self.gate(process(12, 1, 80.1, 'Python')))
        for name in ('runner.worker', 'clang++', 'qemu-system-aarch64', 'vfkit'):
            self.assertFalse(self.gate(process(12, 1, 0, name)))
        self.assertFalse(self.gate(power=False))
        self.assertFalse(self.gate(held=False))
        self.assertFalse(self.gate(drain=True))
        self.assertFalse(self.gate(base=BASE.replace('0 /private/path/qemu',
                                                     '1 /private/path/qemu')))

    def test_incomplete_snapshot_fails_closed(self):
        for bad in ('', BASE + BASE, 'truncated', process(10, 1, 'nan', 'Python'),
                    process(1, 0, 0, 'launchd')):
            with self.assertRaises(ValueError):
                self.gate(base=bad)
