#!/usr/bin/env python3
"""OpenCode adapter for the benchmark construction pipeline.

Implements the pipeline's CommandBackend protocol (protocol_version 1) on top of
`opencode --standalone run --format json --auto` (with automatic fallback to
`opencode run --format json --pure` for OpenCode 1.x):

- Reads one JSON request on stdin: role, cwd, prompt, schema, session_id,
  turn_dir, session_file, model, reasoning_effort, options.
- Prints exactly one JSON object on stdout: {"session_id", "result", "usage"}.
  The pipeline redirects stdout to turn_dir/stdout.jsonl and parses the whole
  file, so nothing else may be printed to stdout. OpenCode exits 0 even on API
  errors, so {"type": "error"} events are detected and turned into failures.
- Session continuity: native OpenCode sessions via `-s SESSION_ID`; the session
  checkpoint is written atomically as soon as the first event reports the id.
- Structured output: appends a JSON-only response instruction carrying the
  pipeline schema, extracts the first balanced JSON object from the final
  assistant message, and retries once with a repair message in the same session.

Model pinning: request.model (from the pipeline config, per-role "options", or
OPENCODE_ADAPTER_MODEL) is passed as `-m provider/model` (`provider/model#variant`
on OpenCode 2.x when reasoning_effort is set, or `--variant` on 1.x) and pinned
in the adapter-managed config when specified. Export HTTPS_PROXY/HTTP_PROXY for
the controller process when network proxy routing is needed.

Isolation: the adapter writes an adapter-managed OpenCode config under the run
root's `.opencode-home/opencode.json` and points the child at it with
OPENCODE_CONFIG and OPENCODE_CONFIG_DIR, while setting
OPENCODE_DISABLE_PROJECT_CONFIG=1 and OPENCODE_DISABLE_CLAUDE_CODE_SKILLS=1.
Together with `--standalone` (private ephemeral stdio server rather than a
shared background daemon), this blocks AGENTS.md auto-discovery, host config
and skill directories, and autoupdate, while denying the skill and question
tools: neither pipeline condition may see runtime-discovered skills; the
with-condition reads the copied BenchSage skill library as plain files under
inputs/skills. All other OPENCODE_* variables are scrubbed from the child
environment. Credentials stay in ~/.local/share/opencode/auth.json, which the
pipeline never reads or logs. OPENCODE_ADAPTER_BASE_CONFIG may name a JSON
config merged underneath the forced settings (e.g. custom providers), with
adapter-forced keys winning.

Usage: token totals and cost are aggregated from step_finish events into a
single usage record per turn.

Environment:
  OPENCODE_ADAPTER_BIN          override for the opencode executable (default: opencode on PATH)
  OPENCODE_ADAPTER_HOME         override for the adapter-managed config home
  OPENCODE_ADAPTER_MODEL        fallback provider/model when not set in pipeline config
  OPENCODE_ADAPTER_BASE_CONFIG  optional base config JSON merged under forced settings
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_MODEL = None
REPO_ROOT = Path(__file__).resolve().parent.parent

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

FORCED_PERMISSION = {
    "read": "allow",
    "edit": "allow",
    "glob": "allow",
    "grep": "allow",
    "list": "allow",
    "bash": {
        "*": "allow",
        "pkill*": "deny",
        "kill*": "deny",
        "killall*": "deny",
        "sudo*": "deny",
        "reboot*": "deny",
        "shutdown*": "deny",
        "rm*": "deny",
        "nvidia-smi -r*": "deny",
    },
    "external_directory": "allow",
    "webfetch": "allow",
    "todowrite": "allow",
    "task": "allow",
    "doom_loop": "allow",
    "question": "deny",
    "skill": "deny",
}


def run_root_from(cwd: Path) -> Path:
    # Role workspaces live at <run_root>/workspaces/<role>; fall back to cwd.
    if cwd.parent.name == "workspaces":
        return cwd.parent.parent
    return cwd


def ensure_opencode_config(run_root: Path, model: str | None) -> Path:
    override = os.environ.get("OPENCODE_ADAPTER_HOME")
    home = Path(override) if override else run_root / ".opencode-home"
    home.mkdir(parents=True, exist_ok=True)
    forced = {
        "$schema": "https://opencode.ai/config.json",
        "instructions": [],
        "autoupdate": False,
        "permission": FORCED_PERMISSION,
    }
    if model:
        forced["model"] = model
    base_path = os.environ.get("OPENCODE_ADAPTER_BASE_CONFIG")
    config = {}
    if base_path:
        config = json.loads(Path(base_path).read_text())
        if not isinstance(config, dict):
            raise ValueError("OPENCODE_ADAPTER_BASE_CONFIG must be a JSON object")
    config.update(forced)
    path = home / "opencode.json"
    path.write_text(json.dumps(config, indent=2))
    return path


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


def consume_events(lines, on_session):
    """Consume `opencode run --format json` events.

    Returns (session_id, final_text, usage). Calls on_session(session_id) once,
    as soon as the first event reveals it. The final text is the concatenated
    text of the last assistant message that produced any, since tool-calling
    turns emit several messages and only the last one answers the prompt.
    Raises RuntimeError on an error event: OpenCode exits 0 for API errors.
    """
    session_id = None
    texts_by_message = {}
    message_order = []
    tokens = {"total": 0, "input": 0, "output": 0, "reasoning": 0}
    cost = 0.0
    saw_tokens = False
    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        current = event.get("sessionID")
        if current and session_id is None:
            session_id = current
            on_session(session_id)
        if event.get("type") == "error":
            detail = event.get("error") or {}
            if isinstance(detail, str):
                message = detail
            else:
                message = (
                    detail.get("message")
                    or (detail.get("data") or {}).get("message")
                    or detail.get("type")
                    or detail.get("name")
                    or "unknown error"
                )
            raise RuntimeError(f"opencode reported an error: {message}")
        part = event.get("part") or {}
        if event.get("type") == "text" and part.get("text"):
            message_id = part.get("messageID") or ""
            if message_id not in texts_by_message:
                texts_by_message[message_id] = []
                message_order.append(message_id)
            texts_by_message[message_id].append(part["text"])
        elif event.get("type") == "step_finish":
            usage = part.get("tokens") or {}
            input_tokens = usage.get("input") or 0
            output_tokens = usage.get("output") or 0
            reasoning_tokens = usage.get("reasoning") or 0
            step_total = usage.get("total")
            if not step_total:
                step_total = input_tokens + output_tokens + reasoning_tokens
            tokens["input"] += input_tokens
            tokens["output"] += output_tokens
            tokens["reasoning"] += reasoning_tokens
            tokens["total"] += step_total
            cost += part.get("cost") or 0.0
            saw_tokens = True
    final_text = "".join(texts_by_message[message_order[-1]]) if message_order else ""
    usage_records = []
    if saw_tokens:
        usage_records.append({"framework": "opencode", "tokens": tokens, "cost": cost})
    return session_id, final_text, usage_records


def child_env(config_path: Path):
    # Scrub inherited OPENCODE_* variables (server credentials, config pointers
    # from an interactive setup), then pin the adapter-managed config and
    # disable project/host instruction and skill auto-discovery.
    env = {key: value for key, value in os.environ.items() if not key.startswith("OPENCODE_")}
    env["OPENCODE_CONFIG"] = str(config_path)
    env["OPENCODE_CONFIG_DIR"] = str(config_path.parent)
    env["OPENCODE_DISABLE_PROJECT_CONFIG"] = "1"
    env["OPENCODE_CONFIG_PROJECT_DISABLE"] = "1"
    env["OPENCODE_DISABLE_CLAUDE_CODE_SKILLS"] = "1"
    env["OPENCODE_DISABLE_AUTOUPDATE"] = "1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def build_opencode_argv(binary: str, prompt: str, session_id, model: str | None, variant,
                        *, legacy_v1: bool = False):
    if legacy_v1:
        argv = [binary, "run", "--format", "json", "--pure"]
        if model:
            argv += ["-m", model]
        if variant:
            argv += ["--variant", str(variant)]
        if session_id:
            argv += ["-s", session_id]
        argv += ["--", prompt]
        return argv
    argv = [binary, "--standalone", "run", "--format", "json", "--auto"]
    if model:
        model_spec = f"{model}#{variant}" if variant and "#" not in model else model
        argv += ["-m", model_spec]
    if session_id:
        argv += ["-s", session_id]
    argv += ["--", prompt]
    return argv


def _looks_like_legacy_flag_error(returncode: int, session, stderr_tail: str) -> bool:
    lowered = stderr_tail.lower()
    if returncode != 0 and any(token in lowered for token in (
            "unknown argument", "unknown flag", "unknown option", "unrecognized option")):
        return any(flag in lowered for flag in ("standalone", "auto"))
    if session is None and "--pure" in lowered:
        return True
    return False


def invoke_opencode(prompt: str, cwd: Path, config_path: Path, session_id, model: str | None, variant,
                    session_file: Path):
    binary = os.environ.get("OPENCODE_ADAPTER_BIN", "opencode")

    def checkpoint(found_id):
        tmp = session_file.with_suffix(".tmp")
        tmp.write_text(json.dumps({"session_id": found_id}))
        os.replace(tmp, session_file)

    def run_once(legacy_v1: bool):
        argv = build_opencode_argv(binary, prompt, session_id, model, variant, legacy_v1=legacy_v1)
        # The pipeline kills the adapter's process group on timeout; keep the child
        # in the same group so the model turn dies with us. Close stdin so the CLI
        # never waits on an inherited pipe, and redirect stderr to a temp file so
        # a chatty child cannot deadlock stdout reading.
        with tempfile.TemporaryFile(mode="w+t") as stderr_capture:
            proc = subprocess.Popen(argv, cwd=cwd, env=child_env(config_path),
                                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                    stderr=stderr_capture, text=True)
            try:
                seen_session, seen_text, seen_usage = consume_events(proc.stdout, checkpoint)
            except BaseException:
                proc.kill()
                proc.wait()
                raise
            code = proc.wait()
            stderr_capture.seek(0)
            tail = stderr_capture.read()[-2000:]
        return code, seen_session, seen_text, seen_usage, tail

    returncode, session, text, usage, stderr_tail = run_once(legacy_v1=False)
    if _looks_like_legacy_flag_error(returncode, session, stderr_tail):
        returncode, session, text, usage, stderr_tail = run_once(legacy_v1=True)
    if stderr_tail.strip():
        sys.stderr.write(stderr_tail)
        if not stderr_tail.endswith("\n"):
            sys.stderr.write("\n")
    if returncode != 0:
        raise RuntimeError(f"opencode exited {returncode}: {stderr_tail}")
    if session is None:
        raise RuntimeError("opencode produced no events; no session id observed")
    return session, text, usage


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
        sys.stderr.write("opencode_adapter: unsupported preflight protocol_version\n")
        return 2
    cwd = Path(payload["cwd"])
    cwd.mkdir(parents=True, exist_ok=True)
    env = {key: value for key, value in os.environ.items() if not key.startswith("OPENCODE_")}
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
        sys.stderr.write(f"opencode_adapter: invalid request JSON: {error}\n")
        return 2
    if request.get("protocol_version") != 1:
        sys.stderr.write("opencode_adapter: unsupported protocol_version\n")
        return 2

    cwd = Path(request["cwd"])
    cwd.mkdir(parents=True, exist_ok=True)
    session_id = request.get("session_id")
    session_file = Path(request["session_file"])

    if session_file.is_file():
        saved = json.loads(session_file.read_text())["session_id"]
        if session_id and saved != session_id:
            sys.stderr.write("opencode_adapter: session checkpoint mismatch\n")
            return 2
        session_id = saved

    options = request.get("options") or {}
    model = options.get("model") or request.get("model") or os.environ.get("OPENCODE_ADAPTER_MODEL") or DEFAULT_MODEL
    variant = options.get("reasoning_effort") or request.get("reasoning_effort")
    config_path = ensure_opencode_config(run_root_from(cwd), model)

    schema = request.get("schema") or {}
    message = request["prompt"] + JSON_INSTRUCTION.format(schema=json.dumps(schema))

    result = None
    for attempt in (0, 1):
        try:
            session_id, text, usage = invoke_opencode(message, cwd, config_path, session_id, model,
                                                      variant, session_file)
        except RuntimeError as error:
            sys.stderr.write(f"opencode_adapter: {error}\n")
            return 1
        result, error = extract_json(text)
        if result is not None:
            break
        message = REPAIR_INSTRUCTION.format(error=error)
    if result is None:
        sys.stderr.write(f"opencode_adapter: model did not produce schema-valid JSON after retry: {error}\n")
        return 1

    # Exactly one JSON object on stdout; the pipeline parses the whole file.
    json.dump({"session_id": session_id, "result": result, "usage": usage}, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
