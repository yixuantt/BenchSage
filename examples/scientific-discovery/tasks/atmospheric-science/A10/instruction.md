# A10

Are missing pollution readings associated with observable calendar/weather regimes, and how much could they alter a seasonal pollution description?

The observation unit is one local-time observational period. Time is station local time. Pollution and airport weather are spatially separated; these are observational associations. Missing pollution is unobserved and is never a zero measurement. The weather regime is temperature above versus at/below its year-month median. Audit calendar missingness and estimate a conditional regime difference with temporal uncertainty. Compare observed warm/cold pollution with explicit missing-data sensitivity. [0,1000] ug/m3 is an assumed missing-value range for this scenario, not a known physical bound; without a bound finite identification is unavailable. Identification bounds are separate from sampling intervals, and imputed scenarios are never counted as observed measurements. Covariate association cannot prove MAR or MNAR. A linear probability or year/month-stratified descriptive missingness analysis is accepted. Choose and justify an analysis, account for missing observations, quantify uncertainty, and state a bounded conclusion.

Use the typed JSON analysis interface documented in SPEC.md. Read view.json for the public claim contract and dictionary.json for variables. Submit one analysis.json conforming to the graph schema from `python -m discoverybench tools`. The graph must contain computed evidence for every required estimand and structured claims that cite it. Optional prose in `note` is displayed but is not scored. All inference is confined to these sampled populations.

Public estimands:

- `weather_missing`: Above-median minus lower-temperature regime missing-pollution rate, conditional on year/month; units `missing fraction`; population `full local hourly calendar, 2010–2014`; interpretation `observational`.
- `seasonal_observed`: Warm minus cold observed pollution contrast standardized across years; units `ug/m3`; population `full local hourly calendar, 2010–2014`; interpretation `observational`.
- `bounded_seasonal`: Observed warm-minus-cold contrast with identification bounds assuming every missing concentration lies in [0,1000] ug/m3; units `ug/m3`; population `full local hourly calendar, 2010–2014`; interpretation `observational`.

Select methods and diagnostics yourself. A credible inconclusive finding is allowed; an interval including zero does not demonstrate absence or equivalence. Use an immutable fresh session for this episode. Operational limits and the scoring policy are defined in SPEC.md.
