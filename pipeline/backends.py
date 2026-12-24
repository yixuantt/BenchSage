"""Agent backends. The controller never depends on Codex event formats."""

from dataclasses import dataclass
import json
import os
from pathlib import Path
import signal
import subprocess
import time

from .storage import now, read_json, resolve_command, write_json
from .isolation import isolated_codex
from contextlib import nullcontext


class AgentError(RuntimeError):
    def __init__(self, message, session_id=None, paused=False):
        super().__init__(message)
        self.session_id = session_id
        self.paused = paused


@dataclass
class AgentRequest:
    role: str
    cwd: Path
    prompt: str
    schema: dict
    session_id: str | None
    turn_dir: Path
    stop_file: Path


@dataclass
class AgentResponse:
    session_id: str
    result: dict
    usage: list


def terminate(process):
    """Stop the CLI and its local children, allowing a short cleanup window."""
    if process.poll() is not None:
        return
    try:
        os.killpg(process.pid, signal.SIGTERM)
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.wait()
    except ProcessLookupError:
        process.wait()


def execute(argv, request, stdin_path, timeout, environment=None):
    started = time.monotonic()
    invocation = {"argv": argv, "cwd": str(request.cwd), "started_at": now(),
                  "role": request.role, "session_id": request.session_id}
    write_json(request.turn_dir / "invocation.json", invocation)
    outcome = None
    with stdin_path.open("rb") as input_stream, (request.turn_dir / "stdout.jsonl").open("wb") as output, \
            (request.turn_dir / "stderr.log").open("wb") as errors:
        process = subprocess.Popen(argv, cwd=request.cwd, stdin=input_stream, env=environment,
                                   stdout=output, stderr=errors, start_new_session=True)
        heartbeat = started
        try:
            while process.poll() is None:
                if request.stop_file.exists():
                    outcome = "paused"
                    break
                if time.monotonic() - started >= timeout:
                    outcome = "timeout"
                    break
                if time.monotonic() - heartbeat >= 30:
                    print(f"[{now()}] {request.role}: running", flush=True)
                    heartbeat = time.monotonic()
                time.sleep(0.25)
        except KeyboardInterrupt:
            outcome = "paused"
        finally:
            if process.poll() is None:
                terminate(process)
            invocation.update({"finished_at": now(), "elapsed_seconds": time.monotonic() - started,
                               "exit_code": process.returncode, "outcome": outcome})
            write_json(request.turn_dir / "invocation.json", invocation)
    return process.returncode, outcome


class CodexBackend:
    def __init__(self, config):
        self.config = config

    def invoke(self, request):
        config = self.config
        schema_path = request.turn_dir / "schema.json"
        answer_path = request.turn_dir / "answer.json"
        prompt_path = request.turn_dir / "prompt.txt"
        write_json(schema_path, request.schema)
        prompt_path.write_text(request.prompt, encoding="utf-8")
        argv = [*config["command"], "exec"]
        # Global exec options precede resume; the resumed process also uses cwd.
        argv += ["-C", str(request.cwd)]
        if not config["codex_isolation"]:
            argv += ["-s", config["sandbox"], "-c", 'approval_policy="never"']
        for override in config["codex_config"]:
            argv += ["-c", override]
        # Isolation options must be global exec options, before resume.
        tail = ["resume", request.session_id] if request.session_id else []
        tail += ["--skip-git-repo-check", "--json", "--output-schema", str(schema_path),
                 "--output-last-message", str(answer_path)]
        role_options = config["roles"].get(request.role, {})
        model = role_options.get("model", config["model"])
        effort = role_options.get("reasoning_effort", config["reasoning_effort"])
        if model:
            tail += ["--model", model]
        if effort:
            tail += ["-c", f'model_reasoning_effort={json.dumps(effort)}']
        tail += ["-"]
        isolation = isolated_codex(config, request) if config["codex_isolation"] else nullcontext((None, []))
        with isolation as (environment, overrides):
            if config["codex_isolation"]:
                from .codex_rpc import invoke_turn
                return invoke_turn(config, request, environment, overrides)
            for override in overrides:
                argv += ["-c", override]
            code, outcome = execute([*argv, *tail], request, prompt_path, config["turn_timeout_seconds"], environment)
        session = request.session_id
        usage, failed, completed = [], False, False
        for line in (request.turn_dir / "stdout.jsonl").read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(event, dict):
                continue
            if event.get("type") == "thread.started":
                observed = event.get("thread_id")
                if session and observed != session:
                    raise AgentError("Codex changed the role session", session)
                session = observed
            if event.get("usage"):
                usage.append(event["usage"])
            failed |= event.get("type") in {"turn.failed", "error"}
            completed |= event.get("type") == "turn.completed"
        if outcome or code != 0 or failed:
            raise AgentError(f"Codex turn failed: {outcome or code}; inspect raw logs",
                             session, paused=outcome == "paused")
        if not session or not completed or not answer_path.is_file():
            raise AgentError("Codex did not produce a completed structured turn", session)
        try:
            result = read_json(answer_path)
        except (ValueError, OSError) as error:
            raise AgentError(f"Invalid Codex answer: {error}", session) from error
        return AgentResponse(session, result, usage)


class CommandBackend:
    """A framework adapter receives JSON on stdin and returns JSON on stdout."""
    def __init__(self, config):
        self.config = config

    def invoke(self, request):
        path = request.turn_dir / "request.json"
        write_json(path, {"protocol_version": 1, "role": request.role, "cwd": str(request.cwd),
                          "prompt": request.prompt, "schema": request.schema,
                          "session_id": request.session_id, "turn_dir": str(request.turn_dir),
                          "session_file": str(request.turn_dir / "session.json"),
                          "options": self.config["roles"].get(request.role, {}),
                          "model": self.config["model"], "reasoning_effort": self.config["reasoning_effort"]})
        code, outcome = execute(resolve_command(self.config["command"]), request, path,
                                self.config["turn_timeout_seconds"])
        session = request.session_id
        checkpoint = request.turn_dir / "session.json"
        if checkpoint.exists():
            try:
                saved = read_json(checkpoint)["session_id"]
                if not isinstance(saved, str) or not saved or (session and saved != session):
                    raise ValueError("Invalid session checkpoint")
                session = saved
            except (ValueError, OSError, KeyError, TypeError) as error:
                raise AgentError(f"Invalid adapter session checkpoint: {error}", request.session_id) from error
        try:
            response = read_json(request.turn_dir / "stdout.jsonl")
            reported = response.get("session_id", session)
            if session and reported != session:
                raise AgentError("Adapter response changed the session checkpoint", session)
            session = reported
        except (ValueError, OSError, AttributeError):
            response = None
        if outcome or code != 0:
            raise AgentError(f"Adapter turn failed: {outcome or code}", session, outcome == "paused")
        if not isinstance(response, dict) or not isinstance(session, str) or not session:
            raise AgentError("Adapter must return a JSON object with session_id", session)
        if request.session_id and session != request.session_id:
            raise AgentError("Adapter changed the role session", request.session_id)
        if not isinstance(response.get("result"), dict) or not isinstance(response.get("usage", []), list):
            raise AgentError("Adapter must return result object and optional usage array", session)
        write_json(request.turn_dir / "answer.json", response["result"])
        return AgentResponse(session, response["result"], response.get("usage", []))


def make_backend(config):
    return {"codex": CodexBackend, "command": CommandBackend}[config["backend"]](config)
