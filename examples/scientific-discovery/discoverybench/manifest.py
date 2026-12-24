"""Verify release hashes and inventory completeness using the standard library."""
import hashlib
from pathlib import Path, PurePosixPath

EXCLUSIONS = {'MANIFEST.sha256'}


def inventory(root):
    files = {}
    for path in sorted(root.rglob('*')):
        relative = path.relative_to(root).as_posix()
        parts = path.relative_to(root).parts
        if '__pycache__' in parts or '.pytest_cache' in parts or path.name == '.DS_Store':
            continue
        if path.is_symlink():
            raise ValueError('Symbolic links are forbidden: ' + relative)
        if path.is_file() and relative not in EXCLUSIONS:
            files[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    return files


def verify(root):
    expected = {}
    for line in (root / 'MANIFEST.sha256').read_text().splitlines():
        digest, relative = line.split('  ', 1)
        parts = PurePosixPath(relative)
        if (relative in expected or parts.is_absolute() or '..' in parts.parts or
                parts.as_posix() != relative or relative in EXCLUSIONS or
                len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest)):
            raise ValueError('Invalid manifest entry: ' + relative)
        expected[relative] = digest
    actual = inventory(root)
    failures = ['Missing: ' + p for p in sorted(expected.keys() - actual.keys())]
    failures += ['Unlisted: ' + p for p in sorted(actual.keys() - expected.keys())]
    failures += ['Changed: ' + p for p in sorted(actual.keys() & expected.keys()) if actual[p] != expected[p]]
    return len(expected), failures


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    try:
        count, failures = verify(root)
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(str(error))
        raise SystemExit(1)
    print(f'{count} files checked; {len(failures)} mismatches')
    for failure in failures:
        print(failure)
    raise SystemExit(bool(failures))
