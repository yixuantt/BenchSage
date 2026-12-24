# Worked family construction: two logistics siblings

**Synthetic construction worksheet**, paired with [the design](../../designer/references/generated-family-worked-design.md). It is an authored example and not a GDPevo, AutoDataBench or SkillGym output.

## Intermediate records

Source seed `seed-logistics-01` is grouped under family `shipment-status-reconciliation`. `train` task `logistics-train-01` uses a route cutoff and statuses A/B; held-out `test` task `logistics-test-01` uses a different route and statuses C/D with the same general rule class. The IDs/values are illustrative. The output manifest:

```json
{
  "dataset_version":"0.1.0",
  "tasks":[
    {"task_id":"logistics-train-01","family_id":"shipment-status-reconciliation","split":"train","source_seed":"seed-logistics-01","generator":"manual-synthetic-v1","license":"authored"},
    {"task_id":"logistics-test-01","family_id":"shipment-status-reconciliation","split":"test","source_seed":"seed-logistics-02","generator":"manual-synthetic-v1","license":"authored"}
  ]
}
```

The two rows use distinct seed IDs. If a draft accidentally reuses `seed-logistics-01` for both, lineage audit rejects it and the corrected test row must use a disjoint seed plus its own fixture hash.

Gate trace for revised candidate: structure valid; reference returns all required keys; verifier accepts reference; no-op fails; leak audit finds no expected result in prompt/workspace; split lineage distinct; independent reviewer marks work nontrivial. A second candidate `logistics-test-02` merely renames IDs and is rejected as surface swap. Retain it in exclusions with reason rather than deleting it from the audit trail.

Calibration record schema is `{task_id, target_model, harness, config_hash, seed, attempt, outcome, infra_status}`. With K=4 for this fixture, 1/4 or 2/4 passes lies inside the authored 25–50% band. If all four calls time out due to environment failure, mark calibration invalid and repair environment before rerunning. Do not count infrastructure failures as target-model failures.

Release output should include accepted/excluded counts, split/family/domain/difficulty histograms, hashes, source rights, gate outcomes and calibration runs. Increment version when task content changes; never overwrite a released manifest in place.
