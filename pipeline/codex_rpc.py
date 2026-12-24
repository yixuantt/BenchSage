"""Drive the installed Codex CLI app-server with explicit per-turn permissions."""

import json
import os
import subprocess
import time

from .backends import AgentError, AgentResponse, terminate
from .storage import now, write_json
from .rpc_stream import JsonLines


def invoke_turn(config, request, environment, overrides):
    argv = [*config["command"], "app-server"]
    for option in [*config["codex_config"], *overrides]:
        argv += ["-c", option]
    started = time.monotonic()
    invocation = {"argv": argv, "cwd": str(request.cwd), "started_at": now(),
                  "role": request.role, "session_id": request.session_id,
                  "transport": "codex-cli-app-server", "permissions": "benchsage-isolated"}
    write_json(request.turn_dir / "invocation.json", invocation)
    session = request.session_id
    last_usage, final_text, finished = [], None, False
    sequence = 0
    responses = {}
    with (request.turn_dir / "stdout.jsonl").open("w") as output, \
            (request.turn_dir / "requests.jsonl").open("w") as sent, \
            (request.turn_dir / "stderr.log").open("w") as errors:
        process = subprocess.Popen(argv, cwd=request.cwd, env=environment, stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=errors, bufsize=0,
                                   start_new_session=True)
        stream = JsonLines(process.stdout)
        heartbeat = started

        def send(method, params, notification=False):
            nonlocal sequence
            sequence += 1
            message = {"method": method, "params": params}
            if not notification:
                message["id"] = sequence
            encoded = json.dumps(message) + "\n"
            sent.write(encoded)
            sent.flush()
            process.stdin.write(encoded.encode("utf-8"))
            process.stdin.flush()
            return sequence

        def pump():
            nonlocal heartbeat, last_usage, final_text, finished
            if request.stop_file.exists():
                raise AgentError("Codex turn stopped by operator", session, paused=True)
            if time.monotonic() - started >= config["turn_timeout_seconds"]:
                raise AgentError("Codex app-server turn timed out", session)
            if time.monotonic() - heartbeat >= 30:
                print(f"[{now()}] {request.role}: running", flush=True)
                heartbeat = time.monotonic()
            try:
                message = stream.read()
            except EOFError as error:
                raise AgentError(str(error), session) from error
            if message is None:
                if process.poll() is not None:
                    raise AgentError("Codex app-server exited before completing the turn", session)
                return
            output.write(json.dumps(message) + "\n")
            output.flush()
            if "id" in message and "method" not in message:
                responses[message["id"]] = message
                return
            if "id" in message:
                # Never grant an unexpected server-originated approval request.
                denial = {"id": message["id"], "error": {"code": -32601, "message": "Interactive requests are disabled"}}
                process.stdin.write((json.dumps(denial) + "\n").encode("utf-8"))
                process.stdin.flush()
                raise AgentError(f"Unexpected interactive request: {message.get('method')}", session)
            params = message.get("params", {})
            if message.get("method") == "item/completed":
                item = params.get("item", {})
                if item.get("type") == "agentMessage" and item.get("phase") == "final_answer":
                    final_text = item.get("text")
            if message.get("method") == "thread/tokenUsage/updated":
                last_usage = [params.get("tokenUsage", {})]
            if message.get("method") == "turn/completed":
                turn = params["turn"]
                if turn["status"] != "completed":
                    raise AgentError(f"Codex turn ended with {turn['status']}: {turn.get('error')}", session)
                finished = True

        def call(method, params):
            identifier = send(method, params)
            while identifier not in responses:
                pump()
            response = responses.pop(identifier)
            if "error" in response:
                raise AgentError(f"Codex {method} failed: {response['error']}", session)
            return response["result"]

        try:
            call("initialize", {"clientInfo": {"name": "benchsage-pipeline", "version": "0.1.0"},
                                "capabilities": {"experimentalApi": True}})
            send("initialized", {}, notification=True)
            role_options = config["roles"].get(request.role, {})
            model = role_options.get("model", config["model"])
            effort = role_options.get("reasoning_effort", config["reasoning_effort"])
            params = {"cwd": str(request.cwd), "approvalPolicy": "never", "permissions": "benchsage-isolated"}
            if model:
                params["model"] = model
            if session:
                response = call("thread/resume", {**params, "threadId": session})
            else:
                response = call("thread/start", {**params, "allowProviderModelFallback": False})
            observed = response["thread"]["id"]
            if session and observed != session:
                raise AgentError("Codex changed the role thread on resume", session)
            session = observed
            write_json(request.turn_dir / "session.json", {"session_id": session})
            write_json(request.turn_dir / "thread.json", {
                "thread_id": session, "model": response.get("model"),
                "instruction_sources": response.get("instructionSources", []),
                "sandbox": response.get("sandbox"), "permissions": "benchsage-isolated"})
            turn_params = {**params, "threadId": session, "input": [{"type": "text", "text": request.prompt}],
                           "outputSchema": request.schema}
            if effort:
                turn_params["effort"] = effort
            call("turn/start", turn_params)
            while not finished:
                pump()
            if final_text is None:
                raise AgentError("Codex completed without a final structured message", session)
            try:
                result = json.loads(final_text)
            except (ValueError, TypeError) as error:
                raise AgentError("Codex final message is not valid JSON", session) from error
            write_json(request.turn_dir / "answer.json", result)
            return AgentResponse(session, result, last_usage)
        except KeyboardInterrupt:
            raise AgentError("Codex turn interrupted", session, paused=True) from None
        finally:
            terminate(process)
            stream.close()
            process.stdin.close()
            process.stdout.close()
            invocation.update(finished_at=now(), elapsed_seconds=time.monotonic() - started,
                              exit_code=process.returncode, completed=finished, session_id=session)
            write_json(request.turn_dir / "invocation.json", invocation)
