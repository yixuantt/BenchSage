#!/usr/bin/env python3
"""Validate this library's frozen plan schema and concrete method handoff.

Standard library only. This is a checker for the bundled schema, not a general
JSON Schema implementation; unsupported schema features are rejected.
"""
import argparse
import json
import re
import sys
from pathlib import Path

KEYWORDS = {'$schema', 'title', 'description', 'type', 'required',
            'additionalProperties', 'properties', 'items', 'minItems',
            'minimum', 'pattern', 'enum'}
TYPES = {'object': lambda x: isinstance(x, dict),
         'array': lambda x: isinstance(x, list),
         'string': lambda x: isinstance(x, str),
         'integer': lambda x: type(x) is int,
         'boolean': lambda x: type(x) is bool}


def supported(schema):
    if not isinstance(schema, dict) or set(schema) - KEYWORDS:
        raise ValueError('unsupported bundled schema shape/keywords')
    if schema.get('type') not in (None, *TYPES):
        raise ValueError('unsupported bundled schema type')
    if 'additionalProperties' in schema and type(schema['additionalProperties']) is not bool:
        raise ValueError('only boolean additionalProperties is supported')
    for child in schema.get('properties', {}).values():
        supported(child)
    if 'items' in schema:
        supported(schema['items'])


def validate(value, schema, path='$'):
    issues = []
    kind = schema.get('type')
    if kind and not TYPES[kind](value):
        return [f'{path}: expected {kind}']
    if 'enum' in schema and value not in schema['enum']:
        issues.append(f'{path}: value outside enum')
    if 'minimum' in schema and value < schema['minimum']:
        issues.append(f'{path}: below minimum')
    if 'pattern' in schema and not re.search(schema['pattern'], value):
        issues.append(f'{path}: pattern mismatch')
    if isinstance(value, dict):
        for key in schema.get('required', []):
            if key not in value:
                issues.append(f'{path}: missing {key}')
        properties = schema.get('properties', {})
        if schema.get('additionalProperties') is False:
            for key in value.keys() - properties.keys():
                issues.append(f'{path}: unexpected {key}')
        for key, item in value.items():
            if key in properties:
                issues.extend(validate(item, properties[key], f'{path}.{key}'))
    if isinstance(value, list):
        if len(value) < schema.get('minItems', 0):
            issues.append(f'{path}: too few items')
        if 'items' in schema:
            for index, item in enumerate(value):
                issues.extend(validate(item, schema['items'], f'{path}[{index}]'))
    return issues


def check(plan_path, library_root=None):
    library = (library_root or Path(__file__).resolve().parent.parent).resolve()
    try:
        plan = json.loads(Path(plan_path).read_text())
        schema = json.loads((library / 'contracts/plan.schema.json').read_text())
        supported(schema)
        issues = validate(plan, schema)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return [f'plan/schema cannot be checked: {exc}']
    if issues:
        return issues
    directions = plan['sub_directions']
    ids = [d['id'] for d in directions]
    if any(not value.strip() for value in ids) or len(ids) != len(set(ids)):
        issues.append('sub-direction IDs must be nonempty and unique')
    if sum(d['quota'] for d in directions) != plan['target_scale']:
        issues.append('sum(quota) must equal target_scale')
    for direction in directions:
        methods = library / 'domains' / direction['domain'] / 'designer/sub-skills'
        method = direction['method']
        target = (methods / method / 'SKILL.md').resolve()
        if Path(method).is_absolute() or not target.is_relative_to(methods.resolve()) or not target.is_file():
            issues.append(f"{direction['id']}: method does not resolve inside the declared designer sub-skills: {method}")
    dependencies_path = Path(plan_path).resolve().parent / 'dependencies.json'
    if dependencies_path.is_file():
        try:
            dependencies = json.loads(dependencies_path.read_text())
            dep_schema = json.loads((library / 'contracts/dependencies.schema.json').read_text())
            supported(dep_schema)
            issues.extend(validate(dependencies, dep_schema, 'dependencies'))
        except (OSError, ValueError, TypeError, KeyError) as exc:
            issues.append(f'dependencies.json cannot be checked: {exc}')
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    parser.add_argument('--library-root', type=Path)
    args = parser.parse_args()
    issues = check(args.plan, args.library_root)
    for issue in issues:
        print(f'FAIL: {issue}')
    if not issues:
        print('OK: bundled plan schema, unique IDs, quota sum and designer routes passed; build/runtime not verified')
    return int(bool(issues))


if __name__ == '__main__':
    sys.exit(main())
