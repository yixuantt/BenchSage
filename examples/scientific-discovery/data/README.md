# Scientific observations and attribution

Five original tables from four source collections are preserved byte-for-byte
under raw/. Exact file, archive and row-count pins are in ../design/sources.json.
Raw archives are construction caches kept outside the release. Archive members
were size/path checked, and only named data/dictionary files were read.

- Palmer Penguins simplified table: Horst, Hill and Gorman (2020), DOI
  [10.5281/zenodo.3960218](https://doi.org/10.5281/zenodo.3960218), CC0. Original
  measurements by Kristen Gorman and Palmer Station Antarctica LTER. Scientific
  study: Gorman, Williams and Fraser (2014), PLoS ONE 9:e90081. The simplified
  table retains 344 observations, species/island/sex/year structure and missingness.
- Abalone: Nash, Sellers, Talbot, Cawthorn and Ford (1994), UCI, DOI
  [10.24432/C55C7W](https://doi.org/10.24432/C55C7W), CC BY 4.0. The 4,177
  records retain the distributed measurement scale: no physical-unit restoration
  is attempted. `I` denotes infant/maturity, not a third biological sex. Rings
  are recorded counts; approximate age conversion does not provide longitudinal
  observations. Original data already excluded some incomplete observations.
- Wine Quality: Cortez, Cerdeira, Almeida, Matos and Reis (2009), UCI, DOI
  [10.24432/C56S3T](https://doi.org/10.24432/C56S3T), CC BY 4.0. Both red
  (1,599 records) and white (4,898) tables are one evaluation source group. Chemistry
  and ordinal sensory scores lack bottle/batch/vintage identifiers. Identical
  records are not proof of repeated bottles. Units are retained from winequality.names.
- Beijing PM2.5: Chen (2015), UCI, DOI
  [10.24432/C5JS49](https://doi.org/10.24432/C5JS49), CC BY 4.0. There are
  43,824 hourly timestamps, 2010–2014. Pollution is US Embassy PM2.5 (micrograms/m³);
  airport weather is spatially separated. `DEWP` is dew point (°C), `TEMP` °C,
  `PRES` hPa, `cbwd` wind direction; `Iws`, `Is`, `Ir` are cumulative quantities.
  In particular `Ir` counts cumulative wet hours, not measured rainfall depth.

licenses/ contains full CC0 and CC BY 4.0 text and downloaded official source-page
snapshots establishing attribution/rights. Original source dictionaries remain
under raw/. Source URLs are attribution only; no runtime download is permitted.

Public task views normalize column names where needed and add opaque row IDs.
Missing values and empirical extremes are retained. Any transformation, exclusion,
grouping or aggregation performed in analysis is recorded in computed lineage.
Private source-row mappings are evaluator materials, excluded from exports.
All observations are public and familiar, so no pretraining decontamination or
world-secret holdout claim is made. All inference is observational unless the
question explicitly concerns held-out predictive performance.
