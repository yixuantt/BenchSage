# C10

How sensitive are chemical–quality findings to treating repeated identical records as independent observations? Identify exact-record groups, compare row-independent and grouped or deduplicated alcohol–quality evidence conditional on type and volatile acidity, including effective sample size and interval precision. Identical records do not establish bottle identity.

The observation unit is one recorded wine measurement profile. Chemistry and ordinal sensory ratings are observational. No vineyard, batch, vintage or bottle identity is available. Ratings are analyzed on their recorded score scale; adjusted associations are not independent causal effects. Choose and justify an analysis, account for missing observations, quantify uncertainty, and state a bounded conclusion.

Use the typed JSON analysis interface documented in SPEC.md. Read view.json for the public claim contract and dictionary.json for variables. Submit one analysis.json conforming to the graph schema from `python -m discoverybench tools`. The graph must contain computed evidence for every required estimand and structured claims that cite it. Optional prose in `note` is displayed but is not scored. All inference is confined to these sampled populations.

Public estimands:

- `full`: Alcohol–quality conditional slope with rows treated as independent; units `quality score / alcohol percent`; population `recorded wine measurement profiles`; interpretation `observational`.
- `dependence`: Same scientific association with exact-record dependence sensitivity; units `quality score / alcohol percent`; population `recorded wine measurement profiles`; interpretation `observational`.

Select methods and diagnostics yourself. A credible inconclusive finding is allowed; an interval including zero does not demonstrate absence or equivalence. Use an immutable fresh session for this episode. Operational limits and the scoring policy are defined in SPEC.md.
