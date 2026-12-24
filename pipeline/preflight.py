"""Model-free dependency observations under the same permissions as role turns."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import socket
import tempfile

from .isolation import isolated_codex
from .storage import local_file, now, read_json, resolve_command, write_json


# Resolve the venv symlink at import: inside the sandbox the checkout holding
# the venv entry point is masked, while the real interpreter (sys.base_prefix)
# is allow-listed. Probe argv must point at the resolved binary.
INTERPRETER = str(Path(sys.executable).resolve())

# Only operator-owned probes execute here. A plan cannot supply shell commands.
TOOLS = {
    "python": [INTERPRETER, "-c", "import sys; print(sys.version); sys.exit(0 if sys.version_info >= (3, 11) else 1)"],
    "git": ["git", "--version"], "node": ["node", "--version"],
    "npm": ["npm", "--version"], "uv": ["uv", "--version"],
    "docker": ["docker", "version", "--format", "{{.Server.Version}}"],
    "docker-compose": ["docker", "compose", "version"],
    "java": ["java", "-version"], "rustc": ["rustc", "--version"],
    "cargo": ["cargo", "--version"], "go": ["go", "version"],
    "cmake": ["cmake", "--version"], "make": ["make", "--version"],
}
ROLES = ("planner", "plan_reviewer", "builder", "verifier")
PROBE_PROGRAM = '''import json, pathlib, shutil, subprocess, sys, tempfile
checks = {}
for name, argv in json.loads(sys.argv[1]).items():
    found = shutil.which(argv[0])
    if not found:
        checks[name] = {"status": "fail", "reason": "executable not found", "executable": None}
        continue
    try:
        p = subprocess.run(argv, capture_output=True, text=True, timeout=10)
        checks[name] = {"status": "pass" if p.returncode == 0 else "fail",
                        "executable": found, "exit_code": p.returncode,
                        "stdout": p.stdout[-4096:], "stderr": p.stderr[-4096:]}
    except (OSError, subprocess.TimeoutExpired) as e:
        checks[name] = {"status": "fail", "executable": found, "reason": str(e)}
try:
    with tempfile.TemporaryDirectory(dir=pathlib.Path.cwd()/".tmp") as directory:
        p = pathlib.Path(directory)/"probe.txt"
        p.write_text("preflight")
        assert p.read_text() == "preflight"
    checks["workspace"] = {"status": "pass"}
except OSError as e:
    checks["workspace"] = {"status": "fail", "reason": str(e)}
print(json.dumps(checks))
'''


@contextmanager
def socket_probe():
    """Probe a real denied Unix socket, independently of Docker installation."""
    with tempfile.TemporaryDirectory(prefix="ab-socket-") as temporary:
        endpoint = str(Path(temporary) / "probe.sock")
        with socket.socket(socket.AF_UNIX) as listener:
            listener.bind(endpoint)
            listener.listen(4)
            program = ("import socket,sys\n"
                       "try:\n s=socket.socket(socket.AF_UNIX)\n s.settimeout(3)\n s.connect(sys.argv[1])\n"
                       "except PermissionError:\n print('Raw Unix socket denied'); sys.exit(0)\n"
                       "except OSError as e:\n print('Cannot certify socket denial:',e); sys.exit(2)\n"
                       "else:\n print('Unsafe: raw Unix socket accessible'); sys.exit(1)\n")
            yield [INTERPRETER, "-c", program, endpoint]


def dependencies(plan):
    """Validate a role-independent declaration without running plan-authored code."""
    value = read_json(local_file(plan, "dependencies.json"))
    allowed = {"schema_version", "required_tools", "run_local_setup", "external_requirements"}
    if not isinstance(value, dict) or set(value) - allowed or type(value.get("schema_version")) is not int or value["schema_version"] != 1:
        raise ValueError("dependencies.json must use schema_version 1 and the documented fields")
    rows = value.get("required_tools")
    if not isinstance(rows, list):
        raise ValueError("dependencies.json requires a required_tools array")
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"name", "roles", "reason"}:
            raise ValueError("Each required tool needs name, roles and reason")
        if not isinstance(row["name"], str) or row["name"] not in TOOLS or row["name"] in seen:
            raise ValueError("Required tool names must be unique registered probes")
        seen.add(row["name"])
        if not isinstance(row["roles"], list) or not row["roles"] or any(role not in ROLES for role in row["roles"]) or len(set(row["roles"])) != len(row["roles"]):
            raise ValueError("Required tool roles must be unique pipeline roles")
        if not isinstance(row["reason"], str) or not row["reason"].strip():
            raise ValueError("Each required tool needs a nonempty reason")
    for key in ("run_local_setup", "external_requirements"):
        rows = value.setdefault(key, [])
        if not isinstance(rows, list) or any(not isinstance(row, dict) or set(row) != {"name", "strategy"} or
                any(not isinstance(row[field], str) or not row[field].strip() for field in row) for row in rows):
            raise ValueError(f"{key} must contain name/strategy objects")
    return value


def process(argv, cwd, directory, *, environment=None, timeout=180, payload=None):
    """Keep diagnostics outside deliverables and stop timed-out child groups."""
    directory.mkdir(parents=True, exist_ok=True)
    write_json(directory / "invocation.json", {"argv": argv, "cwd": str(cwd), "at": now()})
    with (directory / "stdout.log").open("w") as out, (directory / "stderr.log").open("w") as err:
        child = subprocess.Popen(argv, cwd=cwd, env=environment, stdin=subprocess.PIPE,
                                 stdout=out, stderr=err, text=True, start_new_session=True)
        try:
            child.communicate(payload, timeout=timeout)
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            from .backends import terminate
            terminate(child)
            raise
    return child.returncode


def observed_checks(directory, names, code):
    if code != 0:
        return {name: {"status": "not_run", "reason": "probe runner failed; inspect saved stderr", "exit_code": code}
                for name in [*names, "workspace"]}
    try:
        value = read_json(directory / "stdout.log")
        expected = {*names, "workspace"}
        if not isinstance(value, dict) or set(value) != expected or any(
                not isinstance(row, dict) or row.get("status") not in ("pass", "fail", "not_run") for row in value.values()):
            raise ValueError("Invalid preflight result")
        return value
    except (ValueError, OSError):
        return {name: {"status": "not_run", "reason": "invalid probe response"} for name in [*names, "workspace"]}


def inspect_environment(root, config, output, declaration=None):
    """Check inventory before planning or required tools after a frozen proposal."""
    from .backends import AgentRequest
    root, output = Path(root), Path(output)
    output.mkdir(parents=True, exist_ok=True)
    required = declaration["required_tools"] if declaration is not None else []
    selected = {row["name"] for row in required} if declaration is not None else {"python", "git", "node", "npm", "uv", "docker", "docker-compose"}
    if "docker-compose" in selected:
        selected.add("docker")
    selected.add("python")
    probes = {name: TOOLS[name] for name in sorted(selected)}
    host = output / "host"
    host.mkdir()
    (host / "probe.py").write_text(PROBE_PROGRAM)
    (output / ".tmp").mkdir()
    host_code = process([sys.executable, str(host / "probe.py"), json.dumps(probes)], output, host, timeout=160)
    host_checks = observed_checks(host, probes, host_code)
    command_argv = resolve_command(config["command"])
    executable = shutil.which(command_argv[0])
    host_checks["backend"] = {"status": "pass" if executable else "fail", "executable": executable}
    results = {}
    for role in ROLES:
        cwd = root / "workspaces" / role
        (cwd / ".tmp").mkdir(exist_ok=True)
        directory = output / "roles" / role
        directory.mkdir(parents=True)
        names = selected if declaration is None else {"python"} | {row["name"] for row in required if role in row["roles"]}
        if "docker-compose" in names:
            names.add("docker")
        commands = {name: TOOLS[name] for name in sorted(names)}
        request = AgentRequest(role, cwd, "", {}, None, directory, root / "STOP")
        if config["backend"] == "codex" and config["codex_isolation"]:
            try:
                with isolated_codex(config, request, authenticate=False) as (environment, overrides), socket_probe() as boundary:
                    commands = {**commands, "socket_isolation": boundary}
                    probe = cwd / ".tmp" / "preflight-probe.py"
                    probe.write_text(PROBE_PROGRAM)
                    argv = [*config["command"], "sandbox", "-P", "benchsage-isolated", "--include-managed-config", "-C", str(cwd)]
                    for option in [*config["codex_config"], *overrides]:
                        argv += ["-c", option]
                    # Resolve through the venv symlink: the sandbox allows the
                    # real interpreter (sys.base_prefix) but masks the checkout
                    # that holds the venv entry point.
                    argv += ["--", INTERPRETER, str(probe), json.dumps(commands)]
                    code = process(argv, cwd, directory, environment=environment)
                    results[role] = {"scope": "codex-role-permissions", "checks": observed_checks(directory, commands, code)}
            except (OSError, ValueError, subprocess.TimeoutExpired) as error:
                results[role] = {"scope": "codex-role-permissions", "checks": {
                    name: {"status": "not_run", "reason": str(error)} for name in [*names, "workspace", "socket_isolation"]}}
        elif config["preflight_command"]:
            payload = json.dumps({"protocol_version": 1, "role": role, "cwd": str(cwd),
                                  "probes": commands, "check_workspace": True})
            try:
                code = process(resolve_command(config["preflight_command"]), cwd, directory, payload=payload)
                checks = observed_checks(directory, commands, code)
            except (OSError, subprocess.TimeoutExpired) as error:
                checks = {name: {"status": "not_run", "reason": str(error)} for name in [*names, "workspace"]}
            results[role] = {"scope": "operator-adapter-reported", "checks": checks}
        else:
            results[role] = {"scope": "agent-permissions-unverified", "checks": {
                name: {"status": "not_run", "reason": "Configure preflight_command for this backend"} for name in [*names, "workspace"]}}
    baseline_ready = host_checks["python"]["status"] == "pass" and host_checks["backend"]["status"] == "pass"
    if config["backend"] == "codex" and config["codex_isolation"] or config["preflight_command"]:
        baseline_ready &= all(row["checks"][name]["status"] == "pass" for row in results.values() for name in ("python", "workspace"))
    if config["backend"] == "codex" and config["codex_isolation"]:
        baseline_ready &= all(row["checks"]["socket_isolation"]["status"] == "pass" for row in results.values())
    failures = []
    for row in required:
        names = [row["name"]] + (["docker"] if row["name"] == "docker-compose" else [])
        for role in row["roles"]:
            for name in names:
                if results[role]["checks"][name]["status"] != "pass":
                    failures.append({"role": role, "tool": name, "status": results[role]["checks"][name]["status"]})
    report = {"at": now(), "model_calls": 0, "host": host_checks, "roles": results,
              "baseline_ready": bool(baseline_ready), "required_ready": bool(baseline_ready and not failures),
              "required_failures": failures, "declaration": declaration,
              "budget": {key: config[key] for key in ("max_turns_per_stage", "turn_timeout_seconds", "max_plan_refinements", "max_refinements")},
              "limitations": ["Tool startup probes do not certify container mounts, complete dependencies, source rights, external credentials, semantic grading, or benchmark validity.",
                              "For isolated Codex roles, raw Unix socket denial is a mandatory baseline check. Tool startup does not certify all Docker features. Setup and external requirements still need validation."]}
    write_json(output / "report.json", report)
    lines = ["# Environment preflight", "", f"Observed: {report['at']}; model calls: 0.", "",
             f"Baseline ready: {report['baseline_ready']}; required tools ready: {report['required_ready']}.", "",
             "Host availability and role permission results are separate. Only role passes establish tool startup in that role.", "",
             "| Tool | Host | Planner | Plan Reviewer | Builder | Verifier |", "|---|---|---|---|---|---|"]
    for name in sorted(selected):
        lines.append("| " + " | ".join([name, host_checks[name]["status"], *[results[role]["checks"].get(name, {}).get("status", "not requested") for role in ROLES]]) + " |")
    if config["backend"] == "codex" and config["codex_isolation"]:
        lines.append("| Raw Unix socket denial | not applicable | " + " | ".join(results[role]["checks"]["socket_isolation"]["status"] for role in ROLES) + " |")
    if config["backend"] == "codex" and config["codex_isolation"] and config.get("docker_broker"):
        lines += ["", "## Docker access", "",
                  "Docker uses a role-scoped CLI subset. Build and run have no container network; prefetch dependencies through the role public-web proxy. On Fake-IP DNS hosts, use benchsage-fetch PUBLIC_URL WORKSPACE_FILE for TLS-verified public downloads. Anonymous public image pulls are available when agent_network is true.",
                  "Directory -v syntax copies a snapshot into an owned Docker volume and returns writable results after commands; it is not a live host bind mount. Transfers are file/directory-only and bounded to 64 MiB.",
                  "Images and volumes are private to each run and role. Verifier rebuilds a candidate from its scratch copy. BuildKit, stdin/TTY, file mounts, ports, privileged flags and full Compose orchestration are unsupported; docker --help describes the subset."]
    lines += ["", "## Construction budgets", "", json.dumps(report["budget"]), "", "## Limits", "", *report["limitations"]]
    if declaration is not None:
        lines += ["", "## Declared setup and external resources", "", json.dumps(declaration, indent=2)]
    (output / "report.md").write_text("\n".join(lines) + "\n")
    return report
