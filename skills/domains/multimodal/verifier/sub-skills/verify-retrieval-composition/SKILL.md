---
name: verify-multimodal-retrieval-composition
description: Verify visual pool retrieval and bundle outputs for ID validity, cardinality policy, ordering and relation support.
---

# Verify Retrieval and Composition

The retrieval and composition verifier audits visual search and bundle creation benchmark packages to confirm candidate pool stability, order-preserving relation satisfaction, proper penalization of invalid IDs, and absence of oracle-size truncation.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder task packages ([build-retrieval-composition](../../../builder/sub-skills/build-retrieval-composition/SKILL.md)), domain verifier specifications ([domain verifier](../../SKILL.md)), fixed candidate pool manifests, query catalogs, gold ordered bundles, and shared oracle references ([exact-test](../../../../../verifier/references/oracles/exact-test-oracle.md), [execution-metric](../../../../../verifier/references/oracles/execution-metric-oracle.md)).

### Output Artifacts
- **Output Artifacts**: Retrieval and composition verification reports (`retrieval_composition_audit.json`), pool integrity checks, set metric scorecards, relation predicate validation logs, and compliance records adhering to the [task package contract](../../../../../contracts/task_package.md).

### Role Boundary
- **Role Boundary**: Validates candidate image pools, set retrieval metrics, and multi-image relational order oracles.
  - *Mandatory Duties*: Verify candidate pool stability and cryptographic hashes; confirm that oracle answer size is not leaked to candidates; verify that predictions are graded without artificial length truncation; confirm that unknown or hallucinated image IDs penalize precision as false positives; audit relational sequence predicates; test reset cleanliness of query indices.
  - *Strict Prohibitions*: Prohibited from truncating predictions to gold answer size. Prohibited from silently discarding unknown image IDs from denominators. Prohibited from building visual candidate pools (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Certify that visual retrieval and bundle composition benchmarks evaluate genuine visual search precision/recall and multi-image relational reasoning rather than random guesses or set size exploits.

### Observable Evidence
- **Observable Evidence**: Clean calculation of set P/R/F1, rejection of out-of-order sequences where temporal/spatial relations are required, penalty for unknown IDs, and zero credit on empty nop submissions.

### Construct Smells
- **Construct Smells**:
  - *Oracle-Size Truncation*: Truncating candidate predictions to the length of the gold set, artificially inflating precision.
  - *Discarded Invalid IDs*: Silently ignoring non-existent image IDs rather than counting them as false positives.
  - *Order-Insensitive Relations*: Crediting bundles that contain the right images in reverse or chaotic order when the task requires temporal/spatial navigation.
  - *Pool Instability*: Modifying or drifting candidate image pools across evaluated models.

## 3. Operational Procedure

### Step 1: Inspect Pool Integrity and Task Records
- Validate candidate pool manifests: confirm image counts, file paths, and cryptographic SHA-256 hashes.
- Inspect task queries: confirm that candidate pool membership is stable and that gold item IDs and relational annotations are isolated in evaluator-only directories.
- Check task instructions: verify that candidate agents receive no hints regarding the target bundle cardinality unless explicitly designed.

### Step 2: Validate Reference Trajectories (bundle-route-01)
- Replay test fixture `bundle-route-01` (gold ordered bundle `[p02, p07, p11]`):
  - Execute reference prediction `[p02, p03, p07, p11]`:
    - Set Metrics: Precision = 3/4 = 0.75, Recall = 3/3 = 1.0, F1 = 6/7 ≈ 0.857.
    - Relational Check: Prediction contains the valid ordered subsequence `[p02, p07, p11]` -> passes relation predicate.
    - Verify that the grader does NOT truncate the candidate list to 3 items to manufacture Precision = 1.0.

### Step 3: Execute Boundary Controls and Negative Probes
- Order Reversal Probe: Prediction `[p11, p07, p02]` contains all gold items (Set P=1.0, R=1.0) but reverses the navigation route -> must fail the ordered relation predicate.
- Missing Transition Probe: Prediction `[p02, p04, p11]` contains 2 of 3 gold items but omits the corridor transition `p07` -> must fail the relation predicate.
- Unknown ID Probe: Prediction `[p02, p02, p99]` deduplicates `p02` by first occurrence; `p99` is an unknown ID -> Precision = 1/2 = 0.5, Recall = 1/3 ≈ 0.333, F1 = 0.4. Retain invalid ID diagnostic counter.
- Nop Baseline: Empty prediction yields Precision = 0.0, Recall = 0.0, F1 = 0.0.

### Step 4: Verify Environment Teardown and Output Reporting
- Flush search caches, query index state, and temporal session artifacts.
- Verify that repeated runs on the same frozen pool yield identical initial state hashes.
- Export verification audit record with canonical pool hash, set metrics, relation checks, and invalid ID tallies.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (No Oracle Length Truncation)*: Candidates must determine bundle cardinality; graders must never truncate predictions to gold size.
- *Invariant 2 (Invalid IDs Must Penalize Precision)*: Non-existent or hallucinated candidate IDs must be treated as false positives.
- *Invariant 3 (Strict Relational Order Enforcement)*: Where relational sequences are required, permutations that violate ordering constraints must fail the relation predicate.
- *Invariant 4 (Pool Immutability)*: All evaluated agents must face the identical frozen image pool manifest.

## 5. Decision Heuristics & Trade-offs

| Verification Probe | Primary Target Checked | Pass Criterion | Failure Interpretation | Recommended Target |
|:---|:---|:---|:---|:---|
| **No Oracle Truncation Check** | Cardinality grading | Prediction length untouched during scoring | Precision artificially inflated | Multi-image bundle composition |
| **Reversed Order Probe** | Relational sequence logic | Ordered predicate fails despite set match | Ordering ignored by evaluator | Narrative / route image sequences |
| **Unknown Candidate ID Probe** | Identifier validation | Unknown ID counted as false positive | Invalid IDs silently omitted | Open-pool visual search benchmarks |
| **Pool Checksum Attestation** | Candidate set stability | 100% hash match across all test runs | Image pool drift between models | Benchmark reproducibility audits |

## 6. Self-Verification Checklist

- [ ] Candidate image pool manifest and images are verified via SHA-256 hashes.
- [ ] Task prompts withhold target set cardinality from evaluated agents.
- [ ] Grader scores set precision and recall without truncating predictions to gold size.
- [ ] Unknown or hallucinated image IDs are penalized as false positives.
- [ ] Relational sequence evaluations verify ordering constraints in addition to set membership.
