"""Docker CLI subset using a role-local file channel; no engine socket access."""

import fnmatch
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import time
import uuid

try:
    from .docker_protocol import archive, decode, encode, MAX_MESSAGE, MAX_BYTES
except ImportError:
    from docker_protocol import archive, decode, encode, MAX_MESSAGE, MAX_BYTES


def options(argv, valued, switches):
    """Parse only documented flags; never silently discard an unknown option."""
    result, remaining = {}, []
    index = 0
    while index < len(argv):
        token = argv[index]
        if token == "--":
            remaining.extend(argv[index + 1:]); break
        key, separator, value = token.partition("=")
        if key in switches:
            if separator:
                raise ValueError(f"Unexpected value for {key}")
            result.setdefault(key, []).append(True)
        elif key in valued:
            if not separator:
                index += 1
                if index >= len(argv):
                    raise ValueError(f"Missing value for {key}")
                value = argv[index]
            result.setdefault(key, []).append(value)
        elif token.startswith("-"):
            raise ValueError(f"Unsupported Docker option: {token}")
        else:
            remaining.extend(argv[index:]); break
        index += 1
    return result, remaining


def last(opts, *keys, default=None):
    values = [v for k in keys for v in opts.get(k, [])]
    return values[-1] if values else default


def snapshot(location, dockerfile=None):
    root = Path(location).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Docker contexts and snapshot mounts must be directories")
    ignored = []
    ignore = root / ".dockerignore"
    if ignore.is_file():
        ignored = [line.strip().rstrip("/") for line in ignore.read_text().splitlines()
                   if line.strip() and not line.lstrip().startswith("#")]
        if any(line.startswith("!") for line in ignored):
            raise ValueError("Negated .dockerignore patterns are not supported by the Docker broker")
    buffer = io.BytesIO()
    def ignored_path(relative):
        return any(fnmatch.fnmatch(relative, pattern) or relative.startswith(pattern + "/") for pattern in ignored)
    def walk_error(error): raise error
    with tarfile.open(fileobj=buffer, mode="w", dereference=True) as target:
        for directory, dirs, files in os.walk(root, followlinks=False, onerror=walk_error):
            dirs[:] = [name for name in dirs if name not in {".docker-channel", ".tmp", ".codex", ".agents", "__pycache__", ".git"}
                       and not ignored_path((Path(directory) / name).relative_to(root).as_posix())]
            for name in sorted(dirs + files):
                path = Path(directory) / name
                relative = path.relative_to(root).as_posix()
                if ignored_path(relative): continue
                if path.is_symlink(): raise ValueError(f"Docker transfer refuses symlinks: {relative}")
                if not path.is_file() and not path.is_dir(): raise ValueError(f"Docker transfer refuses special files: {relative}")
                if dockerfile is not None and relative == "Dockerfile": continue
                if path.stat().st_size > MAX_BYTES or buffer.tell() + path.stat().st_size > MAX_BYTES:
                    raise ValueError("Docker snapshot exceeds transfer limit")
                target.add(path, arcname=relative, recursive=False)
        if dockerfile is not None:
            data = Path(dockerfile).read_bytes()
            info = tarfile.TarInfo("Dockerfile"); info.size = len(data)
            target.addfile(info, io.BytesIO(data))
    return encode(buffer.getvalue())


def restore(payload, destination):
    """Write under an anchored directory; never follow links from a container."""
    root = Path(destination).resolve()
    allowed = Path(os.environ["BENCHSAGE_DOCKER_WORKSPACE"]).resolve()
    if not root.is_relative_to(allowed):
        raise ValueError("Docker exports may write only to this role's workspace")
    root.mkdir(parents=True, exist_ok=True)
    directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for member, data in archive(decode(payload)):
            parts = Path(member.name).parts
            if not parts:
                continue
            fd = os.dup(directory)
            try:
                parents = parts if member.isdir() else parts[:-1]
                for part in parents:
                    try: os.mkdir(part, dir_fd=fd)
                    except FileExistsError: pass
                    next_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                    os.close(fd); fd = next_fd
                if member.isfile():
                    # Replace the directory entry rather than modifying an existing
                    # inode that could have hard links elsewhere.
                    temporary = ".benchsage-export-" + uuid.uuid4().hex
                    file_fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                                      0o600, dir_fd=fd)
                    try:
                        with os.fdopen(file_fd, "wb") as output:
                            output.write(data)
                            os.fchmod(output.fileno(), 0o755 if member.mode & 0o111 else 0o644)
                        os.replace(temporary, parts[-1], src_dir_fd=fd, dst_dir_fd=fd)
                    finally:
                        try: os.unlink(temporary, dir_fd=fd)
                        except FileNotFoundError: pass
            finally: os.close(fd)
    finally: os.close(directory)


def mounts(argv):
    result = []
    index = 0
    while index < len(argv):
        token = argv[index]
        key, separator, value = token.partition("=")
        if key in {"-v", "--volume"}:
            if not separator:
                index += 1
                if index == len(argv): raise ValueError("Missing mount value")
                value = argv[index]
            pieces = value.split(":")
            if len(pieces) not in (2, 3): raise ValueError("Use source:target[:ro] mounts")
            source, target = pieces[:2]
            if source.startswith(("/", ".")):
                readonly = len(pieces) == 3 and pieces[2] == "ro"
                if len(pieces) == 3 and pieces[2] not in {"ro", "rw"}: raise ValueError("Unsupported snapshot mount mode")
                path = Path(source).resolve(strict=True)
                if not readonly and not path.is_relative_to(Path(os.environ["BENCHSAGE_DOCKER_WORKSPACE"]).resolve()):
                    raise ValueError("Writable snapshot mounts must be inside this role's workspace")
                result.append({"source": source, "target": target, "readonly": readonly,
                               "destination": str(path), "archive": snapshot(path)})
        index += 1
    return result


def rpc(message):
    directory = Path(os.environ["BENCHSAGE_DOCKER_CHANNEL"])
    identifier = uuid.uuid4().hex
    request, response = directory / (identifier + ".request"), directory / (identifier + ".response")
    temporary = directory / (identifier + ".upload")
    data = json.dumps(message).encode()
    if len(data) > MAX_MESSAGE: raise ValueError("Docker request exceeds transfer limit")
    with temporary.open("xb") as stream: stream.write(data)
    temporary.replace(request)
    deadline = time.monotonic() + int(os.environ["BENCHSAGE_DOCKER_TIMEOUT"]) + 30
    try:
        while time.monotonic() < deadline:
            if response.exists():
                if response.is_symlink(): raise ValueError("Invalid Docker response link")
                if response.stat().st_size > MAX_MESSAGE: raise ValueError("Docker response exceeds transfer limit")
                value = json.loads(response.read_text())
                response.unlink()
                return value
            time.sleep(.05)
        raise ValueError("Docker broker did not respond before its deadline")
    finally:
        request.unlink(missing_ok=True)


def main():
    try:
        argv = sys.argv[1:]
        if not argv or argv[0] == "help" or argv[-1] == "--help":
            print("""BenchSage role-owned Docker CLI subset (unsupported options exit 125):
version [--format TEMPLATE]
build [-t TAG] [-f FILE] [--platform PLATFORM] [--build-arg NAME=VALUE] [--target STAGE] [--no-cache] DIRECTORY
run/create [--name NAME] [-d] [--rm] [-e NAME=VALUE] [-w DIR] [-u USER] [--entrypoint PROGRAM] [--platform PLATFORM] [--network none] [-v DIRECTORY:TARGET[:ro|rw]] IMAGE [ARGV...]
start [-a] NAME; exec [-e NAME=VALUE] [-w DIR] [-u USER] NAME ARGV...
cp DIRECTORY NAME:/absolute/path; cp NAME:/directory WORKSPACE_DIRECTORY
logs [--tail N] NAME; stop NAME; rm [-f] NAME; inspect [--format TEMPLATE] NAME
ps [-a] [-q] [--format TEMPLATE]; images; pull [--platform PLATFORM] PUBLIC_IMAGE
volume create/inspect/rm NAME
compose [-f FILE] [-p PROJECT] version/config/build/run [--rm] SERVICE [ARGV...]/up -d/down

Directory bind syntax uses isolated volume snapshots, not live host mounts.
Build/run containers have no network. Images/containers/volumes are private to this run and role.
Build args and environment require explicit NAME=VALUE. Transfers are bounded to 64 MiB.
BuildKit, stdin/TTY, file mounts, ports, privileged/host options and global administration are refused.
For public downloads, use benchsage-fetch PUBLIC_URL WORKSPACE_FILE through the native proxy.""")
            return 0
        message = {"argv": argv}
        op = argv[0]
        if op == "build":
            opts, args = options(argv[1:], {"-t", "--tag", "-f", "--file", "--platform", "--build-arg", "--target"}, {"--no-cache", "--pull", "-q", "--quiet"})
            if len(args) != 1 or args[0] == "-": raise ValueError("Use a local directory build context")
            file = last(opts, "-f", "--file", default=str(Path(args[0]) / "Dockerfile"))
            message["context"] = snapshot(args[0], file)
        if op in {"run", "create"}: message["mounts"] = mounts(argv[1:])
        if op == "cp":
            opts, args = options(argv[1:], set(), set())
            if len(args) != 2: raise ValueError("docker cp needs source and destination")
            if ":" not in args[0]: message["context"] = snapshot(args[0])
            else: message["destination"] = str(Path(args[1]).resolve())
        if op == "compose" and argv[1:] != ["version"]:
            opts, args = options(argv[1:], {"-f", "--file", "-p", "--project-name"}, set())
            if not args: raise ValueError("Missing compose operation")
            executable = os.environ.get("BENCHSAGE_COMPOSE_CLIENT")
            if not executable: raise ValueError("Compose config renderer is unavailable")
            flags = [v for key, values in opts.items() for value in values for v in (key, value)]
            config = subprocess.run([executable, *flags, "config", "--format", "json"], capture_output=True, timeout=30)
            if config.returncode: raise ValueError(config.stderr.decode(errors="replace"))
            spec = json.loads(config.stdout); contexts = {}; snapshots = {}
            for name, service in spec["services"].items():
                if service.get("build") and args[0] in {"build", "up", "run"}:
                    build = service["build"]; location = build["context"]
                    contexts[name] = snapshot(location, str(Path(location) / build.get("dockerfile", "Dockerfile")))
                records = []
                for mount in service.get("volumes", []):
                    if mount["type"] == "bind" and args[0] in {"up", "run"}:
                        source = mount["source"]; ro = bool(mount.get("read_only"))
                        records += mounts(["-v", source + ":" + mount["target"] + (":ro" if ro else ":rw")])
                snapshots[name] = records
            message.update(compose=spec, contexts=contexts, snapshots=snapshots)
        answer = rpc(message)
        for item in answer.get("exports", []): restore(item["archive"], item["destination"])
        sys.stdout.buffer.write(decode(answer.get("stdout", "")))
        sys.stderr.buffer.write(decode(answer.get("stderr", "")))
        return answer["exit_code"]
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired, tarfile.TarError) as error:
        print(f"Docker broker: {error}", file=sys.stderr)
        return 125


if __name__ == "__main__": sys.exit(main())
