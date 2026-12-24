"""Offline unit tests for scripts/antigravity_adapter.py (no model calls)."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADAPTER = ROOT / "scripts" / "antigravity_adapter.py"


def load_adapter():
    spec = importlib.util.spec_from_file_location("antigravity_adapter", ADAPTER)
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
        result, _ = self.adapter.extract_json('```json\n{"a": 1}\n```')
        self.assertEqual(result, {"a": 1})

    def test_no_object(self):
        result, error = self.adapter.extract_json("no json here")
        self.assertIsNone(result)
        self.assertIsNotNone(error)


class ClassifyTransientTests(unittest.TestCase):
    def setUp(self):
        self.adapter = load_adapter()

    def test_edge_and_overload_are_transient(self):
        for detail in ("503 unavailable", "429 rate limited", "connection reset by peer",
                       "proxyconnect tcp: EOF", "agy exited 1 without a result: ",
                       "context deadline exceeded"):
            self.assertTrue(self.adapter.classify_transient(detail), detail)

    def test_client_errors_are_fatal(self):
        for detail in ("401 authentication required", "403 permission denied",
                       "400 invalid argument"):
            self.assertFalse(self.adapter.classify_transient(detail), detail)


class ScrubbedEnvTests(unittest.TestCase):
    def setUp(self):
        self.adapter = load_adapter()
        self.original = dict(os.environ)

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self.original)

    def test_scrubs_provider_redirects_without_forcing_proxy(self):
        os.environ.clear()
        os.environ.update({"PATH": "/usr/bin", "GEMINI_API_KEY": "leak-risk",
                           "GOOGLE_GEMINI_BASE_URL": "https://evil.example",
                           "AGY_ADC_AUTH": "true"})
        env = self.adapter.scrubbed_env()
        self.assertNotIn("GEMINI_API_KEY", env)
        self.assertNotIn("GOOGLE_GEMINI_BASE_URL", env)
        self.assertNotIn("AGY_ADC_AUTH", env)
        self.assertNotIn("HTTPS_PROXY", env)
        self.assertEqual(env["PATH"], "/usr/bin")

    def test_optional_proxy_injection(self):
        os.environ.clear()
        os.environ.update({"PATH": "/usr/bin", "AGY_ADAPTER_PROXY": "http://127.0.0.1:7890"})
        env = self.adapter.scrubbed_env()
        self.assertEqual(env["HTTPS_PROXY"], "http://127.0.0.1:7890")

    def test_existing_proxy_wins(self):
        os.environ.clear()
        os.environ.update({"PATH": "/usr/bin", "HTTPS_PROXY": "http://127.0.0.1:9999"})
        env = self.adapter.scrubbed_env()
        self.assertEqual(env["HTTPS_PROXY"], "http://127.0.0.1:9999")

    def test_proxy_injection_can_be_disabled(self):
        os.environ.clear()
        os.environ.update({"PATH": "/usr/bin", "AGY_ADAPTER_PROXY": ""})
        env = self.adapter.scrubbed_env()
        self.assertNotIn("HTTPS_PROXY", env)


class BackoffTests(unittest.TestCase):
    def setUp(self):
        self.adapter = load_adapter()
        self.original = os.environ.pop("AGY_ADAPTER_BACKOFF", None)

    def tearDown(self):
        if self.original is not None:
            os.environ["AGY_ADAPTER_BACKOFF"] = self.original

    def test_default_schedule(self):
        self.assertEqual(self.adapter.backoff_seconds(2), 30.0)
        self.assertEqual(self.adapter.backoff_seconds(4), 120.0)
        self.assertEqual(self.adapter.backoff_seconds(99), 120.0)

    def test_retry_after_raises_floor_and_caps(self):
        self.assertEqual(self.adapter.backoff_seconds(2, '{"retry_after":120}'), 120.0)
        self.assertEqual(self.adapter.backoff_seconds(2, '{"retry_after":99999}'), 600.0)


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
            session_file.write_text(json.dumps({"session_id": "conv-aaa"}))
            payload = {"protocol_version": 1, "role": "planner", "cwd": str(root),
                       "prompt": "x", "schema": {}, "session_id": "conv-bbb",
                       "turn_dir": str(root), "session_file": str(session_file),
                       "options": {}}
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


STUB_AGY = r"""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
marker = Path(os.environ["STUB_MARKER"])
count = int(marker.read_text()) if marker.exists() else 0
marker.write_text(str(count + 1))
with open(os.environ["STUB_ARGV_LOG"], "a") as log:
    log.write(json.dumps(sys.argv[1:]) + "\n")
mode = os.environ.get("STUB_MODE", "ok")
init = {"event": "init", "conversation_id": "conv-stub",
        "init": {"cwd": os.getcwd(), "tools": ["run_command"], "permission_mode": "always-proceed"}}
if mode == "flaky" and count == 0:
    print(json.dumps(init))
    sys.stdout.flush()
    sys.exit(1)
if mode == "authfail":
    print(json.dumps(init))
    print(json.dumps({"event": "result", "result": {
        "conversation_id": "conv-stub", "status": "ERROR", "response": "",
        "error": "401 authentication required", "duration_seconds": 0, "num_turns": 0,
        "usage": {"input_tokens": 0, "output_tokens": 0}}}))
    sys.stdout.flush()
    sys.exit(1)
if mode == "endfail":
    print(json.dumps(init))
    print(json.dumps({"event": "result", "result": {
        "conversation_id": "conv-stub", "status": "ERROR",
        "response": "```json\n{\"status\": \"ready\"}\n```\n",
        "structured_output": {"status": "ready", "summary": "s", "artifacts": [], "limitations": []},
        "error": "API error (attempt 1): UNAVAILABLE (code 503): The service is currently unavailable.",
        "duration_seconds": 1.0, "num_turns": 3,
        "usage": {"input_tokens": 10, "output_tokens": 5, "thinking_tokens": 2,
                  "cache_read_tokens": 0, "total_tokens": 15}}}))
    sys.stdout.flush()
    sys.exit(1)
result = {"event": "result", "result": {
    "conversation_id": "conv-stub", "status": "SUCCESS",
    "response": "{\"status\": \"ready\"}\n",
    "structured_output": {"status": "ready", "summary": "s", "artifacts": [], "limitations": []},
    "duration_seconds": 1.0, "num_turns": 1,
    "usage": {"input_tokens": 10, "output_tokens": 5, "thinking_tokens": 2,
              "cache_read_tokens": 0, "total_tokens": 15}}}
print(json.dumps(init))
print(json.dumps(result))
"""


class StreamInvokeTests(unittest.TestCase):
    """End-to-end adapter runs against a stub agy binary (no model calls)."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.workspace = root / "workspaces" / "planner"
        self.workspace.mkdir(parents=True)
        self.turn_dir = root / "turns" / "0001-planner-r000"
        self.turn_dir.mkdir(parents=True)
        self.stub = root / "stub_agy.py"
        self.stub.write_text(STUB_AGY)
        self.marker = root / "marker"
        self.argv_log = root / "argv.log"
        self.payload = {"protocol_version": 1, "role": "planner", "cwd": str(self.workspace),
                        "prompt": "plan things", "schema": {"type": "object"},
                        "session_id": None, "turn_dir": str(self.turn_dir),
                        "session_file": str(self.turn_dir / "session.json"), "options": {}}

    def tearDown(self):
        self.temp.cleanup()

    def run_adapter(self, mode):
        wrapper = Path(self.temp.name) / "agy-stub"
        wrapper.write_text(f"#!/bin/sh\nexec {sys.executable} {self.stub} \"$@\"\n")
        wrapper.chmod(0o755)
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
               "AGY_ADAPTER_BIN": str(wrapper), "AGY_ADAPTER_BACKOFF": "0",
               "AGY_ADAPTER_PROXY": "", "STUB_MARKER": str(self.marker),
               "STUB_ARGV_LOG": str(self.argv_log), "STUB_MODE": mode,
               "HOME": self.temp.name}
        return subprocess.run([sys.executable, str(ADAPTER)],
                              input=json.dumps(self.payload), capture_output=True, text=True,
                              env=env, timeout=60)

    def test_stream_success(self):
        proc = self.run_adapter("ok")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        response = json.loads(proc.stdout)
        self.assertEqual(response["session_id"], "conv-stub")
        self.assertEqual(response["result"]["status"], "ready")
        self.assertEqual(response["usage"][0]["usage"]["total_tokens"], 15)
        checkpoint = json.loads((self.turn_dir / "session.json").read_text())
        self.assertEqual(checkpoint["session_id"], "conv-stub")
        stream = (self.turn_dir / "agy-stream.jsonl").read_text()
        self.assertIn('"event": "init"', stream)
        self.assertIn('"event": "result"', stream)

    def test_model_flag_precedes_print(self):
        proc = self.run_adapter("ok")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        argv = json.loads(self.argv_log.read_text().splitlines()[0])
        self.assertLess(argv.index("--model"), argv.index("-p"))
        self.assertEqual(argv[argv.index("--model") + 1],
                         load_adapter().DEFAULT_MODEL)
        schema_path = Path(argv[argv.index("--json-schema") + 1])
        self.assertTrue(schema_path.is_file())

    def test_transient_retried_with_resume(self):
        proc = self.run_adapter("flaky")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.marker.read_text(), "2")
        invocations = [json.loads(line) for line in self.argv_log.read_text().splitlines()]
        self.assertEqual(len(invocations), 2)
        self.assertNotIn("--conversation", invocations[0])
        self.assertEqual(
            invocations[1][invocations[1].index("--conversation") + 1], "conv-stub")

    def test_fatal_401_not_retried(self):
        proc = self.run_adapter("authfail")
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(self.marker.read_text(), "1")

    def test_error_status_with_structured_output_is_salvaged(self):
        proc = self.run_adapter("endfail")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        response = json.loads(proc.stdout)
        self.assertEqual(response["result"]["status"], "ready")
        self.assertEqual(response["session_id"], "conv-stub")
        self.assertEqual(self.marker.read_text(), "1")


if __name__ == "__main__":
    unittest.main()
