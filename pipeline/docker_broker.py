"""Trusted Docker subset. Caller bytes enter Docker, never host bind mounts."""

from contextlib import contextmanager
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tarfile
import threading
import time
import uuid

from .docker_client import options, last
from .docker_protocol import archive, decode, encode, pack, MAX_MESSAGE, MAX_BYTES
from .storage import read_json, write_json

LABEL = "org.benchsage.docker-owner"
SAFE_NAME = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.:/@-]{0,220}\Z")
BASE_IMAGES = {"python:3.11.9-slim-bookworm", "alpine:3.20", "ubuntu:24.04"}
def _find_compose() -> Path:
    for candidate in (
        Path("/Applications/Docker.app/Contents/Resources/cli-plugins/docker-compose"),
        Path.home() / ".docker/cli-plugins/docker-compose",
        Path("/usr/libexec/docker/cli-plugins/docker-compose"),
        Path("/usr/local/lib/docker/cli-plugins/docker-compose"),
        Path("/usr/lib/docker/cli-plugins/docker-compose"),
    ):
        if candidate.is_file():
            return candidate
    found = shutil.which("docker-compose")
    return Path(found) if found else Path("/Applications/Docker.app/Contents/Resources/cli-plugins/docker-compose")


COMPOSE = _find_compose()


class Broker:
    def __init__(self, root, role, workspace, network, timeout):
        self.root, self.role, self.workspace = Path(root), role, Path(workspace)
        self.directory = self.root / "private-runtime/docker" / role
        self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.state_file = self.directory / "state.json"
        if self.state_file.exists(): self.state = read_json(self.state_file)
        else:
            self.state = {"owner": "ab" + uuid.uuid4().hex, "images": {}, "containers": {}, "volumes": {}, "network": None}
            self.save()
        self.online, self.timeout = network, timeout
        self.binary = shutil.which("docker")
        self.config = self.directory / "client"
        self.config.mkdir(exist_ok=True)
        write_json(self.config / "config.json", {"auths": {}})
        self.endpoint = None
        if self.binary:
            endpoint = os.environ.get("DOCKER_HOST")
            if not endpoint:
                try:
                    p = subprocess.run([self.binary, "context", "inspect", "--format", "{{.Endpoints.docker.Host}}"], capture_output=True, text=True, timeout=10)
                    endpoint = p.stdout.strip() if p.returncode == 0 else None
                except (OSError, subprocess.TimeoutExpired):
                    endpoint = None
            if endpoint and endpoint.startswith("unix://"): self.endpoint = endpoint
        self.stop_event = threading.Event()
        self.child = None
        self.lock = threading.Lock()
        # An anchored FD prevents host writes through role-controlled path links.
        fd = os.open(self.workspace, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            try: os.mkdir(".docker-channel", mode=0o700, dir_fd=fd)
            except FileExistsError: pass
            self.channel_fd = os.open(".docker-channel", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
        finally: os.close(fd)
        self.channel = self.workspace / ".docker-channel"
        self.thread = threading.Thread(target=self.serve, name="benchsage-docker-" + role, daemon=True)

    def save(self): write_json(self.state_file, self.state)

    def physical(self, kind, logical):
        if not isinstance(logical, str) or not SAFE_NAME.fullmatch(logical): raise ValueError("Invalid Docker resource name")
        digest = hashlib.sha256(logical.encode()).hexdigest()[:24]
        return self.state["owner"] + "-" + kind + "-" + digest

    def command(self, args, data=None, check=True, timeout=None):
        if not self.binary or not self.endpoint: raise ValueError("A host Docker engine with a Unix endpoint is required")
        env = {key: os.environ[key] for key in ("PATH", "LANG", "LC_ALL", "SSL_CERT_FILE", "SSL_CERT_DIR") if key in os.environ}
        env["HOME"] = str(self.config)
        env["DOCKER_BUILDKIT"] = "0"
        # No host credential store, global CLI config or user hooks are loaded.
        argv = [self.binary, "--config", str(self.config), "--host", self.endpoint, *args]
        with (self.directory / "commands.jsonl").open("a") as log:
            log.write(json.dumps({"argv": args, "at": time.time()}) + "\n")
        import tempfile
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            with self.lock:
                if self.stop_event.is_set() and threading.current_thread() is self.thread:
                    raise ValueError("Docker role turn ended")
                child = subprocess.Popen(argv, env=env, stdin=subprocess.PIPE, stdout=out, stderr=err, start_new_session=True)
                self.child = child
            try:
                child.communicate(data, timeout=self.timeout if timeout is None else timeout)
            except subprocess.TimeoutExpired:
                from .backends import terminate
                terminate(child)
                raise ValueError("Docker operation exceeded its deadline")
            finally:
                with self.lock: self.child = None
            out.seek(0); err.seek(0); stdout, stderr = out.read(MAX_BYTES + 1), err.read(MAX_BYTES + 1)
        if len(stdout) > MAX_BYTES or len(stderr) > MAX_BYTES: raise ValueError("Docker output exceeds transfer limit")
        if check and child.returncode:
            raise ValueError(stderr.decode(errors="replace") or stdout.decode(errors="replace"))
        return {"exit_code": child.returncode, "stdout": encode(stdout), "stderr": encode(stderr)}

    def image(self, logical, platform=None):
        if logical in self.state["images"]: return self.state["images"][logical]
        if logical in self.state["images"].values(): return logical
        if logical == "scratch": return logical
        if not SAFE_NAME.fullmatch(logical) or (logical.startswith("sha256:") or re.match(r"ab[0-9a-f]{32}-", logical)) or re.fullmatch(r"[0-9a-f]{12,64}", logical):
            raise ValueError("Only role-owned images or public registry references are permitted")
        if not self.online and logical not in BASE_IMAGES:
            raise ValueError("Offline mode permits only configured cached public base images and role images")
        physical = self.physical("image", logical)
        first = logical.split("/", 1)[0]
        if "/" in logical and ("." in first or ":" in first or first == "localhost") and first not in {
                "docker.io", "ghcr.io", "quay.io", "mcr.microsoft.com"}:
            raise ValueError("Only anonymous public images from Docker Hub, GHCR, Quay and MCR are supported")
        if self.online:
            pull = ["pull"] + (["--platform", platform] if platform else []) + [logical]
            self.command(pull)
        else:
            self.command(["image", "inspect", logical])
        metadata = self.command(["image", "inspect", *(["--platform", platform] if platform else []), logical])
        description = json.loads(decode(metadata["stdout"]))[0]
        if description["Config"].get("OnBuild"):
            raise ValueError("Base images with ONBUILD triggers are refused")
        self.command(["tag", description["Id"], physical])
        self.state["images"][logical] = physical; self.save()
        return physical

    def owned(self, kind, logical):
        mapping = self.state[kind]
        if logical in mapping:
            value = mapping[logical]
            return value["name"] if isinstance(value, dict) else value
        aliases = [value["name"] if isinstance(value, dict) else value for value in mapping.values()]
        if logical in aliases: return logical
        raise ValueError(f"Docker resource is not owned by this role: {logical}")

    def container_key(self, identifier):
        if identifier in self.state["containers"]: return identifier
        for logical, value in self.state["containers"].items():
            if identifier == value["name"]: return logical
        raise ValueError("Unknown role container")

    def volume(self, logical):
        if logical in self.state["volumes"].values(): return logical
        if re.match(r"ab[0-9a-f]{32}-", logical): raise ValueError("Unowned physical Docker volume")
        if logical not in self.state["volumes"]:
            name = self.physical("volume", logical)
            self.command(["volume", "create", "--label", LABEL + "=" + self.state["owner"], name])
            self.state["volumes"][logical] = name; self.save()
        return self.state["volumes"][logical]

    def rewrite_context(self, payload, platform):
        entries = archive(decode(payload)); found = False; stages = set(); output = []
        for member, data in entries:
            if member.name == "Dockerfile":
                found = True
                lines = data.decode().replace("\\\n", " ").splitlines(); rewritten = []
                for line in lines:
                    text = line.strip()
                    if not text or text.startswith("#"):
                        if re.match(r"#\s*(syntax|escape)\s*=", text, re.I): raise ValueError("Custom Dockerfile frontends/escapes are not supported")
                        rewritten.append(line); continue
                    key, _, rest = text.partition(" "); key = key.upper(); rest = rest.strip()
                    if key not in {"FROM", "RUN", "COPY", "ADD", "ARG", "ENV", "WORKDIR", "USER", "CMD", "ENTRYPOINT", "LABEL", "EXPOSE", "VOLUME", "STOPSIGNAL", "SHELL", "HEALTHCHECK"}:
                        raise ValueError(f"Unsupported Dockerfile instruction: {key}")
                    if key == "FROM":
                        parts = rest.split(); extra = ""
                        if parts and parts[0].startswith("--platform="):
                            extra = parts.pop(0) + " "
                            if "$" in extra: raise ValueError("Dynamic FROM platforms are not supported")
                        if len(parts) not in (1, 3) or "$" in parts[0] or len(parts) == 3 and parts[1].lower() != "as": raise ValueError("Use literal FROM references and optional AS stage")
                        base = parts[0] if parts[0] in stages else self.image(parts[0], platform)
                        rewritten.append("FROM " + extra + base + (" AS " + parts[2] if len(parts) == 3 else ""))
                        rewritten.append("LABEL " + LABEL + "=" + self.state["owner"])
                        stages.add(str(len([x for x in stages if x.isdigit()])))
                        if len(parts) == 3: stages.add(parts[2])
                        continue
                    if key in {"COPY", "ADD"}:
                        match = re.match(r"--from=([^ ]+)\s+", rest)
                        if match and match[1] not in stages:
                            rest = "--from=" + self.image(match[1], platform) + " " + rest[match.end():]
                        if key == "ADD" and re.search(r"https?://|git@", rest): raise ValueError("Remote ADD is refused; download through the role network proxy into the build context")
                    if key == "RUN" and rest.startswith("--"): raise ValueError("BuildKit RUN mounts, entitlements and networking options are not supported")
                    rewritten.append(key + " " + rest)
                data = ("\n".join(rewritten) + "\n").encode(); member = copy.copy(member); member.size = len(data)
            output.append((member, data))
        if not found: raise ValueError("Build context must contain Dockerfile")
        return pack(output)

    def build(self, argv, payload):
        opts, args = options(argv, {"-t", "--tag", "-f", "--file", "--platform", "--build-arg", "--target"}, {"--no-cache", "--pull", "-q", "--quiet"})
        if len(args) != 1: raise ValueError("Build requires one context")
        logical = last(opts, "-t", "--tag", default="build-" + uuid.uuid4().hex[:12])
        if len(opts.get("-t", []) + opts.get("--tag", [])) > 1: raise ValueError("Build supports one tag")
        tag = self.physical("image", logical); platform = last(opts, "--platform")
        data = self.rewrite_context(payload, platform)
        flags = ["build", "--no-cache", "--force-rm", "--network", "none", "--memory", "1g", "--cpu-quota", "200000", "--label", LABEL + "=" + self.state["owner"], "-t", tag]
        for value in opts.get("--build-arg", []):
            if "=" not in value: raise ValueError("Build args require explicit NAME=VALUE; host environment inheritance is refused")
        for key in ("--platform", "--build-arg", "--target"):
            for value in opts.get(key, []): flags += [key, value]
        for key in ("-q", "--quiet"):
            if key in opts: flags.append(key)
        result = self.command([*flags, "-"], data=data, check=False)
        if result["exit_code"] == 0: self.state["images"][logical] = tag; self.save()
        return result

    def snapshot_volume(self, record):
        if set(record) != {"source", "target", "readonly", "destination", "archive"} or type(record["readonly"]) is not bool:
            raise ValueError("Invalid snapshot mount")
        if not isinstance(record["destination"], str): raise ValueError("Invalid snapshot destination")
        data = decode(record["archive"]); archive(data)
        key = "snapshot-" + uuid.uuid4().hex; volume = self.volume(key)
        helper = self.state["owner"] + "-transfer-" + uuid.uuid4().hex
        image = self.image("python:3.11.9-slim-bookworm")
        self.command(["create", "--name", helper, "--network", "none", "--label", LABEL + "=" + self.state["owner"],
                      "--mount", "type=volume,source=" + volume + ",target=/stage", "--entrypoint", "/bin/true", image])
        try: self.command(["cp", "-", helper + ":/stage"], data=data)
        except BaseException:
            self.command(["rm", "-f", helper], check=False)
            self.command(["volume", "rm", volume], check=False)
            self.state["volumes"].pop(key, None); self.save(); raise
        return {**record, "volume": volume, "helper": helper, "key": key}

    def exports(self, records):
        result = []
        for record in records:
            if not record["readonly"]:
                transfer = self.command(["cp", record["helper"] + ":/stage/.", "-"])
                data = decode(transfer["stdout"]); archive(data)
                result.append({"destination": record["destination"], "archive": encode(data)})
        return result

    def container(self, argv, records, create=False):
        valued = {"--name", "-e", "--env", "-w", "--workdir", "-u", "--user", "--entrypoint", "--platform", "--network", "--pids-limit", "--memory", "--cpus", "-v", "--volume"}
        opts, args = options(argv, valued, {"--rm", "-d", "--detach", "--read-only", "--init"})
        if not args: raise ValueError("Container requires an image")
        if any(len(opts.get(key, [])) > 1 for key in ("--name", "--network", "--platform")): raise ValueError("Duplicate singleton Docker option")
        logical = last(opts, "--name", default="container-" + uuid.uuid4().hex[:12])
        name = self.physical("container", logical)
        if logical in self.state["containers"]: raise ValueError("Container name already belongs to a prior instance; remove it first")
        requested = last(opts, "--network")
        if requested not in (None, "none"): raise ValueError("Container networking is disabled; prefetch dependencies through the role network proxy")
        if "--rm" in opts and ("-d" in opts or "--detach" in opts or create):
            raise ValueError("Use --rm only for attached run commands so snapshots can be exported before removal")
        network = "none"
        flags = ["create" if create else "run", "--name", name, "--network", network, "--label", LABEL + "=" + self.state["owner"],
                 "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--pids-limit", "256", "--memory", "1g", "--cpus", "2"]
        for value in opts.get("-e", []) + opts.get("--env", []):
            if "=" not in value: raise ValueError("Container environment requires explicit NAME=VALUE")
        for key in ("-e", "--env", "-w", "--workdir", "-u", "--user", "--entrypoint", "--platform"):
            for value in opts.get(key, []): flags += [key, value]
        for key in ("--rm", "-d", "--detach", "--read-only", "--init"):
            if key in opts: flags.append(key)
        for key in ("--pids-limit", "--memory", "--cpus"):
            if key in opts: raise ValueError("Resource-limit overrides are not supported")
        snapshots = []; used = set(); specs = opts.get("-v", []) + opts.get("--volume", [])
        try:
            for value in specs:
                parts = value.split(":")
                if len(parts) not in (2, 3) or not parts[1].startswith("/") or "," in parts[1] or len(parts) == 3 and parts[2] not in {"ro", "rw"}: raise ValueError("Use source:absolute-target[:ro|rw] mounts")
                source, target = parts[:2]; readonly = len(parts) == 3 and parts[2] == "ro"
                if target in used: raise ValueError("Duplicate container mount target")
                used.add(target)
                if source.startswith(("/", ".")):
                    matches = [r for r in records if r.get("source") == source and r.get("target") == target and r.get("readonly") == readonly]
                    if len(matches) != 1: raise ValueError("Host bind mounts require a validated snapshot payload")
                    item = self.snapshot_volume(matches[0]); snapshots.append(item); volume = item["volume"]
                else: volume = self.volume(source)
                flags += ["--mount", "type=volume,source=" + volume + ",target=" + target + (",readonly" if readonly else "")]
            image = self.image(args[0], last(opts, "--platform"))
            self.state["containers"][logical] = {"name": name, "snapshots": snapshots}; self.save()
            result = self.command([*flags, image, *args[1:]], check=False)
            result["exports"] = self.exports(snapshots)
            if "--rm" in opts:
                self.state["containers"].pop(logical, None); self.save()
                for record in snapshots:
                    self.command(["rm", "-f", record["helper"]], check=False)
                    self.command(["volume", "rm", record["volume"]], check=False)
                    self.state["volumes"].pop(record["key"], None)
                self.save()
            if create or "-d" in opts or "--detach" in opts: result["stdout"] = encode((logical + "\n").encode())
            return result
        except BaseException:
            for record in snapshots:
                self.command(["rm", "-f", record["helper"]], check=False)
                self.command(["volume", "rm", record["volume"]], check=False)
                self.state["volumes"].pop(record["key"], None)
            self.save()
            raise

    def compose(self, argv, request):
        if argv == ["version"]:
            if not COMPOSE.is_file(): raise ValueError("Compose renderer is not installed")
            p = subprocess.run([str(COMPOSE), "version"], capture_output=True, timeout=10)
            return {"exit_code": p.returncode, "stdout": encode(p.stdout), "stderr": encode(p.stderr)}
        opts, args = options(argv, {"-f", "--file", "-p", "--project-name"}, set())
        spec = request["compose"]
        if not isinstance(spec, dict) or set(spec) - {"name", "services", "volumes", "networks"}: raise ValueError("Unsupported Compose top-level feature")
        if not isinstance(spec.get("services"), dict) or not spec["services"] or not args: raise ValueError("Invalid Compose services")
        operation = args[0]
        flags, selected = options(args[1:], set(), {"-d", "--detach", "--build", "--rm"})
        if operation not in {"up", "down", "build", "run", "config"}: raise ValueError("Unsupported Compose operation")
        if operation == "run":
            if not selected or selected[0] not in spec["services"]: raise ValueError("Compose run requires a known service")
            selection, command = [selected[0]], selected[1:]
        else:
            if selected: raise ValueError("Only Compose run supports a service selection")
            selection, command = list(spec["services"]), None
        permitted = {"up": {"-d", "--detach", "--build"}, "run": {"-d", "--detach", "--rm", "--build"}, "build": set(), "down": set(), "config": set()}[operation]
        if set(flags) - permitted: raise ValueError("Unsupported Compose operation flag")
        project = spec.get("name", "compose")
        if not isinstance(project, str) or not SAFE_NAME.fullmatch(project): raise ValueError("Invalid Compose project")
        for name, volume in (spec.get("volumes") or {}).items():
            if set(volume or {}) - {"name"}: raise ValueError("External or driver-configured Compose volumes are refused")
        if set(spec.get("networks") or {}) - {"default"}: raise ValueError("Custom Compose networks are refused")
        for network in (spec.get("networks") or {}).values():
            if set(network or {}) - {"name", "ipam"} or (network or {}).get("ipam") not in (None, {}): raise ValueError("Custom Compose network options are refused")
        # Validate the entire specification before starting any workload.
        for name, service in spec["services"].items():
            allowed = {"image", "build", "command", "entrypoint", "environment", "working_dir", "user", "volumes", "networks", "init", "platform"}
            if not isinstance(service, dict) or set(service) - allowed: raise ValueError(f"Unsupported Compose service settings for {name}")
            if set(service.get("networks") or {}) - {"default"}: raise ValueError("Custom Compose networks are refused")
            for settings in (service.get("networks") or {}).values():
                if settings not in (None, {}): raise ValueError("Compose network aliases/options are refused")
            if service.get("build") and (not isinstance(service["build"], dict) or set(service["build"]) - {"context", "dockerfile", "args"}): raise ValueError("Unsupported Compose build setting")
            if not service.get("image") and not service.get("build"): raise ValueError("Compose service requires image or build")
            if isinstance(service.get("command"), str): raise ValueError("Use an argv array for Compose command")
            entrypoint = service.get("entrypoint")
            if entrypoint is not None and (not isinstance(entrypoint, list) or len(entrypoint) != 1): raise ValueError("Compose entrypoint supports one executable")
            if any(value is None for value in (service.get("environment") or {}).values()): raise ValueError("Compose environment values must be explicit")
            for mount in service.get("volumes", []):
                if set(mount) - {"type", "source", "target", "read_only", "bind"}: raise ValueError("Unsupported Compose mount setting")
                if mount.get("bind") not in (None, {}, {"create_host_path": True}): raise ValueError("Unsupported bind propagation")
                if mount["type"] not in {"bind", "volume"} or "source" not in mount: raise ValueError("Unsupported Compose mount type")
                if mount["type"] == "volume" and mount["source"] not in (spec.get("volumes") or {}): raise ValueError("Compose named volumes must be declared")
        if operation == "config": return {"exit_code": 0, "stdout": encode((json.dumps(spec, indent=2) + "\n").encode()), "stderr": ""}
        stdout, stderr, exports = b"", b"", []
        for name in selection:
            service = spec["services"][name]; logical = project + "_" + name
            if operation == "down":
                if logical in self.state["containers"]:
                    result = self.dispatch({"argv": ["rm", "-f", logical]})
                    if result["exit_code"]: return result
                    exports += result.get("exports", [])
                continue
            image = service.get("image", logical + ":latest")
            if service.get("build") and (operation == "build" or "--build" in flags or image not in self.state["images"]):
                build = service["build"]; build_flags = ["-t", image]
                if service.get("platform"): build_flags += ["--platform", service["platform"]]
                for key, value in (build.get("args") or {}).items(): build_flags += ["--build-arg", key + "=" + str(value)]
                result = self.build([*build_flags, "."], request["contexts"][name])
                stdout += decode(result["stdout"]); stderr += decode(result["stderr"])
                if result["exit_code"]: return result
            if operation == "build": continue
            run = ["--name", logical]
            if operation == "up" or "-d" in flags or "--detach" in flags: run.append("-d")
            if "--rm" in flags: run.append("--rm")
            for key, flag in (("working_dir", "-w"), ("user", "-u"), ("platform", "--platform")):
                if service.get(key): run += [flag, service[key]]
            if service.get("init"): run.append("--init")
            if service.get("entrypoint"): run += ["--entrypoint", service["entrypoint"][0]]
            for key, value in (service.get("environment") or {}).items(): run += ["-e", key + "=" + str(value)]
            for mount in service.get("volumes", []):
                source = mount["source"] if mount["type"] == "bind" else project + "_" + mount["source"]
                run += ["-v", source + ":" + mount["target"] + (":ro" if mount.get("read_only") else ":rw")]
            result = self.container([*run, image, *((command if command else service.get("command")) or [])], request["snapshots"].get(name, []))
            stdout += decode(result["stdout"]); stderr += decode(result["stderr"]); exports += result.get("exports", [])
            if result["exit_code"]: return result
        return {"exit_code": 0, "stdout": encode(stdout), "stderr": encode(stderr), "exports": exports}

    def dispatch(self, request):
        if not isinstance(request, dict) or set(request) - {"argv", "context", "mounts", "destination", "compose", "contexts", "snapshots"}: raise ValueError("Invalid Docker request fields")
        argv = request.get("argv")
        if not isinstance(argv, list) or not argv or len(argv) > 1024 or any(not isinstance(v, str) or "\x00" in v for v in argv): raise ValueError("Invalid Docker argv")
        op, args = argv[0], argv[1:]
        if op == "version":
            opts, remaining = options(args, {"--format", "-f"}, set())
            if remaining: raise ValueError("Invalid version arguments")
            return self.command(["version", *[v for k, values in opts.items() for value in values for v in (k, value)]])
        if op == "compose": return self.compose(args, request)
        if op == "build": return self.build(args, request["context"])
        if op in {"run", "create"}: return self.container(args, request.get("mounts", []), create=op == "create")
        if op == "pull":
            opts, values = options(args, {"--platform"}, set())
            if len(values) != 1: raise ValueError("pull requires an image")
            self.image(values[0], last(opts, "--platform"))
            return {"exit_code": 0, "stdout": encode((values[0] + "\n").encode()), "stderr": ""}
        if op == "exec":
            opts, values = options(args, {"-e", "--env", "-w", "--workdir", "-u", "--user"}, set())
            if len(values) < 2: raise ValueError("exec requires a container and command")
            for value in opts.get("-e", []) + opts.get("--env", []):
                if "=" not in value: raise ValueError("Container environment requires explicit NAME=VALUE")
            flags = [v for k, rows in opts.items() for value in rows for v in ((k,) if value is True else (k, value))]
            result = self.command(["exec", *flags, self.owned("containers", values[0]), *values[1:]], check=False)
            result["exports"] = self.exports(self.state["containers"][self.container_key(values[0])]["snapshots"])
            return result
        if op == "cp":
            if len(args) != 2 or (":" in args[0]) == (":" in args[1]): raise ValueError("cp requires one local directory and one container path")
            incoming = ":" not in args[0]; remote = args[1] if incoming else args[0]
            name, path = remote.split(":", 1)
            if not path.startswith("/"): raise ValueError("Use absolute container paths")
            container = self.owned("containers", name)
            if incoming:
                data = decode(request["context"]); archive(data)
                return self.command(["cp", "-", container + ":" + path], data=data, check=False)
            result = self.command(["cp", container + ":" + path.rstrip("/") + "/.", "-"], check=False)
            if result["exit_code"] == 0:
                archive(decode(result["stdout"]))
                result["exports"] = [{"destination": request["destination"], "archive": result["stdout"]}]; result["stdout"] = ""
            return result
        if op in {"start", "stop", "rm", "logs", "inspect"}:
            allowed = {"--format", "-f"} if op == "inspect" else ({"--tail"} if op == "logs" else set())
            switches = {"-f", "--force"} if op == "rm" else ({"-a", "--attach"} if op == "start" else set())
            opts, values = options(args, allowed, switches)
            if not values: raise ValueError(f"{op} requires role-owned container names")
            flags = [v for k, rows in opts.items() for value in rows for v in ((k,) if value is True else (k, value))]
            result = self.command([op, *flags, *[self.owned("containers", v) for v in values]], check=False)
            result["exports"] = [e for v in values for e in self.exports(self.state["containers"][self.container_key(v)]["snapshots"])]
            if op == "rm" and result["exit_code"] == 0:
                for value in values:
                    for record in self.state["containers"].pop(self.container_key(value))["snapshots"]:
                        self.command(["rm", "-f", record["helper"]], check=False)
                        self.command(["volume", "rm", record["volume"]], check=False)
                        self.state["volumes"].pop(record["key"], None)
                self.save()
            return result
        if op in {"ps", "images"}:
            opts, values = options(args, {"--format"}, {"-a", "--all", "-q", "--quiet"})
            if values: raise ValueError("List supports flags only")
            flags = [v for k, rows in opts.items() for value in rows for v in ((k,) if value is True else (k, value))]
            if op == "ps": return self.command(["ps", "--filter", "label=" + LABEL + "=" + self.state["owner"], *flags])
            return {"exit_code": 0, "stdout": encode(("\n".join(self.state["images"]) + "\n").encode()), "stderr": ""}
        if op == "volume":
            if len(args) != 2 or args[0] not in {"create", "inspect", "rm"}: raise ValueError("volume supports create/inspect/rm NAME only")
            action, name = args
            if action == "create":
                self.volume(name); return {"exit_code": 0, "stdout": encode((name + "\n").encode()), "stderr": ""}
            result = self.command(["volume", action, self.owned("volumes", name)], check=False)
            if action == "rm" and result["exit_code"] == 0: self.state["volumes"].pop(name); self.save()
            return result
        raise ValueError(f"Unsupported Docker operation: {op}")

    def serve(self):
        seen = set()
        while not self.stop_event.is_set():
            for name in os.listdir(self.channel_fd):
                if name in seen or not re.fullmatch(r"[0-9a-f]{32}\.request", name): continue
                seen.add(name)
                try:
                    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=self.channel_fd)
                    with os.fdopen(fd, "rb") as file:
                        info = os.fstat(file.fileno())
                        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_MESSAGE: raise ValueError("Invalid Docker request file")
                        data = file.read(MAX_MESSAGE + 1)
                    if len(data) > MAX_MESSAGE: raise ValueError("Docker message exceeds transfer limit")
                    answer = self.dispatch(json.loads(data))
                    if len(json.dumps(answer).encode()) > MAX_MESSAGE:
                        raise ValueError("Docker response exceeds transfer limit")
                except (OSError, ValueError, KeyError, TypeError, IndexError, tarfile.TarError, subprocess.TimeoutExpired) as error:
                    answer = {"exit_code": 125, "stdout": "", "stderr": encode(("Docker broker: " + str(error) + "\n").encode())}
                response = name.removesuffix(".request") + ".response"
                try:
                    fd = os.open(response + ".partial", os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=self.channel_fd)
                    with os.fdopen(fd, "w") as output: json.dump(answer, output)
                    os.replace(response + ".partial", response, src_dir_fd=self.channel_fd, dst_dir_fd=self.channel_fd)
                except OSError: pass
            self.stop_event.wait(.05)

    def cleanup(self):
        """Remove only this broker's labelled containers/volumes and image aliases."""
        owner = self.state["owner"]
        if not re.fullmatch(r"ab[0-9a-f]{32}", owner): raise ValueError("Invalid Docker ownership receipt")
        for kind, listing, removing in (
                ("containers", ["ps", "-a", "-q", "--filter", "label=" + LABEL + "=" + owner], ["rm", "-f", "-v"]),
                ("volumes", ["volume", "ls", "-q", "--filter", "label=" + LABEL + "=" + owner], ["volume", "rm"])):
            names = decode(self.command(listing)["stdout"]).decode().splitlines()
            if names: self.command([*removing, *names])
            self.state[kind] = {}
        for image in set(self.state["images"].values()):
            if not image.startswith(owner + "-image-"): raise ValueError("Unowned image in Docker receipt")
            # Untag only the private alias; retain public base-image cache.
            self.command(["image", "rm", "-f", image], check=False)
        # Legacy build intermediates carry the role label and no foreign tags.
        images = decode(self.command(["image", "ls", "-q", "--filter", "label=" + LABEL + "=" + owner])["stdout"]).decode().splitlines()
        for image in set(images):
            tags = json.loads(decode(self.command(["image", "inspect", "--format", "{{json .RepoTags}}", image])["stdout"])) or []
            if all(tag.startswith(owner + "-image-") for tag in tags): self.command(["image", "rm", "-f", image], check=False)
        self.state["images"] = {}; self.save()

    def close(self):
        with self.lock:
            self.stop_event.set()
            child = self.child
        if child:
            from .backends import terminate
            terminate(child)
        self.thread.join(timeout=12)
        if self.thread.is_alive(): raise ValueError("Docker broker did not stop")
        os.close(self.channel_fd)
        # Stop role workloads before returning control; keep data for explicit resume.
        if self.binary and self.endpoint:
            names = [value["name"] for value in self.state["containers"].values()]
            if names: self.command(["stop", "--time", "1", *names], check=False, timeout=10)


@contextmanager
def docker_access(config, request):
    if not config.get("docker_broker", True):
        yield {}; return
    broker = Broker(request.stop_file.parent, request.role, request.cwd, config["agent_network"], config["turn_timeout_seconds"])
    broker.thread.start()
    try:
        client = request.stop_file.parent / "inputs/docker-client"
        yield {"PATH": str(client) + os.pathsep + os.environ.get("PATH", ""),
               "BENCHSAGE_DOCKER_CHANNEL": str(broker.channel), "BENCHSAGE_DOCKER_WORKSPACE": str(request.cwd),
               "BENCHSAGE_DOCKER_TIMEOUT": str(config["turn_timeout_seconds"]),
               **({"BENCHSAGE_COMPOSE_CLIENT": str(COMPOSE)} if COMPOSE.is_file() else {})}
    finally: broker.close()


def prepare_client(inputs):
    client = Path(inputs) / "docker-client"; client.mkdir()
    source = Path(__file__).parent
    interpreter = str(Path(os.sys.executable).resolve())
    content = (source / "docker_client.py").read_text()
    (client / "docker").write_text("#!" + interpreter + "\n" + content)
    (client / "docker").chmod(0o755)
    shutil.copy2(source / "docker_protocol.py", client / "docker_protocol.py")
    (client / "benchsage-fetch").write_text("#!" + interpreter + "\n" + (source / "web_fetch.py").read_text())
    (client / "benchsage-fetch").chmod(0o755)


def cleanup_run(root):
    """Operator action under the controller lock; no engine-wide prune."""
    from .storage import lock
    root = Path(root).resolve()
    with lock(root):
        config = read_json(root / "inputs/config.json")
        if config["backend"] != "codex" or not config["codex_isolation"] or not config.get("docker_broker"):
            raise ValueError("This run did not enable the isolated Docker broker")
        roles = []
        for role in ("planner", "plan_reviewer", "builder", "verifier"):
            if not (root / "private-runtime/docker" / role / "state.json").exists(): continue
            broker = Broker(root, role, root / "workspaces" / role, False, 30)
            try: broker.cleanup(); roles.append(role)
            finally: os.close(broker.channel_fd)
        return roles
