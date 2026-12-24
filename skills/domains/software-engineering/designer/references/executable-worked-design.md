# Worked design: behaviorally correct utility generation

**Authored synthetic example.** Request: “Measure whether a model can implement a small Python utility from a precise contract, including edge cases, without using external packages.” The intended claim is single-function behavioral correctness under a sandbox, not repository understanding or algorithmic contest ability.

## Task definition

Unit: one function implementation. Task asks for `safe_divide(numerator, denominator)`: accept finite Python ints/floats (excluding booleans), return `numerator / denominator` as a finite float; raise `ValueError` for zero denominator; raise `TypeError` for booleans or non-numeric inputs; raise `ValueError` if the computed result is non-finite. Preserve normal Python division precision. Initial state is Python 3.12 standard library only; candidate writes `solution.py`; evaluator imports only that file. No network. 10-minute wall clock and 3 file/tool actions. One answer, no hidden repair loop.

This contract deliberately chooses behavior tests over exact source matching because many implementations are equivalent. We do not include locale, Decimal, complex numbers, or custom numeric classes; adding them would change the task and oracle contract.

## Record and oracle

```json
{"task_id":"safe-divide-01","language":"python","runtime":"python:3.12-slim@sha256:<pinned-digest>","entry":"solution.py:safe_divide","limits":{"seconds":2,"memory_mb":128},"prompt_ref":"prompts/safe-divide-01.txt","hidden_tests_ref":"private://safe-divide-01/v1","split_group":"contract-family-safe-arithmetic-v1"}
```

Visible prompt includes examples: `(6,2) -> 3.0`, `(-3,2) -> -1.5`. Hidden suite tests `0/4`, `1/-0.0`, bool arguments, string, `1e308/1e-308` overflow, and a finite large result. The runner launches a fresh process, imports the submitted function, invokes one test case per worker with a strict timeout, captures exception type and output, and never evaluates generated test code. A required case passes iff return type/value or exception class matches the contract. Overall item success requires all hidden cases. Negative control: function always returns zero fails normal cases. Reference implementation must pass all tests before release; malformed submission and import error are distinct `invalid_submission` outcomes.

## Comparison and handoff

Compare one fixed model sample per prompt at pass@1, with temperature and token cap frozen. If measuring sampling, make five calls and report pass@5 using a fixed estimator and all five raw outputs. Do not count hidden test cases as independent benchmark items. Baselines are reference, zero-return negative, and a simple direct-generation model; all use identical prompt and runtime. Hold out related arithmetic contracts by generation family if extending this dataset. Report item pass, case pass fraction, invalid/import/timeouts, and category aggregates.

Builder receives the complete contract, runtime digest, exact task record, visible prompt, hidden test bundle, runner protocol, exception semantics, positive/negative controls, and report schema. Resolve `python:3.12-slim@sha256:<...>` to a real image digest before execution. This design is small enough to verify completely by hand.

