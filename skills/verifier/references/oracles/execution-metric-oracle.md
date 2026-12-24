# Verify execution-metric oracles

Supporting reference for the [shared verifier](../../SKILL.md). Use when submission execution produces a continuous or thresholded metric. See the [verifier digest](../../../references/verifier-digest.md), §1B, for source examples.

## Establish measurement semantics

Trace the measured quantity from execution to package reward. Check the declared units, optimization direction, feasibility requirements, reference values, thresholds/tolerances and reward mapping. Independently recompute a result or inspect a feasibility predicate when shared assumptions could hide an error.

A reference optimizer is an anchor unless optimality is established. Check how the scorer handles a valid submission outperforming it; do not assume a handcrafted solution or timed-out optimizer defines a proven ceiling. Missing or non-finite required reference values prevent a meaningful comparison.

## Reference and discriminating controls

Execute the reference through the candidate execution and scoring path. The current package contract requires gold reward 1.0 and empty-nop reward 0.0; raw metrics can use other scales. Interpret timing or stochastic measurements under the frozen tolerance/repeat protocol. Report a compatibility gap if the declared mapping cannot support those controls.

Use weak baselines as separate diagnostics when informative. They may earn legitimate nonzero scores and cannot replace the empty nop. Establish grader health before trusting a zero.

Select boundary probes according to the metric: values around a decision threshold, infeasible solutions with attractive objective values, or known shortcut strategies can expose different defects. Include relevant valid alternatives when a reference-specific acceptance band could reject a sound method. A failed probe must have exercised its intended behavior; a process crash alone cannot validate a numerical predicate.

## Repeatability and execution conditions

Check whether seeds, hardware, concurrency, clocks or external services materially affect measurement. Apply the declared repeat count, aggregation, time budget and acceptance rule. Rerunning gold can reveal instability; two matching verdicts do not establish general timing reliability. Do not increase budgets or widen tolerances after observing candidates to obtain a pass.

Reset relevant state, including generated artifacts, worker processes and caches. Keep protected reference outputs and private evaluation data outside participant access under the declared policy. When a source protocol relies on shared live stochastic state, preserve its required gold/candidate coordination; this is not a general ban on replaying saved results.

## Aggregation and failure ownership

Trace per-case measurements into the final aggregate. Preserve the declared task set, valid scored count, missing results and infrastructure-error count. Do not silently shrink the denominator or turn `harness_error` into a numeric zero; apply the frozen reporting/completeness policy and disclose any incomplete result.

A valid out-of-tolerance result is interpreted under the candidate scoring policy. Malformed candidate submissions are `invalid_submission`; trusted measurement/parser faults are `harness_error`. Non-finite or missing candidate outputs require attribution: candidate-invalid metrics and broken evaluator computations are different cases.
