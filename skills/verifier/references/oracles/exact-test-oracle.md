# Verify exact-test oracles

Supporting reference for the [shared verifier](../../SKILL.md). Use for executable assertions, exact-answer checks and test suites. Apply repair-specific controls only to tasks using that protocol. See the [verifier digest](../../../references/verifier-digest.md), §1A and §2, for source examples.

## Establish what actually runs

Trace the submission through execution, test collection, parsing and reward production. Check that required assertions execute and their results reach the scorer. Missing, skipped or errored required tests cannot count as passes. Empty test collections and success markers found in arbitrary log text can produce misleading rewards.

Run the gold and empty nop through this path under the declared budgets; the current contract requires rewards 1.0 and 0.0 respectively. Compare collected checks with the declared required set where one exists. Keep collection, parser and infrastructure errors separate from substantive assertion failures.

## Repair-specific checks

For FAIL_TO_PASS/PASS_TO_PASS repairs, compare the unmodified base and gold states. The declared FAIL_TO_PASS tests should fail on base and pass after repair; PASS_TO_PASS tests should retain their passing status. An empty regression list cannot demonstrate preservation, and a suite already passing on base does not demonstrate repair.

Check patch application and test provenance where relevant. Apply against the declared revision and preserve diagnostics; unintended repeated or fuzzy application can change the task. Ensure candidate edits cannot suppress protected tests, for example by restoring evaluator-owned tests at grade time within the authorized grading environment.

## Investigate discrimination and overfitting

Choose plausible wrong submissions that exercise the intended failure modes. A symptom-only fix is useful when regressions matter; a functionally correct but constraint-violating patch is useful when the task declares that constraint. Neither is a universal fixture requirement for unrelated program tasks.

Where tests appear tied to a reference's implementation details, try a different valid solution. Check failure paths that could suppress test discovery, alter imports or forge parser inputs when the architecture exposes those paths. Keep probes outside the frozen package.

## Reset, visibility and attribution

Use fresh declared state for independent attempts and exercise the shared reset protocol. A clean worktree may establish source state while leaving services, generated files or caches unchanged; inspect those when relevant.

Protected tests and gold remain outside participant access. Public examples and test names follow the visibility contract. Verify that logs originate from the trusted test run, and that missing output cannot become success.

Malformed diffs or candidate-owned apply rejection are `invalid_submission` under the declared interface. Missing trusted logs, parser crashes and build failures are `harness_error`. Assertion failures, candidate crashes and timeouts need the shared ownership and budget policy; process exit alone does not identify the fault owner.
