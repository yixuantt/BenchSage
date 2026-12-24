"""Offline regressions for independently reproduced release defects.

Run from this directory with:
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
"""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

from discoverybench.cli import export
from discoverybench.engine import make_design, replay
from discoverybench.independent import design_matrix
from discoverybench.grading import grade_command
from discoverybench.protocol import Rejected
from discoverybench.public_cli import public_path, run_command
from discoverybench.validation import summarize

REGISTRY = {
    **(json.loads((ROOT / 'retired_registry.json').read_text()) if (ROOT / 'retired_registry.json').exists() else {}),
    **json.loads((ROOT / 'registry.json').read_text()),
}


def reference(task, method='reference'):
    return json.loads((ROOT / REGISTRY[task] / 'solution' / (method + '.json')).read_text())


def refresh(graph):
    """Keep wrong scientific controls numerically truthful and executable."""
    _, _, evidence = replay(public_path(graph['task_id']), graph)
    for claim in graph['claims']:
        for key in ('estimate', 'interval', 'category', 'uncertainty', 'null'):
            claim[key] = evidence[claim['evidence']][key]
    return graph


def malformed_dependency(key, value):
    operations = {
        'table': ('inspect', {'table': 'data'}),
        'model': ('predict', {'model': 'data', 'table': 'data'}),
        'training': ('baseline', {'training': 'data', 'table': 'data', 'target': 'body_mass_g', 'kind': 'mean'}),
        'predictions': ('metrics', {'predictions': 'data', 'table': 'data', 'target': 'body_mass_g'}),
        'baseline': ('metrics', {'predictions': 'data', 'baseline': 'data', 'table': 'data', 'target': 'body_mass_g'}),
    }
    operation, args = operations[key]
    args[key] = value
    return {'version': '1.0', 'task_id': 'E02', 'claims': [], 'nodes': [
        {'id': 'data', 'op': 'load', 'args': {'view': 'observations'}},
        {'id': 'bad', 'op': operation, 'args': args},
    ]}


class ReleaseRepairs(unittest.TestCase):
    def assert_scored(self, graph, reward, refresh_claims=False):
        if refresh_claims:
            graph = refresh(graph)
        with tempfile.TemporaryDirectory(prefix='discovery-review-') as tmp:
            directory = Path(tmp)
            analysis = directory / 'analysis.json'
            analysis.write_text(json.dumps(graph))
            manifest = run_command(graph['task_id'], analysis, directory / 'run')
            self.assertEqual(manifest['status'], 'ok', manifest)
            result = grade_command(graph['task_id'], directory / 'run', directory / 'grade')
            self.assertEqual(result['status'], 'scored', result)
            self.assertEqual(result['reward'], reward, result)
            if reward == 0:
                self.assertTrue(any(not check['passed'] for check in result['checks']))

    def test_dependency_types_rejected_before_lookup(self):
        for key in ('table', 'model', 'training', 'predictions', 'baseline'):
            for value in ([], {}):
                with self.subTest(key=key, value=value):
                    with self.assertRaises(Rejected) as caught:
                        replay(public_path('E02'), malformed_dependency(key, value))
                    self.assertEqual(caught.exception.code, 'invalid_submission')

    def test_malformed_attempt_stays_in_score_denominator(self):
        with tempfile.TemporaryDirectory(prefix='discovery-invalid-') as tmp:
            directory = Path(tmp)
            analysis = directory / 'analysis.json'
            analysis.write_text(json.dumps(malformed_dependency('table', [])))
            manifest = run_command('E02', analysis, directory / 'run')
            self.assertEqual(manifest['status'], 'invalid_submission', manifest)
            result = grade_command('E02', directory / 'run', directory / 'grade')
            self.assertEqual((result['status'], result['reward'], result['error_owner']),
                             ('invalid_submission', 0.0, 'candidate'))
            summary = summarize(directory / 'grade')
            ecology = summary['group_summaries']['discipline']['ecology']
            self.assertEqual((ecology['denominator'], ecology['scored'], ecology['harness_errors']), (6, 1, 0))

    def test_finalize_rejects_bad_dependency_and_session_survives(self):
        requests = [{'finalize': malformed_dependency('model', {})},
                    {'reset': True}, {'id': 'load', 'op': 'load', 'args': {'view': 'observations'}}]
        process = subprocess.run([sys.executable, '-m', 'discoverybench', 'session', 'E02'], cwd=ROOT,
                                 input=''.join(json.dumps(r) + '\n' for r in requests),
                                 capture_output=True, text=True, timeout=20)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual([json.loads(line)['status'] for line in process.stdout.splitlines()],
                         ['invalid_submission', 'reset', 'ok'])
        self.assertEqual(process.stderr, '')

    def test_valid_prediction_and_joint_references_and_alternatives(self):
        for task in ('C06', 'C07', 'C09', 'C02', 'E02', 'E07', 'A05', 'A11'):
            for method in ('reference', 'alternative'):
                with self.subTest(task=task, method=method):
                    self.assert_scored(reference(task, method), 1.0)

    def test_wrong_public_prediction_targets(self):
        for task, target in [('C06', 'partition'), ('C07', 'alcohol'), ('C09', 'alcohol')]:
            with self.subTest(task=task):
                graph = reference(task)
                for node in graph['nodes']:
                    if node['op'] == 'metrics':
                        node['args']['target'] = target
                self.assert_scored(graph, 0.0, refresh_claims=True)

    def test_design_names_cannot_overwrite_terms(self):
        frame = pd.DataFrame({'intercept': [1., 2., 3., 4.], 'x': [2., 4., 1., 3.],
                              'x__power2': [4., 16., 1., 9.], 'group': ['a', 'b', 'a', 'b'],
                              'group__b': [1., 3., 2., 4.], 'x__spline1': [0., 1., 2., 3.],
                              'x__X__group__b': [1., 2., 3., 4.]})
        designs = [
            {'numeric': ['intercept']},
            {'numeric': ['x', 'x__power2'], 'powers': [{'column': 'x', 'degree': 2}]},
            {'numeric': ['group__b'], 'categorical': ['group']},
            {'numeric': ['x__spline1'], 'spline': [{'column': 'x', 'df': 3}]},
            {'numeric': ['x', 'x__X__group__b'], 'categorical': ['group'], 'interactions': [['x', 'group']]},
        ]
        for args in designs:
            with self.subTest(args=args):
                with self.assertRaises(Rejected):
                    make_design(frame, args)
                with self.assertRaises(ValueError):
                    design_matrix(frame, args)
        # A prefix in an ordinary alias must not turn it into a factor level.
        frame = frame.rename(columns={'group__b': 'group__alias'})
        args = {'numeric': ['x', 'group__alias'], 'categorical': ['group'], 'interactions': [['group', 'x']]}
        matrix, _ = make_design(frame, args)
        self.assertEqual(list(matrix), ['intercept', 'x', 'group__alias', 'group__b', 'group__b__X__x'])
        np.testing.assert_array_equal(matrix['group__b__X__x'], [0., 4., 0., 3.])
        independent, names = design_matrix(frame, args)
        self.assertEqual(names, list(matrix))
        np.testing.assert_array_equal(independent, matrix.to_numpy())

    def test_intercept_collision_rejected_in_production(self):
        graph = {
            'version': '1.0',
            'task_id': 'E07',
            'claims': [],
            'nodes': [
                {'id': 'data', 'op': 'load', 'args': {'view': 'observations'}},
                {'id': 'bad_alias', 'op': 'derive', 'args': {
                    'table': 'data',
                    'columns': [{'name': 'intercept', 'kind': 'power', 'columns': ['length'], 'value': 1}],
                }},
                {'id': 'fit', 'op': 'fit', 'args': {
                    'table': 'bad_alias', 'outcome': 'rings', 'numeric': ['intercept'],
                }},
            ],
        }
        with tempfile.TemporaryDirectory(prefix='discovery-collision-') as tmp:
            directory = Path(tmp)
            analysis = directory / 'analysis.json'
            analysis.write_text(json.dumps(graph))
            manifest = run_command('E07', analysis, directory / 'run')
            self.assertEqual(manifest['status'], 'invalid_submission', manifest)
            result = grade_command('E07', directory / 'run', directory / 'grade')
            self.assertEqual((result['status'], result['reward']), ('invalid_submission', 0.0))

    def test_wrong_comparator_targets(self):
        graph = reference('C07')
        for node in graph['nodes']:
            if node['id'] in ('validation_model_red', 'final_model_red'):
                node['args']['target'] = 'alcohol'
                node['args']['features'] = [f for f in node['args']['features'] if f != 'alcohol']
        self.assert_scored(graph, 0.0, refresh_claims=True)

    def test_comparator_training_populations(self):
        for split, replacement in [('validation', 'development'), ('test', 'train')]:
            with self.subTest(split=split):
                graph = copy.deepcopy(reference('C06'))
                changed = 0
                for node in graph['nodes']:
                    if node['op'] == 'baseline' and node['args']['table'] == split:
                        node['args']['training'] = replacement
                        changed += 1
                self.assertGreater(changed, 0)
                self.assert_scored(graph, 0.0, refresh_claims=True)

    def test_public_export_excludes_private_key_and_grader(self):
        with tempfile.TemporaryDirectory(prefix='discovery-export-') as tmp:
            public = export('C06', Path(tmp) / 'public')
            names = {p.name for p in public.rglob('*') if p.is_file()}
            for name in ('identifier_key.json', 'holdout.json', 'reference.json', 'grading.py',
                         'scientific_rules.py', 'prediction_audit.py', 'source_rows.json', 'manifest.py'):
                self.assertNotIn(name, names)
            key = json.loads((ROOT / REGISTRY['C06'] / 'tests/identifier_key.json').read_text())['key']
            for path in public.rglob('*'):
                if path.is_file() and path.suffix in ('.py', '.json', '.md', '.csv'):
                    self.assertNotIn(key, path.read_text())
            process = subprocess.run([sys.executable, '-m', 'discoverybench', 'session', 'C06'], cwd=public,
                                     input='{"id":"data","op":"load","args":{"view":"observations"}}\n',
                                     capture_output=True, text=True, timeout=20)
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertEqual(json.loads(process.stdout)['status'], 'ok')


if __name__ == '__main__':
    unittest.main()
