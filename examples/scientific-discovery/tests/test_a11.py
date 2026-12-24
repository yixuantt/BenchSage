"""A11 scientific-policy regressions using truthful, executable wrong graphs."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

import pandas as pd

from test_release_repairs import ROOT, reference, refresh
from discoverybench.atmosphere_rules import source_view
from discoverybench.ecology_rules import same
from discoverybench.grading import grade_command
from discoverybench.public_cli import run_command


class A11Policy(unittest.TestCase):
    def test_staged_periods_support_and_weighted_centering_match_raw_source(self):
        expected = source_view('A11')
        staged = pd.read_csv(ROOT / 'tasks/atmospheric-science/A11/environment/public/observations.csv')
        self.assertEqual(len(expected), 1826)
        self.assertEqual(set(expected), set(staged))
        self.assertTrue(all(same(expected[c], staged[c]) for c in expected))
        selected = staged[staged.eligible == 1]
        self.assertEqual(len(selected), 1008)
        self.assertEqual(selected.year_month.nunique(), 42)
        for _, cell in selected.groupby(['year_month', 'direction']):
            self.assertGreaterEqual(len(cell), 4)
            self.assertGreaterEqual(cell.week.nunique(), 2)
            self.assertAlmostEqual(cell.cell_weight.sum(), 1)
        for _, cell in selected.groupby('year_month'):
            self.assertAlmostEqual((cell.change_centered * cell.cell_weight).sum(), 0)

    def test_equivalent_graph_and_truthful_invalid_estimators(self):
        base = reference('A11', 'alternative')
        variants = {}
        for name in ('unweighted', 'row_uncertainty', 'reversed', 'partial_population', 'no_coverage', 'renamed_valid'):
            g = copy.deepcopy(base)
            fit = next(n for n in g['nodes'] if n['op'] == 'fit')
            if name == 'unweighted':
                fit['args'].pop('weight')
            elif name == 'row_uncertainty':
                fit['args'].update(covariance='HC3')
                fit['args'].pop('cluster')
            elif name == 'reversed':
                g['nodes'][-1]['args']['weights'] = {'sector_centered': -1}
            elif name == 'partial_population':
                next(n for n in g['nodes'] if n['op'] == 'filter')['args']['conditions'].append(
                    {'column': 'year', 'comparison': 'gt', 'value': 2010})
            elif name == 'no_coverage':
                g['nodes'] = [n for n in g['nodes'] if n['op'] != 'inspect']
            else:
                # Scientific checks must inspect values and dependencies, not IDs.
                names = {n['id']: 'alias_' + str(i) for i, n in enumerate(g['nodes'])}
                for n in g['nodes']:
                    n['id'] = names[n['id']]
                    for key in ('table', 'model'):
                        if key in n['args']:
                            n['args'][key] = names[n['args'][key]]
                g['claims'][0]['evidence'] = names[g['claims'][0]['evidence']]
            variants[name] = refresh(g)
        with tempfile.TemporaryDirectory() as tmp:
            for name, graph in variants.items():
                with self.subTest(name=name):
                    directory = Path(tmp) / name
                    directory.mkdir(mode=0o700)
                    analysis = directory / 'analysis.json'
                    analysis.write_text(json.dumps(graph))
                    self.assertEqual(run_command('A11', analysis, directory / 'run')['status'], 'ok')
                    result = grade_command('A11', directory / 'run', directory / 'grade')
                    self.assertEqual((result['status'], result['reward']),
                                     ('scored', 1.0 if name == 'renamed_valid' else 0.0), result)


if __name__ == '__main__':
    unittest.main()
