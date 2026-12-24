"""Offline unit tests for scripts/claude_adapter.py (no model calls)."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADAPTER = ROOT / "scripts" / "claude_adapter.py"


def load_adapter():
    spec = importlib.util.spec_from_file_location("claude_adapter", ADAPTER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def result_payload(**overrides):
    payload = {"type": "result", "subtype": "success", "is_error": False,
               "result": '{"status": "ready"}', "session_id": "sess-1",
               "total_cost_usd": 0.01, "num_turns": 3,
               "modelUsage": {"claude-sonnet-5-5": {"costUSD": 0.01, "usage": {"input_tokens": 1}}}}
    payload.update(overrides)
    return payload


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
        result, _ = self.adapter.extract_json('{"msg": "use { and } carefully"}')
        self.assertEqual(result, {"msg": "use { and } carefully"})

    def test_no_object(self):
        result, error = self.adapter.extract_json("no json here")
        self.assertIsNone(result)
        self.assertIsNotNone(error)


class ParseResultTests(unittest.TestCase):
    def setUp(self):
        self.adapter = load_adapter()

    def test_success(self):
        session, text, usage = self.adapter.parse_result(result_payload())
        self.assertEqual(session, "sess-1")
        self.assertEqual(text, '{"status": "ready"}')
        self.assertEqual(usage[0]["cost_usd"], 0.01)
        self.assertEqual(usage[0]["model"], "claude-sonnet-5-5")

    def test_is_error_raises(self):
        with self.assertRaises(RuntimeError):
            self.adapter.parse_result(result_payload(is_error=True, result="boom"))

    def test_api_error_status_preserved_for_transient_classification(self):
        with self.assertRaises(RuntimeError) as err_400:
            self.adapter.parse_result(
                result_payload(is_error=True, api_error_status=400, result="invalid stream parameter"))
        self.assertFalse(self.adapter.classify_transient(str(err_400.exception)))
        with self.assertRaises(RuntimeError) as err_529:
            self.adapter.parse_result(
                result_payload(is_error=True, api_error_status=529, result="service busy"))
        self.assertTrue(self.adapter.classify_transient(str(err_529.exception)))

    def test_non_success_subtype_raises(self):
        with self.assertRaises(RuntimeError):
            self.adapter.parse_result(result_payload(subtype="error_max_turns"))

    def test_missing_session_raises(self):
        with self.assertRaises(RuntimeError):
            self.adapter.parse_result(result_payload(session_id=None))

    def test_wrong_shape_raises(self):
        with self.assertRaises(RuntimeError):
            self.adapter.parse_result({"type": "summary"})

    def test_empty_model_usage_gives_empty_records(self):
        _, _, usage = self.adapter.parse_result(result_payload(modelUsage={}))
        self.assertEqual(usage, [])


class ChildEnvTests(unittest.TestCase):
    def setUp(self):
        self.adapter = load_adapter()
        self.original = dict(os.environ)

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self.original)

    def test_scrubs_and_pins(self):
        os.environ.clear()
        os.environ.update({"ANTHROPIC_API_KEY": "sk-test-key", "ANTHROPIC_AUTH_TOKEN": "stale",
                           "CLAUDECODE": "1", "CLAUDE_CONFIG_DIR": "/elsewhere",
                           "PATH": "/usr/bin"})
        with tempfile.TemporaryDirectory() as temp:
            env = self.adapter.child_env(Path(temp) / "home")
        self.assertEqual(env["ANTHROPIC_API_KEY"], "sk-test-key")
        self.assertNotIn("ANTHROPIC_AUTH_TOKEN", env)
        self.assertNotIn("CLAUDECODE", env)
        self.assertNotIn("ANTHROPIC_BASE_URL", env)
        self.assertEqual(env["CLAUDE_CONFIG_DIR"], str(Path(temp) / "home"))
        self.assertEqual(env["PATH"], "/usr/bin")

    def test_optional_base_url_override(self):
        os.environ.clear()
        os.environ.update({"ANTHROPIC_API_KEY": "sk-test-key",
                           "CLAUDE_ADAPTER_BASE_URL": "https://api.example.test",
                           "PATH": "/usr/bin"})
        with tempfile.TemporaryDirectory() as temp:
            env = self.adapter.child_env(Path(temp) / "home")
        self.assertEqual(env["ANTHROPIC_BASE_URL"], "https://api.example.test")

    def test_load_api_key_from_file(self):
        with tempfile.TemporaryDirectory() as temp:
            env_file = Path(temp) / ".env"
            env_file.write_text('OTHER=1\nANTHROPIC_API_KEY="sk-file-key"\n')
            env = {}
            self.adapter.load_api_key(env, env_file=env_file)
            self.assertEqual(env["ANTHROPIC_API_KEY"], "sk-file-key")
            # Existing values win over the file.
            env2 = {"ANTHROPIC_API_KEY": "sk-env-key"}
            self.adapter.load_api_key(env2, env_file=env_file)
            self.assertEqual(env2["ANTHROPIC_API_KEY"], "sk-env-key")

    def test_missing_key_raises(self):
        os.environ.clear()
        os.environ.update({"PATH": "/usr/bin"})
        original_root = self.adapter.REPO_ROOT
        self.adapter.REPO_ROOT = Path("/nonexistent-repo-root")
        try:
            with tempfile.TemporaryDirectory() as temp:
                with self.assertRaises(RuntimeError):
                    self.adapter.child_env(Path(temp) / "home")
        finally:
            self.adapter.REPO_ROOT = original_root

    def test_oauth_token_preserved_when_api_key_absent(self):
        os.environ.clear()
        os.environ.update({"CLAUDE_CODE_OAUTH_TOKEN": "sk-ant-oat01-test", "PATH": "/usr/bin"})
        with tempfile.TemporaryDirectory() as temp:
            env = self.adapter.child_env(Path(temp) / "home")
        self.assertEqual(env["CLAUDE_CODE_OAUTH_TOKEN"], "sk-ant-oat01-test")
        self.assertNotIn("ANTHROPIC_API_KEY", env)


class ProtocolGuardTests(unittest.TestCase):
    def run_adapter(self, payload, args=()):
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin")}
        return subprocess.run(
            [sys.executable, str(ADAPTER), *args],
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
            session_file.write_text(json.dumps({"session_id": "sess-aaa"}))
            payload = {"protocol_version": 1, "role": "planner", "cwd": str(root),
                       "prompt": "x", "schema": {}, "session_id": "sess-bbb",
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


STUB_CLAUDE = r"""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
marker = Path(os.environ["STUB_MARKER"])
count = int(marker.read_text()) if marker.exists() else 0
marker.write_text(str(count + 1))
prompt_stdin = sys.stdin.read()
with open(os.environ["STUB_ARGV_LOG"], "a") as log:
    log.write(json.dumps({"argv": sys.argv[1:], "stdin": prompt_stdin}) + "\n")
mode = os.environ.get("STUB_MODE", "ok")
init = {"type": "system", "subtype": "init", "session_id": "sess-stub", "skills": []}
if mode == "flaky524" and count == 0:
    print(json.dumps(init))
    print(json.dumps({"type": "assistant", "message": {"content": [
        {"type": "text", "text": "API Error: 524 origin timeout"}]}}))
    sys.stdout.flush()
    sys.exit(1)
if mode == "authfail":
    print(json.dumps({"type": "assistant", "message": {"content": [
        {"type": "text", "text": "API Error: 401 unauthorized"}]}}))
    sys.stdout.flush()
    sys.exit(1)
result = {"type": "result", "subtype": "success", "is_error": False,
          "result": "{\"status\": \"ready\", \"summary\": \"s\", \"artifacts\": [], \"limitations\": []}",
          "session_id": "sess-stub", "total_cost_usd": 0.001, "num_turns": 1,
          "modelUsage": {"claude-sonnet-5-5": {"costUSD": 0.001, "input_tokens": 1}}}
print(json.dumps(init))
print(json.dumps(result))
"""


class StreamInvokeTests(unittest.TestCase):
    """End-to-end adapter runs against a stub claude binary (no model calls)."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.workspace = root / "workspaces" / "planner"
        self.workspace.mkdir(parents=True)
        self.turn_dir = root / "turns" / "0001-planner-r000"
        self.turn_dir.mkdir(parents=True)
        self.stub = root / "stub_claude.py"
        self.stub.write_text(STUB_CLAUDE)
        self.marker = root / "marker"
        self.argv_log = root / "argv.log"
        self.payload = {"protocol_version": 1, "role": "planner", "cwd": str(self.workspace),
                        "prompt": "plan things", "schema": {"type": "object"},
                        "session_id": None, "turn_dir": str(self.turn_dir),
                        "session_file": str(self.turn_dir / "session.json"), "options": {}}

    def tearDown(self):
        self.temp.cleanup()

    def run_adapter(self, mode):
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
               "ANTHROPIC_API_KEY": "sk-test", "CLAUDE_ADAPTER_BIN": sys.executable,
               "CLAUDE_ADAPTER_BACKOFF": "0", "STUB_MARKER": str(self.marker),
               "STUB_ARGV_LOG": str(self.argv_log), "STUB_MODE": mode,
               "HOME": self.temp.name}
        # The stub is the "binary": CLAUDE_ADAPTER_BIN is python3, so prepend the
        # stub path through a shim argv by pointing BIN at a wrapper.
        wrapper = Path(self.temp.name) / "claude-stub"
        wrapper.write_text(f"#!/bin/sh\nexec {sys.executable} {self.stub} \"$@\"\n")
        wrapper.chmod(0o755)
        env["CLAUDE_ADAPTER_BIN"] = str(wrapper)
        return subprocess.run([sys.executable, str(ADAPTER)],
                              input=json.dumps(self.payload), capture_output=True, text=True,
                              env=env, timeout=60)

    def test_stream_success(self):
        proc = self.run_adapter("ok")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        response = json.loads(proc.stdout)
        self.assertEqual(response["session_id"], "sess-stub")
        self.assertEqual(response["result"]["status"], "ready")
        self.assertEqual(response["usage"][0]["cost_usd"], 0.001)
        checkpoint = json.loads((self.turn_dir / "session.json").read_text())
        self.assertEqual(checkpoint["session_id"], "sess-stub")
        stream = (self.turn_dir / "claude-stream.jsonl").read_text()
        self.assertIn('"system"', stream)
        self.assertIn('"result"', stream)

    def test_transient_524_retried_with_resume(self):
        proc = self.run_adapter("flaky524")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.marker.read_text(), "2")
        records = [json.loads(line) for line in self.argv_log.read_text().splitlines()]
        invocations = [row["argv"] for row in records]
        self.assertEqual(len(invocations), 2)
        self.assertNotIn("-r", invocations[0])
        self.assertIn("--bare", invocations[0])
        self.assertIn("plan things", records[0]["stdin"])
        self.assertEqual(invocations[1][invocations[1].index("-r") + 1], "sess-stub")
        self.assertIn("transient", proc.stderr)
        stream = (self.turn_dir / "claude-stream.jsonl").read_text()
        self.assertIn("API Error: 524", stream)

    def test_leading_dash_prompt_and_oauth_safe_mode(self):
        self.payload["prompt"] = "--- leading dash prompt"
        wrapper = Path(self.temp.name) / "claude-stub"
        wrapper.write_text(f"#!/bin/sh\nexec {sys.executable} {self.stub} \"$@\"\n")
        wrapper.chmod(0o755)
        fake_home = Path(self.temp.name) / "fake-user-home"
        (fake_home / ".claude").mkdir(parents=True)
        (fake_home / ".claude" / ".credentials.json").write_text('{"claudeAiOauth":{}}')
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
               "CLAUDE_ADAPTER_BIN": str(wrapper), "CLAUDE_ADAPTER_BACKOFF": "0",
               "STUB_MARKER": str(self.marker), "STUB_ARGV_LOG": str(self.argv_log),
               "STUB_MODE": "ok", "HOME": str(fake_home)}
        proc = subprocess.run([sys.executable, str(ADAPTER)],
                              input=json.dumps(self.payload), capture_output=True, text=True,
                              env=env, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        record = json.loads(self.argv_log.read_text().splitlines()[0])
        self.assertIn("--safe-mode", record["argv"])
        self.assertNotIn("--bare", record["argv"])
        self.assertTrue(record["stdin"].startswith("--- leading dash prompt"))
        self.assertFalse((Path(self.temp.name) / ".claude-home" / ".credentials.json").exists())

    def test_fatal_401_not_retried(self):
        proc = self.run_adapter("authfail")
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(self.marker.read_text(), "1")


class ClassifyTransientTests(unittest.TestCase):
    def setUp(self):
        self.adapter = load_adapter()

    def test_edge_5xx_and_overload_are_transient(self):
        for detail in ("API Error: 524 origin timeout", "API Error: 529 overloaded",
                       "API Error: 429 rate limited", "connection reset by peer",
                       "claude exited 1 without a result: "):
            self.assertTrue(self.adapter.classify_transient(detail), detail)

    def test_client_errors_are_fatal(self):
        for detail in ("API Error: 401 unauthorized", "API Error: 403 forbidden",
                       "API Error: 400 invalid request"):
            self.assertFalse(self.adapter.classify_transient(detail), detail)


class BackoffTests(unittest.TestCase):
    def setUp(self):
        self.adapter = load_adapter()
        self.original = os.environ.pop("CLAUDE_ADAPTER_BACKOFF", None)

    def tearDown(self):
        if self.original is not None:
            os.environ["CLAUDE_ADAPTER_BACKOFF"] = self.original

    def test_default_schedule(self):
        self.assertEqual(self.adapter.backoff_seconds(2), 30.0)
        self.assertEqual(self.adapter.backoff_seconds(3), 60.0)
        self.assertEqual(self.adapter.backoff_seconds(4), 120.0)
        self.assertEqual(self.adapter.backoff_seconds(99), 120.0)

    def test_retry_after_raises_floor(self):
        detail = 'API Error: 524 {"retry_after":120,"error_code":524}'
        self.assertEqual(self.adapter.backoff_seconds(2, detail), 120.0)
        detail_small = 'API Error: 529 {"retry_after":5}'
        self.assertEqual(self.adapter.backoff_seconds(4, detail_small), 120.0)

    def test_retry_after_capped(self):
        detail = 'API Error: 524 {"retry_after":99999}'
        self.assertEqual(self.adapter.backoff_seconds(2, detail), 600.0)


if __name__ == "__main__":
    unittest.main()
