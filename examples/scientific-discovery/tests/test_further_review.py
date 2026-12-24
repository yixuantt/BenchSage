"""Regressions for 20-task roster eligibility and operator-owned evaluator state."""
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_release_repairs import ROOT, REGISTRY
from discoverybench.cli import export
from discoverybench.grading import grade_command
from discoverybench.public_cli import run_command
from discoverybench.state import UnsafeState, check_state, new_state
from discoverybench.validation import summarize, validate_all


class FurtherReview(unittest.TestCase):
    def test_roster_consistency_and_unlisted_task_rejection(self):
        active = json.loads((ROOT / 'registry.json').read_text())
        roster = json.loads((ROOT / 'roster.json').read_text())
        self.assertEqual(len(active), 20)
        self.assertNotIn('A09', active)
        self.assertIn('A11', active)
        expected_counts = {'analytical-chemistry': 10, 'ecology': 6, 'atmospheric-science': 4}
        self.assertEqual({discipline: sum(discipline in p for p in active.values())
                          for discipline in expected_counts},
                         expected_counts)
        self.assertEqual(roster['discipline_counts'], expected_counts)
        self.assertEqual(roster['scored_task_count'], 20)
        self.assertEqual(roster['scored_task_ids'], sorted(active))
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            with self.assertRaises(ValueError):
                export('A09', directory / 'A09-public')
            self.assertFalse((directory / 'A09-public').exists())
            with self.assertRaises(ValueError):
                grade_command('A09', directory / 'run', directory / 'grade')
            self.assertFalse((directory / 'grade').exists())
            # An unlisted result, even reward 1, cannot add an eligible episode.
            results = new_state(directory / 'results')
            (results / 'result.json').write_text(json.dumps({'task_id': 'A09', 'status': 'scored', 'reward': 1.0}))
            (results / 'result.json').chmod(0o600)
            summary = summarize(results)
            self.assertEqual(len(summary['episodes']), 20)
            self.assertNotIn('A09', {row['task_id'] for row in summary['episodes']})
            self.assertEqual(summary['group_summaries']['discipline']['atmospheric-science']['denominator'], 4)
            self.assertEqual(summary['group_summaries']['discipline']['ecology']['denominator'], 6)
            self.assertEqual(summary['group_summaries']['discipline']['analytical-chemistry']['denominator'], 10)
            self.assertEqual(summary['group_summaries']['discipline']['atmospheric-science']['success_mean'], 0.0)

    def test_state_entrypoints_reject_public_workspaces_and_write_grants(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            public = export('E02', directory / 'public')
            for root in (public, directory / 'shared'):
                if root != public:
                    root.mkdir(mode=0o777)
                    root.chmod(0o777)
                # Existing leaf permissions do not make an exported workspace safe.
                (root / 'input').mkdir(mode=0o700)
                for operation in (
                    lambda: run_command('E02', ROOT / REGISTRY['E02'] / 'solution/reference.json', root / 'run'),
                    lambda: grade_command('E02', root / 'input', directory / 'grade'),
                    lambda: grade_command('E02', directory, root / 'grade'),
                    lambda: summarize(root),
                    lambda: validate_all(root / 'validation', ['E02']),
                ):
                    with self.subTest(root=root, operation=operation), self.assertRaises(UnsafeState):
                        operation()
                self.assertFalse((root / 'run').exists())
                self.assertFalse((root / 'grade').exists())
            # File-level permissions are checked even inside a protected directory.
            safe = new_state(directory / 'safe')
            manifest = safe / 'manifest.json'
            manifest.write_text('{"status":"harness_error"}')
            for mode in (0o666, 0o664):
                manifest.chmod(mode)
                with self.subTest(mode=mode):
                    for operation in (lambda: grade_command('E02', safe, directory / 'grade'),
                                      lambda: summarize(safe)):
                        with self.assertRaises(UnsafeState):
                            operation()
                self.assertFalse((directory / 'grade').exists())

    def test_private_directories_links_ownership_and_cli_refusal(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            previous = os.umask(0)
            try:
                safe = new_state(directory / 'missing' / 'safe')
            finally:
                os.umask(previous)
            self.assertEqual(stat.S_IMODE(safe.stat().st_mode), 0o700)
            self.assertEqual(stat.S_IMODE(safe.parent.stat().st_mode), 0o700)
            alias = directory / 'alias'
            alias.symlink_to(safe, target_is_directory=True)
            with self.assertRaises(UnsafeState):
                new_state(alias / 'run')
            with patch('discoverybench.state.os.geteuid', return_value=os.geteuid() + 1000):
                with self.assertRaises(UnsafeState):
                    check_state(safe)
            public = export('E02', directory / 'public')
            process = subprocess.run([sys.executable, '-m', 'discoverybench', 'summarize', str(public)],
                                     cwd=ROOT, capture_output=True, text=True, timeout=10)
            self.assertEqual(process.returncode, 2)
            self.assertEqual(json.loads(process.stderr)['status'], 'unsafe_evaluator_state')
            self.assertIn('public workspace', process.stderr)

    def test_manifest_cannot_create_harness_exclusion(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            run = directory / 'run'
            analysis = ROOT / REGISTRY['E02'] / 'solution/reference.json'
            self.assertEqual(run_command('E02', analysis, run)['status'], 'ok')
            manifest = json.loads((run / 'manifest.json').read_text())
            manifest['status'] = 'harness_error'
            (run / 'manifest.json').write_text(json.dumps(manifest))
            result = grade_command('E02', run, directory / 'grade')
            self.assertEqual((result['status'], result['reward']), ('scored', 1.0), result)
            (run / 'evidence.json').unlink()
            result = grade_command('E02', run, directory / 'missing-evidence-grade')
            self.assertEqual((result['status'], result['reward']), ('scored', 0.0), result)
            (run / 'manifest.json').write_text('{"task_id":"E02","status":"harness_error"}')
            result = grade_command('E02', run, directory / 'missing-digest-grade')
            self.assertEqual((result['status'], result['reward']), ('invalid_submission', 0.0), result)
            (run / 'manifest.json').write_text('{')
            result = grade_command('E02', run, directory / 'malformed-grade')
            self.assertEqual((result['status'], result['reward']), ('invalid_submission', 0.0), result)
            malformed = directory / 'malformed.json'
            malformed.write_bytes(b'\xff')
            run_command('E02', malformed, directory / 'malformed-run')
            path = directory / 'malformed-run/manifest.json'
            manifest = json.loads(path.read_text())
            manifest['status'] = 'harness_error'
            path.write_text(json.dumps(manifest))
            result = grade_command('E02', directory / 'malformed-run', directory / 'malformed-forged-grade')
            self.assertEqual((result['status'], result['reward']), ('invalid_submission', 0.0), result)


if __name__ == '__main__':
    unittest.main()
