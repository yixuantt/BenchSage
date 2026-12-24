"""Offline unit tests for scripts/opencode_adapter.py (no model calls)."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADAPTER = ROOT / "scripts" / "opencode_adapter.py"


def load_adapter():
    spec = importlib.util.spec_from_file_location("opencode_adapter", ADAPTER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def event(type_, session="ses_1", **part):
    return json.dumps({"type": type_, "sessionID": session, "part": part})


class ExtractJsonTests(unittest.TestCase):
    def setUp(self):
        self.adapter = load_adapter()

    def test_plain_object(self):
        result, error = self.adapter.extract_json('{"status": "ready"}')
        self.assertIsNone(error)
        self.assertEqual(result, {"status": "ready"})

    def test_fenced_json(self):
        result, _ = self.adapter.extract_json('```json\n{"a": 1}\n```')
        self.assertEqual(result, {"a": 1})

    def test_braces_inside_strings(self):
        result, error = self.adapter.extract_json('{"msg": "use { and } carefully"}')
        self.assertEqual(result, {"msg": "use { and } carefully"})

    def test_no_object(self):
        result, error = self.adapter.extract_json("no json here")
        self.assertIsNone(result)
        self.assertIsNotNone(error)


class ConsumeEventsTests(unittest.TestCase):
    def setUp(self):
        self.adapter = load_adapter()
        self.sessions = []

    def consume(self, lines):
        return self.adapter.consume_events(lines, self.sessions.append)

    def test_session_text_and_usage(self):
        lines = [
            event("step_start"),
            event("text", messageID="m1", text="hello"),
            event("step_finish", reason="stop", messageID="m1",
                  tokens={"total": 10, "input": 6, "output": 4, "reasoning": 0}, cost=0.01),
        ]
        session, text, usage = self.consume(lines)
        self.assertEqual(session, "ses_1")
        self.assertEqual(self.sessions, ["ses_1"])
        self.assertEqual(text, "hello")
        self.assertEqual(usage[0]["tokens"]["total"], 10)
        self.assertEqual(usage[0]["cost"], 0.01)

    def test_final_message_wins(self):
        lines = [
            event("text", messageID="m1", text="tool prelude "),
            event("text", messageID="m1", text="more"),
            event("text", messageID="m2", text='{"status": "ready"}'),
        ]
        _, text, _ = self.consume(lines)
        self.assertEqual(text, '{"status": "ready"}')

    def test_usage_aggregates_across_steps(self):
        lines = [
            event("step_finish", tokens={"total": 3, "input": 1, "output": 2, "reasoning": 0}, cost=0.01),
            event("step_finish", tokens={"total": 5, "input": 2, "output": 3, "reasoning": 0}, cost=0.02),
        ]
        _, _, usage = self.consume(lines)
        self.assertEqual(usage[0]["tokens"]["output"], 5)
        self.assertAlmostEqual(usage[0]["cost"], 0.03)

    def test_error_event_raises_despite_zero_exit(self):
        lines = [json.dumps({"type": "error", "sessionID": "ses_1",
                             "error": {"name": "APIError", "data": {"message": "boom"}}})]
        with self.assertRaises(RuntimeError) as ctx:
            self.consume(lines)
        self.assertIn("boom", str(ctx.exception))

    def test_v2_error_event_and_missing_token_total(self):
        err_lines = [json.dumps({
            "type": "error", "sessionID": "ses_2",
            "error": {"type": "provider.auth", "message": "quota exceeded", "status": 403},
        })]
        with self.assertRaises(RuntimeError) as ctx:
            self.consume(err_lines)
        self.assertIn("quota exceeded", str(ctx.exception))

        lines = [
            event("step_start", session="ses_2"),
            event("text", session="ses_2", messageID="m1", text='{"ok": true}'),
            event("step_finish", session="ses_2", reason="stop", messageID="m1",
                  tokens={"input": 100, "output": 10, "reasoning": 25, "cache": {"read": 8, "write": 0}},
                  cost=0.0),
        ]
        _, text, usage = self.consume(lines)
        self.assertEqual(text, '{"ok": true}')
        self.assertEqual(usage[0]["tokens"]["total"], 135)

    def test_garbage_lines_are_skipped(self):
        lines = ["not json", "", event("text", messageID="m1", text="ok")]
        session, text, _ = self.consume(lines)
        self.assertEqual((session, text), ("ses_1", "ok"))


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.adapter = load_adapter()

    def test_forced_keys_and_skill_denied(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = self.adapter.ensure_opencode_config(root, "provider/model")
            config = json.loads(path.read_text())
            self.assertEqual(config["model"], "provider/model")
            self.assertEqual(config["instructions"], [])
            self.assertEqual(config["permission"]["skill"], "deny")
            self.assertEqual(config["permission"]["question"], "deny")

    def test_base_config_merged_under_forced(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            base = root / "base.json"
            base.write_text(json.dumps({"model": "other/model", "provider": {"custom": {}},
                                        "permission": {"skill": "allow"}}))
            os_environ = dict(os.environ)
            os.environ["OPENCODE_ADAPTER_BASE_CONFIG"] = str(base)
            try:
                path = self.adapter.ensure_opencode_config(root, "provider/model")
            finally:
                os.environ.clear()
                os.environ.update(os_environ)
            config = json.loads(path.read_text())
            self.assertEqual(config["provider"], {"custom": {}})
            self.assertEqual(config["model"], "provider/model")
            self.assertEqual(config["permission"]["skill"], "deny")

    def test_child_env_disables_project_and_host_discovery(self):
        os_environ = dict(os.environ)
        os.environ["OPENCODE_API_KEY"] = "should-be-scrubbed"
        try:
            with tempfile.TemporaryDirectory() as temp:
                cfg_path = Path(temp) / ".opencode-home" / "opencode.json"
                env = self.adapter.child_env(cfg_path)
            self.assertNotIn("OPENCODE_API_KEY", env)
            self.assertEqual(env["OPENCODE_CONFIG"], str(cfg_path))
            self.assertEqual(env["OPENCODE_CONFIG_DIR"], str(cfg_path.parent))
            self.assertEqual(env["OPENCODE_DISABLE_PROJECT_CONFIG"], "1")
            self.assertEqual(env["OPENCODE_DISABLE_CLAUDE_CODE_SKILLS"], "1")
        finally:
            os.environ.clear()
            os.environ.update(os_environ)

    def test_v2_argv_and_v1_fallback(self):
        argv_v2 = self.adapter.build_opencode_argv(
            "opencode", "--- plan", "ses_9", "prov/mod", "high", legacy_v1=False)
        self.assertEqual(
            argv_v2,
            ["opencode", "--standalone", "run", "--format", "json", "--auto",
             "-m", "prov/mod#high", "-s", "ses_9", "--", "--- plan"],
        )
        argv_v1 = self.adapter.build_opencode_argv(
            "opencode", "--- plan", "ses_9", "prov/mod", "high", legacy_v1=True)
        self.assertEqual(
            argv_v1,
            ["opencode", "run", "--format", "json", "--pure",
             "-m", "prov/mod", "--variant", "high", "-s", "ses_9", "--", "--- plan"],
        )

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            stub = root / "opencode-v1-stub"
            stub.write_text(
                f"#!{sys.executable}\n"
                "import json, sys\n"
                "if '--standalone' in sys.argv:\n"
                "    sys.stderr.write('Unknown argument: standalone\\n')\n"
                "    sys.exit(1)\n"
                "assert '--pure' in sys.argv\n"
                "print(json.dumps({'type': 'text', 'sessionID': 'ses_v1',\n"
                "                  'part': {'messageID': 'm1', 'text': '{\"status\": \"ready\"}'}}))\n"
            )
            stub.chmod(0o755)
            ws = root / "workspaces" / "planner"
            turn = root / "turns" / "0001"
            ws.mkdir(parents=True)
            turn.mkdir(parents=True)
            payload = {
                "protocol_version": 1, "role": "planner", "cwd": str(ws),
                "prompt": "--- plan", "schema": {"type": "object"},
                "session_id": None, "turn_dir": str(turn),
                "session_file": str(turn / "session.json"), "options": {},
            }
            env = {"PATH": "/usr/bin:/bin", "OPENCODE_ADAPTER_BIN": str(stub)}
            proc = subprocess.run([sys.executable, str(ADAPTER)], input=json.dumps(payload),
                                  capture_output=True, text=True, env=env, timeout=30)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            out = json.loads(proc.stdout)
            self.assertEqual(out["session_id"], "ses_v1")
            self.assertEqual(out["result"]["status"], "ready")


class ProtocolGuardTests(unittest.TestCase):
    def run_adapter(self, payload, args=()):
        return subprocess.run(
            [sys.executable, str(ADAPTER), *args],
            input=payload if isinstance(payload, str) else json.dumps(payload),
            capture_output=True, text=True, timeout=30)

    def test_invalid_json_exits_2(self):
        self.assertEqual(self.run_adapter("not json").returncode, 2)

    def test_wrong_protocol_version_exits_2(self):
        self.assertEqual(self.run_adapter({"protocol_version": 99}).returncode, 2)

    def test_session_checkpoint_mismatch_exits_2(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            session_file = root / "session.json"
            session_file.write_text(json.dumps({"session_id": "ses_aaa"}))
            payload = {"protocol_version": 1, "role": "planner", "cwd": str(root),
                       "prompt": "x", "schema": {}, "session_id": "ses_bbb",
                       "turn_dir": str(root), "session_file": str(session_file),
                       "options": {}}
            # The mismatch check happens before any model call.
            self.assertEqual(self.run_adapter(payload).returncode, 2)

    def test_preflight_runs_probes(self):
        with tempfile.TemporaryDirectory() as temp:
            payload = {"protocol_version": 1, "role": "builder", "cwd": temp,
                       "probes": {"python": [sys.executable, "--version"],
                                  "missing": ["definitely-not-a-real-binary-xyz", "--version"]},
                       "check_workspace": True}
            proc = self.run_adapter(payload, args=("--preflight",))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            checks = json.loads(proc.stdout)
            self.assertEqual(checks["python"]["status"], "pass")
            self.assertEqual(checks["missing"]["status"], "fail")
            self.assertEqual(checks["workspace"]["status"], "pass")


if __name__ == "__main__":
    unittest.main()
