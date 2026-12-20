# Pre-registration draft: Quantum Quantitative Models constraint-violation audit

Status: wording approved by Saby 2026-12-16; Chronos scope reduced the same
day at Saby's direction after the smoke-test compute check, amended wording
approved by Saby 2026-12-16. Not yet timestamped in a
registry. No confirmatory data generated, no model run on confirmatory data,
and no confirmatory outcome inspected at the time of drafting. Pilot data and
pilot numbers were used only for design calibration and are excluded from
confirmatory evidence.

Registry: [fill: OSF or other registry, DOI/URL after timestamping]
Timestamp: [fill: registry timestamp, must precede confirmatory generation]
Author: Saurabh Kohli, Senior Member, IEEE; Independent Researcher,
Livingston, New Jersey, USA. ORCID 0009-0002-0106-5730.

## 1. Research questions

RQ1. On identical forecasting tasks, does raw pre-repair hard-constraint
violation magnitude differ by model class: quantum exact simulation, classical
ridge, classical reservoir, and a foundation-model forecaster?

RQ2. Which mechanism channel explains observed violation: encoding/readout,
reservoir horizon drift, shared-shot sampling noise, or training failure?

RQ3. What are the accuracy, calibration, and cost consequences of a
deterministic projection gate and of abstention with a coherent fallback?

"Quantum Quantitative Models" (QQM) is a proposed study label defined
operationally in the manuscript, not an established model class. No quantum
advantage is hypothesised as a foregone conclusion; null and negative results
are reportable outcomes.

## 2. Primary endpoint and contrasts

Primary endpoint: paired normalised raw violation magnitude before repair,
computed on the full hierarchy forecast vector at one origin and horizon,
normalised as frozen in `confirmatory.py` and `config.json`.

Primary paired contrasts, Holm-controlled across the three:
1. Quantum exact vs ridge independent.
2. Quantum exact vs classical reservoir.
3. Quantum shared-shots 64 vs quantum exact.

All other contrasts are secondary or exploratory and will be labelled as such.

## 3. Data

### 3.1 Synthetic confirmatory hierarchy
Fresh seeds only: 101, 211, 307, 401, 503. Pilot seeds 11/23/37/41/53 are
excluded. Same feasible-set logic as the pilot, expanded with cumulative series
for monotonicity and quantile tasks. 48 origins per seed, giving 240 paired
vectors per horizon.

### 3.2 Public primary: Labour
Nixtla HierarchicalData Labour: 57 series, 32 bottom, monthly February 1978 to
November 2020 in the downloaded bundle (514 rows). Bundle SHA-256
`6512d9aa80f111ee26480bc6f3f4eb3b5655d4ceecc384933100edc85adf704b`.
Historical identity residuals verified to floating-point precision
(max 1.82e-12). Source data: Australian Bureau of Statistics, CC BY 4.0,
attribution required.

### 3.3 Public secondary: US Census Building Permits Survey (BPS)
State monthly housing units authorised by building permits, estimates with
imputation, by 1-unit, 2-unit, 3-4 unit, and 5+ unit structures. Hierarchy:
50 states plus DC -> 9 Census divisions -> 4 Census regions -> United States,
crossed with structure type (204 bottom series, 325 nodes including structure
totals). Frozen window January 2000 to October 2026 (322 months). Acquisition
check found exactly zero identity residuals for every structure type in all
parsed files. Vintage pinned by hash manifest
`acquisition/bps/manifest-2000-2026.sha256`, SHA-256
`a53920a11b1e7a6305d4f781acc24230e1e03afff097bed0e9e96a99eb8ddb63`; the vintage
will not be refreshed after timestamping. TourismLarge was replaced by BPS
before any confirmatory outcome was inspected because its 228 months cannot
supply 240 paired vectors per horizon.

### 3.4 Excluded datasets
Traffic is excluded: bound semantics and underlying licence were not verified.
TourismLarge is not analysed in the confirmatory run. No dataset will be added,
dropped, or substituted after outcome inspection.

## 4. Origins, horizons, and sample size

Horizons: 1, 3, 6, and 12 months for public data; matched steps for synthetic.
Paired unit: one origin-horizon full-hierarchy forecast vector, identical
across arms. Public origins: the most recent 240 eligible origins per dataset
and horizon under an expanding training window with a minimum of 60 training
months, so every dataset/horizon cell has exactly 240 paired vectors.
Synthetic: 5 seeds x 48 origins = 240 paired vectors per horizon.

Sample-size basis: paired pilot differences in violation magnitude (240
vectors, generated) gave a largest required paired sample of 69 vectors for a
0.01 magnitude difference at two-sided alpha 0.05 and power 0.80 before
clustering; inflated by a design effect of 3 for seed/origin/hierarchy
clustering and rounded up to the frozen minimum of 240 paired vectors per
dataset and horizon.

## 5. Arms

Seasonal naive; ridge independent; ridge bottom-up; classical reservoir;
Chronos-T5 base zero-shot; quantum exact; quantum shared-shots 64/256/1024.
Optional TimesFM 2.5 zero-shot only if the Chronos arm completes and its
checkpoint revision is pinned before running; otherwise omitted and reported
as not run.

Foundation model: `amazon/chronos-t5-base`, Apache-2.0, pinned revision
`ad294eaacead15db499b740ea4122266dd2a81a2`, `model.safetensors` SHA-256
`44a2eef44aa13d9048a625ea289beb1ea5d709d7b2044f72134c974132644bf2`.
Chronos is a secondary arm and runs on a frozen subset for compute reasons
declared before timestamping: every fifth origin of the 240 (48 origins per
public dataset, same origin dates for every series in that dataset), all
hierarchy series forecast independently, context capped at the most recent
120 months, 20 samples per series/origin, batches of at most 8 series.
Quantiles 0.1/0.5/0.9 extracted from samples. Seed 20261216. Chronos
comparisons are secondary, paired on the same 48 origins, and reported with
their achieved interval width; they are not part of the Holm-controlled
primary contrasts and do not change the 240-vector primary design for the
other arms. An unpinned checkpoint must not be run. The pilot-format smoke
test at the pinned revision passed on 2026-12-16 with hash verification;
smoke-test outputs are not evidence.

Quantum arm: 4-qubit exact statevector simulation, hybrid readout (quantum
expectations plus lag features), independent per-node models, matched
classical-reservoir and ridge controls. Finite-shot estimation uses shared-shot
bitstring sampling: all Z and ZZ expectations come from the same sampled
outcomes. Quantum hardware is excluded.

## 6. Secondary endpoints

Any-violation rate; violation by constraint family (identity, non-negativity,
bounds where bounds are verified); quantile crossing rate and depth at
0.1/0.5/0.9; monotonicity violation on cumulative tasks; raw and projected
MAE; pinball loss; interval coverage and width before/after projection;
projection distance by level, horizon, and quantile; abstention coverage-risk
over tolerances 0/0.01/0.03/0.05/0.10 with ridge bottom-up fallback;
training-failure rate; runtime, encoding cost, and shot cost.

Invalid, missing, non-numeric, truncated, and non-converged outputs are
counted and reported separately, never dropped silently.

## 7. Analysis plan

Paired contrasts on identical origin/horizon units. Cluster bootstrap by
hierarchy/series and origin block; synthetic seed treated as a block factor.
Holm control across the three primary contrasts at alpha 0.05. Magnitude
summarised by median, mean paired difference, and upper quantiles, with
interval widths reported. Mechanism tests: shot grid within the same trained
model; bound violation by distance to limit where bounds are verified;
identity residual by horizon; accuracy-conditioned violation difference;
failed vs converged runs. Projection reported as paired before/after
differences allowing benefit or cost, by level/horizon/quantile. No log score
for reconciled-vs-unreconciled contrasts.

## 8. Freeze, stopping, and deviations

Fixed sample. No optional stopping, no pilot-seed reuse, no outcome-dependent
dropping of arms, datasets, origins, or horizons. Code, `config.json`, dataset
hashes, checkpoint revision, and seeds are frozen at timestamping. Raw
forecasts are stored before projection; every table must be regenerable from
stored raw outputs. Any deviation will be logged with date, reason, and
whether it occurred before or after outcome inspection, and reported in the
manuscript.

## 9. Known limitations declared in advance

Exact statevector simulation, not quantum hardware. Independent per-node
models by design, so coherence is tested rather than built in except for
bottom-up and seasonal-naive controls. BPS values are survey estimates with
imputation, subject to Census revision; the frozen vintage is pinned by hash.
Labour ends November 2020 in the downloaded bundle. Novelty wording remains
"no study found so far" from targeted manual prior-art search, not a
systematic review and not a novelty score.

## 10. Data and code availability

Download scripts, configuration, hash manifests, and aggregate results will be
published. Labour redistribution follows ABS CC BY 4.0 with attribution. BPS is
US federal government survey data, cited to the US Census Bureau with access
date and vintage. Chronos-T5 base is Apache-2.0 at the pinned revision.
