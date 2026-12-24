#!/usr/bin/env python3
"""Deterministic scoring primitives for research benchmark fixtures.

Accepts parsed passage IDs, checklist verdicts, and SQLite delta tuples.
"""

from __future__ import annotations

import argparse
import json
import math
from collections.abc import Mapping, Sequence
from typing import Any


def retrieval_scores(returned: Sequence[str], relevant: Sequence[str], k: int) -> dict[str, float]:
    if k <= 0:
        raise ValueError("k must be positive")
    top = list(returned[:k])
    if len(top) != len(set(top)):
        raise ValueError("returned IDs must be unique")
    relevant_set = set(relevant)
    hits = len(set(top) & relevant_set)
    return {
        "precision_at_k": hits / k,
        "precision_returned": hits / len(top) if top else 0.0,
        "recall_at_k": hits / len(relevant_set) if relevant_set else 0.0,
    }


def aspect_recall(returned: Sequence[str], qrels_by_aspect: Mapping[str, Sequence[str]], k: int) -> float:
    if k <= 0:
        raise ValueError("k must be positive")
    aspects = list(qrels_by_aspect)
    if not aspects:
        return 0.0
    top = set(returned[:k])
    covered = sum(bool(top.intersection(qrels_by_aspect[a])) for a in aspects)
    return covered / len(aspects)


def ndcg_at_k(returned: Sequence[str], relevance: Mapping[str, float], k: int) -> float:
    if k <= 0:
        raise ValueError("k must be positive")
    if len(returned[:k]) != len(set(returned[:k])):
        raise ValueError("returned IDs must be unique")

    def dcg(scores: Sequence[float]) -> float:
        return sum((2**score - 1) / math.log2(rank + 2) for rank, score in enumerate(scores))

    actual = [float(relevance.get(item, 0)) for item in returned[:k]]
    ideal = sorted((float(x) for x in relevance.values()), reverse=True)[:k]
    ideal_dcg = dcg(ideal)
    return dcg(actual) / ideal_dcg if ideal_dcg else 0.0


def weighted_checklist(criteria: Sequence[Mapping[str, Any]], verdicts: Mapping[str, float | str]) -> dict[str, float | int]:
    """Require one verdict per criterion; explicit ``unknown`` is excluded and counted.

    Omission is a malformed judge response rather than an ``unknown`` verdict.
    Excludes ``unknown`` items from the weighted denominator while returning ``unknown_count``.
    """
    ids = [str(c["id"]) for c in criteria]
    if not ids:
        raise ValueError("criteria must not be empty")
    if len(ids) != len(set(ids)):
        raise ValueError("criterion IDs must be unique")
    extra = set(verdicts) - set(ids)
    if extra:
        raise ValueError(f"unknown criterion IDs: {sorted(extra)}")
    missing = set(ids) - set(verdicts)
    if missing:
        raise ValueError(f"missing criterion IDs: {sorted(missing)}")
    total_weight = 0.0
    earned = 0.0
    unknown = 0
    for criterion in criteria:
        cid = str(criterion["id"])
        weight = float(criterion["weight"])
        if not math.isfinite(weight) or weight <= 0:
            raise ValueError(f"criterion {cid} has invalid weight")
        if verdicts[cid] == "unknown":
            unknown += 1
            continue
        if isinstance(verdicts[cid], bool):
            raise ValueError(f"criterion {cid} verdict must not be boolean")
        verdict = float(verdicts[cid])
        if verdict not in (0.0, 0.5, 1.0):
            raise ValueError(f"criterion {cid} verdict must be 0, 0.5, or 1")
        total_weight += weight
        earned += weight * verdict
    return {"score": earned / total_weight if total_weight else 0.0, "unknown_count": unknown}


def delta_f1(expected: Sequence[tuple[Any, ...]], actual: Sequence[tuple[Any, ...]]) -> dict[str, float | int]:
    expected_set, actual_set = set(expected), set(actual)
    tp = len(expected_set & actual_set)
    fp = len(actual_set - expected_set)
    fn = len(expected_set - actual_set)
    precision = tp / (tp + fp) if tp + fp else (1.0 if not fn else 0.0)
    recall = tp / (tp + fn) if tp + fn else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall, "f1": f1}


def example_results() -> dict[str, Any]:
    retrieved = ["P02", "P04", "P01"]
    qrels = {"change": ["P02"], "failure_cause": ["P03"], "supporting_experiment": ["P04"]}
    criteria = [
        {"id": "O1", "weight": 2},
        {"id": "O2", "weight": 3},
        {"id": "O3", "weight": 2},
        {"id": "O4", "weight": 3},
    ]
    return {
        "retrieval_A": {
            **retrieval_scores(retrieved, ["P02", "P03", "P04"], 3),
            "aspect_recall_at_3": aspect_recall(retrieved, qrels, 3),
        },
        "open_question_C": weighted_checklist(criteria, {"O1": 1, "O2": 0.5, "O3": 1, "O4": 1}),
        "database_D": delta_f1(
            [("projects", "P7", "budget_usd", 42000)],
            [("projects", "P7", "budget_usd", 42000)],
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--examples", action="store_true", help="print the worked example scores")
    args = parser.parse_args()
    if not args.examples:
        parser.error("use --examples to print the bundled synthetic fixture scores")
    print(json.dumps(example_results(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
