# QQM confirmatory deviation and implementation log

OSF pre-registration: https://osf.io/6wehb/overview, timestamped
2026-12-17 00:18 EST, embargoed to 2030-12-16. Saby approved starting the
run 2026-12-17.

## Implementation choices settled before confirmatory outcome generation

All entries below were settled on 2026-12-17, before any confirmatory
forecast was generated or outcome inspected. They resolve points the frozen
pre-registration leaves unspecified, using pilot conventions where they exist.
No entry changes a frozen design element (datasets, seeds, origins, horizons,
arms, endpoints, contrasts, sample sizes, Chronos scope).

1. **Violation magnitude generalisation.** Pilot formula extended to arbitrary
   hierarchies: scale = max(|forecast grand-total node|, 1); identity =
   max over aggregate nodes of |forecast aggregate - sum of its bottom
   members| / scale; non-negativity = sum of negative parts over all nodes /
   scale; bound = sum of amounts above verified node caps / scale (synthetic
   capacities only; no verified bounds exist for Labour/BPS, so the bound
   family is not applicable there); magnitude = identity + non-negativity +
   bound. Any-violation uses identity > 1e-9 or any negative/bound excess.
2. **Features.** Synthetic: pilot features exactly (21-step window, lags
   1/2/3/7/14/21, period-7 calendar terms). Public monthly: 25-month window,
   lags 1/2/3/6/12/13/24 months, means over 3/12 months, 25-month SD,
   12-month difference, recent-12 vs prior-12 mean difference, annual sine
   term. 13 features in both cases.
3. **Training/refit.** Readout ridge (lambda 1.0, pilot) refit at every
   origin on all label times t with full feature window and t + horizon <=
   origin (expanding window; public origins also satisfy >= 60 observed
   months). Standardisation by training-feature mean/SD per node/origin/
   horizon, intercept included and penalised as in the pilot. Sufficient
   statistics (cumulative XtX/Xty) make the per-origin refit exact, not an
   approximation.
4. **Fixed feature maps.** Classical reservoir (16 units, pilot weights
   distribution, seed base + node*17) and quantum feature map (projection
   seed base + node*131, pilot angle/fixed-parameter distributions) are fixed
   per node across origins and horizons. Reservoir input scale and quantum
   feature standardisation (mu/SD) are computed once from the initial
   training segment (public: first 60 months / feature times up to month 59;
   synthetic: pilot train segment to step 170) and frozen, so feature maps do
   not drift with origin. This differs from the pilot only in that the pilot
   recomputed mu/SD on its single fixed training set, which is the same
   construction for a fixed train/test split.
5. **Shared-shot arms.** Only the 10 Z/ZZ expectations are replaced by
   shared-shot bitstring estimates (multinomial counts from exact outcome
   probabilities, identical in law to `shared_shot_expectations` in
   confirmatory.py); lag features stay exact. The pilot sampled the whole
   hybrid vector including lag features; the pre-registration's shared-shot
   definition supersedes that. Readout weights are the quantum-exact weights
   trained at the same origin/horizon. RNG seeds are deterministic functions
   of dataset, horizon, and shot count (base 20261216).
6. **Quantile forecasts (secondary).** Point forecast is the median (0.5).
   0.1/0.9 offsets are the 0.1/0.9 quantiles of in-sample training residuals
   over the most recent up-to-60 label times at that origin/horizon/node/arm.
   Shared-shot arms reuse quantum-exact offsets around their own point
   forecast. Seasonal naive offsets come from its own historical seasonal
   errors. Chronos quantiles come from its 20 samples. Crossing is measured
   as frozen; for residual-offset arms it is zero by construction unless
   offsets are degenerate, which will be reported honestly.
7. **Seasonal naive.** Public: value 12 months before the target month.
   Synthetic: pilot rule, value 7 steps before target.
8. **Synthetic generation.** Pilot generator exactly (6 bottom, 2 groups,
   total, capacities at 0.995 quantile x 1.03, capped), length 300 steps,
   fresh seeds 101/211/307/401/503, origins 240..287 inclusive (48 per seed),
   horizons 1/3/6/12. Cumulative monotonicity task: for synthetic only,
   additional readout models at steps 1..12 for the total node; cumulative
   forecast path is the cumulative sum of step forecasts; drops are measured
   with confirmatory.py `monotonicity_violation`, scale = final cumulative
   truth.
9. **Public origins.** Most recent 240 eligible origins per dataset/horizon:
   origin indices T-h-240 .. T-h-1 (0-based, target origin+h <= T-1), which
   satisfy the 60-month minimum for both Labour (T=514) and BPS (T=322).
10. **Chronos origin set.** One origin set per public dataset: every fifth
    origin of the horizon-12 origin list (indices 0,5,...,235 of that list,
    48 origins), 12-step forecasts, evaluated at horizons 1/3/6/12. Other
    arms are also evaluated at these origins/horizons (stored as a secondary
    paired subset) so Chronos comparisons are paired on identical origins.
    Primary cells remain the frozen 240 per dataset/horizon. Context: most
    recent up-to-120 months ending at the origin, all series independently,
    20 samples, batches of at most 8 series, seed 20261216 (torch and NumPy
    seeded once per origin as 20261216 + origin position, recorded per
    checkpoint, so a resumed run reproduces the same draws).
11. **Projection.** Pilot construction generalised: least-squares over bottom
    level with bounds [0, capacity] synthetic, [0, inf) public, aggregates by
    summation (scipy `lsq_linear`, bvls). Applied to point forecasts and to
    each quantile level separately. Raw forecasts stored before projection.
12. **Primary analysis pooling.** The three Holm-controlled contrasts are
    tested pooled across the three datasets and four horizons (2,880 paired
    vectors per contrast). Per-dataset and per-horizon effects are secondary
    descriptive estimates with intervals. Cluster bootstrap (10,000 resamples,
    seed 20261217): clusters are origin blocks within dataset (synthetic:
    seed x origin; public: origin date), resampled within dataset strata,
    carrying all horizons of that origin together. Two-sided p from the
    bootstrap distribution (proportion of resampled mean differences on the
    opposite side of zero, doubled, with +1 correction), Holm-adjusted across
    the three contrasts; 95% percentile intervals.
13. **Training failure.** No variational training exists in this design;
    training failure is counted as non-finite readout weights or forecasts.
    Invalid/non-finite forecast values are counted per arm/dataset/horizon
    and retained in raw stores; magnitude for a vector containing non-finite
    values is recorded as NaN and counted, never silently dropped. (If none
    occur, that is reported as zero.)
14. **TimesFM 2.5 optional arm:** not run unless Chronos completes and a
    revision is pinned first, per pre-registration. Default expectation:
    reported as not run.

15. **Projection solver.** For public datasets (lower bound only) the
    projection is computed with Lawson-Hanson NNLS (`scipy.optimize.nnls`),
    which solves the identical least-squares problem as the pilot's
    `lsq_linear` bvls; verified equal objective on a BPS sample before
    analysis. Synthetic capacities keep bvls. Projected median equals
    projected point forecast by construction.

## Deviations after outcome inspection

None at run start. Any later deviation will be appended here with date,
reason, and before/after outcome inspection status.

## 2026-12-18 Chronos runner memory fix (implementation only, after primary outcomes, before Chronos outcomes)
Chronos runner died twice at 21/96 checkpoints with no error in log (presumed OOM in 6GB VM). Batch reduced 8 -> 4 series (frozen cap is batch <=8, so design unchanged), explicit gc after each batch, and a supervisor loop restarts the resumable runner until CHRONOS COMPLETE. Seeds, origins, samples, context unchanged.
