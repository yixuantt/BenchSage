#!/usr/bin/env python3
"""Score a tiny answer-plus-evidence fixture with no third-party dependencies."""

import json
import sys
from pathlib import Path


def score(task, passages, submission):
    known = {p["evidence_id"] for p in passages}
    gold = set(task["gold_evidence_ids"])
    cited_list = submission.get("cited_evidence", [])
    if len(cited_list) != len(set(cited_list)):
        raise ValueError("duplicate evidence IDs are invalid")
    cited = set(cited_list)
    unknown = cited - known
    if unknown:
        raise ValueError(f"unknown evidence IDs: {sorted(unknown)}")
    if not gold or gold - known:
        raise ValueError("gold evidence must be nonempty and present in corpus")
    answer = " ".join(submission.get("final_answer", "").casefold().split())
    expected = " ".join(task["gold_answer"].casefold().split())
    tp = len(cited & gold)
    precision = tp / len(cited) if cited else 0.0
    recall = tp / len(gold)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    exact = int(answer == expected)
    return {
        "answer_exact": exact,
        "evidence_precision": precision,
        "evidence_recall": recall,
        "evidence_f1": f1,
        "grounded_success": int(bool(exact and cited == gold)),
    }


def main(path):
    fixture = json.loads(Path(path).read_text(encoding="utf-8"))
    print(json.dumps({
        "task_id": fixture["task"]["task_id"],
        "normal": score(fixture["task"], fixture["passages"], fixture["submission"]),
        "boundary": score(fixture["task"], fixture["passages"], fixture["boundary_submission"]),
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 score_compositional.py FIXTURE.json")
    main(sys.argv[1])
