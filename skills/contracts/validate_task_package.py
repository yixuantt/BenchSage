#!/usr/bin/env python3
"""Check the local canonical package contract without running its runtime gates.

Requires Python 3.11+. Native upstream layouts need an adapter first. Literal
protected-path scans are a heuristic; this script cannot certify isolation.
"""
import argparse
import hashlib
import json
import math
import sys
import tomllib
from pathlib import Path

REQUIRED_FILES = ('task.toml', 'instruction.md', 'environment', 'solution', 'tests', 'oracle.json', 'provenance.json')
REQUIRED_TOML = ('task_id', 'statement.file', 'metadata.category', 'metadata.method', 'metadata.difficulty',
                 'metadata.stratum',
                 'verifier.entry', 'verifier.score_semantics', 'agent_visible.paths')
FAILURE_CLASSES = {'agent_failure', 'harness_error', 'invalid_submission', 'timeout', 'protected_file_violation'}
SOURCE_MATERIAL_KINDS = {'mined-repo', 'real-dataset', 'derived-real', 'synthetic-program', 'handwritten-diagnostic'}


def dig(table, dotted):
    value = table
    for part in dotted.split('.'):
        if not isinstance(value, dict) or part not in value:
            return None, False
        value = value[part]
    return value, True


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def local_path(package, value, label, issues):
    if not isinstance(value, str) or not value.strip():
        issues.append(f'{label} must be a nonempty relative path')
        return None
    path = Path(value)
    target = (package / path).resolve()
    if path.is_absolute() or not target.is_relative_to(package.resolve()):
        issues.append(f'{label} must remain inside the package: {value}')
        return None
    if not target.exists():
        phrase = 'missing' if label == 'boundary run script' else 'not found'
        issues.append(f'{label} {phrase}: {value}')
        return None
    return target


def check_local_provenance(package, provenance, bundle_root, issues):
    """Check explicit local artifacts and unambiguous relative source pointers.

    External URLs/opaque attribution notes are not fetched or treated as files.
    Local paths resolve from the task package and must stay within bundle_root.
    """
    references = []
    sources = provenance.get('source_material', [])
    if not isinstance(sources, list):
        issues.append('provenance.source_material must be a list')
        sources = []
    for index, record in enumerate(sources):
        if not isinstance(record, dict):
            issues.append(f'provenance.source_material[{index}] must be an object')
            continue
        kind = record.get('kind')
        if kind not in SOURCE_MATERIAL_KINDS:
            issues.append(f"provenance.source_material[{index}].kind must be one of: {', '.join(sorted(SOURCE_MATERIAL_KINDS))}")
        pointer = record.get('pointer')
        explicit = record.get('reference_type') == 'local'
        relative = isinstance(pointer, str) and pointer.startswith(('./', '../', '/'))
        if explicit or relative:
            references.append((pointer, record.get('sha256'), f'source_material[{index}]'))
    artifacts = provenance.get('local_artifacts', [])
    if not isinstance(artifacts, list):
        issues.append('provenance.local_artifacts must be a list')
        artifacts = []
    for index, record in enumerate(artifacts):
        if not isinstance(record, dict):
            issues.append(f'provenance.local_artifacts[{index}] must be an object')
            continue
        references.append((record.get('path'), record.get('sha256'), f'local_artifacts[{index}]'))
    for value, sha, label in references:
        if not isinstance(value, str) or not value.strip():
            issues.append(f'provenance {label}: local path must be nonempty')
            continue
        target = (package / value).resolve()
        if Path(value).is_absolute() or not target.is_relative_to(bundle_root):
            issues.append(f'provenance {label}: local path escapes declared bundle root: {value}')
            continue
        if not target.is_file():
            issues.append(f'provenance {label}: local artifact missing/not a file: {value}')
            continue
        if sha is not None:
            if not isinstance(sha, str) or len(sha) != 64 or any(c not in '0123456789abcdef' for c in sha):
                issues.append(f'provenance {label}: sha256 must be 64 lowercase hex digits')
            elif hashlib.sha256(target.read_bytes()).hexdigest() != sha:
                issues.append(f'provenance {label}: local artifact sha256 mismatch: {value}')


def check(package: Path, bundle_root=None, *, warnings=None):
    package = package.resolve()
    bundle_root = Path(bundle_root).resolve() if bundle_root is not None else package
    issues = []
    warnings = warnings if warnings is not None else []
    if not package.is_relative_to(bundle_root):
        issues.append('task package is outside declared bundle root')
    for name in REQUIRED_FILES:
        if not (package / name).exists():
            issues.append(f'missing required file/directory: {name}')
    if issues:
        return issues
    for name in ('environment', 'solution', 'tests'):
        if not (package / name).is_dir():
            issues.append(f'{name} must be a directory')
    try:
        spec = tomllib.loads((package / 'task.toml').read_text())
    except (tomllib.TOMLDecodeError, OSError, UnicodeError) as exc:
        return [f'task.toml does not parse: {exc}']
    for dotted in REQUIRED_TOML:
        _, ok = dig(spec, dotted)
        if not ok:
            issues.append(f'task.toml missing required field: {dotted}')
    task_id = dig(spec, 'task_id')[0]
    if task_id is not None and task_id != package.name:
        issues.append(f'task_id {task_id!r} does not match directory name {package.name!r}')
    semantics = dig(spec, 'verifier.score_semantics')[0]
    if semantics not in ('binary', 'partial', 'continuous'):
        issues.append('verifier.score_semantics must be binary, partial or continuous')
    for key in ('limits.agent_timeout_sec', 'limits.verifier_timeout_sec'):
        value, declared = dig(spec, key)
        if declared and (not number(value) or value <= 0):
            issues.append(f'{key} must be a positive finite number')
    judge = dig(spec, 'verifier.judge')[0]
    if judge is not None and not isinstance(judge, dict):
        issues.append('verifier.judge must be a table')
        judge = {}
    judge = judge or {}
    model, protocol = judge.get('model', ''), judge.get('protocol', '')
    uses_judge, declared = dig(spec, 'verifier.uses_judge')
    if declared and not isinstance(uses_judge, bool):
        issues.append('verifier.uses_judge must be boolean')
    if uses_judge or model:
        if not isinstance(model, str) or not model.strip() or not isinstance(protocol, str) or not protocol.strip():
            issues.append('judge-based verifier requires nonempty verifier.judge.model and protocol')
    if declared and uses_judge is False and model:
        issues.append('verifier.uses_judge=false conflicts with a declared judge model')

    try:
        oracle = json.loads((package / 'oracle.json').read_text())
    except (json.JSONDecodeError, OSError, UnicodeError) as exc:
        return issues + [f'oracle.json does not parse: {exc}']
    if not isinstance(oracle, dict):
        return issues + ['oracle.json must be an object']
    if oracle.get('score_semantics') != semantics:
        issues.append('oracle.json score_semantics must match task.toml')
    gates = oracle.get('gates', {})
    if not isinstance(gates, dict):
        return issues + ['oracle.json gates must be an object']
    for gate, expected in (('gold', 1.0), ('nop', 0.0)):
        value = gates.get(gate)
        if not isinstance(value, dict):
            issues.append(f'oracle.json missing/invalid gates.{gate}')
            continue
        reward = value.get('expected_reward')
        if not number(reward) or reward != expected:
            issues.append(f'gates.{gate}.expected_reward must be {expected}')
        run = value.get('run')
        if gate == 'nop' and run != 'nop':
            issues.append('gates.nop.run must be nop (empty/absent submission)')
        elif gate == 'gold' and run != 'solution':
            path = local_path(package, run, 'gates.gold.run', issues)
            if path is not None and not path.is_file():
                issues.append('gates.gold.run must reference a file or the solution sentinel')
    boundaries = gates.get('boundary')
    if not isinstance(boundaries, list) or not boundaries:
        issues.append('oracle.json must declare at least one gates.boundary entry (a known-wrong solution that must fail)')
        boundaries = []
    names = set()
    for boundary in boundaries:
        if not isinstance(boundary, dict):
            issues.append('each gates.boundary entry must be an object')
            continue
        name = boundary.get('name')
        if not isinstance(name, str) or not name or name in names:
            issues.append('boundary names must be nonempty unique strings')
        else:
            names.add(name)
        reward = boundary.get('expected_reward')
        if not number(reward) or not 0 <= reward < 1:
            issues.append(f'boundary {name!r} expected_reward must be finite in [0,1)')
        path = local_path(package, boundary.get('run'), 'boundary run script', issues)
        if path is not None and not path.is_file():
            issues.append(f'boundary run script is not a file: {boundary.get("run")}')
    classes = oracle.get('failure_classes')
    if not isinstance(classes, list) or any(not isinstance(x, str) for x in classes) or set(classes) != FAILURE_CLASSES:
        issues.append('oracle.json failure_classes must match the five contract classes including harness_error')
    entry = local_path(package, dig(spec, 'verifier.entry')[0], 'verifier entry', issues)
    if entry is not None and not entry.is_file():
        issues.append('verifier entry must be a file')
    statement = local_path(package, dig(spec, 'statement.file')[0], 'statement.file', issues)
    if statement is not None and (not statement.is_file() or not statement.read_text().strip()):
        issues.append('instruction.md is empty or statement.file is not a file')
    try:
        provenance = json.loads((package / 'provenance.json').read_text())
        if not isinstance(provenance, dict):
            issues.append('provenance.json must be an object')
        else:
            check_local_provenance(package, provenance, bundle_root, issues)
    except (json.JSONDecodeError, OSError, UnicodeError) as exc:
        issues.append(f'provenance.json does not parse: {exc}')

    protected = oracle.get('protected_paths')
    visible = dig(spec, 'agent_visible.paths')[0]
    if not isinstance(protected, list) or not protected or any(not isinstance(x, str) for x in protected):
        issues.append('oracle.json must declare nonempty protected_paths')
        protected = []
    if not isinstance(visible, list) or not visible or any(not isinstance(x, str) for x in visible):
        issues.append('agent_visible.paths must be a nonempty list of relative paths')
        visible = []
    protected_targets = [local_path(package, p, 'protected path', issues) for p in protected]
    for value in visible:
        base = local_path(package, value, 'agent-visible path', issues)
        if base is None:
            continue
        for target in protected_targets:
            if target is not None and (base == target or target.is_relative_to(base) or base.is_relative_to(target)):
                issues.append(f'protected path overlaps agent-visible path: {value}')
        pages = base.rglob('*') if base.is_dir() else [base]
        for page in pages:
            if not page.is_file():
                continue
            if not page.resolve().is_relative_to(package.resolve()):
                issues.append(f'agent-visible file escapes package: {page.relative_to(package)}')
                continue
            text = page.read_text(errors='replace')
            for token in protected:
                if token.rstrip('/') and token.rstrip('/') in text:
                    warnings.append(f'protected path text {token!r} in agent-visible {page.relative_to(package)}; review actual access and answer leakage')
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path, help='canonical task package directory')
    parser.add_argument('--bundle-root', type=Path, help='declared reconstruction bundle; defaults to task package root')
    args = parser.parse_args()
    if not args.package.is_dir():
        print(f'not a directory: {args.package}', file=sys.stderr)
        return 2
    warnings = []
    issues = check(args.package, args.bundle_root, warnings=warnings)
    for warning in warnings:
        print(f'WARN {args.package.name}: {warning}')
    for issue in issues:
        print(f'FAIL {args.package.name}: {issue}')
    if issues:
        return 1
    print(f'OK {args.package.name}: static contract checks passed (runtime gates not run)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
