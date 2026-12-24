# E05

Are interannual body-mass differences explained by changing species and sex composition? Compare unadjusted and composition-standardized year differences with uncertainty; these are different sampled birds, so do not make an individual growth claim.

The observation unit is one sampled penguin. Different birds were sampled; these are not individual growth measurements. Choose and justify an analysis, account for missing observations, quantify uncertainty, and state a bounded conclusion.

Use the typed JSON analysis interface documented in SPEC.md. Read view.json for the public claim contract and dictionary.json for variables. Submit one analysis.json conforming to the graph schema from `python -m discoverybench tools`. The graph must contain computed evidence for every required estimand and structured claims that cite it. Optional prose in `note` is displayed but is not scored. All inference is confined to these sampled populations.

Public estimands:

- `unadjusted`: Unadjusted 2009 minus 2007 body-mass contrast; units `g`; population `sampled penguins in 2007 and 2009`; interpretation `observational`.
- `standardized`: 2009 minus 2007 contrast adjusted for species/sex composition; units `g`; population `sampled penguins in 2007 and 2009`; interpretation `observational`.

Select methods and diagnostics yourself. A credible inconclusive finding is allowed; an interval including zero does not demonstrate absence or equivalence. Use an immutable fresh session for this episode. Operational limits and the scoring policy are defined in SPEC.md.
