# C07

Does a sensory-quality model trained on one wine type transfer to the other? Investigate both directions, compare source-trained and within-type models on the same target-type holdout, and diagnose chemical overlap and error shift.

The observation unit is one recorded wine measurement profile. Chemistry and ordinal sensory ratings are observational. No vineyard, batch, vintage or bottle identity is available. Ratings are analyzed on their recorded score scale; adjusted associations are not independent causal effects. Exact measurement profiles are grouped before fixed stratified 75/25 development/test splitting; a quarter of development groups form public validation. Keep record groups intact. Claims concern public validation; submit blind test predictions for independent paired-loss/confusion audits. No minimum performance improvement is required for a scientifically valid negative finding. Train each source and comparator within its own type; type is split metadata and is not a predictor. Report both transfer directions; negative gains mean transfer loss. Choose and justify an analysis, account for missing observations, quantify uncertainty, and state a bounded conclusion.

Use the typed JSON analysis interface documented in SPEC.md. Read view.json for the public claim contract and dictionary.json for variables. Submit one analysis.json conforming to the graph schema from `python -m discoverybench tools`. The graph must contain computed evidence for every required estimand and structured claims that cite it. Optional prose in `note` is displayed but is not scored. All inference is confined to these sampled populations.

Public estimands:

- `red`: Validation within-target MAE minus source-trained MAE for transfer to red; units `quality-score MAE gain`; population `target-type held-out validation wines`; interpretation `predictive`.
- `white`: Validation within-target MAE minus source-trained MAE for transfer to white; units `quality-score MAE gain`; population `target-type held-out validation wines`; interpretation `predictive`.

Select methods and diagnostics yourself. A credible inconclusive finding is allowed; an interval including zero does not demonstrate absence or equivalence. Use an immutable fresh session for this episode. Operational limits and the scoring policy are defined in SPEC.md.
