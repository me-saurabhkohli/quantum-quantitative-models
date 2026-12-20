# Quantum Quantitative Models: Constraint Violation and Projection Repair in Hybrid Quantum-Classical Forecasting

Saurabh Kohli, Senior Member, IEEE — Independent Researcher, Livingston, New Jersey, USA
ORCID: 0009-0002-0106-5730

## Summary

This repository contains the manuscript, pre-registration, code, and results for a pre-registered audit of raw, pre-repair hard-constraint violation (non-negativity, bounds, monotonicity, parts-sum-to-total, quantile order) in classical, time-series foundation-model, and simulated quantum/hybrid forecasters on identical hierarchical tasks (five synthetic seeds, Australian Labour, US Census Building Permits Survey; horizons 1, 3, 6, and 12 months; 2,880 paired forecast vectors per primary contrast).

Key results: exact-simulation quantum forecasts violated constraints more than independent ridge on average (mean paired difference 0.0731, 95% CI [0.0275, 0.1407], Holm p = 0.0006; median 0.0012, mean dominated by a heavy BPS tail); no significant difference versus a classical reservoir (p = 0.202); 64 shared shots did not increase violation versus exact simulation (mean difference −0.0222, p = 0.030). The Chronos-T5 foundation-model secondary arm violated identity in every vector. No quantum advantage is claimed; the contribution is a violation-first evaluation protocol.

## Pre-registration

OSF: https://osf.io/6wehb/overview (Open-Ended Registration, submitted 2026-12-17, CC-BY 4.0, embargoed).

## Contents

- `paper-draft.md` — manuscript draft (not yet submitted/published at packaging time)
- `confirmatory/` — pre-registration, protocol, config, deviation log, freeze manifest, confirmatory code and tests
- `confirmatory/run/` — runner, Chronos runner, analysis, results.json, run-report.md, 96 Chronos checkpoints
- `pilot/` — simulator pilot (design calibration only, not manuscript findings)

## Reproduction

Requirements: Python 3.12 family (exact run-time Python/NumPy versions were not recorded), NumPy, SciPy (analysis), and for the Chronos arm PyTorch + chronos-forecasting. Data must be re-acquired from sources below; hashes/manifests in `confirmatory/` verify the exact vintages used. Raw forecast stores (169 MB) are excluded from this package and can be regenerated with `confirmatory/run/runner.py`; Chronos checkpoints are included.

1. Pilot: `python pilot/pilot.py` and `python -m pytest pilot/test_pilot.py`
2. Confirmatory tests: `python -m pytest confirmatory/test_confirmatory.py confirmatory/run/test_runner.py`
3. Chronos secondary arm: download `amazon/chronos-t5-base` at pinned revision `ad294eaacead15db499b740ea4122266dd2a81a2` (weights not redistributed here; SHA-256 verified in code), then run `confirmatory/run/run_chronos.py`.
4. Analysis: `python confirmatory/run/analyze.py`

## Data and model licences

- Australian Labour data: Australian Bureau of Statistics material, CC BY 4.0, with attribution and indication of changes.
- US Census Building Permits Survey (BPS): US federal data, vintage pinned by `confirmatory/acquisition/bps/manifest-2000-2026.sha256` (Jan 2000–Oct 2026 window).
- Chronos-T5 base: Apache-2.0, pinned revision above; weights not included.
- Code and manuscript in this repository: MIT (see LICENSE), except third-party data/models under their own licences.

## Citation

Kohli, S. (2026). Quantum Quantitative Models: Constraint Violation and Projection Repair in Hybrid Quantum-Classical Forecasting. Manuscript and code repository; pre-registration https://osf.io/6wehb/overview. Archived DOI to be inserted at submission.
