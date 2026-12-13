#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Session failure teardown and bounded optional GC diagnostics, without X."""
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent / 'live_x'))
import desktop_session_live as session
from live_x_harness import HarnessCancelled


class ObservationOwnershipTests(unittest.TestCase):
    def test_resident_totals_exclude_transients_and_require_stable_set(self):
        names = ['fvwm3', 'FvwmBacker', 'FvwmDesktop', 'FvwmButtons',
                 'FvwmEvent', 'FvwmEvent', 'FvwmMFL', 'FvwmPager']
        samples = [dict(phase='idle', processes=[
            dict(pid=i, ppid=10, start_ticks=i, executable='/bin/' + name,
                 rss_kib=20 - n, pss_kib=10 + n, cpu_ticks=n)
            for i, name in enumerate(names, 10)]) for n in (1, 2)]
        samples[0]['processes'].append(dict(executable='/bin/helper'))
        observation = dict(snapshots=samples, root_pid=10, error=None,
                           limits_reached=[], lifecycle='stopped')
        args = (observation, Path('/bin/fvwm3'), Path('/bin'), 'pager')
        result = session.resident_costs(*args)
        self.assertEqual(result['samples'], 2)
        self.assertEqual(result['cpu_ticks'], 8)
        self.assertEqual(result['rss_peak_kib'], 152)
        self.assertEqual(result['rss_last_kib'], 144)
        self.assertEqual(result['pss_peak_kib'], 96)
        pager = samples[1]['processes'][-1]
        for field, value in [('start_ticks', 999), ('ppid', 1),
                             ('executable', None), ('rss_kib', None),
                             ('pss_kib', None), ('cpu_ticks', 0)]:
            with self.subTest(field=field), patch.dict(pager, {field: value}):
                with self.assertRaises(ValueError):
                    session.resident_costs(*args)
        observation['limits_reached'] = ['sample_limit']
        with self.assertRaises(ValueError):
            session.resident_costs(*args)

    @staticmethod
    def usage(user, system):
        return SimpleNamespace(ru_utime=user, ru_stime=system)

    def test_core_wait_excludes_earlier_helpers_and_collects_orphans(self):
        core = session.waited_cpu(self.usage(1.0, .25), self.usage(1.5, .375))
        with patch.object(session.os, 'wait4', side_effect=[
                (20, 0, self.usage(.125, .25)), ChildProcessError()]):
            result = session.finish_costs(core)
        self.assertEqual(result['core_wait_us'], 625000)
        self.assertEqual(result['adopted'], [
            {'pid': 20, 'exit': 0, 'cpu_us': 375000}])
        self.assertEqual(result['total_wait_us'], 1000000)

    def test_costs_refuse_negative_deltas_and_incomplete_collection(self):
        with self.assertRaises(ValueError):
            session.waited_cpu(self.usage(2, 1), self.usage(1, 4))
        with patch.object(session.os, 'wait4', return_value=(0, 0, None)), \
                patch.object(session.time, 'monotonic', side_effect=[1., 5.]):
            with self.assertRaises(TimeoutError):
                session.finish_costs(0)
        with patch.object(session.os, 'wait4',
                          return_value=(99, 0, self.usage(0, 0))):
            with self.assertRaises(RuntimeError):
                session.finish_costs(0)

    def test_cost_profile_requires_exclusive_child_ownership(self):
        with patch.object(session, 'os') as system:
            system.waitid.return_value = None
            with self.assertRaises(RuntimeError):
                session.require_no_children()

    def test_runtime_reaps_before_kernel_removal_on_failure_and_cancellation(self):
        for failure in (AssertionError('readiness'), HarnessCancelled('cancel')):
            events = []
            class Runtime:
                def __init__(self, **kwargs):
                    pass
                def __enter__(self):
                    events.append('session-start')
                    return self
                def __exit__(self, *args):
                    events.append('session-reaped')
            with patch.object(session, 'HarnessRuntime', Runtime):
                with self.assertRaises(type(failure)):
                    with session.session_runtime() as (runtime, owners):
                        owners.callback(lambda: events.append('kernel-removed'))
                        raise failure
            self.assertEqual(events, ['session-start', 'session-reaped',
                                      'kernel-removed'])

    def test_gc_reader_caps_input_before_decoding(self):
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / 'stderr'
            log.write_bytes(b'x' * (2 * 1024 * 1024))
            received = []
            def parser(text):
                received.append(len(text))
                return {'bounded': True}
            with patch.object(session, 'parse_gc', parser):
                self.assertEqual(session.resident_gc(log), {'bounded': True})
            self.assertEqual(received, [1024 * 1024 + 1])

    def test_prelaunch_journal_survives_failure_and_preserves_creation_identity(self):
        class Kernel:
            def ownership(self):
                return {'cgroup': {'path': '/owned/group', 'device': 7, 'inode': 9}}
            def close(self):
                return []
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory)
            runtime = SimpleNamespace(root=artifact / 'runtime')
            server = SimpleNamespace(process=SimpleNamespace(pid=123))
            with patch.object(session, 'process_identity',
                              side_effect=lambda pid: {'pid': pid, 'start_ticks': 4}):
                session.write_ownership(Kernel(), artifact, runtime, server)
            import json
            saved = json.loads((artifact / 'ownership.json').read_text())
            self.assertEqual(saved['launch_state'], 'prepared')
            self.assertIsNone(saved['core'])
            self.assertEqual(saved['kernel']['cgroup']['inode'], 9)
            session.close_kernel(Kernel(), artifact)
            saved = json.loads((artifact / 'ownership.json').read_text())
            self.assertEqual(saved['launch_state'], 'prepared')
            self.assertIsNone(saved['core'])
            self.assertEqual(saved['cleanup'], {'errors': [], 'runtime_closed': True})


if __name__ == '__main__':
    unittest.main()
