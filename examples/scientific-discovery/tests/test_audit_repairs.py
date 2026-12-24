"""Focused regressions for row-identity integrity, prediction ordering, and manifest verification."""
import hashlib
import hmac
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np
import pandas as pd

from test_release_repairs import ROOT, REGISTRY, reference, refresh
from discoverybench.cli import export
from discoverybench.engine import Session, replay
from discoverybench.grading import grade_command
from discoverybench.manifest import verify
from discoverybench.protocol import Rejected
from discoverybench.public_cli import public_path, run_command


class AuditRepairs(unittest.TestCase):
    def test_aggregate_cannot_supply_row_identities(self):
        graph = {
            'version': '1.0',
            'task_id': 'E02',
            'claims': [],
            'nodes': [
                {'id': 'data', 'op': 'load', 'args': {'view': 'observations'}},
                {'id': 'forged', 'op': 'aggregate', 'args': {
                    'table': 'data',
                    'by': ['species'],
                    'measures': [{'column': 'body_mass_g', 'statistic': 'mean', 'name': '_row_id'}],
                }},
            ],
        }
        with self.assertRaises(Rejected) as caught:
            replay(public_path('E02'), graph)
        self.assertEqual(caught.exception.code, 'invalid_submission')
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            fixture = directory / 'analysis.json'
            fixture.write_text(json.dumps(graph))
            manifest = run_command('E02', fixture, directory / 'run')
            self.assertEqual(manifest['status'], 'invalid_submission')
            result = grade_command('E02', directory / 'run', directory / 'grade')
            self.assertEqual((result['reward'], result['error_owner']), (0.0, 'candidate'))

    def test_ordinary_aggregation_still_computes_groups(self):
        session = Session(public_path('E02'))
        loaded = session.request({'id': 'data', 'op': 'load', 'args': {'view': 'observations'}})['handle']
        result = session.request({'id': 'means', 'op': 'aggregate', 'args': {
            'table': loaded, 'by': ['species'], 'measures': [
                {'column': 'body_mass_g', 'statistic': 'mean', 'name': 'mass'}]}})
        table = session.objects[result['handle']].df.set_index('species')
        expected = session.raw.groupby('species').body_mass_g.mean()
        np.testing.assert_allclose(table.loc[expected.index, 'mass'], expected)
        self.assertTrue(table['_row_id'].is_unique)
        self.assertFalse(set(table['_row_id']) & set(session.raw['_row_id']))

    def test_c06_majority_must_predict_type(self):
        for population in ('validation', 'test', 'both'):
            graph = reference('C06')
            for node in graph['nodes']:
                if node['op'] == 'baseline' and (population == 'both' or node['args']['table'] == population):
                    node['args']['target'] = 'alcohol'
            graph = refresh(graph)
            with self.subTest(population=population), tempfile.TemporaryDirectory() as tmp:
                directory = Path(tmp)
                analysis = directory / 'analysis.json'
                analysis.write_text(json.dumps(graph))
                self.assertEqual(run_command('C06', analysis, directory / 'run')['status'], 'ok')
                result = grade_command('C06', directory / 'run', directory / 'grade')
                self.assertEqual((result['status'], result['reward']), ('scored', 0.0), result)
                self.assertTrue(any(c['name'] == 'chemistry_gain_grouped_prediction_design' and not c['passed']
                                    for c in result['checks']))

    def test_private_order_preserves_raw_measurements_splits_and_labels(self):
        wine = pd.concat([pd.read_csv(ROOT / f'data/raw/winequality-{kind}.csv', sep=';').assign(type=kind)
                          for kind in ('red', 'white')], ignore_index=True)
        wine.columns = wine.columns.str.replace(' ', '_')
        for task in ('C06', 'C07', 'C09'):
            with self.subTest(task=task):
                package = ROOT / REGISTRY[task]
                public = pd.read_csv(package / 'environment/public/observations.csv')
                mapping = json.loads((package / 'tests/source_rows.json').read_text())
                key = bytes.fromhex(json.loads((package / 'tests/identifier_key.json').read_text())['key'])
                private = json.loads((package / 'tests/holdout.json').read_text())
                raw = wine
                source_indices = [mapping[rid]['zero_based_source_record'] +
                                  (1599 if mapping[rid].get('file') == 'winequality-white.csv' else 0)
                                  for rid in public['_row_id']]
                self.assertEqual(sorted(source_indices), list(range(len(raw))))
                self.assertEqual(public['_row_id'].tolist(), sorted(public['_row_id']))
                self.assertEqual(public['_row_id'].tolist(), [
                    'r' + hmac.new(key, ('row:' + str(i)).encode(), hashlib.sha256).hexdigest()[:24]
                    for i in source_indices])
                expected = raw.iloc[source_indices].reset_index(drop=True)
                target = private['target']
                for column in expected:
                    if column not in public:
                        self.assertIn(column, ('quality',))  # C06 intentionally omits quality.
                        continue
                    observed = public[column].notna() if column == target else np.ones(len(public), bool)
                    pd.testing.assert_series_equal(public.loc[observed, column].reset_index(drop=True),
                                                   expected.loc[observed, column].reset_index(drop=True), check_dtype=False)
                test = public.partition.eq('test')
                self.assertTrue(public.loc[test, target].isna().all())
                self.assertEqual(set(private['outcomes']), set(public.loc[test, '_row_id']))
                self.assertEqual([private['outcomes'][rid] for rid in public.loc[test, '_row_id']],
                                 expected.loc[test, target].tolist())
                for kind, frame in raw.groupby('type', sort=True):
                    hashes = pd.util.hash_pandas_object(frame, index=False).astype(str)
                    groups = sorted(hashes.unique())
                    seed = 1729 + int(hashlib.sha256((task + kind).encode()).hexdigest()[:7], 16)
                    np.random.default_rng(seed).shuffle(groups)
                    test_groups = set(groups[:int(np.ceil(len(groups) * .25))])
                    valid_groups = set(groups[int(np.ceil(len(groups) * .25)):int(np.ceil(len(groups) * .4375))])
                    split = hashes.map(lambda h: 'test' if h in test_groups else 'validation' if h in valid_groups else 'train')
                    for i, source_index in enumerate(source_indices):
                        if source_index in frame.index:
                            self.assertEqual(public.loc[i, 'partition'], split.loc[source_index])
                if task == 'C06':
                    positions = np.random.RandomState(1729).permutation(len(public))
                    guessed = np.where(positions < 1599, 'red', 'white')
                    self.assertFalse(all(guessed[i] == private['outcomes'][public.loc[i, '_row_id']] for i in public.index[test]))

    def test_export_order_keys_and_source_mappings_are_private(self):
        with tempfile.TemporaryDirectory() as tmp:
            for task in ('C06', 'C07', 'C09'):
                public = export(task, Path(tmp) / task)
                names = {p.name for p in public.rglob('*') if p.is_file()}
                self.assertFalse(names & {'identifier_key.json', 'source_rows.json', 'holdout.json', 'grading.py'})
                process = subprocess.run([sys.executable, '-m', 'discoverybench', 'session', task], cwd=public,
                                         input='{"id":"data","op":"load","args":{"view":"observations"}}\n',
                                         capture_output=True, text=True, timeout=20)
                self.assertEqual(process.returncode, 0, process.stderr)
                self.assertEqual(json.loads(process.stdout)['status'], 'ok')

    def test_reordered_controls_and_c09_alternatives(self):
        cases = [(task, analysis, 0.0) for task in ('C06', 'C07', 'C09')
                 for analysis in sorted((ROOT / REGISTRY[task] / 'boundary').glob('*.json'))]
        self.assertEqual(len(cases), 6)
        cases += [('C09', ROOT / REGISTRY['C09'] / 'solution' / (method + '.json'), 1.0)
                  for method in ('reference', 'alternative')]
        for task, analysis, reward in cases:
            with self.subTest(task=task, case=analysis.stem), tempfile.TemporaryDirectory() as tmp:
                directory = Path(tmp)
                manifest = run_command(task, analysis, directory / 'run')
                self.assertEqual(manifest['status'], 'ok', manifest)
                result = grade_command(task, directory / 'run', directory / 'grade')
                self.assertEqual((result['status'], result['reward']), ('scored', reward), result)

    def test_manifest_checks_inventory_and_hashes(self):
        count, failures = verify(ROOT)
        self.assertEqual(failures, [])
        self.assertGreater(count, 200)
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            data = directory / 'runtime.py'
            data.write_text('original')
            line = hashlib.sha256(data.read_bytes()).hexdigest() + '  runtime.py\n'
            (directory / 'MANIFEST.sha256').write_text(line)
            self.assertEqual(verify(directory), (1, []))
            extra = directory / 'unlisted.py'
            extra.write_text('unexpected')
            self.assertEqual(verify(directory)[1], ['Unlisted: unlisted.py'])
            extra.unlink()
            data.write_text('changed')
            self.assertEqual(verify(directory)[1], ['Changed: runtime.py'])
            data.unlink()
            self.assertEqual(verify(directory)[1], ['Missing: runtime.py'])
            extra.symlink_to('/tmp')
            with self.assertRaises(ValueError):
                verify(directory)
            extra.unlink()
            (directory / 'MANIFEST.sha256').write_text(line + line)
            with self.assertRaises(ValueError):
                verify(directory)


if __name__ == '__main__':
    unittest.main()
