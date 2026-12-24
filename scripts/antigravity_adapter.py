#!/usr/bin/env python3
"""Antigravity CLI (agy) adapter for the benchmark construction pipeline.

Implements the pipeline's CommandBackend protocol (protocol_version 1) on top of
`agy -p --output-format stream-json`:

- Reads one JSON request on stdin: role, cwd, prompt, schema, session_id,
  turn_dir, session_file, model, reasoning_effort, options.
- Prints exactly one JSON object on stdout: {"session_id", "result", "usage"}.
  The pipeline redirects stdout to turn_dir/stdout.jsonl and parses the whole
  file, so nothing else may be printed to stdout.
- Session continuity: agy conversations via `--conversation ID`. The session
  checkpoint is written atomically as soon as the stream's init event reports
  the conversation id, so an interrupted turn keeps its identity for the retry.
- Structured output: the pipeline schema is handed to agy's native
  --json-schema enforcement (written to turn_dir/agy-schema.json); the terminal
  result event carries `structured_output`. If the CLI omits it, the adapter
  falls back to extracting the first balanced JSON object from `response`.
- Streaming and retries: the event stream is teed to turn_dir/agy-stream.jsonl
  for forensics. Infrastructure failures (5xx, 429, connection resets, proxy
  deaths, or the CLI exiting nonzero without a result event) are retried up to
  AGY_ADAPTER_ATTEMPTS times with backoff; when a conversation id is already
  known the retry resumes it with a continuation instruction instead of
  starting over. Client-side 4xx (except 429) are fatal.

Model pinning: request.model (from the pipeline config, or the per-role
"options" override) is passed as `--model`; when null the adapter falls back
to DEFAULT_MODEL below. Antigravity exposes reasoning effort inside the model
slug (e.g. gemini-4-carbon-high); request.reasoning_effort, when set, is also
passed through as --effort. Note agy 1.3.x misroutes some models when --model
comes after -p, so --model always precedes -p here.

Network: existing HTTP(S)_PROXY variables pass through unchanged. On hosts that
require an explicit proxy not present in the environment, set AGY_ADAPTER_PROXY
(for example http://127.0.0.1:7890); default is empty (direct / host network).

Isolation: the child runs with --disable-slash-commands (no slash command or
skill expansion; the with-condition reads the copied BenchSage skill library as
plain files under inputs/skills). GEMINI_*/GOOGLE_* /AGY_* variables are
scrubbed from the child environment so a stray GEMINI_API_KEY or
GOOGLE_GEMINI_BASE_URL cannot silently reroute model traffic off the
subscription account. User-level settings under ~/.gemini/antigravity-cli are
shared with the host — the CLI offers no supported way to relocate them while
reusing the cached account credentials; keep that in mind when interpreting
isolation receipts (command adapters certify far less than isolated Codex).

Environment:
  AGY_ADAPTER_BIN      override for the agy executable (default: agy on PATH)
  AGY_ADAPTER_PROXY    optional proxy injected when the environment has none
                       (default: empty; e.g. http://127.0.0.1:7890)
  AGY_ADAPTER_ATTEMPTS transient-failure attempts per turn (default: 8)
  AGY_ADAPTER_BACKOFF  comma-separated base backoff seconds (default: 30,60,120)
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

DEFAULT_MODEL = "gemini-4-carbon-high"
DEFAULT_PROXY = ""

TRANSIENT_ATTEMPTS = int(os.environ.get("AGY_ADAPTER_ATTEMPTS", "8"))

CONTINUATION_INSTRUCTION = (
    "The previous attempt was cut off by an infrastructure error ({detail}). "
    "Continue the task from where it stopped; do not redo completed work. "
    "Your final message must still satisfy the JSON schema given earlier."
)


def backoff_seconds(attempt, detail=None):
    """Delay before retry `attempt` (2-based); AGY_ADAPTER_BACKOFF overrides."""
    schedule = os.environ.get("AGY_ADAPTER_BACKOFF", "30,60,120")
    try:
        values = [max(0.0, float(piece)) for piece in schedule.split(",") if piece.strip()]
    except ValueError:
        values = [30.0, 60.0, 120.0]
    if not values:
        values = [30.0, 60.0, 120.0]
    base = values[min(attempt - 2, len(values) - 1)]
    if detail:
        match = re.search(r'"retry_after":\s*(\d+)', str(detail))
        if match:
            base = max(base, min(float(match.group(1)), 600.0))
    return base


def atomic_write_text(path: Path, text: str):
    path = Path(path)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def extract_json(text: str):
    """Return (parsed_object, error). Extract the first balanced JSON object."""
    candidate = (text or "").strip()
    fence = re.search(r"```(?:json)?\s*(\{.*)", candidate, re.DOTALL)
    if fence:
        candidate = fence.group(1)
    start = candidate.find("{")
    if start < 0:
        return None, "no JSON object found"
    depth = 0
    in_string = False
    escape = False
    for index in range(start, len(candidate)):
        char = candidate[index]
        if in_string:
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(candidate[start:index + 1]), None
                except ValueError as error:
                    return None, str(error)
    return None, "unbalanced braces"


def classify_transient(detail):
    """Infrastructure/edge failures are worth retrying; client 4xx are not."""
    text = str(detail).lower()
    if re.search(r"\b4\d\d\b", text) and "429" not in text:
        return False
    return any(token in text for token in (
        "5", "429", "overloaded", "timeout", "timed out", "deadline",
        "connection", "econnreset", "socket", "stream", "unavailable",
        "exited", "without a result", "proxy", "EOF"))


def scrubbed_env():
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("GEMINI_", "GOOGLE_", "AGY_"))}
    # Agent-run python must not drop __pycache__/*.pyc inside the frozen
    # inputs tree (skills), or the integrity check fails the run.
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proxy = os.environ.get("AGY_ADAPTER_PROXY", DEFAULT_PROXY)
    if proxy and not any(env.get(key) for key in
                         ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy")):
        env["HTTPS_PROXY"] = env["HTTP_PROXY"] = env["ALL_PROXY"] = proxy
        env["NO_PROXY"] = "localhost,127.0.0.1"
    return env


def usage_records(envelope, model):
    usage = envelope.get("usage") or {}
    return [{"framework": "antigravity-cli", "model": model,
             "usage": usage, "num_turns": envelope.get("num_turns")}]


def invoke_agy(prompt: str, cwd: Path, session_id, model: str, effort,
               turn_dir: Path, session_file: Path, schema_path: Path):
    """Run one `agy -p` turn over stream-json.

    Returns (status, conversation_id, result_object, usage, detail) with status
    in {"ok", "transient", "fatal"}. The raw event stream is appended to
    turn_dir/agy-stream.jsonl; the session checkpoint is written as soon as the
    init event arrives so an interrupted turn keeps its identity.
    """
    # --model must precede -p: agy 1.3.x silently falls back to the default
    # model for some flag orders.
    argv = [os.environ.get("AGY_ADAPTER_BIN", "agy"),
            "--model", model,
            "--output-format", "stream-json",
            "--json-schema", str(schema_path),
            "--disable-slash-commands",
            "--dangerously-skip-permissions",
            "--print-timeout", "0"]
    if effort:
        argv += ["--effort", str(effort)]
    if session_id:
        argv += ["--conversation", session_id]
    argv += ["-p", prompt]
    stderr_log = Path(turn_dir) / "agy-stderr.log"
    with stderr_log.open("ab") as err_sink:
        proc = subprocess.Popen(argv, cwd=cwd, env=scrubbed_env(), stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=err_sink, text=True)
        result_payload = None
        stream_log = Path(turn_dir) / "agy-stream.jsonl"
        with stream_log.open("a", encoding="utf-8") as log:
            for line in proc.stdout:
                log.write(line)
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if event.get("event") == "init":
                    observed = event.get("conversation_id")
                    if observed and observed != session_id:
                        if session_id:
                            proc.kill()
                            return "fatal", session_id, None, [], \
                                f"agy init reported a different conversation: {observed}"
                        session_id = observed
                        atomic_write_text(session_file, json.dumps({"session_id": session_id}))
                elif event.get("event") == "result":
                    result_payload = event.get("result") or {}
        code = proc.wait()
    stderr_tail = ""
    if stderr_log.is_file():
        with stderr_log.open("rb") as stream:
            stream.seek(0, 2)
            size = stream.tell()
            stream.seek(max(0, size - 2000))
            stderr_tail = stream.read().decode("utf-8", "replace")
    if result_payload:
        status = result_payload.get("status")
        structured = result_payload.get("structured_output")
        if status == "SUCCESS" or isinstance(structured, dict):
            # agy can end a fully completed turn with status ERROR when a trailing
            # bookkeeping API call fails (observed: 503 UNAVAILABLE after the
            # structured output was emitted). Salvage the finished output; the
            # pipeline still validates it against the role contract.
            result = structured
            if not isinstance(result, dict):
                result, error = extract_json(result_payload.get("response"))
                if result is None:
                    return "fatal", session_id, None, usage_records(result_payload, model), \
                        f"no structured output: {error}"
            if status != "SUCCESS":
                sys.stderr.write(
                    f"agy_adapter: salvaged completed output despite status {status}:"
                    f" {str(result_payload.get('error'))[:200]}\n")
            return "ok", result_payload.get("conversation_id") or session_id, result, \
                usage_records(result_payload, model), None
        detail = result_payload.get("error") or f"agy reported status {status}"
        status_class = "transient" if classify_transient(detail) else "fatal"
        return status_class, result_payload.get("conversation_id") or session_id, None, \
            usage_records(result_payload, model), detail
    detail = f"agy exited {code} without a result: {stderr_tail[-500:]}"
    status_class = "fatal" if re.search(r"\b4\d\d\b", stderr_tail) and "429" not in stderr_tail \
        else "transient"
    return status_class, session_id, None, [], detail


def invoke_with_retries(message: str, cwd: Path, session_id, model: str, effort,
                        turn_dir: Path, session_file: Path, schema_path: Path):
    """Retry infrastructure failures, resuming the same conversation when known."""
    detail = None
    for attempt in range(1, TRANSIENT_ATTEMPTS + 1):
        if attempt > 1:
            time.sleep(backoff_seconds(attempt, detail))
        outgoing = CONTINUATION_INSTRUCTION.format(detail=str(detail)[:300]) \
            if attempt > 1 and session_id else message
        status, session_id, result, usage, detail = invoke_agy(
            outgoing, cwd, session_id, model, effort, turn_dir, session_file, schema_path)
        sys.stderr.write(f"agy_adapter: attempt {attempt}/{TRANSIENT_ATTEMPTS}: {status}"
                         + (f" ({str(detail)[:300]})" if status != "ok" and detail else "") + "\n")
        if status == "ok":
            return session_id, result, usage
        if status == "fatal":
            raise RuntimeError(detail)
    raise RuntimeError(
        f"transient failure persisted across {TRANSIENT_ATTEMPTS} attempts: {str(detail)[:500]}")


def preflight_main():
    """Operator-side probe runner for the pipeline's preflight_command hook."""
    import shutil
    payload = json.load(sys.stdin)
    if payload.get("protocol_version") != 1:
        sys.stderr.write("agy_adapter: unsupported preflight protocol_version\n")
        return 2
    cwd = Path(payload["cwd"])
    cwd.mkdir(parents=True, exist_ok=True)
    env = scrubbed_env()
    checks = {}
    for name, argv in payload.get("probes", {}).items():
        argv[0] = shutil.which(argv[0]) or argv[0]
        if not shutil.which(argv[0]):
            checks[name] = {"status": "fail", "reason": "executable not found", "executable": None}
            continue
        try:
            proc = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, timeout=10)
            checks[name] = {"status": "pass" if proc.returncode == 0 else "fail",
                            "executable": argv[0], "exit_code": proc.returncode,
                            "stdout": proc.stdout[-4096:], "stderr": proc.stderr[-4096:]}
        except (OSError, subprocess.TimeoutExpired) as error:
            checks[name] = {"status": "fail", "executable": argv[0], "reason": str(error)}
    if payload.get("check_workspace", True):
        try:
            tmp = cwd / ".tmp"
            tmp.mkdir(exist_ok=True)
            probe = tmp / "probe.txt"
            probe.write_text("preflight")
            assert probe.read_text() == "preflight"
            probe.unlink()
            checks["workspace"] = {"status": "pass"}
        except OSError as error:
            checks["workspace"] = {"status": "fail", "reason": str(error)}
    json.dump(checks, sys.stdout)
    return 0


def main():
    if "--preflight" in sys.argv[1:]:
        return preflight_main()
    try:
        request = json.load(sys.stdin)
    except ValueError as error:
        sys.stderr.write(f"agy_adapter: invalid request JSON: {error}\n")
        return 2
    if request.get("protocol_version") != 1:
        sys.stderr.write("agy_adapter: unsupported protocol_version\n")
        return 2

    cwd = Path(request["cwd"])
    cwd.mkdir(parents=True, exist_ok=True)
    session_id = request.get("session_id")
    session_file = Path(request["session_file"])
    turn_dir = Path(request["turn_dir"])

    if session_file.is_file():
        saved = json.loads(session_file.read_text())["session_id"]
        if session_id and saved != session_id:
            sys.stderr.write("agy_adapter: session checkpoint mismatch\n")
            return 2
        session_id = saved

    options = request.get("options") or {}
    model = options.get("model") or request.get("model") or DEFAULT_MODEL
    effort = options.get("reasoning_effort") or request.get("reasoning_effort")

    schema = request.get("schema") or {}
    schema_path = turn_dir / "agy-schema.json"
    atomic_write_text(schema_path, json.dumps(schema))

    try:
        session_id, result, usage = invoke_with_retries(
            request["prompt"], cwd, session_id, model, effort, turn_dir, session_file, schema_path)
    except RuntimeError as error_detail:
        sys.stderr.write(f"agy_adapter: {error_detail}\n")
        return 1

    atomic_write_text(session_file, json.dumps({"session_id": session_id}))
    # Exactly one JSON object on stdout; the pipeline parses the whole file.
    json.dump({"session_id": session_id, "result": result, "usage": usage}, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
