"""Offline export and worker-startup regressions."""
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from test_release_repairs import ROOT, reference
from discoverybench.cli import export
from discoverybench.grading import grade_command
from discoverybench.public_cli import run_command, session_command, worker_command


class SecondReview(unittest.TestCase):
    def test_export_rejects_links_and_unexpected_public_material(self):
        original = ROOT / 'tasks/ecology/E02/environment/public'
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            source = directory / 'source'
            shutil.copytree(original, source)
            for kind in ('file', 'directory', 'dangling', 'extra', 'parent'):
                with self.subTest(kind=kind):
                    visible = source
                    victim = source / 'SOURCE.md'
                    saved = victim.read_bytes()
                    if kind in ('file', 'directory', 'dangling'):
                        victim.unlink()
                        destination = (ROOT / 'tasks/ecology/E02/solution/reference.json' if kind == 'file'
                                       else ROOT / 'tasks/ecology/E02/tests' if kind == 'directory'
                                       else directory / 'missing')
                        victim.symlink_to(destination)
                    elif kind == 'extra':
                        (source / 'reference.json').write_text('evaluator-only material')
                    else:
                        (directory / 'alias').symlink_to(source, target_is_directory=True)
                        visible = directory / 'alias'
                    output = directory / kind
                    with patch('discoverybench.cli.public.public_path', return_value=visible):
                        with self.assertRaises(ValueError):
                            export('E02', output)
                    self.assertFalse(output.exists())
                    if victim.is_symlink():
                        victim.unlink()
                        victim.write_bytes(saved)
                    (source / 'reference.json').unlink(missing_ok=True)

    def test_export_uses_enumerated_environment_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            # A scratch release root avoids altering the actual evaluator.
            release = directory / 'release'
            release.mkdir()
            for name in ('SPEC.md',):
                shutil.copyfile(ROOT / name, release / name)
            shutil.copytree(ROOT / 'discoverybench', release / 'discoverybench',
                            ignore=shutil.ignore_patterns('__pycache__'))
            environment = release / 'environment'
            environment.mkdir()
            for name in ('setup.sh', 'requirements.txt', 'requirements.lock'):
                shutil.copyfile(ROOT / 'environment' / name, environment / name)
            (environment / 'reference.json').write_text('must not be exported')
            with patch('discoverybench.cli.ROOT', release):
                output = export('E02', directory / 'public')
            self.assertFalse((output / 'environment/reference.json').exists())
            self.assertTrue((output / 'environment/requirements.txt').is_file())
            files = json.loads((output / 'EXPORT.json').read_text())['files']
            self.assertEqual(files, sorted(str(p.relative_to(output)) for p in output.rglob('*')
                                           if p.is_file() and p.name != 'EXPORT.json'))
            for source in (release / 'discoverybench/engine.py', environment / 'setup.sh', environment / 'requirements.txt'):
                saved = source.read_bytes()
                source.unlink()
                source.symlink_to(ROOT / 'tasks/ecology/E02/solution/reference.json')
                with patch('discoverybench.cli.ROOT', release), self.assertRaises(ValueError):
                    export('E02', directory / 'linked-private-source')
                self.assertFalse((directory / 'linked-private-source').exists())
                source.unlink()
                source.write_bytes(saved)

    def test_all_workers_ignore_environment_startup_injection(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            injection = directory / 'injection'
            injection.mkdir()
            marker = directory / 'executed'
            (injection / 'sitecustomize.py').write_text(
                'from pathlib import Path\nPath(' + repr(str(marker)) + ').write_text("injected")\n')
            analysis = directory / 'analysis.json'
            analysis.write_text(json.dumps(reference('E02')))
            with patch.dict(os.environ, {'PYTHONPATH': str(injection), 'PYTHONHOME': str(directory / 'invalid-home')}):
                manifest = run_command('E02', analysis, directory / 'run')
                self.assertEqual(manifest['status'], 'ok', manifest)
                self.assertFalse(marker.exists())
                result = grade_command('E02', directory / 'run', directory / 'grade')
                self.assertEqual((result['status'], result['reward']), ('scored', 1.0), result)
                self.assertFalse(marker.exists())
                stdin = SimpleNamespace(buffer=io.BytesIO(b'{"id":"load","op":"load","args":{"view":"observations"}}\n'))
                stdout = SimpleNamespace(buffer=io.BytesIO())
                children = []
                original_popen = subprocess.Popen
                def spawn(*args, **kwargs):
                    child = original_popen(*args, **kwargs)
                    children.append(child)
                    return child
                with patch('sys.stdin', stdin), patch('sys.stdout', stdout), patch('subprocess.Popen', side_effect=spawn):
                    session_command('E02')
                self.assertEqual(json.loads(stdout.buffer.getvalue())['status'], 'ok')
                self.assertFalse(marker.exists())
                self.assertEqual(len(children), 1)
                self.assertTrue(children[0].stdin.closed)
                self.assertTrue(children[0].stdout.closed)

    def test_isolated_worker_runs_from_relocated_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            public = export('A08', Path(tmp) / 'public')
            with patch('discoverybench.public_cli.ROOT', public):
                command = worker_command('discoverybench.public_cli', '--worker', 'session', 'A08')
            process = subprocess.run(command, cwd=public, input='{"id":"data","op":"load","args":{"view":"observations"}}\n',
                                     text=True, capture_output=True, timeout=20)
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertEqual(json.loads(process.stdout)['status'], 'ok')
            self.assertEqual(process.stderr, '')


if __name__ == '__main__':
    unittest.main()
