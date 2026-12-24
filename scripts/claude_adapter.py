#!/usr/bin/env python3
"""Claude Code adapter for the benchmark construction pipeline.

Implements the pipeline's CommandBackend protocol (protocol_version 1) on top of
`claude -p --output-format stream-json --verbose`:

- Reads one JSON request on stdin: role, cwd, prompt, schema, session_id,
  turn_dir, session_file, model, reasoning_effort, options.
- Prints exactly one JSON object on stdout: {"session_id", "result", "usage"}.
  The pipeline redirects stdout to turn_dir/stdout.jsonl and parses the whole
  file, so nothing else may be printed to stdout.
- Session continuity: native Claude Code sessions via `-r SESSION_ID`. The
  session checkpoint is written atomically as soon as the stream's init event
  reports the id, so an interrupted turn keeps its identity for the retry.
- Structured output: appends a JSON-only response instruction carrying the
  pipeline schema, extracts the first balanced JSON object from the result
  text, and retries once with a repair message in the same session.
- Streaming and retries: the event stream is teed to turn_dir/claude-stream.jsonl
  for forensics (the one-shot json output mode silently loses all evidence when
  the CLI dies mid-turn). Infrastructure failures — server/edge 5xx such as
  Cloudflare 524, 429 overload, connection resets, or the CLI exiting nonzero
  without a result event — are retried up to TRANSIENT_ATTEMPTS times with
  backoff; when a session id is already known the retry resumes that session
  with a continuation instruction instead of starting over. Client-side 4xx
  API errors (except 429) are fatal and fail the turn immediately.

Model pinning: request.model (from the pipeline config, or the per-role
"options" override) is passed as `--model`; when null the adapter falls back
to DEFAULT_MODEL below. The shipped config pins claude-sonnet-5-5.

Endpoint: requests go to Anthropic's official API by default using
ANTHROPIC_API_KEY or CLAUDE_CODE_OAUTH_TOKEN (from the environment, falling back
to the repo .env; on Linux, an existing ~/.claude/.credentials.json is also
bridged via a temporary symlink when no env credential is set; never logged).
Set ANTHROPIC_BASE_URL (or CLAUDE_ADAPTER_BASE_URL) only when routing through a
custom endpoint.

Isolation: with ANTHROPIC_API_KEY the child runs with --bare (no hooks, plugins,
attribution, auto-memory or CLAUDE.md auto-discovery); with OAuth credentials
(--bare disables OAuth in Claude Code) it runs with --safe-mode --setting-sources ""
(which likewise disables CLAUDE.md, skills, installed plugins, hooks, MCP
servers, and user/project/local settings). Both paths pass
--disable-slash-commands (no skills at all, including bundled ones; the
with-condition reads the copied BenchSage skill library as plain files under
inputs/skills) and --strict-mcp-config (no MCP servers), and send the prompt via
stdin rather than argv (preventing leading-dash option parsing errors and Linux
MAX_ARG_STRLEN limits).
CLAUDE_CONFIG_DIR points at an adapter-managed home under the run root, so
user-level settings, skills and sessions never leak in; all other ANTHROPIC_*
and CLAUDE* variables are scrubbed from the child environment. Telemetry,
error reporting, autoupdate and non-essential background model calls are
disabled via their documented switches.

Environment:
  ANTHROPIC_API_KEY       API key (loaded from environment or repo .env)
  CLAUDE_CODE_OAUTH_TOKEN OAuth token from `claude setup-token` when not using ANTHROPIC_API_KEY
  CLAUDE_ADAPTER_BIN      override for the claude executable (default: claude on PATH)
  CLAUDE_ADAPTER_HOME     override for the adapter-managed config home
  CLAUDE_ADAPTER_BASE_URL optional override for ANTHROPIC_BASE_URL
  CLAUDE_ADAPTER_ATTEMPTS transient-failure attempts per turn (default: 8)
  CLAUDE_ADAPTER_BACKOFF  comma-separated base backoff seconds (default: 30,60,120);
                          an error payload's retry_after always raises the floor
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

DEFAULT_MODEL = "claude-sonnet-5-5"
REPO_ROOT = Path(__file__).resolve().parent.parent

TRANSIENT_ATTEMPTS = int(os.environ.get("CLAUDE_ADAPTER_ATTEMPTS", "8"))


def backoff_seconds(attempt, detail=None):
    """Delay before retry `attempt` (2-based). Honors the server's retry_after
    (HTTP 5xx/429 payloads may carry one); CLAUDE_ADAPTER_BACKOFF
    overrides the base schedule for tests."""
    schedule = os.environ.get("CLAUDE_ADAPTER_BACKOFF", "30,60,120")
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

JSON_INSTRUCTION = (
    "\n\n---\nADAPTER CONTRACT (mandatory): Your final message must be a single raw JSON "
    "object matching this JSON schema, with no markdown fences, no prose before or "
    "after it. Schema:\n{schema}\n"
)

REPAIR_INSTRUCTION = (
    "Your previous message could not be parsed as JSON (error: {error}). "
    "Respond again with ONLY the raw JSON object matching the schema already given. "
    "No markdown fences, no commentary."
)

CONTINUATION_INSTRUCTION = (
    "The previous attempt was cut off by an infrastructure error ({detail}). "
    "Continue the task from where it stopped; do not redo completed work. "
    "Your final message must still be a single raw JSON object matching the schema "
    "given earlier, with no markdown fences or commentary."
)


def load_api_key(env, env_file=None):
    if env.get("ANTHROPIC_API_KEY") or env.get("CLAUDE_CODE_OAUTH_TOKEN"):
        return
    if env_file is None:
        env_file = REPO_ROOT / ".env"
    if env_file.is_file():
        for line in env_file.read_text().splitlines():
            for key in ("ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN"):
                if line.startswith(f"{key}=") and not env.get(key):
                    value = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if value:
                        env[key] = value


def run_root_from(cwd: Path) -> Path:
    # Role workspaces live at <run_root>/workspaces/<role>; fall back to cwd.
    if cwd.parent.name == "workspaces":
        return cwd.parent.parent
    return cwd


def ensure_claude_home(run_root: Path) -> Path:
    override = os.environ.get("CLAUDE_ADAPTER_HOME")
    home = Path(override) if override else run_root / ".claude-home"
    home.mkdir(parents=True, exist_ok=True)
    return home


def atomic_write_text(path: Path, text: str):
    path = Path(path)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def extract_json(text: str):
    """Return (parsed_object, error). Extract the first balanced JSON object."""
    candidate = text.strip()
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


def usage_records(payload, attempt=None):
    return [{"framework": "claude-code", "model": model,
             "usage": {key: value for key, value in data.items() if key != "costUSD"},
             "cost_usd": data.get("costUSD", payload.get("total_cost_usd")),
             "num_turns": payload.get("num_turns"),
             **({"attempt": attempt, "subtype": payload.get("subtype")} if attempt is not None else {})}
            for model, data in (payload.get("modelUsage") or {}).items()]


def parse_result(payload):
    """Validate one result payload (the final event of a stream-json run).

    Returns (session_id, result_text, usage_records). Raises RuntimeError on
    API-level errors, which Claude Code reports with is_error while still
    exiting 0.
    """
    if not isinstance(payload, dict) or payload.get("type") != "result":
        raise RuntimeError("unexpected claude output shape")
    session_id = payload.get("session_id")
    if payload.get("is_error") or payload.get("subtype") != "success":
        status_code = payload.get("api_error_status")
        detail = payload.get("result") or status_code or payload.get("subtype")
        if status_code and f"api error: {status_code}" not in str(detail).lower():
            detail = f"API Error: {status_code} ({detail})"
        raise RuntimeError(f"claude reported an error: {detail}")
    if not session_id:
        raise RuntimeError("claude produced no session id")
    return session_id, payload.get("result") or "", usage_records(payload)


def classify_transient(detail):
    """Infrastructure/edge failures are worth retrying; client 4xx are not."""
    text = str(detail).lower()
    if re.search(r"api error: 4\d\d", text) and "429" not in text:
        return False
    return any(token in text for token in (
        "api error: 5", "api error: 429", "overloaded", "timeout", "timed out",
        "connection", "econnreset", "socket", "stream", "exited 1", "without a result"))


def _host_credentials_file():
    host_cfg = os.environ.get("CLAUDE_CONFIG_DIR")
    if host_cfg:
        return Path(host_cfg) / ".credentials.json"
    host_home = os.environ.get("HOME")
    if not host_home:
        return None
    return Path(host_home) / ".claude" / ".credentials.json"


def child_env(home: Path):
    # Scrub inherited ANTHROPIC_*/CLAUDE* variables (a parent agent session
    # exports markers like CLAUDECODE=1), then restore the API key or OAuth
    # token, optional base URL override, and adapter-managed home.
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    oauth_token = os.environ.get("CLAUDE_CODE_OAUTH_TOKEN")
    base_url = os.environ.get("CLAUDE_ADAPTER_BASE_URL") or os.environ.get("ANTHROPIC_BASE_URL")
    host_creds = _host_credentials_file()
    env = {key: value for key, value in os.environ.items()
           if not key.startswith("ANTHROPIC_") and not key.startswith("CLAUDE")}
    if api_key:
        env["ANTHROPIC_API_KEY"] = api_key
    elif oauth_token:
        env["CLAUDE_CODE_OAUTH_TOKEN"] = oauth_token
    load_api_key(env)
    has_file_creds = bool(host_creds and host_creds.is_file())
    if not env.get("ANTHROPIC_API_KEY") and not env.get("CLAUDE_CODE_OAUTH_TOKEN") and not has_file_creds:
        raise RuntimeError(
            "No Claude credentials found: set ANTHROPIC_API_KEY (or CLAUDE_CODE_OAUTH_TOKEN "
            "from `claude setup-token`) in the environment or repo .env"
        )
    if base_url:
        env["ANTHROPIC_BASE_URL"] = base_url
    env["CLAUDE_CONFIG_DIR"] = str(home)
    env["DISABLE_TELEMETRY"] = "1"
    env["DISABLE_ERROR_REPORTING"] = "1"
    env["DISABLE_AUTOUPDATER"] = "1"
    env["DISABLE_NON_ESSENTIAL_MODEL_CALLS"] = "1"
    # Agent-run python must not drop __pycache__/*.pyc inside the frozen
    # inputs tree (skills), or the integrity check fails the run.
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def invoke_claude(prompt: str, cwd: Path, home: Path, session_id, model: str, effort,
                  turn_dir: Path, session_file: Path):
    """Run one `claude -p` turn over stream-json.

    Returns (status, session_id, text, usage, detail) where status is one of
    "ok", "transient" or "fatal". The raw event stream is appended to
    turn_dir/claude-stream.jsonl; the session checkpoint is written as soon as
    the init event arrives so an interrupted turn keeps its identity.
    """
    host_creds = _host_credentials_file()
    env = child_env(home)
    home.mkdir(parents=True, exist_ok=True)
    temp_creds = None
    if not env.get("ANTHROPIC_API_KEY") and not env.get("CLAUDE_CODE_OAUTH_TOKEN"):
        target_creds = home / ".credentials.json"
        if host_creds and host_creds.is_file() and not target_creds.exists() and not target_creds.is_symlink():
            target_creds.symlink_to(host_creds.resolve())
            temp_creds = target_creds

    isolation_flags = (
        ["--bare"] if env.get("ANTHROPIC_API_KEY")
        else ["--safe-mode", "--setting-sources", ""]
    )
    argv = [os.environ.get("CLAUDE_ADAPTER_BIN", "claude"), "-p",
            "--output-format", "stream-json", "--verbose", "--model", model,
            *isolation_flags, "--disable-slash-commands", "--strict-mcp-config",
            "--permission-mode", "bypassPermissions"]
    if effort:
        argv += ["--effort", str(effort)]
    if session_id:
        argv += ["-r", session_id]
    # The pipeline kills the adapter's process group on timeout; keep the child
    # in the same group so the model turn dies with us. Send prompt over stdin
    # rather than argv (so leading dashes and >128 KiB prompts never fail CLI
    # parsing or execve), and write stderr to a file to avoid pipe deadlocks.
    stderr_log = Path(turn_dir) / "claude-stderr.log"
    try:
        with stderr_log.open("ab") as err_sink:
            proc = subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.PIPE,
                                    stdout=subprocess.PIPE, stderr=err_sink, text=True)
            try:
                proc.stdin.write(prompt)
                proc.stdin.close()
            except BrokenPipeError:
                pass
            result_payload = None
            api_error = None
            usage = []
            stream_log = Path(turn_dir) / "claude-stream.jsonl"
            with stream_log.open("a", encoding="utf-8") as log:
                for line in proc.stdout:
                    log.write(line)
                    try:
                        event = json.loads(line)
                    except ValueError:
                        continue
                    if event.get("type") == "system" and event.get("subtype") == "init":
                        observed = event.get("session_id")
                        if observed and observed != session_id:
                            if session_id:
                                proc.kill()
                                return "fatal", session_id, None, usage, \
                                    f"claude init reported a different session: {observed}"
                            session_id = observed
                            atomic_write_text(session_file, json.dumps({"session_id": session_id}))
                    elif event.get("type") == "assistant":
                        for content in (event.get("message") or {}).get("content") or []:
                            if isinstance(content, dict) and content.get("type") == "text" \
                                    and "API Error:" in content.get("text", ""):
                                api_error = content["text"][:300]
                    elif event.get("type") == "result":
                        result_payload = event
                        usage.extend(usage_records(event))
            code = proc.wait()
    finally:
        if temp_creds is not None:
            temp_creds.unlink(missing_ok=True)
    stderr_tail = ""
    if stderr_log.is_file():
        with stderr_log.open("rb") as stream:
            stream.seek(0, 2)
            size = stream.tell()
            stream.seek(max(0, size - 2000))
            stderr_tail = stream.read().decode("utf-8", "replace")
    if result_payload is not None:
        try:
            session, text, usage = parse_result(result_payload)
            return "ok", session, text, usage, None
        except RuntimeError as error:
            detail = str(error)
            status = "transient" if classify_transient(detail) else "fatal"
            return status, session_id or result_payload.get("session_id"), None, usage, detail
    detail = api_error or f"claude exited {code} without a result: {stderr_tail[-500:]}"
    if api_error:
        status = "transient" if classify_transient(api_error) else "fatal"
    else:
        # No result event and no parsed API error: the CLI died silently (the
        # observed Cloudflare 524 mode). Worth retrying unless stderr says 4xx.
        status = "fatal" if re.search(r"\b4\d\d\b", stderr_tail) and "429" not in stderr_tail \
            else "transient"
    return status, session_id, None, usage, detail


def invoke_with_retries(message: str, cwd: Path, home: Path, session_id, model: str, effort,
                        turn_dir: Path, session_file: Path):
    """Retry infrastructure failures, resuming the same session when known."""
    detail = None
    for attempt in range(1, TRANSIENT_ATTEMPTS + 1):
        if attempt > 1:
            time.sleep(backoff_seconds(attempt, detail))
        outgoing = CONTINUATION_INSTRUCTION.format(detail=str(detail)[:300]) \
            if attempt > 1 and session_id else message
        status, session_id, text, usage, detail = invoke_claude(
            outgoing, cwd, home, session_id, model, effort, turn_dir, session_file)
        sys.stderr.write(f"claude_adapter: attempt {attempt}/{TRANSIENT_ATTEMPTS}: {status}"
                         + (f" ({str(detail)[:300]})" if status != "ok" and detail else "") + "\n")
        if status == "ok":
            return session_id, text, usage
        if status == "fatal":
            raise RuntimeError(detail)
    raise RuntimeError(
        f"transient failure persisted across {TRANSIENT_ATTEMPTS} attempts: {str(detail)[:500]}")


def preflight_main():
    """Operator-side probe runner for the pipeline's preflight_command hook.

    Reads {"protocol_version": 1, "role", "cwd", "probes": {name: argv},
    "check_workspace": bool} on stdin and prints {"<name>": {"status": ...},
    "workspace": {...}} on stdout, matching pipeline.preflight.observed_checks.
    Probes run in the role workspace with the adapter-scrubbed environment, which
    approximates role-level tool access for a non-Codex backend.
    """
    import shutil
    payload = json.load(sys.stdin)
    if payload.get("protocol_version") != 1:
        sys.stderr.write("claude_adapter: unsupported preflight protocol_version\n")
        return 2
    cwd = Path(payload["cwd"])
    cwd.mkdir(parents=True, exist_ok=True)
    env = {key: value for key, value in os.environ.items()
           if not key.startswith("ANTHROPIC_") and not key.startswith("CLAUDE")}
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
        sys.stderr.write(f"claude_adapter: invalid request JSON: {error}\n")
        return 2
    if request.get("protocol_version") != 1:
        sys.stderr.write("claude_adapter: unsupported protocol_version\n")
        return 2

    cwd = Path(request["cwd"])
    cwd.mkdir(parents=True, exist_ok=True)
    session_id = request.get("session_id")
    session_file = Path(request["session_file"])

    if session_file.is_file():
        saved = json.loads(session_file.read_text())["session_id"]
        if session_id and saved != session_id:
            sys.stderr.write("claude_adapter: session checkpoint mismatch\n")
            return 2
        session_id = saved

    options = request.get("options") or {}
    model = options.get("model") or request.get("model") or DEFAULT_MODEL
    effort = options.get("reasoning_effort") or request.get("reasoning_effort")
    home = ensure_claude_home(run_root_from(cwd))
    turn_dir = Path(request["turn_dir"])

    schema = request.get("schema") or {}
    message = request["prompt"] + JSON_INSTRUCTION.format(schema=json.dumps(schema))

    result = None
    error = "no attempt made"
    usage = []
    for attempt in (0, 1):
        try:
            session_id, text, turn_usage = invoke_with_retries(
                message, cwd, home, session_id, model, effort, turn_dir, session_file)
        except RuntimeError as error_detail:
            sys.stderr.write(f"claude_adapter: {error_detail}\n")
            return 1
        usage.extend(turn_usage)
        result, error = extract_json(text)
        if result is not None:
            break
        message = REPAIR_INSTRUCTION.format(error=error)
    if result is None:
        sys.stderr.write(f"claude_adapter: model did not produce schema-valid JSON after retry: {error}\n")
        return 1

    atomic_write_text(session_file, json.dumps({"session_id": session_id}))
    # Exactly one JSON object on stdout; the pipeline parses the whole file.
    json.dump({"session_id": session_id, "result": result, "usage": usage}, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
