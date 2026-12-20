# QQM simulator pilot report

Status: pilot generated programmatically 2026-12-16. Synthetic data, exact 4-qubit
NumPy statevector simulation, no hardware, no foundation-model arm. These numbers test
whether the endpoint discriminates; they are not confirmatory paper results and have
not been applied to paper-draft.md.

Vectors per arm: 240 (5 seeds x 24 origins x 2 horizons). Runtime 14.631 s. Raw records SHA-256: `7ac56ea3e7a632d0e88cfd8e9024f4467c41fb932805179b3718044eecbcecfb`.

| Arm | Any violation | Identity | Negative | Bound | Median magnitude | Raw MAE | Projected MAE | MAE change |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| classical_reservoir | 100.0% | 100.0% | 0.0% | 0.0% | 0.0464 | 8.215 | 8.186 | -0.35% |
| quantum_exact | 100.0% | 100.0% | 0.0% | 0.0% | 0.0413 | 8.274 | 8.225 | -0.59% |
| quantum_shots_1024 | 100.0% | 100.0% | 0.0% | 0.0% | 0.0350 | 9.641 | 9.690 | +0.51% |
| quantum_shots_256 | 100.0% | 100.0% | 0.0% | 0.0% | 0.0355 | 9.663 | 9.714 | +0.53% |
| quantum_shots_64 | 100.0% | 100.0% | 0.0% | 0.0% | 0.0387 | 9.663 | 9.710 | +0.49% |
| ridge | 100.0% | 100.0% | 0.0% | 0.0% | 0.0299 | 8.026 | 8.006 | -0.25% |
| ridge_bottom_up | 0.0% | 0.0% | 0.0% | 0.0% | 0.0000 | 7.881 | 7.881 | -0.00% |
| seasonal_naive | 0.0% | 0.0% | 0.0% | 0.0% | 0.0000 | 10.758 | 10.758 | +0.00% |

## Horizon split (median identity residual)

- classical_reservoir: h=1 0.0337, h=7 0.0602; raw MAE h=1 5.681, h=7 10.749.
- quantum_exact: h=1 0.0298, h=7 0.0603; raw MAE h=1 5.684, h=7 10.864.
- quantum_shots_1024: h=1 0.0283, h=7 0.0426; raw MAE h=1 8.345, h=7 10.938.
- quantum_shots_256: h=1 0.0296, h=7 0.0436; raw MAE h=1 8.347, h=7 10.978.
- quantum_shots_64: h=1 0.0319, h=7 0.0463; raw MAE h=1 8.389, h=7 10.937.
- ridge: h=1 0.0176, h=7 0.0553; raw MAE h=1 5.499, h=7 10.553.
- ridge_bottom_up: h=1 0.0000, h=7 0.0000; raw MAE h=1 5.422, h=7 10.340.
- seasonal_naive: h=1 0.0000, h=7 0.0000; raw MAE h=1 10.969, h=7 10.547.

## Abstention (quantum arms, fallback ridge_bottom_up)

- quantum_exact: tol 0.0: coverage 0.0%, MAE 7.881; tol 0.01: coverage 2.1%, MAE 7.884; tol 0.03: coverage 28.3%, MAE 7.954; tol 0.05: coverage 62.1%, MAE 8.053; tol 0.1: coverage 93.3%, MAE 8.194.
- quantum_shots_64: tol 0.0: coverage 0.0%, MAE 7.881; tol 0.01: coverage 2.1%, MAE 7.977; tol 0.03: coverage 30.4%, MAE 8.653; tol 0.05: coverage 70.8%, MAE 9.301; tol 0.1: coverage 99.2%, MAE 9.675.
- quantum_shots_256: tol 0.0: coverage 0.0%, MAE 7.881; tol 0.01: coverage 2.1%, MAE 7.954; tol 0.03: coverage 38.8%, MAE 8.723; tol 0.05: coverage 76.7%, MAE 9.514; tol 0.1: coverage 99.6%, MAE 9.690.
- quantum_shots_1024: tol 0.0: coverage 0.0%, MAE 7.881; tol 0.01: coverage 2.9%, MAE 7.969; tol 0.03: coverage 38.8%, MAE 8.834; tol 0.05: coverage 77.1%, MAE 9.555; tol 0.1: coverage 100.0%, MAE 9.690.

## Limits

- Synthetic hierarchy only; no public data, foundation model, variational training,
  quantile/monotonicity endpoint, or hardware execution.
- Finite-shot Z and ZZ expectations sampled independently; shared-shot device
  estimation may differ.
- Independent per-node models make identity violation likely by construction;
  bottom-up control shows the by-construction coherent comparator.
- Pilot variance can inform confirmatory sample size; pilot effect sizes must not
  be reported as findings.
