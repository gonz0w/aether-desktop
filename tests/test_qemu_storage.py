#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Tiny read-only QEMU capacity fixtures; never download, decompress or boot."""
import argparse
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools/maintenance'))
import qemu_bsd as qemu
import qemu_storage as storage


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='fvwm-storage-policy-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.main = self.root / 'canonical'
        self.checkout = self.root / 'worktree'
        self.main.mkdir()
        self.checkout.mkdir()
        self.real_canonical = storage.canonical_root
        self.canonical = patch.object(storage, 'canonical_root', return_value=self.main)
        self.canonical.start()
        self.addCleanup(self.canonical.stop)

    def args(self, **changes):
        values = dict(cache=self.checkout / 'builddir/cache',
                      output=self.checkout / 'builddir/job',
                      storage_root=[], image_budget_gib=20)
        values.update(changes)
        return argparse.Namespace(**values)

    def test_shared_worktree_paths_and_empty_output_allocate_nothing(self):
        args = self.args()
        with patch.object(storage.shutil, 'disk_usage') as usage:
            usage.return_value.free = 201 * storage.GIB
            out, cache, receipt = storage.preflight(args, self.checkout, 1, 2)
        self.assertEqual(out, self.main / 'builddir/job')
        self.assertEqual(cache, self.main / 'builddir/cache')
        self.assertEqual(receipt['allocated_bytes'], 0)
        self.assertEqual(receipt['peak_bytes'], 3)
        self.assertEqual(list(self.main.iterdir()), [])
        self.assertEqual(list(self.checkout.iterdir()), [])
        # Check real linked-worktree Git metadata, not only a mocked destination.
        marker = ROOT / '.git'
        expected = ROOT
        if marker.is_file():
            gitdir = Path(marker.read_text().strip().removeprefix('gitdir: '))
            if not gitdir.is_absolute():
                gitdir = ROOT / gitdir
            expected = gitdir.resolve().parents[2]
        self.assertEqual(self.real_canonical(ROOT), expected)
        # End-to-end positive publication stays in the measured canonical root.
        with qemu.fresh_output(out, self.checkout) as stage:
            (stage / 'receipt').write_text('tiny accepted fixture\n')
        self.assertEqual((out / 'receipt').read_text(), 'tiny accepted fixture\n')
        self.assertFalse((self.checkout / 'builddir').exists())

    def test_aggregate_classes_and_hardlinks_share_one_budget(self):
        build = self.main / 'builddir'
        build.mkdir()
        for name in ('old-job', 'cache'):
            (build / name).mkdir()
            (build / name / 'receipt').write_bytes(b'x' * 8192)
        (build / 'old-job/link').hardlink_to(build / 'cache/receipt')
        used = sum(path.lstat().st_blocks * 512 for path in build.rglob('*')
                   if path.name != 'link') + build.stat().st_blocks * 512
        self.assertEqual(storage.guard.allocated_bytes([build]), used)
        with patch.object(storage.shutil, 'disk_usage') as usage:
            usage.return_value.free = 1000 * storage.GIB
            with self.assertRaisesRegex(ValueError, 'output budget'):
                storage.preflight(self.args(image_budget_gib=1), self.checkout,
                                  storage.GIB - used + 1, 0)
        self.assertEqual((build / 'old-job/receipt').read_bytes(), b'x' * 8192)

    def test_reserve_and_explicit_external_roots(self):
        external = self.root / 'external'
        args = self.args(output=external / 'job')
        with self.assertRaisesRegex(ValueError, 'storage root'):
            storage.preflight(args, self.checkout, 1, 0)
        args.storage_root = [external]
        with patch.object(storage.shutil, 'disk_usage') as usage:
            usage.return_value.free = 200 * storage.GIB
            with self.assertRaisesRegex(ValueError, 'reserve'):
                storage.preflight(args, self.checkout, 1, 0)
            usage.return_value.free += 1
            storage.preflight(args, self.checkout, 1, 0)
        self.assertFalse(external.exists())

    def test_distinct_filesystems_cannot_borrow_free_space(self):
        storage.check_groups([dict(allocated=30, free=100, peak=20)], 50, 80)
        with self.assertRaisesRegex(ValueError, 'output budget'):
            storage.check_groups([dict(allocated=31, free=100, peak=20)], 50, 80)
        first = dict(allocated=0, free=1000, peak=1)
        second = dict(allocated=0, free=99, peak=20)
        with self.assertRaisesRegex(ValueError, 'reserve'):
            storage.check_groups([first, second], budget=2000, reserve=80)
        storage.check_groups([first, dict(second, free=100)], 2000, 80)

    def test_adapter_groups_output_and_cache_peaks_by_filesystem(self):
        external = self.root / 'second-volume'
        args = self.args(cache=external / 'cache', storage_root=[external])
        def fake_anchor(path):
            device = 2 if path == external or external in path.parents else 1
            return argparse.Namespace(device=device,
                stat=lambda: argparse.Namespace(st_dev=device))
        free = {1: 1000 * storage.GIB, 2: storage.RESERVE + 1}
        with patch.object(storage, 'anchor', side_effect=fake_anchor), \
             patch.object(storage.shutil, 'disk_usage', side_effect=lambda path:
                          argparse.Namespace(free=free[path.device])):
            with self.assertRaisesRegex(ValueError, 'reserve'):
                storage.preflight(args, self.checkout, 1, 2)
            free[2] += 1
            out, cache, receipt = storage.preflight(args, self.checkout, 1, 2)
        self.assertEqual(sorted(g['peak'] for g in receipt['filesystems']), [1, 2])
        self.assertEqual(cache, external / 'cache')
        self.assertFalse(out.exists())
        self.assertFalse(external.exists())

    def test_symlinks_unknown_measurements_and_invalid_budget_refuse(self):
        for owner in (self.main, self.checkout):
            with self.assertRaises(ValueError):
                storage.preflight(self.args(output=owner / 'builddir/../libs/new-job'),
                                  self.checkout, 1, 1)
            with self.assertRaises(ValueError):
                storage.preflight(self.args(storage_root=[owner / 'fvwm']),
                                  self.checkout, 1, 1)
        for value in (0, -1, True):
            with self.assertRaises(ValueError):
                storage.preflight(self.args(image_budget_gib=value), self.checkout, 1, 1)
        with patch.object(Path, 'lstat', side_effect=PermissionError('unreadable')):
            with self.assertRaises(PermissionError):
                storage.anchor(self.main / 'unreadable')
        build = self.main / 'builddir'
        build.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ValueError):
            storage.preflight(self.args(), self.checkout, 1, 1)
        build.unlink()  # Only this owned fixture link, never retained artifacts.
        with patch.object(storage.shutil, 'disk_usage', side_effect=OSError('unknown')):
            with self.assertRaises(OSError):
                storage.preflight(self.args(), self.checkout, 1, 1)

    def test_run_refusal_precedes_source_parsing_publication_and_producers(self):
        source = self.root / 'source.tgz'
        source.write_bytes(b'tiny not-yet-parsed input')
        script = self.root / 'run.sh'
        script.write_text('true\n')
        args = self.args(source_archive=source, run_script=script,
                         prepare_script=None, profile='freebsd-amd64',
                         boot_timeout=1, run_timeout=1)
        with patch.object(qemu, 'preflight_storage', side_effect=ValueError('full')), \
             patch.object(qemu, 'fresh_output') as publish, \
             patch.object(qemu, 'validate_source') as parse, \
             patch.object(qemu.ci_assets, 'materialize') as acquire, \
             patch.object(qemu, 'command') as command, \
             patch.object(qemu, 'LoggedVM') as vm:
            with self.assertRaisesRegex(ValueError, 'full'):
                qemu.run(args)
            self.assertGreater(qemu.preflight_storage.call_args.args[2], qemu.MAX_IMAGE)
            self.assertGreater(qemu.preflight_storage.call_args.args[3], 0)
            for blocked in (publish, parse, acquire, command, vm):
                blocked.assert_not_called()
        self.assertEqual(source.read_bytes(), b'tiny not-yet-parsed input')
        self.assertFalse(args.output.exists())
        self.assertFalse(args.cache.exists())


if __name__ == '__main__':
    unittest.main()
