#!/usr/bin/env python3
"""Offline arithmetic/invariant checks for the authored multimodal fixtures."""

from __future__ import annotations

import json


def retrieval_scores(predicted: list[str], gold: set[str], pool: set[str]) -> dict[str, float | int]:
    unique = list(dict.fromkeys(predicted))
    invalid = sum(item not in pool for item in unique)
    valid = {item for item in unique if item in pool}
    tp = len(valid & gold)
    precision = tp / len(unique) if unique else 0.0
    recall = tp / len(gold) if gold else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1, "invalid_ids": invalid}


def interval_iou(a: tuple[float, float], b: tuple[float, float]) -> float:
    overlap = max(0.0, min(a[1], b[1]) - max(a[0], b[0]))
    union = max(a[1], b[1]) - min(a[0], b[0])
    return overlap / union if union > 0 else 0.0


def check() -> dict:
    # Interactive evidence: two independent records satisfy two milestones.
    returned_ids = {"f5", "tr-warning"}
    milestones = [{"f5"}, {"tr-warning"}]
    coverage = sum(bool(m & returned_ids) for m in milestones) / len(milestones)
    assert coverage == 1.0
    assert sum(bool(m & {"tr-warning"}) for m in milestones) / len(milestones) == 0.5

    # Streaming: correct timely trigger; early trigger does not match the window.
    gold_window = (6.0, 8.0)
    timely = 6.5
    timely_match = gold_window[0] <= timely <= gold_window[1]
    early_match = gold_window[0] <= 4.0 <= gold_window[1]
    assert timely_match and not early_match
    latency = timely - gold_window[0]
    assert latency == 0.5

    # Retrieval: a valid extra distractor lowers precision, but not recall.
    pool = {f"p{i:02d}" for i in range(1, 13)}
    gold = {"p02", "p07", "p11"}
    normal = retrieval_scores(["p02", "p03", "p07", "p11"], gold, pool)
    assert normal["precision"] == 0.75 and normal["recall"] == 1.0
    assert abs(normal["f1"] - 6 / 7) < 1e-12
    boundary = retrieval_scores(["p02", "p02", "p99"], gold, pool)
    assert boundary["precision"] == 0.5 and boundary["recall"] == 1 / 3
    assert abs(boundary["f1"] - 0.4) < 1e-12 and boundary["invalid_ids"] == 1

    # Structured environment: correct answer cannot substitute for state success.
    answer_ok = "October" == "October"
    state_ok = {"selected_month": "September"} == {"selected_month": "October"}
    assert answer_ok and not state_ok
    monthly_sales = [10, 9, 11, 10, 12, 11, 12, 10, 11, 6, 8, 9]
    drops = [monthly_sales[i] - monthly_sales[i - 1] for i in range(1, len(monthly_sales))]
    assert min(drops) == -5 and drops.index(-5) + 1 == 9  # October is index 9.

    # Artifact sessions collapse only on two consecutive degraded turns.
    degraded = [False, False, False, False, False, True, True, False, False, False]
    collapse_turn = next((i + 1 for i in range(1, len(degraded)) if degraded[i - 1] and degraded[i]), None)
    assert collapse_turn == 7

    # Audio-visual alignment: semantics and timing are separate dimensions.
    assert abs(interval_iou((3.2, 3.8), (3.0, 4.0)) - 0.6) < 1e-12
    assert interval_iou((5.5, 6.0), (3.0, 4.0)) == 0.0

    # Rubric gates dominate primary success, independently of aesthetic mean.
    rubric_mean = sum([4, 4, 5]) / 3
    assert rubric_mean == 13 / 3
    assert not all([True, False, True])

    return {
        "status": "ok",
        "interactive_milestone_coverage": coverage,
        "streaming_timely_trigger_latency_s": latency,
        "retrieval_normal": normal,
        "retrieval_invalid_duplicate_boundary": boundary,
        "structured_answer_pass_state_fail": {"answer": answer_ok, "state": state_ok},
        "artifact_collapse_turn": collapse_turn,
        "audio_visual_iou": {"in_tolerance": 0.6, "late": 0.0},
        "rubric_eligible_mean": rubric_mean,
        "invariant_groups": 7,
    }


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
