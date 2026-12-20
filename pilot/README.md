# QQM simulator pilot

Run: `python3 pilot.py` (NumPy + SciPy only; exact 4-qubit statevector simulator
implemented in `pilot.py`, no PennyLane/Qiskit, no hardware).
Tests: `python3 -m pytest -q test_pilot.py` where pytest is available; the four
tests were also run directly and passed on 2026-12-16.

Outputs: `pilot-report.md`, `results.json`, `raw_records.csv.gz` (deterministic
gzip, SHA-256 recorded in the report; two consecutive runs verified identical).

Pilot only: synthetic hierarchy, independent per-node models, no foundation-model
arm, no public data, no variational training, no quantile/monotonicity endpoint.
Finite-shot Z/ZZ expectations are sampled independently. Numbers are generated
programmatically for design calibration and must not be reported as confirmatory
findings or applied to `../paper-draft.md` without Saby's wording approval.
