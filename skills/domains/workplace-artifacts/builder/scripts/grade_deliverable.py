#!/usr/bin/env python3
"""Offline teaching grader for small JSON artifact tasks; not production isolation."""
import argparse
import json
import math
from pathlib import Path
from typing import Any


def pointer_get(value: Any, pointer: str) -> Any:
    if pointer == "":
        return value
    if not pointer.startswith("/"):
        raise ValueError(f"JSON pointer must be empty or start with '/': {pointer}")
    current = value
    for token in pointer[1:].split("/"):
        token = token.replace("~1", "/").replace("~0", "~")
        if isinstance(current, list):
            if not token.isdigit() or int(token) >= len(current):
                raise KeyError(pointer)
            current = current[int(token)]
        elif isinstance(current, dict) and token in current:
            current = current[token]
        else:
            raise KeyError(pointer)
    return current


def finite_json_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def grade(spec: dict, submission_dir: Path) -> dict:
    artifact = submission_dir / spec["artifact"]
    result = {"task_id": spec["task_id"], "gate_pass": False, "status": "invalid", "earned": 0, "possible": 0, "score": 0.0, "checks": []}
    checks = spec.get("checks", [])
    result["possible"] = sum(int(c["points"]) for c in checks)
    try:
        if not artifact.is_file():
            raise ValueError("required artifact is missing")
        payload = json.loads(artifact.read_text(encoding="utf-8"), parse_constant=lambda x: (_ for _ in ()).throw(ValueError(f"non-finite JSON number: {x}")))
        if not isinstance(payload, dict):
            raise ValueError("top-level JSON value must be an object")
        required = spec.get("required_top_level_keys", [])
        missing = sorted(set(required) - set(payload))
        if missing:
            raise ValueError(f"missing top-level keys: {missing}")
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        result["gate_reason"] = str(exc)
        return result

    result["gate_pass"] = True
    result["status"] = "graded"
    for check in checks:
        points = int(check["points"])
        try:
            actual = pointer_get(payload, check["pointer"])
            if "map_field" in check:
                if not isinstance(actual, list) or any(not isinstance(row, dict) for row in actual):
                    raise ValueError("mapped value requires a list of objects")
                actual = [row.get(check["map_field"]) for row in actual]
            hit = type(actual) is type(check["equals"]) and actual == check["equals"]
            detail = "matched" if hit else f"expected {check['equals']!r}, got {actual!r}"
        except (KeyError, ValueError) as exc:
            hit, detail = False, f"unavailable: {exc}"
        earned = points if hit else 0
        result["earned"] += earned
        result["checks"].append({"id": check["id"], "points": points, "earned": earned, "hit": hit, "detail": detail})
    result["score"] = result["earned"] / result["possible"] if result["possible"] else 0.0
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--submission", type=Path, required=True)
    args = parser.parse_args()
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    output = grade(spec, args.submission)
    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if output["gate_pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
