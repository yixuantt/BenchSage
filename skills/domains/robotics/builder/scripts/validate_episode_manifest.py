#!/usr/bin/env python3
"""Validate public robotics episode JSONL rows and split-group isolation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable

REQUIRED = {"episode_id", "split", "seed", "scene_id"}
FORBIDDEN = {
    "target_pose", "goal_pose", "private_goal", "reference_path", "gold_actions",
    "grader", "evaluation_private", "oracle_state", "shortest_path_m",
}
SPLITS = {"train", "dev", "test"}


def load_rows(path: Path) -> list[dict]:
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"line {line_no}: invalid JSON: {exc.msg}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"line {line_no}: episode must be a JSON object")
        rows.append(row)
    return rows


def validate(rows: Iterable[dict], disjoint_by: str = "scene_id") -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    group_split: dict[str, str] = {}
    for index, row in enumerate(rows, 1):
        missing = REQUIRED - row.keys()
        if missing:
            errors.append(f"row {index}: missing required keys {sorted(missing)}")
            continue
        episode_id = row["episode_id"]
        if not isinstance(episode_id, str) or not episode_id:
            errors.append(f"row {index}: episode_id must be a nonempty string")
        elif episode_id in seen:
            errors.append(f"row {index}: duplicate episode_id {episode_id!r}")
        seen.add(episode_id)
        if row["split"] not in SPLITS:
            errors.append(f"row {index}: split must be one of {sorted(SPLITS)}")
        if not isinstance(row["seed"], int) or isinstance(row["seed"], bool) or row["seed"] < 0:
            errors.append(f"row {index}: seed must be a nonnegative integer")
        if not isinstance(row["scene_id"], str) or not row["scene_id"]:
            errors.append(f"row {index}: scene_id must be a nonempty string")
        leaked = FORBIDDEN.intersection(row.keys())
        if leaked:
            errors.append(f"row {index}: public row contains protected keys {sorted(leaked)}")
        if disjoint_by in row and row["split"] in SPLITS:
            group = row[disjoint_by]
            owner = group_split.setdefault(str(group), row["split"])
            if owner != row["split"]:
                errors.append(
                    f"row {index}: {disjoint_by}={group!r} crosses {owner!r} and {row['split']!r}"
                )
    if not seen:
        errors.append("manifest contains no episode rows")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="public episode JSONL")
    parser.add_argument("--disjoint-by", default="scene_id", help="group key required to stay in one split")
    args = parser.parse_args(argv)
    try:
        errors = validate(load_rows(args.manifest), args.disjoint_by)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("OK: manifest rows, protected fields, and split groups are valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
