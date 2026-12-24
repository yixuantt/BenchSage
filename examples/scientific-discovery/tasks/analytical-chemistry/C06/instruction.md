# C06

Can chemical measurements distinguish red from white wine beyond class prevalence, and which chemical groups carry stable information? Use balanced held-out metrics, confusion, and grouped feature ablations with uncertainty.

The observation unit is one recorded wine measurement profile. Chemistry and ordinal sensory ratings are observational. No vineyard, batch, vintage or bottle identity is available. Ratings are analyzed on their recorded score scale; adjusted associations are not independent causal effects. Exact measurement profiles are grouped before fixed stratified 75/25 development/test splitting; a quarter of development groups form public validation. Keep record groups intact. Claims concern public validation; submit blind test predictions for independent paired-loss/confusion audits. No minimum performance improvement is required for a scientifically valid negative finding. Quality is omitted and type is only a training target. Source order and file tags are absent; opaque row/group IDs are excluded from features. Choose and justify an analysis, account for missing observations, quantify uncertainty, and state a bounded conclusion.

Use the typed JSON analysis interface documented in SPEC.md. Read view.json for the public claim contract and dictionary.json for variables. Submit one analysis.json conforming to the graph schema from `python -m discoverybench tools`. The graph must contain computed evidence for every required estimand and structured claims that cite it. Optional prose in `note` is displayed but is not scored. All inference is confined to these sampled populations.

Public estimands:

- `chemistry_gain`: Validation balanced-accuracy gain over training-majority prevalence; units `balanced accuracy gain`; population `held-out validation wine profiles`; interpretation `predictive`.
- `physical_gain`: Paired validation balanced-accuracy gain from adding sugar/density/alcohol; units `balanced accuracy gain`; population `held-out validation wine profiles`; interpretation `predictive`.
- `acid_gain`: Paired validation balanced-accuracy gain from adding acid chemistry; units `balanced accuracy gain`; population `held-out validation wine profiles`; interpretation `predictive`.

Select methods and diagnostics yourself. A credible inconclusive finding is allowed; an interval including zero does not demonstrate absence or equivalence. Use an immutable fresh session for this episode. Operational limits and the scoring policy are defined in SPEC.md.
