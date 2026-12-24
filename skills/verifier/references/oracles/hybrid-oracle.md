# Verify hybrid oracles

Supporting reference for the [shared verifier](../../SKILL.md). Use when several mechanisms contribute to package reward. Read the references for the active components as needed. Source examples appear in the [verifier digest](../../../references/verifier-digest.md), §1E.

## Understand the composition

Trace each component's input, result and failure status into the declared combination: conjunction, weighted sum, critical gating or another documented rule. Inspect the effective implementation, including weights, missing-result handling and short-circuit behavior. oracle.json's optional `composition` can record these details; `score_semantics` alone cannot encode them.

Record component outcomes separately from the combined score. A diagnostic fraction may differ from published binary reward, and a weighted rule may permit compensation between dimensions. Verify the actual declared semantics rather than assuming every hybrid is a conjunction.

## Establish component and combined behavior

Run the reference through the full scoring path; the current contract requires combined gold reward 1.0. For a conjunction, establish that every required component passed. For other rules, check the observed component vector against the frozen composition.

Run the actual empty nop and require combined reward 0.0. If the policy permits an early validity rejection, preserve later components as unexecuted. Exercise required components through other controls where necessary to establish their behavior; do not invent per-component nop verdicts.

Choose probes that distinguish component failure from composition failure. Useful cases include a critical component failing while others pass, a missing required result, or values near a weighted threshold. Select them based on impact and uncertainty; a fixed number of fixtures per component cannot establish adequate coverage. Try valid alternatives where components may reject legitimate solutions for incompatible reasons.

## Shared state, visibility and replay

Inspect shared caches, files and intermediate values where one component can influence another. Apply the relevant reset and repeatability protocol, including interactions between deterministic and stochastic components.

Record which protected inputs each evaluator component is authorized to consume. A reference-based judge may legitimately access gold; verify that this access does not expose gold to participants or unauthorized simulator roles.

Deterministic components may rescore saved raw outputs. Saved judge verdicts can replay aggregation under the original fingerprint; fresh judging is a new model run. Record which operation produced the reported result.

A required component crash is `harness_error`, not a substantive zero or a reason to renormalize weights silently. Distinguish permitted short-circuiting from an unexpectedly absent result. Preserve component errors and the combined decision, identifying demonstrated causes without dropping additional findings.
