"""Offline unit tests for scripts/dsh_adapter.py (no model calls)."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADAPTER = ROOT / "scripts" / "dsh_adapter.py"


def load_adapter():
    spec = importlib.util.spec_from_file_location("dsh_adapter", ADAPTER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ExtractJsonTests(unittest.TestCase):
    def setUp(self):
        self.adapter = load_adapter()

    def test_plain_object(self):
        result, error = self.adapter.extract_json('{"status": "ready"}')
        self.assertIsNone(error)
        self.assertEqual(result, {"status": "ready"})

    def test_fenced_json(self):
        result, error = self.adapter.extract_json('```json\n{"a": 1}\n```')
        self.assertEqual(result, {"a": 1})

    def test_prose_around_object(self):
        result, _ = self.adapter.extract_json('Here you go: {"a": {"b": 2}} done')
        self.assertEqual(result, {"a": {"b": 2}})

    def test_braces_inside_strings(self):
        result, error = self.adapter.extract_json('{"msg": "use { and } carefully"}')
        self.assertEqual(result, {"msg": "use { and } carefully"})

    def test_no_object(self):
        result, error = self.adapter.extract_json("no json here")
        self.assertIsNone(result)
        self.assertIsNotNone(error)

    def test_unbalanced(self):
        result, error = self.adapter.extract_json('{"a": 1')
        self.assertIsNone(result)


class RenderTaskTests(unittest.TestCase):
    def setUp(self):
        self.adapter = load_adapter()

    def test_never_starts_with_dash(self):
        task = self.adapter.render_task([{"role": "user", "content": "hi"}], {})
        self.assertFalse(task.startswith("-"))

    def test_transcript_order(self):
        turns = [{"role": "user", "content": "one"},
                 {"role": "assistant", "content": "two"},
                 {"role": "user", "content": "three"}]
        task = self.adapter.render_task(turns, {})
        self.assertLess(task.index("one"), task.index("two"))
        self.assertLess(task.index("two"), task.index("three"))


class ProtocolGuardTests(unittest.TestCase):
    def run_adapter(self, payload, extra_env=None):
        env = {"PATH": "/usr/bin:/bin", **(extra_env or {})}
        return subprocess.run(
            [sys.executable, str(ADAPTER)],
            input=payload if isinstance(payload, str) else json.dumps(payload),
            capture_output=True, text=True, env=env, timeout=30)

    def test_invalid_json_exits_2(self):
        self.assertEqual(self.run_adapter("not json").returncode, 2)

    def test_wrong_protocol_version_exits_2(self):
        self.assertEqual(self.run_adapter({"protocol_version": 99}).returncode, 2)

    def test_session_checkpoint_mismatch_exits_2(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            session_file = root / "session.json"
            session_file.write_text(json.dumps({"session_id": "dsh-planner-aaa"}))
            payload = {"protocol_version": 1, "role": "planner", "cwd": str(root),
                       "prompt": "x", "schema": {}, "session_id": "dsh-planner-bbb",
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
            proc = self.run_adapter(payload)
            # run_adapter does not pass --preflight; invoke directly
            proc = subprocess.run([sys.executable, str(ADAPTER), "--preflight"],
                                  input=json.dumps(payload), capture_output=True,
                                  text=True, timeout=30)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            checks = json.loads(proc.stdout)
            self.assertEqual(checks["python"]["status"], "pass")
            self.assertEqual(checks["missing"]["status"], "fail")
            self.assertEqual(checks["workspace"]["status"], "pass")


class ParseEventsTests(unittest.TestCase):
    def setUp(self):
        self.adapter = load_adapter()

    def test_session_final_and_usage(self):
        raw = "\n".join([
            '{"type": "session", "sessionId": "session-abc"}',
            '{"type": "status", "phase": "turn_start", "turn": 1}',
            '{"type": "status", "phase": "step_end", "turn": 1, "step": 1,'
            ' "usage": {"inputTokens": 100, "outputTokens": 5}}',
            '{"type": "text", "text": "partial"}',
            '{"type": "final", "text": "{\\"reply\\": \\"ok\\"}"}',
        ])
        text, session_id, usage = self.adapter.parse_events(raw)
        self.assertEqual(session_id, "session-abc")
        self.assertEqual(text, '{"reply": "ok"}')
        self.assertEqual(usage, {"input_tokens": 100, "output_tokens": 5})

    def test_missing_final_returns_none(self):
        text, session_id, usage = self.adapter.parse_events('{"type": "session", "sessionId": "s"}')
        self.assertIsNone(text)
        self.assertEqual(session_id, "s")
        self.assertEqual(usage, {"input_tokens": 0, "output_tokens": 0})

    def test_garbage_lines_ignored(self):
        raw = "not json\n" + '{"type": "final", "text": "ok"}'
        text, _, _ = self.adapter.parse_events(raw)
        self.assertEqual(text, "ok")


class LegacyCliAndCredentialsTests(unittest.TestCase):
    def test_legacy_cli_without_json_flag_falls_back_and_cleans_creds_link(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            fake_host_dsh = root / "host-dsh"
            fake_host_dsh.mkdir()
            (fake_host_dsh / ".credentials.yaml").write_text("version: 1\n")
            stub = root / "dsh-legacy"
            stub.write_text(
                f"#!{sys.executable}\n"
                "import os, pathlib, sys\n"
                "assert (pathlib.Path(os.environ['DSH_HOME']) / '.credentials.yaml').is_symlink()\n"
                "if '--json' in sys.argv:\n"
                "    sys.stderr.write(\"error: unknown option '--json'\\n\")\n"
                "    sys.exit(1)\n"
                "print('{\"status\": \"ready\", \"summary\": \"ok\", \"artifacts\": [], \"limitations\": []}')\n"
            )
            stub.chmod(0o755)
            ws = root / "run/workspaces/planner"
            turn = root / "run/turns/0001"
            ws.mkdir(parents=True)
            turn.mkdir(parents=True)
            payload = {
                "protocol_version": 1, "role": "planner", "cwd": str(ws),
                "prompt": "plan", "schema": {"type": "object"},
                "session_id": None, "turn_dir": str(turn),
                "session_file": str(turn / "session.json"), "options": {},
            }
            env = {"PATH": "/usr/bin:/bin", "DSH_HOME": str(fake_host_dsh), "DSH_ADAPTER_BIN": str(stub)}
            proc = subprocess.run([sys.executable, str(ADAPTER)], input=json.dumps(payload),
                                  capture_output=True, text=True, env=env, timeout=30)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            out = json.loads(proc.stdout)
            self.assertEqual(out["result"]["status"], "ready")
            self.assertFalse((root / "run/.dsh-home/.credentials.yaml").exists())


if __name__ == "__main__":
    unittest.main()
