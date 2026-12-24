import copy
import json
import tempfile
import unittest
from pathlib import Path
import validate_plan as validator

ROOT = Path(__file__).resolve().parent.parent
PLAN = {'plan_id': 'transfer-test', 'claim': 'test resource selection', 'unit': 'episode',
        'target_scale': 2, 'sub_directions': [{'id': 'stateful', 'domain': 'tool-use',
        'method': 'stateful-protocol', 'quota': 2, 'difficulty_tiers': ['simple'],
        'source_material': [{'kind': 'handwritten', 'pointer': 'authored'}]}],
        'contamination_policy': {'split_unit': 'episode'}, 'baselines': ['gold', 'nop']}


class PlanChecks(unittest.TestCase):
    def check(self, plan):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'plan.json'; path.write_text(json.dumps(plan))
            return validator.check(path, ROOT)

    def test_valid(self):
        self.assertEqual(self.check(PLAN), [])

    def test_quota_mismatch(self):
        plan = copy.deepcopy(PLAN); plan['target_scale'] = 3
        self.assertTrue(any('sum(quota)' in x for x in self.check(plan)))

    def test_duplicate_ids(self):
        plan = copy.deepcopy(PLAN); plan['sub_directions'] *= 2; plan['target_scale'] = 4
        self.assertTrue(any('unique' in x for x in self.check(plan)))

    def test_missing_method(self):
        plan = copy.deepcopy(PLAN); plan['sub_directions'][0]['method'] = 'nonexistent'
        self.assertTrue(any('does not resolve' in x for x in self.check(plan)))

    def test_escaping_method(self):
        plan = copy.deepcopy(PLAN); plan['sub_directions'][0]['method'] = '../../builder'
        self.assertTrue(any('does not resolve' in x for x in self.check(plan)))

    def test_boolean_quota_is_not_integer(self):
        plan = copy.deepcopy(PLAN); plan['sub_directions'][0]['quota'] = True
        self.assertTrue(any('expected integer' in x for x in self.check(plan)))

    def test_extra_top_field_rejected(self):
        plan = copy.deepcopy(PLAN); plan['surprise'] = 1
        self.assertTrue(any('unexpected surprise' in x for x in self.check(plan)))

    def test_unknown_schema_feature_rejected(self):
        with self.assertRaises(ValueError):
            validator.supported({'type': 'string', 'format': 'date'})

    def test_missing_target_scale_rejected(self):
        plan = copy.deepcopy(PLAN); del plan['target_scale']
        self.assertTrue(any('missing target_scale' in x for x in self.check(plan)))

    def test_dependencies_valid(self):
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp)/'plan.json').write_text(json.dumps(PLAN))
            (Path(temp)/'dependencies.json').write_text(json.dumps({
                'schema_version': 1,
                'required_tools': [{'name': 'docker', 'roles': ['builder'], 'reason': 'Build task images'}],
                'run_local_setup': [{'name': 'python deps', 'strategy': 'pip install -r requirements.txt, pinned'}],
                'external_requirements': []}))
            self.assertEqual(validator.check(Path(temp)/'plan.json', ROOT), [])

    def test_dependencies_missing_field_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp)/'plan.json').write_text(json.dumps(PLAN))
            (Path(temp)/'dependencies.json').write_text(json.dumps({
                'schema_version': 1,
                'required_tools': [{'name': 'docker', 'roles': ['builder']}],
                'run_local_setup': [],
                'external_requirements': []}))
            self.assertTrue(any('dependencies' in x for x in validator.check(Path(temp)/'plan.json', ROOT)))

    def test_dependencies_unregistered_tool_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp)/'plan.json').write_text(json.dumps(PLAN))
            (Path(temp)/'dependencies.json').write_text(json.dumps({
                'schema_version': 1,
                'required_tools': [{'name': 'kubectl', 'roles': ['builder'], 'reason': 'orchestration'}]}))
            self.assertTrue(any('dependencies' in x for x in validator.check(Path(temp)/'plan.json', ROOT)))

    def test_dependencies_wrong_version_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp)/'plan.json').write_text(json.dumps(PLAN))
            (Path(temp)/'dependencies.json').write_text(json.dumps({
                'schema_version': 2, 'required_tools': []}))
            self.assertTrue(any('dependencies' in x for x in validator.check(Path(temp)/'plan.json', ROOT)))

    def test_dependencies_ignored_when_absent(self):
        self.assertEqual(self.check(PLAN), [])


if __name__ == '__main__':
    unittest.main()
