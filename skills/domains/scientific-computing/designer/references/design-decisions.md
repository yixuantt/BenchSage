# Scientific-computing design decisions

Use this reference after selecting a route in the designer track. It explains how task unit, visibility, oracle, and comparison choices shape the capability claim. Pin and verify any cited upstream repository before reusing its code or schemas.

## 1. Pick the task unit from the claim

Write the claim as a verb plus observable evidence before choosing source data. A useful form is: “Given [visible inputs], the agent will [operation/decision] and produce [inspectable artifact] under [budget], scored by [evidence].” If a task cannot name what evidence could falsify success, it is not ready to hand to a builder.

| Claim focus | Task unit | Good primary evidence | Main cost |
| --- | --- | --- | --- |
| Improve model/code | Repository or competition run | Hidden test metric, format validation | Compute, leakage control |
| Reproduce a reported claim | Paper × attempt | Re-executed artifact and result checks | Expert rubric and environment |
| Replicate on new data | Claim × new cohort | Stage checkpoints plus outcome | Data acquisition and method comparability |
| Analyze supplied data | Question × frozen dataset | Deterministic answer, callable, or evidence rubric | Label generation and split leakage |
| Experiment in a simulator | Scenario × seed × episode | Hidden state, result and action trace | Reset fidelity and simulator realism |
| Open-ended discovery | Goal × evidence package | Supported claims, robustness/control checks | Judge calibration and domain review |

These are comparison groups, not mutually exclusive categories. A paper reproduction can include a simulated environment; a competition can include experimental planning. Pick one primary outcome claim and keep secondary skills as distinct score components.

## 2. Choose data/task construction route

**Curated real cases** are appropriate when ecological realism or domain diversity is central. State the search frame, version/time cutoff, inclusion/exclusion rules, access/license checks and why each selected case is answerable. MLE-bench (2410.07095) uses competition directories with preparation and grading functions; ReplicatorBench (2602.11354) builds from human replication cases; DCA-Bench (2406.07275) mines dataset issue histories. The tradeoff is dependence on external availability, licensing and historical versions.

**Hand-authored controlled tasks** are preferable when the claim depends on a known causal factor or exact answer. FML-bench (2510.10472) defines research tasks over selected repositories; its later repository main is a distinct version (2605.17373). This route makes a private evaluator easier to define but increases author choice bias. Publish the task-selection rule and a human/domain baseline.

**Programmatic variants** are useful when hidden state and answer are generated together. DISCOVERYWORLD (2406.06769) uses parameterized templates and seed instances; DSGym (2601.16344) uses generated query and trajectory filtering. Variants must be independently checked for answerability, duplication, difficulty and train/test leakage. LLM-generated tasks are candidates, not gold.

**Claim-neutral discovery packages** are appropriate when “find the paper's answer” would undermine discovery. TruthInsightBench (2609.05079) describes blinding study identity/conclusions and scoring evidence maturity with reference findings limited to auxiliary use. This makes self-formed claims possible but makes judge calibration and artifact audit central.

## 3. Decide what the agent can see

For each item, enumerate public prompt, files, schemas, hints, feedback, state, source identity, prior outputs and tools. Anything not named in the spec is either a potential leak or an untested interaction.

- Expose validation feedback if iterative optimization is part of the capability. Keep test data, labels and metrics outside the agent process. A test-only evaluator is unsuitable for measuring search under feedback.
- Hide source identity and conclusions when measuring independent discovery; retain neutral goals and raw data. If source identity is visible, make the claim about evidence reconstruction rather than independent discovery.
- For hint studies, freeze task, data, budget, evaluator and all prompt text except the hint field. DCA-Bench's h0–h3 variants illustrate staged hint exposure.
- For GUI benchmarks, freeze application version, screen size, window state and reset. For code tasks, specify filesystem/network access and writable paths. A directory called private is not an access-control mechanism.
- State whether agent trajectories or prior task summaries persist across instances. Cross-task memory is an experimental condition; either isolate it or report it as such.

## 4. Select an oracle that matches the output

### Exact and numeric outcomes

Use a strict parser plus task-native comparison for counts, tables, structured files and known quantities. Declare units, rounding, null policy, cardinality, absolute/relative tolerance and zero-gold behavior. Normalize units first. InfiAgent-DABench (2401.05507) uses answer-name tokens and exact strings or a narrow numeric tolerance, though its upstream grader can skip unmatched IDs and shrink denominators. A new benchmark should reject malformed or missing records explicitly rather than silently shrinking the denominator.

### Executable and state outcomes

Run code against frozen inputs in an isolated evaluator; use state predicates for simulators. Keep oracle state inaccessible. A valid output should not imply the underlying scientific claim is correct: report artifact validity and outcome separately. DISCOVERYWORLD (2406.06769) separates completion, procedural progress and critical knowledge; BoxingGym (2501.01540) separates predictive error from information-gain regret.

### Rubric or judge outcomes

Use a rubric only where valid outputs genuinely differ. Each criterion needs a short observable pass rule, artifact location, weight, and example of passing/failing evidence. Blind agent identity and baseline rank. Calibrate against double-reviewed examples; report judge model/version, prompt, repeat variance, human agreement and abstentions. Do not let a judge decide an exact numeric fact when a deterministic calculation is possible. DACO (2403.02528) reports human-refined insight bullets and pairwise helpfulness judging; TruthInsightBench uses item-level evidence checks; these support different claims.

### Formal verification

For formal mathematics, Lean compilation is a strong syntactic/proof-check oracle, not a complete check of whether the formal theorem faithfully expresses the informal question. Require theorem-boundary alignment, premise review and approved human alignment. FormalPhysics (2604.23002) distinguishes original and revised (`FormalPhysics_v2`) dataset/build pipelines; pin the version explicitly.

## 5. Difficulty, splits and baselines

Vary one or two interpretable axes: number of analysis operations, data scale, ambiguity, hidden variables, tool steps, simulator noise or compute budget. Maintain a feasible reference solution for every scored task. A task unsolved by a reference is not evidence of difficulty unless it is intentionally open-ended and has a separately validated rubric.

Split by the highest shared leakage unit: source paper, dataset, study, repository, generating template or scenario seed. Do not put questions about one CSV in both train and test. Freeze public development and private test membership; test results must never drive agent search or task author tuning.

Use a cheap baseline (majority/no-op/direct calculation), a domain baseline, and human/domain experts where possible. For ablations change only the treatment being tested. Pair seeds or windows; report per-task and per-stratum values. Use macro-averaging for heterogeneous task units; never average metrics with different units. Include invalid actions, timeouts, missing outputs and run failures in declared denominators.

## 6. Validity threats to write into the handoff

- **Construct mismatch:** answer matching measures formatting, not scientific analysis; progress points measure procedure, not result quality.
- **Leakage:** paper identity, public leaderboard, shared dataset, private files in mounted image, or stale workspace exposes gold.
- **Feasibility bias:** a task's GPU/runtime barrier dominates reasoning; either normalize resource access or define resource use as part of the claim.
- **Oracle bias:** LLM judge rewards length/style, provider self-preference, or a familiar conclusion; test with short/long, correct/incorrect, and contradictory artifacts.
- **Version drift:** upstream code and data evolve across commits. FML-bench `2510.10472` refers to an earlier branch while current `main` tracks `2605.17373`; state the exact commit/version before comparison.
- **Scoring denominator:** dropping malformed/missing responses inflates accuracy. Preserve attempts and classify status.
- **Saturation:** all baselines solve every task or all fail. Add a predeclared difficulty stratum or revise before the main comparison.

## Read next

Use [worked design handoffs](worked-designs.md) for full concrete specifications and paired inputs. For source inventory and gaps, see [source-provenance.md](source-provenance.md).
