#!/usr/bin/env python3
"""DeepSeek Harness adapter for the benchmark construction pipeline.

Implements the pipeline's CommandBackend protocol (protocol_version 1) on top of
`dsh --profile headless`:

- Reads one JSON request on stdin: role, cwd, prompt, schema, session_id,
  turn_dir, session_file, model, reasoning_effort.
- Prints exactly one JSON object on stdout: {"session_id", "result", "usage"}.
  The pipeline redirects stdout to turn_dir/stdout.jsonl and parses the whole
  file, so nothing else may be printed to stdout.
- Session continuity: the headless bundle supports persisted native Sessions
  (`--session-id`), so role sessions resume server-side under the adapter's own
  DSH_HOME and each turn carries only its delta. Sessions created before this
  existed (or after a lost native session) are re-seeded once with the recorded
  transcript; an unrecoverable failure falls back to the legacy one-shot full
  transcript replay bounded by MAX_ARG_BYTES.
- Structured output: appends a JSON-only response instruction carrying the
  pipeline schema, extracts the first balanced JSON object from the reply, and
  retries once with a repair message when parsing fails.

Model pinning: the adapter uses its own DSH_HOME (default: the run root's
`.dsh-home`, derived from the role workspace path) so pipeline sessions and
settings never touch the interactive GUI home. It writes a profile patch and a
settings.yaml pinning provider/model; the shipped defaults already select
DeepSeek-V4.1-Flash (provider deepseek-official, model deepseek-flash), and the
pin keeps that choice immune to user settings in other DSH_HOMEs.

Environment:
  DEEPSEEK_API_KEY   optional when already signed in via ~/.dsh/.credentials.yaml;
                     otherwise loaded from the environment or repo .env
  DEEPSEEK_BASE_URL  optional Messages-compatible endpoint override honored by
                     the dsh deepseek provider
  DSH_ADAPTER_HOME   override for the adapter-managed DSH_HOME
  DSH_ADAPTER_BIN    override for the dsh executable (default: dsh on PATH)
  DSH_ADAPTER_PROFILE  headless profile name (default: headless)
  DSH_ADAPTER_PROVIDER / DSH_ADAPTER_MODEL
                     override the pinned provider/model written into the
                     adapter-managed DSH_HOME on every turn (defaults keep the
                     shipped deepseek-official/deepseek-flash selection)

Note: DSH_PROFILE/DSH_SESSION_ID etc. exported by a parent harness session are
always scrubbed from the child environment and never used as configuration.

Limitations: token usage is summed from the headless run events and reported
per turn. Very long native sessions rely on the harness's own context
management; the replay fallback path has no compaction and is still bounded by
MAX_ARG_BYTES.
"""
import json
import os
import re
import subprocess
import sys
import uuid
from pathlib import Path

DEFAULT_MODEL_PROVIDER = "deepseek-official"
DEFAULT_MODEL_ID = "deepseek-flash"  # catalog name: DeepSeek-V41-Flash
# execve fails with E2BIG once a single argv string exceeds MAX_ARG_STRLEN
# (128 KiB on Linux); keep the rendered task comfortably below that kernel
# limit and truncate the oldest turns instead.
MAX_ARG_BYTES = 120_000
REPO_ROOT = Path(__file__).resolve().parent.parent


def model_selection(requested_model=None):
    """Provider/model pin for the adapter-managed DSH_HOME."""
    provider = os.environ.get("DSH_ADAPTER_PROVIDER", DEFAULT_MODEL_PROVIDER)
    model = os.environ.get("DSH_ADAPTER_MODEL") or requested_model or DEFAULT_MODEL_ID
    if "/" in model and "DSH_ADAPTER_PROVIDER" not in os.environ:
        provider, model = model.split("/", 1)
    return provider, model


def patch_yml(provider: str, model: str) -> str:
    return f"""\
# Adapter-managed overlay: pin the pipeline model selection.
- id: agent-default-model
  config:
    provider: {provider}
    model: {model}

# Skill isolation: disable all filesystem skill roots (project .dsh/.agents,
# user $DSH_HOME/skills, ~/.agents, bundled). Neither pipeline condition may see
# runtime-discovered skills; the with-condition reads the copied BenchSage
# skill library as plain files under inputs/skills. This also makes isolation
# independent of where the run directory lives.
- id: skill-filesystem
  config:
    includeDefaultRoots: false
    customSkillDirs: []
"""


def settings_yml(provider: str, model: str) -> str:
    return f"""\
# Adapter-managed settings: keep the pipeline model immune to GUI choices.
agent-default-model:
  provider: {provider}
  model: {model}
"""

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


def load_api_key(env):
    if env.get("DEEPSEEK_API_KEY"):
        return
    env_file = REPO_ROOT / ".env"
    if env_file.is_file():
        for line in env_file.read_text().splitlines():
            if line.startswith("DEEPSEEK_API_KEY="):
                env["DEEPSEEK_API_KEY"] = line.split("=", 1)[1].strip().strip('"').strip("'")


def run_root_from(cwd: Path) -> Path:
    # Role workspaces live at <run_root>/workspaces/<role>; fall back to cwd.
    if cwd.parent.name == "workspaces":
        return cwd.parent.parent
    return cwd


def ensure_dsh_home(run_root: Path, requested_model=None) -> Path:
    override = os.environ.get("DSH_ADAPTER_HOME")
    home = Path(override) if override else run_root / ".dsh-home"
    home.mkdir(parents=True, exist_ok=True)
    provider, model = model_selection(requested_model)
    (home / "settings.yaml").write_text(settings_yml(provider, model))
    patch = home / "pipeline-model.patch.yml"
    patch.write_text(patch_yml(provider, model))
    # Skill isolation: DSH scans $DSH_HOME/skills (empty here), the project
    # roots of the role workspace (a clean run dir outside any checkout), and
    # ~/.agents by default — the last one would leak the user's interactive
    # skills into both conditions, so point it at an empty directory. Bundled
    # skills never load: DSH_BUNDLED_SKILL_DIR is scrubbed from the child env.
    (home / "agents-home").mkdir(exist_ok=True)
    return home


def transcript_path(cwd: Path, session_id: str) -> Path:
    return cwd / ".dsh-adapter" / "sessions" / f"{session_id}.json"


def load_transcript(cwd: Path, session_id: str):
    path = transcript_path(cwd, session_id)
    if path.is_file():
        return json.loads(path.read_text())
    return []


def save_transcript(cwd: Path, session_id: str, turns):
    path = transcript_path(cwd, session_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(turns, indent=2))


def guard_leading_dash(task: str) -> str:
    # The dsh CLI parses argv with commander; a leading dash would be read as
    # an option, and passThroughOptions does not rescue it even after "--".
    return "[CONTEXT]\n" + task if task.startswith("-") else task


def render_task(turns, schema):
    parts = []
    for turn in turns:
        speaker = "USER" if turn["role"] == "user" else "ASSISTANT"
        parts.append(f"[{speaker}]\n{turn['content']}")
    body = "\n\n".join(parts)
    return guard_leading_dash(body + JSON_INSTRUCTION.format(schema=json.dumps(schema)))


def truncate_to_budget(turns):
    """Drop oldest assistant content (keep the newest turns verbatim)."""
    rendered = render_task(turns, {})
    while len(rendered.encode()) > MAX_ARG_BYTES and len(turns) > 4:
        for i, turn in enumerate(turns):
            if turn["role"] == "assistant" and not turn["content"].startswith("[truncated"):
                turns[i] = {"role": "assistant",
                            "content": "[truncated by adapter: earlier assistant reply omitted to fit the context budget]"}
                break
        else:
            turns.pop(0)
        rendered = render_task(turns, {})
    return turns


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


def invoke_dsh(task: str, cwd: Path, home: Path, native_session_id=None, capture_events=False, on_session=None):
    # Scrub inherited DSH_* variables: a parent harness session exports
    # DSH_PROFILE/DSH_SESSION_ID/etc., which would hijack the child profile.
    host_dsh_home = Path(os.environ.get("DSH_HOME") or (Path.home() / ".dsh"))
    env = {key: value for key, value in os.environ.items() if not key.startswith("DSH_")}
    env["DSH_HOME"] = str(home)
    env["DSH_AGENTS_HOME"] = str(home / "agents-home")
    # Agent-run python must not drop __pycache__/*.pyc inside the frozen
    # inputs tree (skills), or the integrity check fails the run.
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    load_api_key(env)
    temp_creds = None
    if not env.get("DEEPSEEK_API_KEY"):
        host_creds = host_dsh_home / ".credentials.yaml"
        target_creds = home / ".credentials.yaml"
        if host_creds.is_file() and not target_creds.exists() and not target_creds.is_symlink():
            target_creds.symlink_to(host_creds.resolve())
            temp_creds = target_creds
    argv = [os.environ.get("DSH_ADAPTER_BIN", "dsh"), "--profile", os.environ.get("DSH_ADAPTER_PROFILE", "headless"),
            "--patch", str(home / "pipeline-model.patch.yml")]
    if native_session_id:
        argv += ["--session-id", native_session_id]
    if capture_events:
        argv += ["--json"]
    argv.append(task)
    # The pipeline kills the adapter's process group on timeout; keep the child
    # in the same group so the model turn dies with us. In event mode, stream
    # stdout line by line so the native session id is reported (and persisted
    # by the caller) as soon as it appears — a turn killed at the timeout then
    # still leaves a resumable native session behind.
    try:
        if capture_events:
            proc = subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    text=True, bufsize=1)
            chunks = []
            try:
                for line in proc.stdout:
                    chunks.append(line)
                    if on_session and '"type": "session"' in line:
                        try:
                            event = json.loads(line)
                        except ValueError:
                            event = None
                        if event and event.get("type") == "session" and event.get("sessionId"):
                            on_session(event["sessionId"])
            finally:
                proc.stdout.close()
                stderr = proc.stderr.read()
                proc.stderr.close()
                returncode = proc.wait()
            if returncode != 0:
                raise RuntimeError(f"dsh exited {returncode}: {stderr[-2000:]}")
            return "".join(chunks)
        proc = subprocess.run(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, timeout=None)
        if proc.returncode != 0:
            raise RuntimeError(f"dsh exited {proc.returncode}: {proc.stderr[-2000:]}")
        return proc.stdout
    finally:
        if temp_creds is not None:
            temp_creds.unlink(missing_ok=True)


def orphan_native_session(home: Path):
    """Newest native session recorded under the adapter-managed home.

    A turn killed at the pipeline timeout leaves its native session behind
    (dsh persists sessions incrementally) but writes no checkpoint. Resuming
    that orphan keeps the partial in-flight context instead of restarting the
    whole turn from an empty transcript. The adapter home is exclusive to one
    run role, so any session found here belongs to this role.
    """
    root = home / "sessions"
    if not root.is_dir():
        return None
    newest, newest_mtime = None, -1.0
    for session_dir in root.glob("*/session-*"):
        try:
            mtime = session_dir.stat().st_mtime
        except OSError:
            continue
        if mtime > newest_mtime:
            newest, newest_mtime = session_dir.name, mtime
    return newest


def parse_events(raw: str):
    """Extract (final_text, session_id, usage) from `--json` NDJSON events."""
    final_text, session_id = None, None
    tokens = {"input_tokens": 0, "output_tokens": 0}
    for line in raw.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        kind = event.get("type")
        if kind == "session":
            session_id = event.get("sessionId")
        elif kind == "final":
            final_text = event.get("text", "")
        elif kind == "status" and event.get("phase") == "step_end":
            usage = event.get("usage") or {}
            tokens["input_tokens"] += usage.get("inputTokens", 0)
            tokens["output_tokens"] += usage.get("outputTokens", 0)
    return final_text, session_id, tokens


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
        sys.stderr.write("dsh_adapter: unsupported preflight protocol_version\n")
        return 2
    cwd = Path(payload["cwd"])
    cwd.mkdir(parents=True, exist_ok=True)
    env = {key: value for key, value in os.environ.items() if not key.startswith("DSH_")}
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
        sys.stderr.write(f"dsh_adapter: invalid request JSON: {error}\n")
        return 2
    if request.get("protocol_version") != 1:
        sys.stderr.write("dsh_adapter: unsupported protocol_version\n")
        return 2

    cwd = Path(request["cwd"])
    cwd.mkdir(parents=True, exist_ok=True)
    session_id = request.get("session_id")
    session_file = Path(request["session_file"])

    checkpoint = json.loads(session_file.read_text()) if session_file.is_file() else {}
    if checkpoint:
        saved = checkpoint["session_id"]
        if session_id and saved != session_id:
            sys.stderr.write("dsh_adapter: session checkpoint mismatch\n")
            return 2
        session_id = saved
    # Native dsh session (persisted server-side under the adapter-managed
    # DSH_HOME). Absent for sessions created before native resume existed —
    # those seed a native session with one full-transcript replay first.
    native_id = checkpoint.get("native_session_id")
    if not session_id:
        session_id = f"dsh-{request.get('role', 'role')}-{uuid.uuid4().hex[:12]}"

    turns = load_transcript(cwd, session_id)
    turns.append({"role": "user", "content": request["prompt"]})

    options = request.get("options") or {}
    requested_model = options.get("model") or request.get("model")
    home = ensure_dsh_home(run_root_from(cwd), requested_model=requested_model)
    if not native_id and not turns[:-1] and not checkpoint:
        # No checkpoint and no recorded transcript: every prior turn died at
        # the pipeline timeout. Resume the orphaned native session (if any)
        # instead of restarting the turn's work from an empty context.
        native_id = orphan_native_session(home)
        if native_id:
            sys.stderr.write(f"dsh_adapter: resuming orphaned native session {native_id}\n")
    schema = request.get("schema") or {}

    def call(task_text, resume_id):
        def keep(native_seen):
            # Persist the native id immediately: a turn killed at the timeout
            # still leaves a resumable session checkpoint behind.
            session_file.write_text(json.dumps({"session_id": session_id, "native_session_id": native_seen}))
        try:
            raw = invoke_dsh(task_text, cwd, home, native_session_id=resume_id,
                             capture_events=True, on_session=keep)
        except RuntimeError as err:
            if "unknown option '--json'" in str(err):
                # Older dsh CLI (< 0.2) without --json / --session-id flags:
                # run full-transcript one-shot headless mode.
                full_task = task_text if resume_id is None else render_task(truncate_to_budget(list(turns)), schema)
                raw = invoke_dsh(full_task, cwd, home, native_session_id=None, capture_events=False)
                return raw, None, {"input_tokens": 0, "output_tokens": 0}
            raise
        text, seen_id, usage = parse_events(raw)
        if text is None:
            raise RuntimeError("dsh produced no final message event")
        return text, (seen_id or resume_id), usage

    result = None
    error = None
    usage = {"input_tokens": 0, "output_tokens": 0}
    for attempt in (0, 1):
        try:
            if native_id:
                # Native continuation: only the new turn travels, the session
                # history stays server-side.
                delta = request["prompt"] if attempt == 0 else REPAIR_INSTRUCTION.format(error=error)
                text, native_id, turn_usage = call(
                    guard_leading_dash(delta + JSON_INSTRUCTION.format(schema=json.dumps(schema))),
                    native_id,
                )
            else:
                # Seed (or re-seed after a lost session): one full-transcript
                # replay creates a fresh native session carrying the context.
                text, native_id, turn_usage = call(render_task(truncate_to_budget(list(turns)), schema), None)
        except RuntimeError as err:
            if native_id is not None:
                sys.stderr.write(f"dsh_adapter: native session failed ({err}); "
                                 "falling back to one-shot transcript replay\n")
                try:
                    native_id = None
                    text, native_id, turn_usage = call(render_task(truncate_to_budget(list(turns)), schema), None)
                except RuntimeError as fallback_error:
                    sys.stderr.write(f"dsh_adapter: {fallback_error}\n")
                    return 1
            else:
                sys.stderr.write(f"dsh_adapter: {err}\n")
                return 1
        usage["input_tokens"] += turn_usage.get("input_tokens", 0)
        usage["output_tokens"] += turn_usage.get("output_tokens", 0)
        result, error = extract_json(text)
        if result is not None:
            break
        turns.append({"role": "assistant", "content": text[:4000]})
        turns.append({"role": "user", "content": REPAIR_INSTRUCTION.format(error=error)})
    if result is None:
        sys.stderr.write(f"dsh_adapter: model did not produce schema-valid JSON after retry: {error}\n")
        return 1

    turns.append({"role": "assistant", "content": json.dumps(result)})
    save_transcript(cwd, session_id, turns)
    session_file.write_text(json.dumps({"session_id": session_id, "native_session_id": native_id}))

    # Exactly one JSON object on stdout; the pipeline parses the whole file.
    json.dump({"session_id": session_id, "result": result, "usage": [usage]}, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
