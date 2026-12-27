# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Source-tool policy and real Git publication/failure regressions."""
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import source
from distribution import filter_stage


class SourcePolicyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='fvwm source policy ')
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_dist_filters_private_copy_without_following_links(self):
        stage = self.root / 'meson-dist/fvwm3-1'
        stage.mkdir(parents=True)
        (stage / 'meson.build').touch()
        (stage / 'AGENTS.md').touch()
        (stage / '.codex').mkdir()
        (stage / '.codex/agent').touch()
        (stage / 'doc').mkdir()
        (stage / 'doc/.DS_Store').touch()
        (stage / 'doc/AGENTS.md').touch()
        (stage / 'dev-docs').symlink_to(self.root)
        (self.root / 'keep').touch()
        filter_stage(self.root, stage, self.root)
        self.assertEqual(sorted(p.name for p in stage.iterdir()), ['doc', 'meson.build'])
        self.assertEqual(list((stage / 'doc').iterdir()), [stage / 'doc/AGENTS.md'])
        self.assertTrue((self.root / 'keep').exists())

    def test_dist_rejects_checkout_and_redirected_stage(self):
        stage = self.root / 'meson-dist/fvwm3-1'
        stage.mkdir(parents=True)
        (stage / 'meson.build').touch()
        (stage / 'AGENTS.md').touch()
        alias = stage.with_name('fvwm3-alias')
        alias.symlink_to(stage)
        for path, source_root in ((stage, stage), (alias, self.root),
                                  (self.root, stage)):
            with self.assertRaises(ValueError):
                filter_stage(self.root, path, source_root)
        self.assertTrue((stage / 'AGENTS.md').exists())

    def go_fixture(self, text):
        path = self.root / 'bin/FvwmPrompt/go.mod'
        path.parent.mkdir(parents=True)
        path.write_text(text)
        return path

    def fake_git(self, root, *args):
        if args[0] == 'ls-files':
            return b'large file\0link\0deleted\0'
        if args[0] == 'rev-parse':
            return b'a' * 40 + b'\n'
        return b''

    def test_hashing_bounds_reads_and_preserves_exact_bytes(self):
        data = bytes(range(256)) * 5000
        class BoundedStream(io.BytesIO):
            def read(self, size=-1):
                if size < 0 or size > 128 * 1024:
                    raise AssertionError('unbounded source read')
                return super().read(size)
        class Input:
            def open(self, mode):
                return BoundedStream(data)
        self.assertEqual(source.file_identity(Input()),
                         {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()})

    def test_inventory_streams_regular_files_and_never_follows_link_targets(self):
        data = b'large payload\0' * 100000
        (self.root / 'large file').write_bytes(data)
        (self.root / 'link').symlink_to('/absent target')
        with patch('source.git', side_effect=self.fake_git), \
                patch.object(Path, 'read_bytes', side_effect=AssertionError('whole-file read')):
            entries = {item['path']: item for item in source.inventory(self.root)['files']}
        self.assertEqual(entries['large file']['sha256'], hashlib.sha256(data).hexdigest())
        self.assertEqual(entries['link']['sha256'], hashlib.sha256(b'/absent target').hexdigest())
        self.assertEqual(entries['deleted']['state'], 'deleted')

    def test_missing_pkg_config_is_explicit_and_inventory_survives(self):
        with patch('source.git', side_effect=self.fake_git), \
                patch('source.subprocess.run', side_effect=FileNotFoundError('pkg-config')):
            result = source.inventory(self.root, dependencies=True)
        self.assertFalse(result['pkg_config_available'])
        self.assertEqual(set(result['pkg_config']), set(source.DEPENDENCIES))
        self.assertTrue(all(value is None for value in result['pkg_config'].values()))

    def test_pkg_config_package_absence_differs_from_missing_executable(self):
        with patch('source.git', side_effect=self.fake_git), \
                patch('source.subprocess.run', return_value=subprocess.CompletedProcess([], 1, '', 'missing')):
            result = source.inventory(self.root, dependencies=True)
        self.assertTrue(result['pkg_config_available'])
        self.assertTrue(all(value is None for value in result['pkg_config'].values()))

    def test_go_directives_keep_provenance_and_local_replacement_as_data(self):
        path = self.go_fixture('module fixture\ngo 1.26\ntoolchain go1.26.2\n'
                               'require ( // declarations\n\texample.org/a v1.2.3 // indirect\n)\n'
                               'replace example.org/a => "../local modules/a"\n'
                               'exclude (\n example.org/b v2.0.0\n)\n')
        result = source.go_metadata(self.root, 'bin/FvwmPrompt/go.mod')
        directives = result['directives']
        self.assertEqual([item['kind'] for item in directives],
                         ['module', 'go', 'toolchain', 'require', 'replace', 'exclude'])
        self.assertEqual([item['line'] for item in directives], [1, 2, 3, 5, 7, 9])
        self.assertEqual(directives[4]['text'], 'example.org/a => "../local modules/a"')
        self.assertEqual(result['sha256'], hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertIn('not a resolved module graph', result['note'])

    def test_go_companion_identities_and_legacy_requirement_map(self):
        path = self.go_fixture('module fixture\ngo 1.26\nrequire example.org/a v1.2.3\n')
        (path.parent / 'go.sum').write_text('checksum fixture\n')
        (path.parent / 'vendor').mkdir()
        (path.parent / 'vendor/modules.txt').write_text('# example.org/a v1.2.3\n')
        result = source.maintenance_metadata(self.root)
        self.assertEqual(result['vendored']['go_modules'], {'example.org/a': 'v1.2.3'})
        companions = result['go_manifest']['companions']
        self.assertEqual([item['path'] for item in companions],
                         ['bin/FvwmPrompt/go.sum', 'bin/FvwmPrompt/vendor/modules.txt'])
        for item in companions:
            self.assertEqual(item['sha256'], hashlib.sha256((self.root / item['path']).read_bytes()).hexdigest())

    def test_missing_go_manifest_or_companions_is_an_observation(self):
        self.assertNotIn('go_manifest', source.maintenance_metadata(self.root))
        self.go_fixture('module fixture\n')
        self.assertEqual(source.go_metadata(self.root, 'bin/FvwmPrompt/go.mod')['companions'], [])

    def test_unfinished_go_block_is_recorded_without_asserting_validation(self):
        self.go_fixture('require (\n example.org/a v1.2.3\n')
        self.assertEqual(source.go_metadata(self.root, 'bin/FvwmPrompt/go.mod')['unfinished_block'], 'require')

    def test_linked_go_companion_refused(self):
        path = self.go_fixture('module fixture\n')
        (path.parent / 'go.sum').symlink_to(path)
        with self.assertRaises(ValueError):
            source.go_metadata(self.root, 'bin/FvwmPrompt/go.mod')

    def test_git_archive_failure_does_not_publish_partial_output(self):
        output = self.root / 'output'
        with patch('source.git', side_effect=self.fake_git), \
                patch('source.subprocess.run', side_effect=subprocess.CalledProcessError(7, ['git', 'archive'])):
            with self.assertRaises(subprocess.CalledProcessError):
                source.archive(self.root, output)
        self.assertFalse(output.exists())
        self.assertEqual(list(self.root.glob('.fvwm-maint-*')), [])

    def test_existing_destination_is_preserved_before_git_archive_runs(self):
        output = self.root / 'output'
        output.mkdir()
        (output / 'evidence').write_text('retain')
        with patch('source.git', side_effect=self.fake_git), patch('source.subprocess.run') as run:
            with self.assertRaises(ValueError):
                source.archive(self.root, output)
            run.assert_not_called()
        self.assertEqual((output / 'evidence').read_text(), 'retain')

    def test_negative_epoch_is_rejected_by_programmatic_api(self):
        with self.assertRaises(ValueError):
            source.archive(self.root, self.root / 'output', epoch=-1)
        self.assertFalse((self.root / 'output').exists())

    def test_dependency_and_workflow_inventory_records_sources_without_a_security_verdict(self):
        (self.root / 'libs').mkdir()
        (self.root / 'libs/cJSON.h').write_text(
            '#define CJSON_VERSION_MAJOR 2\n#define CJSON_VERSION_MINOR 0\n#define CJSON_VERSION_PATCH 1\n')
        (self.root / 'bin/FvwmPrompt').mkdir(parents=True)
        (self.root / 'bin/FvwmPrompt/go.mod').write_text(
            'module fixture\ngo 1.21\nrequire golang.org/x/text v0.9.0\n')
        (self.root / '.github/workflows').mkdir(parents=True)
        (self.root / '.github/workflows/fixture.yml').write_text(
            'steps:\n  - uses: actions/checkout@v5\n  - uses: owner/action@' + 'a' * 40 + '\n')
        report = source.maintenance_metadata(self.root)
        self.assertEqual(report['vendored']['cJSON'], '2.0.1')
        self.assertEqual(report['vendored']['go_modules']['golang.org/x/text'], 'v0.9.0')
        self.assertEqual([item['full_commit_pin'] for item in report['workflow_references']], [False, True])
        for reference in report['workflow_references']:
            self.assertGreater(reference['line'], 0)
            self.assertIn('Text reference only', reference['note'])

    def test_archive_rejects_traversal_and_unsafe_symlinks(self):
        for name in ('../escape', '/absolute'):
            with self.assertRaises(ValueError):
                source.safe_member(tarfile.TarInfo(name))
        link = tarfile.TarInfo('safe/link')
        link.type = tarfile.SYMTYPE
        link.linkname = '../../escape'
        with self.assertRaises(ValueError):
            source.safe_member(link)


@unittest.skipUnless(shutil.which('git'), 'real Git controls require Git')
class SourceGitTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='fvwm source git ')
        self.root = Path(self.temp.name) / 'checkout'
        self.root.mkdir()
        self.addCleanup(self.temp.cleanup)

    def commit_fixture(self, data=b'source\n'):
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True)
        (self.root / 'dev-docs').mkdir()
        (self.root / 'dev-docs/evidence').write_text('keep\n')
        (self.root / 'source name.c').write_bytes(data)
        (self.root / 'source name.c').chmod(0o755)
        (self.root / 'link').symlink_to('source name.c')
        (self.root / '.current-version').write_text('test\n')
        subprocess.run(['git', '-C', str(self.root), 'add', '.'], check=True)
        subprocess.run(['git', '-C', str(self.root), '-c', 'commit.gpgsign=false',
                        '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                        'commit', '-qm', 'fixture'], check=True)

    def test_archive_streams_large_payload_and_manifest_hash_matches(self):
        data = bytes(range(256)) * 20000
        self.commit_fixture(data)
        output = Path(self.temp.name) / 'archive'
        with patch.object(Path, 'read_bytes', side_effect=AssertionError('whole-file read')):
            source.archive(self.root, output, epoch=123)
        manifest = json.loads((output / 'archive.json').read_text())
        target = output / 'source.tar.gz'
        self.assertEqual(manifest['sha256'], hashlib.sha256(target.read_bytes()).hexdigest())
        self.assertEqual(manifest['bytes'], target.stat().st_size)
        with tarfile.open(target) as archive:
            self.assertEqual(archive.extractfile('source name.c').read(), data)
            self.assertEqual(archive.getmember('source name.c').mode, 0o755)
            self.assertEqual(archive.getmember('link').linkname, 'source name.c')
            self.assertTrue(all(item.mtime == 123 for item in archive.getmembers()))

    def test_dirty_development_archive_contains_commit_not_worktree(self):
        data = b'committed source\n'
        self.commit_fixture(data)
        (self.root / 'source name.c').write_text('uncommitted change')
        with self.assertRaises(ValueError):
            source.archive(self.root, Path(self.temp.name) / 'refused')
        output = Path(self.temp.name) / 'development'
        source.archive(self.root, output, allow_dirty=True)
        self.assertTrue(json.loads((output / 'archive.json').read_text())['development_only'])
        with tarfile.open(output / 'source.tar.gz') as archive:
            self.assertEqual(archive.extractfile('source name.c').read(), data)

    def test_invalid_commit_does_not_create_output(self):
        self.commit_fixture()
        output = Path(self.temp.name) / 'output'
        with self.assertRaises(subprocess.CalledProcessError):
            source.archive(self.root, output, ref='no-such-ref')
        self.assertFalse(output.exists())

    def test_inventory_handles_spaces_links_and_deleted_files(self):
        self.commit_fixture()
        (self.root / 'source name.c').unlink()
        (self.root / 'new file').write_text('new')
        files = {item['path']: item for item in source.inventory(self.root, True)['files']}
        self.assertEqual(files['source name.c']['state'], 'deleted')
        self.assertEqual(files['link']['kind'], 'symlink')
        self.assertIn('new file', files)

    def test_archive_is_deterministic_does_not_delete_and_refuses_dirty(self):
        self.commit_fixture()
        # Output outside the fixture keeps it clean between archive calls.
        with tempfile.TemporaryDirectory() as out:
            for name, mask in (('first', '0002'), ('second', '0077')):
                subprocess.run(['git', '-C', str(self.root), 'config', 'tar.umask', mask], check=True)
                source.archive(self.root, Path(out) / name)
            first = Path(out) / 'first/source.tar.gz'
            self.assertEqual(first.read_bytes(), (Path(out) / 'second/source.tar.gz').read_bytes())
            with tarfile.open(first) as archive:
                self.assertIn('.current-version', archive.getnames())
                self.assertIn('source name.c', archive.getnames())
                self.assertEqual(archive.getmember('source name.c').mode, 0o755)
                self.assertNotIn('dev-docs/evidence', archive.getnames())
            self.assertTrue((self.root / 'dev-docs/evidence').is_file())
            (self.root / 'new file').touch()
            with self.assertRaises(ValueError):
                source.archive(self.root, Path(out) / 'dirty')


if __name__ == '__main__':
    unittest.main()
