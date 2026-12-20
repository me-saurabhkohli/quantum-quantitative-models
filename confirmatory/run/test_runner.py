import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "pilot"))
sys.path.insert(0, str(Path(__file__).parent.parent))

import pilot
import runner


def test_quantum_vectorised_matches_pilot():
    ds = runner.synthetic(999)
    X = runner.lag_features(ds)
    feats, probs, xs = runner.quantum_features(ds, X)
    # rebuild pilot arm for node 0 with same projection/fixed/mu/sd conventions
    node = 0
    seg = X[20:170, node]
    mu, sd = seg.mean(0), seg.std(0)
    r = np.random.default_rng(ds["seed_base"] + node * 131 + 999)
    proj = r.normal(0, 0.55, (13, 4)); fixed = r.uniform(-0.6, 0.6, (2, 4))
    for t in [100, 200, 287]:
        xs_t = (X[t, node] - mu) / sd
        angles = np.pi * np.tanh(xs_t @ proj)
        exact = pilot.quantum_expectations(angles, fixed)
        assert np.allclose(feats[t, node, :10], exact, atol=1e-10), t
        assert np.allclose(feats[t, node, 10:], xs_t, atol=1e-12)
    assert np.allclose(probs.sum(axis=2), 1.0)


def test_ridge_cumulative_matches_pilot():
    rng = np.random.default_rng(5)
    Y = np.abs(rng.normal(100, 10, (200, 3))).cumsum(axis=0) / 10 + 50
    ds = dict(name="synthetic_999", Y=Y, A=np.eye(3), node_names=list("abc"),
              dates=[str(i) for i in range(200)], period=7, window=21,
              total_node=0, capacities=None, seed_base=999)
    X = runner.lag_features(ds)
    origin, h = 180, 3
    point, *_ = runner.readout_predict(ds, X, h, [origin])
    for node in range(3):
        train_o = list(range(20, origin - h + 1))
        x_tr = X[train_o, node]; y_tr = Y[np.array(train_o) + h, node]
        model = pilot.ridge_fit(x_tr, y_tr)
        pred = pilot.ridge_predict(model, X[[origin], node])[0]
        assert abs(point[0, node] - pred) < 1e-8, (node, point[0, node], pred)


def test_labour_identity_and_origins():
    ds = runner.load_labour()
    brow = [np.where((ds["A"][:, c] == 1) & (ds["A"].sum(axis=1) == 1))[0][0]
            for c in range(32)]
    resid = np.abs(ds["Y"] - ds["Y"][:, brow] @ ds["A"].T)
    assert resid.max() < 1e-9
    for h in runner.HORIZONS:
        o = runner.origins_for(ds, h)
        assert len(o) == 240 and o[0] >= 59 and o[-1] + h == 513
    assert len(runner.chronos_origins(ds)) == 48


def test_bps_identity_and_origins():
    ds = runner.load_bps()
    brow = [np.where((ds["A"][:, c] == 1) & (ds["A"].sum(axis=1) == 1))[0][0]
            for c in range(204)]
    resid = np.abs(ds["Y"] - ds["Y"][:, brow] @ ds["A"].T)
    assert resid.max() == 0.0
    for h in runner.HORIZONS:
        o = runner.origins_for(ds, h)
        assert len(o) == 240 and o[0] >= 59 and o[-1] + h == 321
    assert len(runner.chronos_origins(ds)) == 48


def test_violation_and_projection():
    ds = runner.synthetic(999)
    y = ds["Y"][250].copy()
    v = runner.violation_magnitude(y, ds["A"], 8, ds["capacities"])
    assert v["magnitude"] < 1e-12 and not v["any"]
    y2 = y.copy(); y2[0] = -5; y2[8] += 10
    v2 = runner.violation_magnitude(y2, ds["A"], 8, ds["capacities"])
    assert v2["any"] and v2["negative"] > 0 and v2["identity"] > 0
    yp = runner.project(y2, ds["A"], ds["capacities"])
    v3 = runner.violation_magnitude(yp, ds["A"], 8, ds["capacities"])
    assert v3["magnitude"] < 1e-9


def test_synthetic_origins_seeds():
    for seed in [101, 211, 307, 401, 503]:
        ds = runner.synthetic(seed)
        o = runner.origins_for(ds, 12)
        assert len(o) == 48 and o[-1] + 12 < 300


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for f in fns:
        f(); print(f.__name__, "pass")
    print(len(fns), "tests pass")
