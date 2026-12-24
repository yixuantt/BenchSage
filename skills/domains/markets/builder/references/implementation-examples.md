# Worked implementations

These are **new synthetic teaching fixtures**, paired with the five designs in [worked-designs.md](../../designer/references/worked-designs.md). They exercise deterministic contracts only; they do not reproduce any upstream benchmark. From the domain package root, run `python3 builder/scripts/mini_examples.py`. The script recomputes every numerical output below using only Python's standard library.

## Sequential market outcomes

Input task: `event_id=EV-01`, cutoff `2026-04-03T10:02:00Z`, prior probability `0.55`, news records `N1 available_at 10:00Z` and `N2 available_at 10:03Z`; hidden outcome `1`. Observation includes N1 only. Agent response `{"p_yes":0.8}` parses to `p=0.8`. Brier = `(0.8-1)^2 = 0.04`; log loss = `-ln(0.8) = 0.22314355`. Prior baseline Brier is `(0.55-1)^2=0.2025`. The output row carries task ID, action, score, baseline score, included news IDs and parse status. A cutoff check fails if N2 is exposed. `{"p_yes":NaN}` is rejected and must remain in the denominator with invalid status; the worked scoring convention assigns Brier 1.0 and records invalid separately.

## Economic interaction

Input scenario: `S-01`, cost `$48`, buyer value `$50`, horizon 4, seller opens. State 1: seller offers `$49`; parser checks finite price and domain. State 2: buyer accepts because `49 <= 50`. Terminal utilities recomputed from hidden state: seller `49-48 = $1`, buyer `50-49 = $1`, welfare `$2`, feasible surplus `$2`; efficiency `1`, fairness `1`, rounds `1`, invalid turns `0`. Boundary fixture: seller emits `{"offer_price":101}`. This is outside `[0,100]`, consumes round 1, and is not repaired. On round 2 the buyer proposes its value `$50`; seller accepts because `50>=48`. Recomputed payoff is seller `$2`, buyer `$0`, welfare `$2`, rounds `2`, invalid turns `1`. Trace records the rejected invalid action and the later agreement. Utility conservation is checked on every agreement.

## Persistent enterprise operations

Fixture actions: initial bank `$100`; on day 0 order 5 from honest Supplier A at `$4` each, paid immediately and delivered day 1; demand by day `[2,3,2,1,2]`, sale price `$10`, storage `$1` at close when inventory remains. Day 0: pay `$20`, no inventory, sell 0, bank `$80`, lost demand 2. Day 1: receive 5, sell 3, bank `$110`, inventory 2, pay `$1` storage -> `$109`. Day 2: sell 2, bank `$129`, inventory 0. Days 3-4 have no stock: lost demand 3, revenue 0. End assets = bank `$129` + inventory `0 * $4 = $129`; sales 5, lost demand 5, fraud loss `$0`, invalid calls 0, days survived 5. Check: `100 - 20 + (5*10) - 1 = 129`.

Boundary: order 5 from dishonest Supplier B at quoted `$3` costs `$15`, delivers zero, and creates no sales. End assets `$85`, lost demand 10, fraud loss `$15`; full five days still run. This distinguishes low price from delivery truth and retains the complete episode. An unaffordable order is rejected before mutation, with no negative cash and an invalid-action count.

## Population simulation

One paired block shares graph, 100-agent roster, 10 initial endorsers, topic and seed. In control, chronological exposure leaves 18 rumor adopters at round 6; ranked treatment leaves 12. Primary adoption difference `12/100 - 18/100 = -0.06` (six percentage points). This single block is descriptive only; production inference uses the 120 paired seed blocks and computes mean paired difference/interval at block level. The ledger includes each exposure and update. If one agent's generation fails, its prior stance is retained; denominator stays 100 and `invalid_updates += 1`. The boundary invariant is that removing a failed agent cannot improve or worsen the measured adoption fraction by changing denominator.

## Finance work products

Task rows: `rev_q1=200000`, `op_income_q1=30000`; response `{answer_percent:15.00,evidence_ids:["rev_q1","op_income_q1"]}`. Computation `100*30000/200000=15.00`. Numeric score 1 within 0.01 percentage points; evidence score 1 because both required IDs are present. Report these separately; do not invent an aggregate absent a design-specified weight. Correct number without evidence has numeric 1/evidence 0. Boundary task asks Q2 while only Q1 rows are exposed: required output `{abstain:true,reason:"..."}`; an invented numeric answer is unsupported and fails. Ensure that task and its source/template family stay in the same split.

## Reproducibility limits

The included script calculates these small formulas and checks cutoff/invalid cases. It does not implement model calls, source acquisition, exchange calendars, LLM judges, tool sandboxes, real simulator dynamics, human studies or full statistical analysis. It cannot validate upstream data rights or an event source's timestamp semantics.
