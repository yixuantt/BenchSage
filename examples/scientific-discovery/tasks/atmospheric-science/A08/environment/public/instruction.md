# A08

Do high-pollution hours form sustained episodes beyond a season-preserving independent-exceedance description?

The observation unit is one local-time observational period. Time is station local time. Pollution and airport weather are spatially separated; these are observational associations. Missing pollution is unobserved and is never a zero measurement. The primary extreme is PM2.5 strictly above 150 ug/m3, fixed before analysis; 200 is the declared sensitivity. Missing values and clock gaps break runs. Compare actual run lengths with independent null draws within each year/month, preserving the missing mask. Permutation fixes each stratum count; Bernoulli preserves its expected prevalence. The interval is observed statistic minus the central 95% null simulation range, not an effect confidence interval. Report hours, episode count and run-length diagnostics separately. Choose and justify an analysis, account for missing observations, quantify uncertainty, and state a bounded conclusion.

Use the typed JSON analysis interface documented in SPEC.md. Read view.json for the public claim contract and dictionary.json for variables. Submit one analysis.json conforming to the graph schema from `python -m discoverybench tools`. The graph must contain computed evidence for every required estimand and structured claims that cite it. Optional prose in `note` is displayed but is not scored. All inference is confined to these sampled populations.

Public estimands:

- `primary`: Mean exceedance-run length minus a year/month-preserving independent null at the fixed 150 ug/m3 definition; units `hours per run above independent null`; population `observed station-local hourly calendar, 2010–2014`; interpretation `observational`.
- `sensitivity`: Same episode-persistence contrast at the fixed 200 ug/m3 sensitivity definition; units `hours per run above independent null`; population `observed station-local hourly calendar, 2010–2014`; interpretation `observational`.

Select methods and diagnostics yourself. A credible inconclusive finding is allowed; an interval including zero does not demonstrate absence or equivalence. Use an immutable fresh session for this episode. Operational limits and the scoring policy are defined in SPEC.md.
