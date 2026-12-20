# QQM confirmatory run report

Status: primary arms complete and analysed 2026-12-17. Chronos secondary subset in progress (1/96 origin checkpoints at report generation), running resumably; rerun `analyze.py` after completion to populate Chronos secondary tables. OSF pre-registration https://osf.io/6wehb/overview (2026-12-17 00:18 EST, embargoed). Manuscript not edited; nothing published. TimesFM 2.5 not run (Chronos not complete, no revision pinned).

## Primary contrasts (pooled synthetic+Labour+BPS, horizons 1/3/6/12)

| Contrast | n paired | Mean diff | Median diff | 95% CI | Holm p |
|---|---:|---:|---:|---|---:|
| quantum_exact vs ridge_independent | 2880 | 0.0731 | 0.0012 | [0.0275, 0.1407] | 0.0005999 |
| quantum_exact vs classical_reservoir | 2880 | 0.0347 | -0.0009 | [-0.0130, 0.1010] | 0.202 |
| quantum_shared_shots_64 vs quantum_exact | 2880 | -0.0222 | 0.0002 | [-0.0595, -0.0012] | 0.0304 |

Positive difference = first arm violates more. Cluster bootstrap 10,000 resamples, origin clusters within dataset strata (deviation-log entry 12). Mean differences are much larger than medians: BPS mean magnitude is dominated by heavy right tail (sum of negative parts over 325 nodes normalised by forecast total); per-dataset table below is essential context.

## Per-dataset mean paired differences (secondary, descriptive)

| Dataset | Q exact - ridge | Q exact - reservoir | Shots64 - Q exact |
|---|---:|---:|---:|
| synthetic_101 | 0.0078 | -0.0014 | 0.0006 |
| synthetic_211 | 0.0132 | 0.0012 | -0.0003 |
| synthetic_307 | 0.0064 | -0.0067 | -0.0003 |
| synthetic_401 | 0.0094 | -0.0022 | 0.0013 |
| synthetic_503 | 0.0084 | -0.0032 | 0.0011 |
| labour | 0.0004 | -0.0013 | 0.0001 |
| bps | 0.2097 | 0.1080 | -0.0671 |

## Arm summary by dataset (pooled horizons; MAE at h=12)

### synthetic_101

| Arm | Median magnitude | Mean magnitude | p90 | Any-viol h12 | Raw MAE h12 | Proj MAE change h12 | Coverage raw/projected h12 |
|---|---:|---:|---:|---:|---:|---:|---|
| seasonal_naive | 0.0000 | 0.0000 | 0.0000 | 0.000 | 13.238 | -0.00% | 0.738/0.706 |
| ridge_independent | 0.0183 | 0.0255 | 0.0549 | 1.000 | 11.503 | +1.81% | 0.634/0.481 |
| ridge_bottom_up | 0.0000 | 0.0000 | 0.0000 | 0.000 | 10.661 | -0.00% | 0.715/0.715 |
| classical_reservoir | 0.0290 | 0.0347 | 0.0650 | 1.000 | 11.442 | +1.26% | 0.595/0.479 |
| quantum_exact | 0.0264 | 0.0333 | 0.0633 | 1.000 | 11.591 | +2.42% | 0.639/0.479 |
| quantum_shared_shots_64 | 0.0262 | 0.0339 | 0.0675 | 1.000 | 11.636 | +2.38% | 0.630/0.484 |
| quantum_shared_shots_256 | 0.0265 | 0.0337 | 0.0626 | 1.000 | 11.588 | +2.57% | 0.627/0.468 |
| quantum_shared_shots_1024 | 0.0268 | 0.0333 | 0.0619 | 1.000 | 11.583 | +2.42% | 0.634/0.477 |

### labour

| Arm | Median magnitude | Mean magnitude | p90 | Any-viol h12 | Raw MAE h12 | Proj MAE change h12 | Coverage raw/projected h12 |
|---|---:|---:|---:|---:|---:|---:|---|
| seasonal_naive | 0.0000 | 0.0000 | 0.0000 | 0.000 | 17.737 | +0.00% | 0.679/0.241 |
| ridge_independent | 0.0027 | 0.0034 | 0.0066 | 1.000 | 13.788 | -0.66% | 0.617/0.234 |
| ridge_bottom_up | 0.0000 | 0.0000 | 0.0000 | 0.000 | 14.380 | -0.00% | 0.725/0.725 |
| classical_reservoir | 0.0036 | 0.0051 | 0.0107 | 1.000 | 14.691 | -0.79% | 0.578/0.215 |
| quantum_exact | 0.0030 | 0.0038 | 0.0075 | 1.000 | 14.236 | -0.71% | 0.608/0.228 |
| quantum_shared_shots_64 | 0.0030 | 0.0039 | 0.0078 | 1.000 | 14.310 | -0.61% | 0.606/0.228 |
| quantum_shared_shots_256 | 0.0030 | 0.0038 | 0.0077 | 1.000 | 14.255 | -0.69% | 0.607/0.227 |
| quantum_shared_shots_1024 | 0.0031 | 0.0038 | 0.0075 | 1.000 | 14.238 | -0.65% | 0.607/0.229 |

### bps

| Arm | Median magnitude | Mean magnitude | p90 | Any-viol h12 | Raw MAE h12 | Proj MAE change h12 | Coverage raw/projected h12 |
|---|---:|---:|---:|---:|---:|---:|---|
| seasonal_naive | 0.0000 | 0.0000 | 0.0000 | 0.000 | 516.313 | -0.00% | 0.728/0.284 |
| ridge_independent | 0.0540 | 0.2896 | 0.2475 | 1.000 | 782.282 | -4.55% | 0.609/0.213 |
| ridge_bottom_up | 0.0003 | 0.0568 | 0.0294 | 0.958 | 663.323 | -3.84% | 0.675/0.719 |
| classical_reservoir | 0.0743 | 0.3913 | 0.2963 | 1.000 | 794.983 | -2.27% | 0.570/0.188 |
| quantum_exact | 0.0677 | 0.4993 | 0.2676 | 1.000 | 776.985 | -4.26% | 0.584/0.197 |
| quantum_shared_shots_64 | 0.0703 | 0.4322 | 0.2713 | 1.000 | 780.249 | -4.09% | 0.579/0.195 |
| quantum_shared_shots_256 | 0.0676 | 0.5197 | 0.2705 | 1.000 | 777.103 | -4.31% | 0.583/0.198 |
| quantum_shared_shots_1024 | 0.0675 | 0.5268 | 0.2681 | 1.000 | 777.022 | -4.27% | 0.584/0.197 |

Synthetic seeds 211/307/401/503 arm tables are in results.json; pattern matches seed 101.

## Cell counts and invalid outputs

- synthetic_101: cell counts [48] vectors per arm/horizon (synthetic 48/seed = 240 pooled; public 240), invalid vectors total 0, generation 3.6s.
- synthetic_211: cell counts [48] vectors per arm/horizon (synthetic 48/seed = 240 pooled; public 240), invalid vectors total 0, generation 3.5s.
- synthetic_307: cell counts [48] vectors per arm/horizon (synthetic 48/seed = 240 pooled; public 240), invalid vectors total 0, generation 3.5s.
- synthetic_401: cell counts [48] vectors per arm/horizon (synthetic 48/seed = 240 pooled; public 240), invalid vectors total 0, generation 3.5s.
- synthetic_503: cell counts [48] vectors per arm/horizon (synthetic 48/seed = 240 pooled; public 240), invalid vectors total 0, generation 3.5s.
- labour: cell counts [240] vectors per arm/horizon (synthetic 48/seed = 240 pooled; public 240), invalid vectors total 0, generation 38.1s.
- bps: cell counts [240] vectors per arm/horizon (synthetic 48/seed = 240 pooled; public 240), invalid vectors total 0, generation 205.4s.
- Chronos target: 48 origins/dataset; checkpoints complete at report generation: 1/48 Labour, 0/48 BPS (live count in checkpoints/).

## Secondary endpoints

- Full per-arm/horizon tables (identity/negative/bound medians, pinball 0.1/0.5/0.9, coverage/width raw and projected, quantile crossing rate/depth, projection distance) in results.json.
- Quantile crossing is zero by construction for residual-offset arms (deviation-log entry 6); Chronos crossing will be measured from samples when complete.
- Monotonicity cumulative task ridge_independent: mean drop rate across seeds 0.000.
- Monotonicity cumulative task classical_reservoir: mean drop rate across seeds 0.000.
- Monotonicity cumulative task quantum_exact: mean drop rate across seeds 0.000.
- Abstention pooled (quantum exact): tol 0.0: coverage 0.000, MAE 162.13; tol 0.01: coverage 0.345, MAE 162.11; tol 0.03: coverage 0.541, MAE 162.87; tol 0.05: coverage 0.712, MAE 165.86; tol 0.1: coverage 0.883, MAE 171.82.
- Accuracy-conditioned quantum-vs-ridge magnitude difference by MAE-difference tercile: bin1 n=960 magdiff 0.1984 maediff -10.79; bin2 n=960 magdiff 0.0032 maediff 0.20; bin3 n=960 magdiff 0.0176 maediff 19.66.

## Compute and files

- Analysis runtime 1023s (includes BPS projections; NNLS solver, deviation-log entry 15).
- Chronos first Labour origin took 862.7s under analysis contention; full subset is many hours on this VM (BPS has 325 series vs Labour 57). It runs detached (nohup, run/chronos.log), checkpoint per origin, resume command: `HF_HOME=$PWD/.hf .venv-chronos/bin/python run/run_chronos.py` from confirmatory/.
- raw/bps_primary.npz: 84111153 bytes, sha256 07aab30268b442f49cf64582342abaed2041ad4b667b6240e7877456ac442343
- raw/labour_primary.npz: 16098434 bytes, sha256 5a0a79d1b241325c9452c7f49ecc0b0f8584ba8806020496669ea447a0bd5038
- raw/synthetic_101_primary.npz: 429926 bytes, sha256 4c99c122b0d87aca14644f6592fb58887cdf9a2c69bdb6c0225c9382fa643b49
- raw/synthetic_211_primary.npz: 429177 bytes, sha256 9aa564fa751e594faabbd7504fd96e6307e3d0d1b697e692310a0031a58c9a29
- raw/synthetic_307_primary.npz: 428387 bytes, sha256 678a46aa781080ebe558358905d919ebed6cce548ca0c1fa0ee24eea3319d6e5
- raw/synthetic_401_primary.npz: 430780 bytes, sha256 267485834b00d282c8d71eecb70145d1cfbc72df3bb95d198d9ffaf56c30f9eb
- raw/synthetic_503_primary.npz: 430340 bytes, sha256 dc2e7e3bd0db7811b3dd1da1691996293ea5e15f5e04db5fc54dd0be390820b0
- Code: runner.py, run_chronos.py, analyze.py, test_runner.py. Raw forecasts stored before projection; projected caches raw/*_projected.npz regenerable by analyze.py.

## Deviations

Implementation choices 1-15 in ../deviation-log.md, all settled before confirmatory outcome generation/inspection. No post-outcome deviations. One service restart killed the first analysis/Chronos attempts; raw stores and checkpoints were intact and both were restarted unchanged.

## Honest limits

- Exact statevector simulation, not hardware. Quantum arm is a fixed random feature map with ridge readout, not variational training; training-failure rate is therefore non-finite-output count (zero).
- Independent per-node models violate identity by construction (any-violation 100% for independent arms at h=12 in all datasets); magnitude, not rate, discriminates. Bottom-up/seasonal-naive controls are coherent except BPS bottom-up non-negativity violations from negative bottom forecasts.
- BPS mean magnitude tail: negative-part sum over 325 nodes; pooled mean contrasts are BPS-dominated. Median and per-dataset effects are far smaller.
- Projection helped MAE on Labour/BPS at h=12 and hurt slightly on synthetic; see tables.
- Chronos secondary results pending completion; no foundation-model conclusion yet.
