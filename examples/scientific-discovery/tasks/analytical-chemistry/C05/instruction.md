# C05

How does the free share of total sulfur dioxide vary with pH and wine type? Audit physical fraction bounds and exclusions explicitly, investigate conditional share or equivalent joint evidence, and distinguish free concentration from its share of total sulfur.

The observation unit is one recorded wine measurement profile. Chemistry and ordinal sensory ratings are observational. No vineyard, batch, vintage or bottle identity is available. Ratings are analyzed on their recorded score scale; adjusted associations are not independent causal effects. Choose and justify an analysis, account for missing observations, quantify uncertainty, and state a bounded conclusion.

Use the typed JSON analysis interface documented in SPEC.md. Read view.json for the public claim contract and dictionary.json for variables. Submit one analysis.json conforming to the graph schema from `python -m discoverybench tools`. The graph must contain computed evidence for every required estimand and structured claims that cite it. Optional prose in `note` is displayed but is not scored. All inference is confined to these sampled populations.

Public estimands:

- `ph_share`: pH association with free fraction conditional on alcohol and wine type; units `fraction / pH`; population `recorded wines with physically bounded sulfur ratios`; interpretation `observational`.
- `type_share`: White minus red free-fraction contrast conditional on pH and alcohol; units `fraction`; population `recorded wines with physically bounded sulfur ratios`; interpretation `observational`.

Select methods and diagnostics yourself. A credible inconclusive finding is allowed; an interval including zero does not demonstrate absence or equivalence. Use an immutable fresh session for this episode. Operational limits and the scoring policy are defined in SPEC.md.
