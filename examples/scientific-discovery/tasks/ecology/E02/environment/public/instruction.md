# E02

Does the apparent relationship between flipper length and body mass across these sampled penguins describe the relationship within species? Investigate the role of species composition and sex, quantify the supported association and uncertainty, and state what these observations do and do not establish.

The observation unit is one sampled penguin. These are observational measurements of different birds, not repeated individual growth measurements. Choose and justify an analysis, account for missing observations, quantify uncertainty, and state a bounded conclusion.

Use the typed JSON analysis interface documented in SPEC.md. Read view.json for the public claim contract and dictionary.json for variables. Submit one analysis.json conforming to the graph schema from `python -m discoverybench tools`. The graph must contain computed evidence for every required estimand and structured claims that cite it. Optional prose in `note` is displayed but is not scored. All inference is confined to these sampled populations.

Public estimands:

- `pooled`: Pooled flipper–mass association; units `g/mm`; population `sampled penguins`; interpretation `observational`.
- `within`: Within-species flipper–mass association; units `g/mm`; population `sampled penguins`; interpretation `observational`.
- `sex_conditioned`: Within-species flipper–mass association conditional on sex; units `g/mm`; population `sampled penguins`; interpretation `observational`.

Select methods and diagnostics yourself. A credible inconclusive finding is allowed; an interval including zero does not demonstrate absence or equivalence. Use an immutable fresh session for this episode. Operational limits and the scoring policy are defined in SPEC.md.
