"""POSIX checks for operator-owned evaluator artifacts, before reading or writing."""
import os
from pathlib import Path
import stat
import sys


class UnsafeState(ValueError):
    """The selected evaluator state can be influenced by a participant."""


def normalize_macos_root(path):
    """Translate macOS /tmp, /var, /etc root symlinks without resolving subpaths."""
    raw = os.path.abspath(path)
    if sys.platform == 'darwin':
        for prefix in ('/tmp', '/var', '/etc'):
            if (raw == prefix or raw.startswith(prefix + '/')) and os.path.islink(prefix):
                if os.readlink(prefix) == 'private' + prefix:
                    raw = '/private' + raw
                break
    return Path(raw)


def _fail(path, reason):
    raise UnsafeState(f'Unsafe evaluator state at {path}: {reason}. Use a private operator-owned directory outside every public export')


def check_state(path, recursive=False, creating=False):
    """Reject public workspaces, links, foreign owners and effective write grants.

    ACL write grants on Linux require the group-class write mask, which is also
    visible in st_mode. Reject that mask conservatively, even for a shared group
    containing only the operator. Sticky shared parents (such as /tmp) protect
    operator-owned children from replacement. A private ancestor prevents access
    to otherwise shared intermediate directories.
    """
    path = normalize_macos_root(path)
    chain = list(reversed((path, *path.parents)))
    private = False
    for index, entry in enumerate(chain):
        if entry.is_symlink():
            _fail(entry, 'symbolic links are forbidden')
        if (entry / 'EXPORT.json').exists() or (entry / 'view.json').exists():
            _fail(entry, 'public workspace')
        if not entry.exists():
            continue
        info = entry.stat()
        if private and info.st_uid != os.geteuid():
            _fail(entry, 'a non-operator owns a component below the private state root')
        if index == len(chain) - 1:
            if info.st_uid != os.geteuid() or info.st_mode & 0o022:
                _fail(entry, 'non-operator ownership or write permission')
        elif info.st_mode & 0o022 and (not private or info.st_mode & 0o002):
            child = chain[index + 1]
            sticky_child = bool(
                info.st_mode & stat.S_ISVTX
                and ((child.exists() and child.stat().st_uid == os.geteuid())
                     or (creating and not child.exists() and not child.is_symlink()))
            )
            if not sticky_child:
                _fail(entry, 'a shared parent permits replacement of evaluator state')
        if info.st_uid == os.geteuid() and stat.S_ISDIR(info.st_mode) and not info.st_mode & 0o077:
            private = True
    if recursive and path.exists():
        for entry in path.rglob('*'):
            if (entry / 'EXPORT.json').exists() or (entry / 'view.json').exists():
                _fail(entry, 'public workspace within evaluator state')
            if entry.is_symlink():
                _fail(entry, 'symbolic links are forbidden')
            info = entry.stat()
            if info.st_uid != os.geteuid() or info.st_mode & 0o022:
                _fail(entry, 'non-operator ownership or write permission')
    return path


def new_state(path):
    path = check_state(path, creating=True)
    if path.exists():
        raise ValueError('Evaluator output directory must be new')
    # Create any missing components privately; never inherit a permissive umask
    # or a parent's default ACL as effective participant permissions.
    missing = []
    parent = path
    while not parent.exists():
        missing.append(parent)
        parent = parent.parent
    for entry in reversed(missing):
        entry.mkdir(mode=0o700)
    check_state(path)
    return path
