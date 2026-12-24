#!/usr/bin/env python3
"""Score a small ordered-coordinate task using its natural-image answer key."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any


def score_task(task: dict[str, Any], answer: dict[str, Any], actions: list[dict[str, Any]]) -> dict[str, Any]:
    """Return score and diagnostics. Invalid clicks consume turns but never hit."""
    canvas = task["canvas"]
    sx = canvas["natural_width"] / canvas["display_width"]
    sy = canvas["natural_height"] / canvas["display_height"]
    expected = answer["targets"]
    hits: list[str] = []
    invalid = 0
    click_attempts = 0
    action_attempts = 0
    submitted = False

    for action in actions:
        action_attempts += 1
        if action.get("tool") == "submit":
            submitted = True
            break
        if action.get("tool") != "click":
            invalid += 1
            continue
        click_attempts += 1
        x, y = action.get("x"), action.get("y")
        if (isinstance(x, bool) or isinstance(y, bool) or
                not isinstance(x, (int, float)) or not isinstance(y, (int, float)) or
                not math.isfinite(x) or not math.isfinite(y) or
                x < 0 or y < 0 or x >= canvas["display_width"] or y >= canvas["display_height"]):
            invalid += 1
            continue
        x_nat, y_nat = x * sx, y * sy
        for target in expected:
            if math.hypot(x_nat - target["x"], y_nat - target["y"]) <= target["radius"]:
                hits.append(target["id"])
                break

    within_budget = (click_attempts <= task["max_clicks"] and
                     ("max_actions" not in task or action_attempts <= task["max_actions"]))
    correct_order = hits[:len(expected)] == [target["id"] for target in expected]
    success = submitted and within_budget and correct_order
    return {
        "task_id": task["task_id"], "success": int(success), "hits": hits,
        "invalid_actions": invalid, "submitted": submitted,
        "within_budget": within_budget, "click_attempts": click_attempts,
        "action_attempts": action_attempts,
    }


def main() -> int:
    if len(sys.argv) != 4:
        print("Usage: python3 interactive_score.py TASK.json ANSWER.json ACTIONS.json", file=sys.stderr)
        return 2
    try:
        task, answer, actions = (json.loads(Path(path).read_text()) for path in sys.argv[1:])
        print(json.dumps(score_task(task, answer, actions), sort_keys=True))
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        print(f"Invalid fixture: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
