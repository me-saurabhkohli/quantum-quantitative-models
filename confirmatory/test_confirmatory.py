import numpy as np

from confirmatory import (
    interval_coverage,
    monotonicity_violation,
    pinball_loss,
    quantile_crossing,
    shared_shot_expectations,
)


def test_shared_shot_deterministic_state():
    probs = np.zeros(16)
    probs[0] = 1.0
    out = shared_shot_expectations(probs, 128, np.random.default_rng(1))
    assert np.allclose(out, 1.0)


def test_shared_shot_correlation_consistency():
    # Equal mixture of |0000> and |1111>: Z means 0, ZZ correlations 1.
    probs = np.zeros(16)
    probs[0] = probs[15] = 0.5
    out = shared_shot_expectations(probs, 20000, np.random.default_rng(2))
    assert np.allclose(out[:4], 0, atol=0.03)
    assert np.allclose(out[4:], 1.0)


def test_quantile_crossing():
    q = np.array([[1.0, 2.0, 1.5], [1.0, 2.0, 3.0]])
    r = quantile_crossing(q, scale=10)
    assert r["any"] and r["rate"] == 0.5 and abs(r["max_depth"] - 0.05) < 1e-12


def test_monotonicity():
    r = monotonicity_violation(np.array([[1.0, 3.0, 2.0]]), scale=10)
    assert r["any"] and abs(r["max_drop"] - 0.1) < 1e-12


def test_pinball_and_coverage():
    assert pinball_loss(np.array([10.0]), np.array([8.0]), 0.9) == 1.8
    c = interval_coverage(np.array([5.0, 15.0]), np.array([0.0, 0.0]), np.array([10.0, 10.0]))
    assert c["coverage"] == 0.5 and c["crossed_rate"] == 0.0
