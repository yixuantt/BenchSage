"""Private Codex discovery context and filesystem boundaries for each run."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from contextlib import ExitStack


from .storage import read_json, write_json
from .rpc_stream import JsonLines


DISABLED_FEATURES = ("plugins", "remote_plugin", "apps", "hooks", "memories", "multi_agent",
                     "skill_search", "browser_use", "computer_use",
                     "image_generation", "workspace_dependencies")


def discover(command, cwd, environment, overrides, log_dir):
    """Ask the installed runtime what it discovers; never infer from directory names."""
    argv = [*command, "app-server"]
    for option in overrides:
        argv += ["-c", option]
    log_dir.mkdir(parents=True, exist_ok=True)
    with (log_dir / "discovery.stderr.log").open("w") as errors:
        process = subprocess.Popen(argv, cwd=cwd, env=environment, stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=errors, bufsize=0,
                                   start_new_session=True)
        stream = JsonLines(process.stdout)

        def send(message):
            process.stdin.write((json.dumps(message) + "\n").encode("utf-8"))
            process.stdin.flush()

        def receive(identifier):
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                try:
                    message = stream.read()
                except EOFError as error:
                    raise ValueError(str(error)) from error
                if message is None:
                    if process.poll() is not None:
                        raise ValueError("Codex discovery process exited; inspect discovery.stderr.log")
                    continue
                if message.get("id") == identifier:
                    if "error" in message:
                        raise ValueError(f"Codex discovery rejected the request: {message['error']}")
                    return message["result"]
            raise ValueError("Codex skill discovery timed out")

        try:
            send({"id": 1, "method": "initialize", "params": {
                "clientInfo": {"name": "benchsage-isolation", "version": "0.1.0"},
                "capabilities": {"experimentalApi": True}}})
            receive(1)
            send({"method": "initialized", "params": {}})
            send({"id": 2, "method": "skills/list", "params": {
                "cwds": [str(cwd)], "forceReload": True}})
            result = receive(2)
            if any(entry.get("errors") for entry in result["data"]):
                raise ValueError("Skill discovery reported errors; isolation cannot be certified")
            return result
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            process.stdin.close()
            process.stdout.close()
            stream.close()


def toml_skills(skills):
    return "skills.config=[" + ",".join(
        "{path=" + json.dumps(path) + ",enabled=false}" for path in sorted(skills)) + "]"


def native_codex_binary(command):
    """Resolve the native Codex binary behind the npm launcher.

    The Linux sandbox re-executes the runtime as `codex-linux-sandbox` (argv[0]
    selects the helper mode) and resolves it through the sandboxed PATH. The
    npm `codex` entry is a JS launcher, so find the bundled ELF beside it.
    """
    launcher = shutil.which(command[0])
    if not launcher:
        raise ValueError(f"Codex executable not found on PATH: {command[0]}")
    resolved = Path(launcher).resolve()
    candidates = [resolved]
    candidates += sorted(resolved.parent.parent.glob("node_modules/@openai/codex-linux-*/vendor/*/bin/codex"))
    candidates += sorted(resolved.parent.parent.parent.glob("codex-linux-*/vendor/*/bin/codex"))
    for candidate in candidates:
        try:
            with candidate.open("rb") as stream:
                if stream.read(4) == b"\x7fELF":
                    return candidate
        except OSError:
            continue
    raise ValueError("Cannot locate the native Codex binary; the Linux sandbox helper cannot be provisioned")


def provision_sandbox_helpers(root, command):
    """Give the sandboxed PATH a resolvable `codex-linux-sandbox`.

    The CLI prepends a per-invocation symlink farm under CODEX_HOME to PATH,
    but our pinned shell_environment_policy replaces that PATH, and the farm
    lives under the denied private runtime anyway — so the helper would be
    unresolvable in the namespace ("bwrap: execvp codex-linux-sandbox"). Stage
    a deterministic farm inside the run and allow-list it with the binary.
    """
    native = native_codex_binary(command)
    helper_dir = root / "sandbox-bin"
    helper_dir.mkdir(parents=True, exist_ok=True)
    for name in ("codex-linux-sandbox", "codex-execve-wrapper", "apply_patch", "applypatch"):
        link = helper_dir / name
        if link.is_symlink() or link.exists():
            link.unlink()
        link.symlink_to(native)
    return helper_dir, native.parent


@contextmanager
def isolated_codex(config, request, *, authenticate=True):
    """Yield invocation environment/options; keep auth references out of artifacts."""
    root = request.stop_file.parent.resolve()
    private = root / "private-runtime"
    codex_home, home = private / "codex", private / "home"
    for directory in (private, codex_home, home):
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        directory.chmod(0o700)
    auth_source = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))) / "auth.json"
    auth_reference = codex_home / "auth.json"
    if authenticate and not auth_source.is_file():
        raise ValueError("Isolated Codex requires an existing file-backed CLI login")
    if authenticate and auth_reference.is_symlink():
        if auth_reference.resolve() != auth_source.resolve():
            raise ValueError("Unexpected private auth reference")
    elif authenticate and auth_reference.exists():
        # A previous CLI auth refresh may have replaced the temporary link. This
        # private auth material is never an output artifact and is discarded.
        auth_reference.unlink()
    if authenticate and not auth_reference.exists():
        auth_reference.symlink_to(auth_source.resolve())
    resources = ExitStack()
    try:
        environment = {key: os.environ[key] for key in (
            "PATH", "LANG", "LC_ALL", "TZ", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY",
            "SSL_CERT_FILE", "SSL_CERT_DIR") if key in os.environ}
        temporary = request.cwd / ".tmp"
        temporary.mkdir(exist_ok=True)
        # The Linux sandbox masks a deny entry with a per-directory tmpfs only
        # when the target already exists as a directory; otherwise it falls back
        # to a --ro-bind-data file mask, which collides with the runtime's own
        # tmpfs masks of .codex/.agents ("bwrap: Can't create file ...: Is a
        # directory"). Materialize both so the deny below takes the tmpfs path.
        for name in (".codex", ".agents"):
            (request.cwd / name).mkdir(exist_ok=True)
        if sys.platform != "darwin":
            helper_dir, native_dir = provision_sandbox_helpers(root, config["command"])
        environment.update(HOME=str(home), CODEX_HOME=str(codex_home), SHELL="/bin/bash",
                           TMPDIR=str(temporary), PYTHONDONTWRITEBYTECODE="1")
        # Custom model_providers resolve their env_key from the codex process
        # environment. It is deliberately absent from shell_values, so the
        # agent's shell never sees the builder credential.
        if "CODEX_API_KEY" in os.environ:
            environment["CODEX_API_KEY"] = os.environ["CODEX_API_KEY"]
        if config.get("docker_broker", False):
            from .docker_broker import docker_access
            environment.update(resources.enter_context(docker_access(config, request)))
        if sys.platform != "darwin":
            # bwrap resolves `codex-linux-sandbox` through the sandboxed PATH;
            # prepend our farm last so a broker-provided PATH cannot shadow it.
            environment["PATH"] = str(helper_dir) + ":" + environment.get("PATH", "")
        overrides = [f"features.{feature}=false" for feature in DISABLED_FEATURES]
        overrides += ["features.skip_host_skill_discovery=true", "features.network_proxy=true"]
        shell_values = {key: value for key, value in environment.items() if key in (
            "PATH", "LANG", "LC_ALL", "TZ", "HOME", "CODEX_HOME", "SHELL", "TMPDIR", "PYTHONDONTWRITEBYTECODE",
            "BENCHSAGE_DOCKER_CHANNEL", "BENCHSAGE_DOCKER_WORKSPACE", "BENCHSAGE_DOCKER_TIMEOUT", "BENCHSAGE_COMPOSE_CLIENT")}
        overrides += ['shell_environment_policy.inherit="none"', "shell_environment_policy.set={" +
                      ",".join(key + "=" + json.dumps(value) for key, value in shell_values.items()) + "}"]
        overrides += ['approval_policy="never"', "project_doc_max_bytes=0",
                      'web_search="live"' if config["agent_network"] else 'web_search="disabled"']
        discovery_dir = request.turn_dir / "isolation"
        preliminary = discover(config["command"], request.cwd, environment, overrides, discovery_dir)
        skills = {skill["path"] for entry in preliminary["data"] for skill in entry["skills"]}
        overrides.append(toml_skills(skills))
        result = discover(config["command"], request.cwd, environment, overrides, discovery_dir)
        enabled = [skill for entry in result["data"] for skill in entry["skills"] if skill.get("enabled", True)]
        write_json(discovery_dir / "skills.json", result)
        if enabled:
            raise ValueError("Codex still exposes enabled skills; refusing to start the agent")
        policy = {":root": "deny", ":minimal": "read", ":tmpdir": "write", ":slash_tmp": "deny",
                  str(request.cwd): "write", str(root / "inputs"): "read", str(root / "frozen"): "read",
                  str(Path(__file__).resolve().parent.parent): "deny",
                  str(Path(sys.base_prefix).resolve()): "read"}
        if sys.platform != "darwin":
            # The app-server builds a per-process `codex-linux-sandbox` symlink
            # farm under CODEX_HOME/tmp/arg0 and execs it by absolute path, so
            # the farm must be visible inside the namespace. Default-deny keeps
            # the rest of the private runtime (sessions, logs) sealed; the auth
            # reference stays explicitly masked. The private HOME is scratch.
            policy[str(codex_home / "tmp")] = "read"
            if authenticate:
                policy[str(codex_home / "auth.json")] = "deny"
            policy[str(home)] = "write"
            # The sandbox helper symlink and its native-binary target must be
            # visible in the namespace for bwrap's execvp to succeed.
            policy[str(helper_dir)] = "read"
            policy[str(native_dir)] = "read"
        if "BENCHSAGE_COMPOSE_CLIENT" in environment:
            policy[environment["BENCHSAGE_COMPOSE_CLIENT"]] = "read"
        for name in (".codex", ".agents"):
            policy[str(request.cwd / name)] = "deny"
        # Explicit denials retain the boundary if a runtime expands :minimal.
        for path in skills:
            policy[str(Path(path).parent)] = "deny"
        # A deny nested under another deny is redundant — and on Linux it breaks
        # sandbox construction: once the ancestor is masked with a read-only
        # tmpfs, the descendant's mask cannot create its mount point inside it
        # ("bwrap: Can't mkdir parents ...: Read-only file system").
        denied = sorted(path for path, access in policy.items() if access == "deny")
        for path in denied:
            if any(path.startswith(ancestor + "/") for ancestor in denied if ancestor != path):
                del policy[path]
        overrides += ['default_permissions="benchsage-isolated"']
        # CLI dotted override keys do not unquote path segments. Send paths as
        # keys inside a TOML table value, where quoted keys are parsed correctly.
        filesystem = ",".join(json.dumps(path) + "=" + json.dumps(access) for path, access in policy.items())
        overrides += ["permissions={benchsage-isolated={filesystem={" + filesystem +
                      "},network={enabled=" + str(config["agent_network"]).lower() + ',proxy_url="http://127.0.0.1:0",enable_socks5=false,domains={"*"="allow"},unix_sockets={}}}}']
        write_json(discovery_dir / "receipt.json", {
            "enabled_skills": 0, "discovered_skills": len(skills), "filesystem": policy,
            "network_enabled": config["agent_network"], "private_home": str(home),
            "docker_access": "Role-scoped file broker; native managed proxy denies raw Unix sockets" if config.get("docker_broker") else "Unavailable through the broker",
            "credential_handling": ("Temporary private reference, removed after invocation; no credential bytes logged"
                                    if authenticate else "No authentication reference created; model-free discovery and sandbox probes"),
        })
        yield environment, overrides
    finally:
        try:
            resources.close()
        finally:
            if authenticate and (auth_reference.exists() or auth_reference.is_symlink()):
                auth_reference.unlink()
