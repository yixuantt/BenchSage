"""Atomic receipts and content-addressed artifact snapshots."""

from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile

REPO_ROOT = Path(__file__).resolve().parent.parent


def resolve_command(argv):
    """Resolve repo-relative script arguments (e.g. 'scripts/foo.py') to absolute paths."""
    resolved = list(argv)
    for idx, token in enumerate(resolved):
        if isinstance(token, str) and not Path(token).is_absolute() and "/" in token and (REPO_ROOT / token).is_file():
            resolved[idx] = str((REPO_ROOT / token).resolve())
    return resolved


def now():
    return datetime.now(timezone.utc).isoformat()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def manifest(root, *, record_fixtures=False):
    """Include file bytes, executable bits and empty directories; reject links."""
    root = Path(root)
    if not root.is_dir() or root.is_symlink():
        raise ValueError(f"Expected a real directory: {root}")
    entries = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root).as_posix()
        if path.is_symlink():
            if record_fixtures:
                entries[relative] = {"type": "symlink", "target": os.readlink(path)}
                continue
            raise ValueError(f"Snapshot cannot contain a symlink: {path}")
        if path.is_dir():
            entries[relative] = {"type": "directory"}
        elif path.is_file():
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
            entries[relative] = {"sha256": digest.hexdigest(), "executable": bool(
                path.stat().st_mode & (stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH))}
        else:
            if record_fixtures:
                entries[relative] = {"type": "special", "mode": stat.S_IFMT(path.lstat().st_mode)}
                continue
            raise ValueError(f"Unsupported snapshot entry: {path}")
    return entries


def fingerprint(entries):
    return hashlib.sha256(json.dumps(entries, sort_keys=True).encode()).hexdigest()


def freeze(source, destination):
    """Stage then atomically publish a copy, with a receipt outside the copy."""
    source, destination = Path(source), Path(destination)
    expected = manifest(source)
    if not any("sha256" in entry for entry in expected.values()):
        raise ValueError(f"Cannot freeze an empty artifact: {source}")
    receipt = destination.with_name(destination.name + ".manifest.json")
    if destination.exists():
        recorded = read_json(receipt)
        if manifest(destination) != recorded["entries"] or expected != recorded["entries"]:
            raise ValueError(f"Conflicting or modified snapshot: {destination}")
        return recorded
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".staging")
    if temporary.exists():
        shutil.rmtree(temporary)
    shutil.copytree(source, temporary)
    actual = manifest(temporary)
    if actual != expected or manifest(source) != expected:
        raise ValueError("Artifact changed during snapshot creation")
    recorded = {"sha256": fingerprint(actual), "entries": actual}
    write_json(receipt, recorded)
    temporary.replace(destination)
    return recorded


def freeze_report(source, destination):
    """Archive regular evidence and record incidental fixtures without following them."""
    source, destination = Path(source), Path(destination)
    expected = manifest(source, record_fixtures=True)
    fixtures = {name: entry for name, entry in expected.items()
                if entry.get("type") in {"symlink", "special"}}
    if not fixtures:
        return freeze(source, destination)
    metadata_name = "_snapshot-fixtures.json"
    if (source / metadata_name).exists() or (source / metadata_name).is_symlink():
        raise ValueError(f"Report reserves {metadata_name} for fixture metadata")
    destination.parent.mkdir(parents=True, exist_ok=True)

    def ignored(directory, names):
        return [name for name in names
                if (Path(directory) / name).relative_to(source).as_posix() in fixtures]

    with tempfile.TemporaryDirectory(prefix=".report-publication-", dir=destination.parent) as directory:
        staged = Path(directory) / "report"
        shutil.copytree(source, staged, ignore=ignored, symlinks=True)
        regular = {name: entry for name, entry in expected.items() if name not in fixtures}
        if manifest(staged) != regular or manifest(source, record_fixtures=True) != expected:
            raise ValueError("Report evidence changed during publication")
        write_json(staged / metadata_name, {
            "format_version": 1, "source_sha256": fingerprint(expected), "fixtures": fixtures,
            "handling": "Recorded without dereferencing; omitted from the frozen evidence tree",
        })
        return freeze(staged, destination)


def check_snapshot(path):
    path = Path(path)
    receipt = read_json(path.with_name(path.name + ".manifest.json"))
    # A receipt is saved before the final rename. Complete that publication after
    # an interruption only if the entire staged tree matches the saved identity.
    if not path.exists():
        staged = path.with_name(path.name + ".staging")
        if staged.is_dir() and not staged.is_symlink() and manifest(staged) == receipt["entries"] and \
                fingerprint(receipt["entries"]) == receipt["sha256"]:
            staged.replace(path)
    if manifest(path) != receipt["entries"] or fingerprint(receipt["entries"]) != receipt["sha256"]:
        raise ValueError(f"Frozen artifact was modified: {path}")
    return receipt["sha256"]


def _local_path(root, relative):
    """Resolve a relative path without permitting traversal or symlink aliases."""
    if not isinstance(relative, str) or not relative.strip() or Path(relative).is_absolute():
        raise ValueError("Artifact paths must be nonempty relative paths")
    if ".." in Path(relative).parts:
        raise ValueError(f"Artifact path cannot contain parent traversal: {relative}")
    root = Path(root).resolve()
    path = root / relative
    cursor = root
    for component in Path(relative).parts:
        cursor = cursor / component
        if cursor.is_symlink():
            raise ValueError(f"Artifact path cannot contain a symlink: {relative}")
    if not path.resolve().is_relative_to(root) or not path.exists():
        raise ValueError(f"Missing or escaping artifact: {relative}")
    return path


def local_file(root, relative, *, allow_empty=False):
    """Require a confined regular file; mandatory documents remain nonempty."""
    path = _local_path(root, relative)
    if not path.is_file():
        raise ValueError(f"Expected an artifact file: {relative}")
    if not allow_empty and not path.stat().st_size:
        raise ValueError(f"Empty artifact: {relative}")
    return path


def local_artifact(root, relative):
    """Accept a saved file or directory, retaining the snapshot's link policy."""
    path = _local_path(root, relative)
    if path.is_dir():
        manifest(path)  # Validate every descendant before accepting a directory.
        return path
    if not path.is_file():
        raise ValueError(f"Expected an artifact file or directory: {relative}")
    return path


@contextmanager
def lock(root):
    with (Path(root) / "controller.lock").open("a") as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("Another controller owns this run") from None
        try:
            yield
        finally:
            fcntl.flock(stream, fcntl.LOCK_UN)
