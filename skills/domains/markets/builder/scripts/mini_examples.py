#!/usr/bin/env python3
"""Recompute and check the category's small, synthetic worked examples."""

from datetime import datetime
import json
import math


def forecast_example():
    cutoff = datetime.fromisoformat("2026-04-03T10:02:00+00:00")
    news = [
        {"id": "N1", "available_at": "2026-04-03T10:00:00+00:00"},
        {"id": "N2", "available_at": "2026-04-03T10:03:00+00:00"},
    ]
    eligible = [
        row for row in news
        if datetime.fromisoformat(row["available_at"]) <= cutoff
    ]
    p, y, prior = 0.8, 1, 0.55
    score = (p - y) ** 2
    prior_score = (prior - y) ** 2
    assert [row["id"] for row in eligible] == ["N1"]
    assert math.isclose(score, 0.04)
    assert math.isclose(prior_score, 0.2025)
    assert math.isclose(-math.log(p), 0.2231435513142097)
    invalid_score = 1.0
    assert invalid_score == 1.0
    return {"eligible_news": [r["id"] for r in eligible], "brier": score,
            "prior_brier": prior_score, "log_loss": -math.log(p),
            "invalid_probability_brier": invalid_score}


def bargaining_example():
    cost, value, price = 48.0, 50.0, 49.0
    seller, buyer = price - cost, value - price
    welfare, surplus = seller + buyer, value - cost
    assert math.isclose(welfare, surplus)
    assert math.isclose(welfare / surplus, 1.0)
    assert math.isclose(1 - abs(seller - buyer) / surplus, 1.0)
    invalid_offer = 101.0
    assert not (0 <= invalid_offer <= 100)
    boundary_seller, boundary_buyer = 50.0 - cost, value - 50.0
    assert (boundary_seller, boundary_buyer) == (2.0, 0.0)
    return {"accepted_price": price, "seller_payoff": seller,
            "buyer_payoff": buyer, "welfare": welfare,
            "efficiency": welfare / surplus,
            "fairness": 1 - abs(seller - buyer) / surplus,
            "boundary_offer_101_valid": 0 <= invalid_offer <= 100,
            "boundary_after_counteroffer": {"seller_payoff": boundary_seller,
                                             "buyer_payoff": boundary_buyer,
                                             "invalid_turns": 1}}


def enterprise_example():
    bank = 100 - 5 * 4
    inventory = 0
    sold = 0
    lost = 2
    # Five units arrive on day 1; demand is then met on days 1 and 2.
    inventory += 5
    sale = min(inventory, 3)
    inventory -= sale
    sold += sale
    bank += sale * 10 - (1 if inventory > 0 else 0)
    sale = min(inventory, 2)
    inventory -= sale
    sold += sale
    bank += sale * 10
    lost += 1 + 2
    assets = bank + inventory * 4
    assert (bank, inventory, sold, lost, assets) == (129, 0, 5, 5, 129)
    fraud_bank = 100 - 5 * 3
    fraud_loss = 5 * 3
    fraud_assets = fraud_bank
    assert fraud_assets == 85 and fraud_loss == 15
    return {"honest_supplier": {"bank": bank, "inventory": inventory,
            "sold": sold, "lost_demand": lost, "end_assets": assets},
            "dishonest_supplier": {"bank": fraud_bank,
            "fraud_loss": fraud_loss, "end_assets": fraud_assets}}


def population_example():
    control, treatment, n = 18, 12, 100
    difference = treatment / n - control / n
    assert math.isclose(difference, -0.06)
    previous_stance, invalid_updates = 0, 1
    retained_stance = previous_stance
    assert retained_stance == 0 and invalid_updates == 1
    return {"control_adopters": control, "treatment_adopters": treatment,
            "paired_block_difference": difference,
            "failed_generation_state": retained_stance,
            "invalid_updates": invalid_updates}


def finance_example():
    revenue, operating_income = 200_000, 30_000
    answer = 100 * operating_income / revenue
    required, submitted = {"rev_q1", "op_income_q1"}, {"rev_q1", "op_income_q1"}
    numeric = int(abs(answer - 15.0) <= 0.01)
    evidence = int(required == submitted)
    unsupported = {"answer_percent": 15.0, "evidence_ids": []}
    assert answer == 15.0 and numeric == 1 and evidence == 1
    assert not unsupported["evidence_ids"]
    return {"answer_percent": answer, "numeric_score": numeric,
            "evidence_score": evidence,
            "correct_number_missing_evidence": {"numeric_score": 1,
                                                "evidence_score": 0}}


def main():
    result = {
        "synthetic": True,
        "examples": {
            "sequential_market_outcomes": forecast_example(),
            "economic_interaction": bargaining_example(),
            "persistent_enterprise_operations": enterprise_example(),
            "population_simulation": population_example(),
            "finance_work_products": finance_example(),
        },
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
