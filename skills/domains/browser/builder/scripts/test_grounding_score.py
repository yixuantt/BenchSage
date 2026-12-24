#!/usr/bin/env python3
"""Unit tests for offline UID-keyed grounding scoring."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from grounding_score import HarnessError, prediction_text, score

FIXTURE = Path(__file__).resolve().parents[1]/'assets/trace_grounding_example.json'
SCRATCH = None

class GroundingCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = None
        if SCRATCH is not None:
            cls.scratch = SCRATCH
        else:
            artifact_root = os.environ.get('BENCHSAGE_TEST_ARTIFACT_ROOT')
            if artifact_root: Path(artifact_root).mkdir(parents=True, exist_ok=True)
            cls.temporary = tempfile.TemporaryDirectory(prefix='grounding-tests-', dir=artifact_root)
            cls.scratch = Path(cls.temporary.name)
    @classmethod
    def tearDownClass(cls):
        if cls.temporary is not None: cls.temporary.cleanup()
    def setUp(self): self.f=json.loads(FIXTURE.read_text())
    def grade(self,name):return score(self.f['public'],self.f['labels'],prediction_text(self.f['predictions'][name]))
    def test_gold_equivalence_and_two_legal_semantic_wrongs(self):
        for name,reward in [('gold',1),('equivalent',1),('sibling',0),('wrong_value',0)]:
            with self.subTest(name=name):
                r=self.grade(name);self.assertEqual(r['reward'],reward);self.assertTrue(all(s['legal'] for s in r['steps']))
        self.assertEqual(self.grade('sibling')['metrics']['operation_accuracy'],1)
        self.assertEqual(self.grade('wrong_value')['metrics']['element_accuracy'],1)
    def test_true_empty_and_missing_denominator(self):
        r=self.grade('nop');self.assertEqual((r['reward'],r['denominator'],r['parsed_predictions']),(0,2,0))
        one=score(self.f['public'],self.f['labels'],prediction_text(self.f['predictions']['gold'][:1]))
        self.assertEqual(one['denominator'],2);self.assertEqual(one['metrics']['joint_step_accuracy'],.5)
    def test_candidate_miss_not_removed(self):
        p=copy.deepcopy(self.f['public']);p['rows'][0]['candidates']=[c for c in p['rows'][0]['candidates'] if c['node_id'] not in ['17','18']]
        r=score(p,self.f['labels'],prediction_text(self.f['predictions']['gold']));self.assertEqual(r['denominator'],2);self.assertEqual(r['metrics']['candidate_set_recall'],.5)
    def test_malformed_duplicate_unknown_are_candidate_invalid(self):
        raw=prediction_text(self.f['predictions']['gold'])
        for text in ['{broken',raw+raw,raw.replace('TG-demo-a1','unknown')]:
            r=score(self.f['public'],self.f['labels'],text);self.assertEqual(r['reward'],0);self.assertEqual(r['failure_class'],'invalid_submission');self.assertEqual(r['grader_status'],'healthy')
    def test_trusted_label_fault_and_public_gold_are_harness_errors(self):
        labels=copy.deepcopy(self.f['labels']);labels['rows'][0]['action_uid']='missing'
        with self.assertRaises(HarnessError):score(self.f['public'],labels,'')
        public=copy.deepcopy(self.f['public']);public['rows'][0]['gold']='leak'
        with self.assertRaises(HarnessError):score(public,self.f['labels'],'')
    def test_shuffled_uid_replay(self):
        a=self.grade('gold');b=score(self.f['public'],self.f['labels'],prediction_text(list(reversed(self.f['predictions']['gold']))))
        self.assertEqual(a,b)
    def test_cli_null_and_exception_not_numeric_zero(self):
        for fault in ['crash','null']:
            out=self.scratch/f'{fault}.json'
            p=subprocess.run([sys.executable,str(Path(__file__).with_name('grounding_score.py')),'--fixture',str(FIXTURE),'--out',str(out),'--fault',fault],capture_output=True,text=True)
            self.assertEqual(p.returncode,2);r=json.loads(out.read_text());self.assertIsNone(r['reward']);self.assertEqual(r['failure_class'],'harness_error')

if __name__=='__main__':
    if '--scratch-root' in sys.argv:
        i=sys.argv.index('--scratch-root');SCRATCH=Path(sys.argv[i+1]).resolve();SCRATCH.mkdir(parents=True,exist_ok=True);del sys.argv[i:i+2]
    unittest.main()
