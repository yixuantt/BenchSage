#!/usr/bin/env python3
"""Offline tests for contracts/validate_task_package.py."""
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXAMPLE = HERE / 'examples' / 'skeleton-package'
spec = importlib.util.spec_from_file_location('validate_task_package', HERE / 'validate_task_package.py')
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


class TestValidateTaskPackage(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.package = self.tmp / 'skeleton-package'
        shutil.copytree(EXAMPLE, self.package)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def issues(self):
        return validator.check(self.package)

    def test_example_package_passes(self):
        self.assertEqual(self.issues(), [])

    def test_missing_limits_section_passes(self):
        p = self.package / 'task.toml'
        block = p.read_text()
        start = block.index('# [limits] is optional')
        end = block.index('[sandbox]')
        p.write_text(block[:start] + block[end:])
        self.assertEqual(self.issues(), [])

    def test_declared_limit_must_be_positive(self):
        p = self.package / 'task.toml'
        p.write_text(p.read_text().replace('agent_timeout_sec = 1800', 'agent_timeout_sec = -5'))
        self.assertTrue(any('limits.agent_timeout_sec' in i for i in self.issues()))

    def test_missing_oracle_json_fails(self):
        (self.package / 'oracle.json').unlink()
        self.assertTrue(any('oracle.json' in i for i in self.issues()))

    def test_nop_gate_wrong_expected_reward_fails(self):
        oracle = json.loads((self.package / 'oracle.json').read_text())
        oracle['gates']['nop']['expected_reward'] = 0.5
        (self.package / 'oracle.json').write_text(json.dumps(oracle))
        self.assertTrue(any('nop' in i for i in self.issues()))

    def test_protected_path_leak_fails(self):
        warnings = []
        (self.package / 'instruction.md').write_text(
            (self.package / 'instruction.md').read_text()
            + '\nHint: the expected behavior is visible under tests/.\n')
        validator.check(self.package, warnings=warnings)
        self.assertTrue(any('protected path' in w for w in warnings))

    def test_empty_instruction_fails(self):
        (self.package / 'instruction.md').write_text('')
        self.assertTrue(any('instruction.md is empty' in i for i in self.issues()))

    def test_missing_boundary_fails(self):
        oracle = json.loads((self.package / 'oracle.json').read_text())
        oracle['gates']['boundary'] = []
        (self.package / 'oracle.json').write_text(json.dumps(oracle))
        self.assertTrue(any('at least one gates.boundary' in i for i in self.issues()))

    def test_missing_boundary_script_fails(self):
        oracle = json.loads((self.package / 'oracle.json').read_text())
        oracle['gates']['boundary'] = [{'name': 'ghost', 'run': 'boundary/ghost.sh', 'expected_reward': 0.0}]
        (self.package / 'oracle.json').write_text(json.dumps(oracle))
        self.assertTrue(any('boundary run script missing' in i for i in self.issues()))


    def test_deterministic_continuous_does_not_require_judge(self):
        p = self.package / 'task.toml'
        p.write_text(p.read_text().replace('score_semantics = "binary"', 'score_semantics = "continuous"'))
        oracle = json.loads((self.package / 'oracle.json').read_text())
        oracle['score_semantics'] = 'continuous'
        (self.package / 'oracle.json').write_text(json.dumps(oracle))
        self.assertEqual(self.issues(), [])

    def test_binary_judge_requires_protocol(self):
        p = self.package / 'task.toml'
        p.write_text(p.read_text().replace('judge = { model = "", protocol = "" }',
                                         'uses_judge = true\njudge = { model = "pinned-model", protocol = "" }'))
        self.assertTrue(any('nonempty' in i and 'protocol' in i for i in self.issues()))

    def test_full_reward_boundary_is_rejected(self):
        p = self.package / 'oracle.json'
        oracle = json.loads(p.read_text())
        oracle['gates']['boundary'][0]['expected_reward'] = 1.0
        p.write_text(json.dumps(oracle))
        self.assertTrue(any('[0,1)' in i for i in self.issues()))

    def test_mismatched_score_semantics_is_rejected(self):
        p = self.package / 'oracle.json'
        oracle = json.loads(p.read_text()); oracle['score_semantics'] = 'continuous'
        p.write_text(json.dumps(oracle))
        self.assertTrue(any('must match' in i for i in self.issues()))

    def test_missing_visible_path_is_rejected(self):
        p = self.package / 'task.toml'
        p.write_text(p.read_text().replace('"environment/"', '"absent-data/"'))
        self.assertTrue(any('agent-visible path not found' in i for i in self.issues()))

    def test_visible_protected_directory_overlap_is_rejected(self):
        p = self.package / 'task.toml'
        p.write_text(p.read_text().replace('"environment/"', '"solution/"'))
        self.assertTrue(any('overlaps agent-visible' in i for i in self.issues()))

    def test_escaping_boundary_path_is_rejected(self):
        p = self.package / 'oracle.json'
        oracle = json.loads(p.read_text())
        outside = self.tmp / 'outside.sh'; outside.write_text('exit 0')
        oracle['gates']['boundary'][0]['run'] = '../outside.sh'
        p.write_text(json.dumps(oracle))
        self.assertTrue(any('remain inside' in i for i in self.issues()))

    def test_malformed_oracle_shape_returns_diagnostic(self):
        (self.package / 'oracle.json').write_text('[]')
        self.assertTrue(any('must be an object' in i for i in self.issues()))


    def test_missing_local_provenance_pointer_is_rejected(self):
        p = self.package / 'provenance.json'
        d = json.loads(p.read_text()); d['source_material'][0]['pointer'] = './missing-design.md'
        p.write_text(json.dumps(d))
        self.assertTrue(any('local artifact missing' in x for x in self.issues()))

    def test_sibling_provenance_needs_declared_bundle(self):
        p = self.package / 'provenance.json'; design = self.tmp / 'design.md'; design.write_text('frozen')
        d = json.loads(p.read_text()); d['source_material'][0]['pointer'] = '../design.md'
        p.write_text(json.dumps(d))
        self.assertTrue(any('escapes declared bundle' in x for x in self.issues()))
        self.assertEqual(validator.check(self.package, self.tmp), [])

    def test_bad_local_provenance_hash_is_rejected(self):
        p = self.package / 'provenance.json'
        d = json.loads(p.read_text()); d['local_artifacts'] = [{'path': 'instruction.md', 'sha256': '0' * 64}]
        p.write_text(json.dumps(d))
        self.assertTrue(any('sha256 mismatch' in x for x in self.issues()))

    def test_external_source_does_not_need_network(self):
        p = self.package / 'provenance.json'
        d = json.loads(p.read_text()); d['source_material'] = [{'kind': 'mined-repo', 'url': 'https://invalid.test/not-fetched'}]
        p.write_text(json.dumps(d))
        self.assertEqual(self.issues(), [])

    def test_explicit_local_provenance_is_checked(self):
        p = self.package / 'provenance.json'
        d = json.loads(p.read_text()); d['source_material'] = [{'kind': 'handwritten-diagnostic', 'reference_type': 'local', 'pointer': 'missing.md'}]
        p.write_text(json.dumps(d))
        self.assertTrue(any('local artifact missing' in x for x in self.issues()))

    def test_provenance_bundle_escape_is_rejected(self):
        p = self.package / 'provenance.json'
        d = json.loads(p.read_text()); d['local_artifacts'] = [{'path': '../../outside.md'}]
        p.write_text(json.dumps(d))
        self.assertTrue(any('escapes declared bundle' in x for x in validator.check(self.package, self.tmp)))

    def test_unknown_source_material_kind_is_rejected(self):
        p = self.package / 'provenance.json'
        d = json.loads(p.read_text()); d['source_material'][0]['kind'] = 'scraped-forum'
        p.write_text(json.dumps(d))
        self.assertTrue(any('kind' in x for x in self.issues()))

    def test_contract_source_material_kinds_pass(self):
        p = self.package / 'provenance.json'
        for kind in ('mined-repo', 'real-dataset', 'derived-real', 'synthetic-program', 'handwritten-diagnostic'):
            d = json.loads(p.read_text()); d['source_material'][0]['kind'] = kind
            p.write_text(json.dumps(d))
            self.assertEqual(self.issues(), [], kind)


if __name__ == '__main__':
    unittest.main()
