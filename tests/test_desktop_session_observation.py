#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Session failure teardown and bounded optional GC diagnostics, without X."""
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zlib
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent / 'live_x'))
import desktop_session_live as session
from live_x_harness import HarnessCancelled


class ScreenshotTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.png = (Path(__file__).resolve().parents[1] /
                    'default-config/fvwm-x.png').read_bytes()
        self.path = self.directory / 'Aether-Desktop-20261231-235959-a1B2c3.png'

    def test_only_new_complete_output(self):
        old = self.directory / 'old.png'
        old.write_bytes(self.png)
        previous = {old}
        self.assertIsNone(session.completed_screenshot(self.directory, previous))
        self.path.touch(mode=0o600)
        for partial in (b'', self.png[:-1]):
            self.path.write_bytes(partial)
            self.assertIsNone(session.completed_screenshot(self.directory, previous))
        self.path.write_bytes(self.png)
        self.assertEqual(session.completed_screenshot(self.directory, previous), self.path)
        (self.directory / 'extra.png').touch()
        with self.assertRaisesRegex(RuntimeError, 'multiple'):
            session.completed_screenshot(self.directory, previous)

    def test_completion_after_size_sample_waits_for_next_poll(self):
        self.path.touch(mode=0o600)
        self.path.write_bytes(self.png[:-1])
        partial = self.path.lstat()
        self.path.write_bytes(self.png)
        with patch.object(Path, 'lstat', return_value=partial):
            self.assertIsNone(session.completed_screenshot(self.directory, set()))
        self.assertEqual(session.completed_screenshot(self.directory, set()), self.path)

    def test_no_image_data_between_header_and_end(self):
        self.path.touch(mode=0o600)
        self.path.write_bytes(self.png[:33] + self.png[-12:])
        with self.assertRaises(RuntimeError):
            session.completed_screenshot(self.directory, set())

    def test_complete_rgb_rows_match_root(self):
        def chunk(kind, data):
            return (struct.pack('!I', len(data)) + kind + data +
                    struct.pack('!I', zlib.crc32(kind + data)))

        def header(width=1, height=1):
            return self.png[:8] + chunk(b'IHDR', struct.pack(
                '!IIBBBBB', width, height, 8, 2, 0, 0, 0))

        end = self.png[-12:]
        row = b'\x00abc'
        pixels = zlib.compress(row)
        valid = (header() + chunk(b'IDAT', pixels[:3]) +
                 chunk(b'IDAT', pixels[3:]) + end)
        self.path.touch(mode=0o600)
        self.path.write_bytes(valid)
        self.assertEqual(session.completed_screenshot(self.directory, set(), (1, 1)),
                         self.path)
        with self.assertRaisesRegex(RuntimeError, 'dimensions'):
            session.completed_screenshot(self.directory, set(), (2, 1))
        for name, data in {
                'bad CRC': valid[:41] + bytes([valid[41] ^ 1]) + valid[42:],
                'duplicate header': header() + valid[8:],
                'early end': header() + end + valid[33:],
                'oversized': header(4097, 4096) + valid[33:],
                'empty': header(0, 1) + valid[33:],
                'wrong depth': self.png[:8] + chunk(b'IHDR', struct.pack(
                    '!IIBBBBB', 1, 1, 16, 2, 0, 0, 0)) + valid[33:],
                'bad length': header() + b'\xff' * 12 + end,
                'short chunk': header() + b'bad' + end,
                'bad filter': header() + chunk(b'IDAT', zlib.compress(b'\x05abc')) + end,
                'short row': header() + chunk(b'IDAT', zlib.compress(row[:-1])) + end,
                'long row': header() + chunk(b'IDAT', zlib.compress(row * 2)) + end,
                'truncated stream': header() + chunk(b'IDAT', pixels[:-1]) + end,
                'extra stream': header() + chunk(b'IDAT', pixels * 2) + end,
                'invalid stream': header() + chunk(b'IDAT', b'bad') + end,
        }.items():
            self.path.write_bytes(data)
            with self.subTest(name=name), self.assertRaises(RuntimeError):
                session.completed_screenshot(self.directory, set())

    def test_private_regular_png(self):
        self.path.symlink_to('missing')
        with self.assertRaisesRegex(RuntimeError, 'private'):
            session.completed_screenshot(self.directory, set())
        self.path.unlink()
        self.path.write_bytes(self.png)
        self.path.chmod(0o644)
        with self.assertRaisesRegex(RuntimeError, 'private'):
            session.completed_screenshot(self.directory, set())
        self.path.chmod(0o600)
        self.path.write_bytes(b'bad data' + self.png[8:])
        with self.assertRaisesRegex(RuntimeError, 'PNG data'):
            session.completed_screenshot(self.directory, set())

    def test_capture_name(self):
        for name in ('FVWM-X-20261231-235959-a1B2c3.png',
                     'Aether-Desktop-20261231-235959.png', 'other.png'):
            path = self.directory / name
            path.touch(mode=0o600)
            with self.subTest(name=name), self.assertRaisesRegex(RuntimeError, 'name'):
                session.completed_screenshot(self.directory, set())
            path.unlink()


class ObservationOwnershipTests(unittest.TestCase):
    def test_worker_uses_staged_prefix_or_installed_namespace(self):
        key = 'FVWM_IMAGE_SVG_WORKER'
        with tempfile.TemporaryDirectory() as directory:
            modules = Path(directory)
            worker = modules / 'fvwm-image-svg-worker'
            env = {key: '/other/worker'}
            with self.assertRaises(RuntimeError):
                session.select_image_worker(env, modules, None)
            worker.touch(mode=0o600)
            with self.assertRaises(RuntimeError):
                session.select_image_worker(env, modules, None)
            worker.chmod(0o700)
            env[key] = '/other/worker'
            session.select_image_worker(env, modules, None)
            self.assertEqual(env[key], str(worker))
            session.select_image_worker(env, modules, Path('/namespace'))
            self.assertNotIn(key, env)

    def test_background_checks_full_display_and_stable_pixels(self):
        witness = Mock()
        image = dict(width=1440, height=900, depth=24, pixels_sha256='first')
        witness.root_state.return_value = dict(image=image)
        before = session.session_background(witness)
        for key, changed in [('width', 1), ('height', 1), ('depth', 8),
                             ('pixels_sha256', 'second')]:
            witness.root_state.return_value = dict(image={**image, key: changed})
            with self.subTest(key=key), self.assertRaises(RuntimeError):
                session.session_background(witness, before)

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

    def test_broker_requires_driver_parent_and_exact_pid(self):
        names = ['fvwm3', 'FvwmBacker', 'FvwmDesktop', 'FvwmButtons',
                 'FvwmEvent', 'FvwmEvent', 'FvwmMFL', 'dbus-daemon']
        samples = [dict(phase='idle', processes=[
            dict(pid=i, ppid=session.os.getpid() if i == 17 else 10,
                 start_ticks=i, executable='/bin/' + name,
                 rss_kib=20, pss_kib=10, cpu_ticks=n)
            for i, name in enumerate(names, 10)]) for n in (1, 2)]
        args = (dict(snapshots=samples, root_pid=10, error=None,
                     limits_reached=[], lifecycle='stopped'),
                Path('/bin/fvwm3'), Path('/bin'), 'broker',
                {'/bin/dbus-daemon': 17})
        self.assertEqual(session.resident_costs(*args)['rss_peak_kib'], 160)
        for field, value in [('pid', 18), ('ppid', -1)]:
            with patch.dict(samples[0]['processes'][-1], {field: value}):
                with self.assertRaises(ValueError):
                    session.resident_costs(*args)

    def test_private_bus_checks_disabled_and_enabled_services(self):
        probe = Mock(backend=None)
        probe.call.return_value = ['boolean', 'false']
        modules = Path('/fixture/modules')
        self.assertEqual(session.service_state(probe, 'broker', modules), {})
        self.assertEqual(probe.call.call_count, 2)
        probe.wait_owner.assert_not_called()
        probe.call.return_value = ['boolean', 'true']
        with self.assertRaises(RuntimeError):
            session.service_state(probe, 'broker', modules)
        probe.wait_owner.return_value = {'executable': '/other/FvwmNotify'}
        with self.assertRaisesRegex(RuntimeError, 'executable'):
            session.service_state(probe, 'notify', modules)

    def test_wait_totals_without_private_services(self):
        core = session.wait_usage(self.usage(.25, .125, 3))
        with patch.object(session.os, 'wait4', side_effect=ChildProcessError):
            result = session.finish_costs(core)
        self.assertEqual(result['totals'], core)
        self.assertIsNone(result['services'])
        self.assertEqual(result['adopted'], [])

    @staticmethod
    def usage(user, system, count=0):
        return SimpleNamespace(ru_utime=user, ru_stime=system,
            ru_nvcsw=count, ru_nivcsw=count, ru_minflt=count,
            ru_majflt=count, ru_inblock=count, ru_oublock=count)

    def test_core_wait_excludes_earlier_helpers_and_collects_orphans(self):
        core = session.wait_usage(self.usage(1.5, .375, 13),
                                  self.usage(1.0, .25, 10))
        services = session.wait_usage(self.usage(.25, 0, 5))
        with patch.object(session.os, 'wait4', side_effect=[
                (20, 0, self.usage(.125, .25, 7)), ChildProcessError()]):
            result = session.finish_costs(core, services)
        self.assertEqual(result['core_wait_us'], 625000)
        self.assertEqual(result['adopted'][0]['cpu_us'], 375000)
        self.assertEqual(result['total_wait_us'], 1250000)
        for key in ('voluntary', 'involuntary', 'minor_faults', 'major_faults',
                    'in_blocks', 'out_blocks'):
            self.assertEqual(result['totals'][key], 15)

    def test_costs_refuse_negative_deltas_and_incomplete_collection(self):
        with self.assertRaises(ValueError):
            session.wait_usage(self.usage(1, 4), self.usage(2, 1))
        with self.assertRaises(ValueError):
            session.wait_usage(self.usage(1, 1, 2), self.usage(1, 1, 3))
        with patch.object(session.os, 'wait4', return_value=(0, 0, None)), \
                patch.object(session.time, 'monotonic', side_effect=[1., 5.]):
            with self.assertRaises(TimeoutError):
                session.finish_costs(session.wait_usage(self.usage(0, 0)))
        with patch.object(session.os, 'wait4',
                          return_value=(99, 0, self.usage(0, 0))):
            with self.assertRaises(RuntimeError):
                session.finish_costs(session.wait_usage(self.usage(0, 0)))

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
