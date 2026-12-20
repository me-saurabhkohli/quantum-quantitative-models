# QQM confirmatory design

Status: design expanded 2026-12-16 after the simulator pilot. Prepared for
Saby's approval. No confirmatory data generated, downloaded, or analysed. Nothing
applied to `../paper-draft.md`. Pilot seeds and pilot numbers are excluded from
confirmatory evidence.

## What the pilot changed

The pilot showed any-violation rate saturates at 100% for independent per-node
models, while normalised magnitude discriminates (median ridge 0.0299, quantum
exact 0.0413, classical reservoir 0.0464; generated pilot numbers, design
calibration only). The confirmatory primary endpoint is therefore paired
normalised raw violation magnitude before repair. Any-violation rate becomes
secondary. Bottom-up and seasonal-naive controls remain mandatory because both
were coherent by construction in the pilot.

## Research questions and primary contrasts

RQ1: violation magnitude by model class on identical tasks. RQ2: mechanism
channel (encoding, readout, reservoir horizon drift, shared-shot sampling,
training failure). RQ3: projection/abstention accuracy, calibration, and cost.

Primary paired contrasts, Holm-controlled:
1. Quantum exact vs ridge independent.
2. Quantum exact vs classical reservoir.
3. Quantum shared-shots 64 vs quantum exact.

All other contrasts are secondary or exploratory and labelled as such.

## Data

1. **Synthetic confirmatory hierarchy.** Fresh seeds only; pilot seeds
   11/23/37/41/53 excluded. Same feasible-set logic as the pilot, expanded with
   cumulative series for monotonicity and quantile tasks. Generator parameters,
   seeds, origins, and horizons frozen in `config.json` before generation.
2. **Public primary: Labour.** Nixtla HierarchicalData. The HierarchicalForecast
   paper reports Labour as 57 series (25 aggregated, 32 bottom, 4 levels, 514
   monthly observations; source: arXiv:2207.03517). Identity construction and
   historical identity residuals must be verified from the downloaded summing
   matrix before any model run.
3. **Public secondary: US Census Building Permits Survey (BPS).** State
   monthly housing units authorised by building permits, estimates with
   imputation, by 1-unit, 2-unit, 3-4 unit, and 5+ unit structures.
   Geography hierarchy: 50 states plus DC -> 9 Census divisions -> 4 Census
   regions -> United States, crossed with structure type (204 bottom series,
   325 nodes including structure totals). Acquisition check 2026-12-16:
   466 monthly files, January 1988 to October 2026; 463 parsed with exactly
   zero identity residuals for every structure type; three files
   (Dec 1992, Jan 1994, Sep 1995) returned Census "Request Rejected" pages.
   Frozen window: January 2000 to October 2026 (322 contiguous months),
   vintage pinned by hash manifest, not refreshed after pre-registration.
   TourismLarge was replaced by BPS with Saby's approval on 2026-12-16
   because its 228 months cannot supply the frozen 240 paired vectors per
   horizon; TourismLarge is not analysed in the confirmatory run.
4. **Optional bounded public set: Traffic.** Same source reports 207 series,
   366 daily observations. Included only after bound semantics (what the
   occupancy values may range over) and underlying licence are verified from
   source documentation. No bound is assumed in advance.

Licence gate: HierarchicalForecast code is Apache-2.0 and DatasetsForecast is
MIT (checked 2026-12-16), but that does not settle underlying dataset
redistribution. Publish download scripts, configuration, hashes, and aggregate
results only until each underlying dataset licence is verified. Record source
URL, download date, file hashes, and version for every dataset.

## Arms

Seasonal naive; ridge independent; ridge bottom-up; classical reservoir;
Chronos-T5 base zero-shot; quantum exact; quantum shared-shots 64/256/1024.
Optional second foundation arm: TimesFM 2.5, only if the Chronos arm completes.

Foundation model: `amazon/chronos-t5-base`, Apache-2.0 on its model card,
200M parameters (checked 2026-12-16). Pin the exact Hugging Face revision and
file hashes at download; record context length, number of samples, quantile
extraction rule, and seed. An unpinned checkpoint must not be run. TimesFM
weights up to 2.5 remain Apache-2.0 while 3.0 weights are non-commercial
(google-research/timesfm, checked 2026-12-16), so only 2.5 is eligible.

Quantum arm: 4-qubit exact statevector simulation as in the pilot, hybrid
readout (quantum expectations plus lag features), independent per-node models,
matched classical-reservoir and ridge controls. Finite-shot estimation uses
shared-shot bitstring sampling: all Z and ZZ expectations come from the same
sampled outcomes (`confirmatory.py`), fixing the pilot's independent-observable
limitation. Hardware remains excluded unless access, device, calibration
window, shot cost, and repeatability are verified before freezing.

## Endpoints

Primary: paired normalised raw violation magnitude before repair.
Secondary: any-violation rate; violation by family (identity, non-negativity,
bounds); quantile crossing rate/depth at levels 0.1/0.5/0.9; monotonicity
violation on cumulative tasks; raw and projected MAE; pinball loss; interval
coverage and width before/after projection; projection distance by level,
horizon, and quantile; abstention coverage-risk over tolerances
0/0.01/0.03/0.05/0.10 with ridge bottom-up fallback; training-failure rate;
runtime, encoding cost, and shot cost. Invalid, missing, non-numeric,
truncated, and non-converged outputs are counted, never dropped silently.

## Sample size from pilot variance

Paired pilot differences in violation magnitude (240 vectors, generated):
quantum exact vs ridge mean difference 0.01078, SD 0.02049; quantum exact vs
classical reservoir mean -0.00190, SD 0.02949; shared-shot predecessor
(independent sampling) 64 vs exact SD 0.02783. For a two-sided alpha 0.05,
power 0.80 paired test of a 0.01 magnitude difference, the largest required
paired sample among primary contrasts is 69 vectors before clustering.
Inflating by a design effect of 3 for seed/origin/hierarchy clustering gives
207; the frozen minimum is therefore **240 paired forecast vectors per dataset
and horizon**, matching the pilot's per-arm count while using fresh data.
If a public dataset cannot supply 240 paired vectors per horizon under the
frozen origin rule, that shortfall is reported as a precision limitation with
achieved interval width, not repaired by changing origins after outcomes.

## Analysis

Paired contrasts on identical task/origin/horizon units. Cluster bootstrap by
hierarchy/series and origin block; synthetic seed treated as a block factor.
Holm control across the three primary contrasts. Magnitude summarised by
median, mean paired difference, and upper quantiles. Mechanism tests: shot
grid within the same trained model; bound violation by distance to limit;
identity residual by horizon; accuracy-conditioned violation difference;
failed vs converged variational/reservoir runs. Projection reported as paired
before/after differences allowing benefit or cost, by level/horizon/quantile.
No log score for reconciled-vs-unreconciled contrasts.

## Freeze and stopping rules

Fixed sample, no optional stopping, no pilot-seed reuse, no outcome-dependent
dropping of arms or datasets. Code, config, dataset hashes, checkpoint
revision, and seeds frozen before confirmatory generation. Any deviation is
logged with date, reason, and whether it occurred before or after outcome
inspection. Raw forecasts stored before projection; every table regenerable
from stored raw outputs.

## Remaining gates before running

1. Saby approves this protocol and the primary-endpoint change.
2. Dataset download, identity verification, and underlying-licence check.
3. Chronos checkpoint revision pinned and hashed; inference smoke test on
   pilot-format data only.
4. Shared-shot and quantile/monotonicity code tests pass (done at design stage;
   rerun at freeze).
5. Pre-registration timestamped before confirmatory generation.

## Sources checked 2026-12-16

- HierarchicalForecast paper and dataset table: https://arxiv.org/html/2207.03517
- Chronos-T5 base model card, Apache-2.0: https://huggingface.co/amazon/chronos-t5-base
- TimesFM licence notice, weights to 2.5 Apache-2.0: https://github.com/google-research/timesfm
- Pilot results: `../pilot/results.json`, `../pilot/pilot-report.md`
