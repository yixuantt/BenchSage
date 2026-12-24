"""Bounded, file-only Docker messages shared by the trusted broker and its client."""

import base64
import io
from pathlib import PurePosixPath
import tarfile

MAX_BYTES = 64 * 1024 * 1024
MAX_MESSAGE = 2 * MAX_BYTES


def encode(data):
    if len(data) > MAX_BYTES:
        raise ValueError("Docker transfer exceeds 64 MiB")
    return base64.b64encode(data).decode("ascii")


def decode(value):
    if not isinstance(value, str) or len(value) > MAX_MESSAGE:
        raise ValueError("Invalid Docker transfer")
    data = base64.b64decode(value, validate=True)
    if len(data) > MAX_BYTES:
        raise ValueError("Docker transfer exceeds 64 MiB")
    return data


def archive(data):
    """Never extract caller-controlled archives on the trusted host."""
    result = []
    total = 0
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:*") as source:
        for member in source:
            path = PurePosixPath(member.name)
            if path.is_absolute() or ".." in path.parts or not (member.isdir() or member.isfile()):
                raise ValueError("Docker archives permit only confined regular files and directories")
            if member.sparse or member.name in seen or member.size < 0:
                raise ValueError("Sparse or duplicate archive entries are refused")
            seen.add(member.name)
            total += member.size
            if total > MAX_BYTES or len(result) >= 10000:
                raise ValueError("Docker archive exceeds transfer limits")
            if member.isfile():
                payload = source.extractfile(member).read()
            else:
                payload = b""
            result.append((member, payload))
    return result


def pack(entries):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as target:
        for member, data in entries:
            target.addfile(member, io.BytesIO(data) if member.isfile() else None)
    data = buffer.getvalue()
    if len(data) > MAX_BYTES:
        raise ValueError("Docker archive exceeds transfer limits")
    return data
