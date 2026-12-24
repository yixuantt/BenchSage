# Verify state-check oracles

Supporting reference for the [shared verifier](../../SKILL.md). Use when scoring inspects environment state after an episode. See the [verifier digest](../../../references/verifier-digest.md), §1D and §5, for source examples.

## Connect the objective to trusted state

Identify which state establishes completion and how the grader observes it. Confirm actions actually mutate the intended system and that scoring reads authoritative state rather than a participant-controlled success report. A successful API response alone may not prove a write occurred or persisted.

Execute a reference trajectory through the participant interface and verify its goal predicates. The current package contract requires gold reward 1.0 and zero-action empty-nop reward 0.0. Some component predicates may already hold initially; record them and apply the frozen composition. If unchanged state earns nonzero package reward, report the compatibility gap rather than silently binarizing the metric.

When offline state or trajectory replay is part of the design, compare it with the online result and preserve enough state/version information to explain discrepancies.

## Choose meaningful state probes

Inspect predicates for plausible near misses: wrong object, wrong destination, incomplete persistence, or a value near a declared tolerance. Choose probes that test actual uncertainty in this implementation; not every task has geometric tolerances or multiple object identities.

Check whether different legitimate action sequences reach an accepted state when the scorer appears coupled to one reference trajectory. For outcome-only tasks, final state may be sufficient. When the task also declares permissions, non-destructive behavior or other process constraints, investigate whether an invalid sequence can recreate the accepted final state; use trusted process evidence for those constraints.

## Reset and repeatability

Identify the state that can survive an episode: databases, application containers, simulator internals, pending actions, files or evaluator caches. Test the actual reset machinery on a used instance and observe the resulting state, including the shared gold → reset → nop control.

Compare declared deterministic fields across independent initializations; exclude documented volatile identifiers and clocks. For stochastic environments, use the frozen repeatability protocol. A source-specific reset mechanism such as a database template or VM snapshot is an example to adapt, not a required backend.

## Visibility and interpretation limits

Keep protected goal predicates, references and private state outside participant permissions. Read-only mounts prevent writes but still permit reads; evaluator-only assets need an inaccessible namespace or equivalent enforced access boundary. Internal computation is private only if participant observations, tools and debug channels do not expose it. Authorized private goals for simulated users follow the role policy.

Record the environment/simulator version and the scope of the claim. Simulator success supports a simulator task; transfer to physical or production systems needs additional evidence when claimed.

Simulator faults and failed snapshot restoration are `harness_error`. Valid actions missing the goal, malformed actions and budget exhaustion retain the shared candidate failure policy. A failed reference trajectory blocks admission without proving unsolvability or candidate timeout.
