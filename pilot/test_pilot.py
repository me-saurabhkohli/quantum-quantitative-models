import numpy as np

from pilot import A, finite_shot, generate_series, project, quantum_expectations, violations


def test_generated_identities_exact():
    nodes, caps = generate_series(11)
    assert np.allclose(nodes, nodes[:, :6] @ A.T)
    assert np.all(nodes[:, :6] >= 0)
    assert np.all(nodes[:, :6] <= caps + 1e-9)


def test_projection_feasible():
    _, caps = generate_series(23)
    y = np.array([50, -2, 10, 10, 10, 10, 70, 20, 100], dtype=float)
    yp = project(y, caps)
    v = violations(yp, caps)
    assert v["identity"] < 1e-9
    assert v["negative"] == 0
    assert v["bound"] == 0


def test_quantum_expectations_bounded():
    out = quantum_expectations(np.array([0.3, -0.7, 1.1, 0.0]), np.zeros((2, 4)))
    assert out.shape == (10,)
    assert np.all(out >= -1 - 1e-9)
    assert np.all(out <= 1 + 1e-9)


def test_finite_shot_converges():
    rng = np.random.default_rng(7)
    exact = np.array([0.4, -0.2])
    est = np.mean([finite_shot(exact, 4096, rng) for _ in range(40)], axis=0)
    assert np.allclose(est, exact, atol=0.03)
