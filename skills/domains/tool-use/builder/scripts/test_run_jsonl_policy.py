import sys
import tempfile
import unittest
from pathlib import Path
from run_jsonl_policy import run_policy


class TransportChecks(unittest.TestCase):
    def run_case(self, code, *, execute=None, argv=None, max_calls=2, seconds=2):
        with tempfile.TemporaryDirectory() as temp:
            policy=Path(temp)/'policy.py';policy.write_text(code)
            return run_policy(argv or [sys.executable,'-I','-u',str(policy)], {'input':1},
                lambda c:c['tool']=='echo' and c['arguments']=={},
                execute or (lambda c:{'reply':1}), lambda f:f=={'ok':True},
                Path(temp)/'run',max_calls=max_calls,wall_seconds=seconds)

    def test_completed_has_no_reward(self):
        r=self.run_case('import json,sys\njson.loads(sys.stdin.readline())\nprint(json.dumps({"tool":"echo","arguments":{}}),flush=True)\nsys.stdin.readline()\nprint(json.dumps({"finish":{"ok":True}}),flush=True)\n')
        self.assertEqual(r['participant_status'],'completed');self.assertEqual(len(r['events']),1)
        self.assertNotIn('score',r);self.assertEqual(r['grader_status'],'not_run')

    def test_real_empty_nop(self):
        r=self.run_case('')
        self.assertEqual(r['participant_status'],'empty');self.assertEqual(r['events'],[])

    def test_candidate_exception_is_not_grader_error(self):
        r=self.run_case('import sys\nsys.stdin.readline()\nraise RuntimeError("candidate bug")\n')
        self.assertEqual(r['failure_class'],'agent_failure');self.assertNotEqual(r['exit'],0)

    def test_missing_launcher_is_harness_error(self):
        r=self.run_case('',argv=['/definitely-missing-runtime-for-test'])
        self.assertEqual(r['failure_class'],'harness_error');self.assertIsNone(r['exit'])
        self.assertEqual(r['error_owner'],'adapter_launch')

    def test_unhashable_tool_is_invalid(self):
        r=self.run_case('import json,sys\nsys.stdin.readline()\nprint(json.dumps({"tool":[],"arguments":{}}),flush=True)\n')
        self.assertEqual(r['failure_class'],'invalid_submission')

    def test_executor_exception_is_harness_error(self):
        def broken(call):raise RuntimeError('executor bug')
        r=self.run_case('import json,sys\nsys.stdin.readline()\nprint(json.dumps({"tool":"echo","arguments":{}}),flush=True)\nsys.stdin.readline()\n',execute=broken)
        self.assertEqual(r['failure_class'],'harness_error')
        self.assertEqual(r['error_owner'],'executor')

    def test_output_after_finish_is_invalid(self):
        r=self.run_case('import json,sys\nsys.stdin.readline()\nprint(json.dumps({"finish":{"ok":True}}))\nprint(json.dumps({"finish":{"ok":True}}))\n')
        self.assertEqual(r['failure_class'],'invalid_submission')

    def test_action_budget_stops_before_side_effect(self):
        r=self.run_case('import json,sys\nsys.stdin.readline()\nprint(json.dumps({"tool":"echo","arguments":{}}),flush=True)\nsys.stdin.readline()\n',max_calls=0)
        self.assertEqual(r['failure_class'],'timeout');self.assertEqual(r['events'],[])

    def test_silent_participant_times_out(self):
        r=self.run_case('import time\ntime.sleep(10)\n',seconds=.1)
        self.assertEqual(r['failure_class'],'timeout')

    def test_events_snapshot_mutable_handler_results(self):
        state={'counter':0}
        def handler(call):
            state['counter']+=1
            return state
        code='import json,sys\nsys.stdin.readline()\nfor _ in range(2):\n print(json.dumps({"tool":"echo","arguments":{}}),flush=True)\n sys.stdin.readline()\nprint(json.dumps({"finish":{"ok":True}}),flush=True)\n'
        r=self.run_case(code,execute=handler)
        self.assertEqual([e['result']['counter'] for e in r['events']],[1,2])

    def test_nonreading_input_pipe_still_obeys_deadline(self):
        with tempfile.TemporaryDirectory() as temp:
            policy=Path(temp)/'policy.py';policy.write_text('import time\ntime.sleep(10)\n')
            r=run_policy([sys.executable,'-I',str(policy)],{'large':'x'*1048576},
                lambda c:True,lambda c:{},lambda f:True,Path(temp)/'run',wall_seconds=.1)
            self.assertEqual(r['failure_class'],'timeout')
            self.assertLess(r['wall_seconds'],2)

    def test_validator_fault_is_not_candidate_invalid(self):
        with tempfile.TemporaryDirectory() as temp:
            policy=Path(temp)/'policy.py';policy.write_text('import sys,json\nsys.stdin.readline()\nprint(json.dumps({"finish":{}}),flush=True)\n')
            def broken(f):raise RuntimeError('validator bug')
            r=run_policy([sys.executable,'-I',str(policy)],{},lambda c:True,
                lambda c:{},broken,Path(temp)/'run')
            self.assertEqual(r['failure_class'],'harness_error')
            self.assertEqual(r['error_owner'],'validator')


if __name__=='__main__':unittest.main()
