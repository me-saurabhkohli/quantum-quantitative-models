#!/usr/bin/env python3
"""QQM simulator pilot.

Synthetic, simulator-only pilot for the violation-first audit in ../paper-draft.md.
No PennyLane/Qiskit dependency: the quantum arm is an exact 4-qubit statevector
simulation implemented with NumPy, plus finite-shot sampling of expectation values.
Pilot numbers are generated programmatically and are not confirmatory evidence.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import math
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.optimize import lsq_linear

ROOT = Path(__file__).resolve().parent
SEEDS = [11, 23, 37, 41, 53]
N_BOTTOM = 6
GROUPS = [[0, 1, 2], [3, 4, 5]]
N_NODES = 9  # 6 bottom + 2 groups + total
LENGTH = 260
TRAIN_END = 170
TEST_ORIGINS = list(range(190, 238, 2))  # 24 origins
HORIZONS = [1, 7]
WINDOW = 21
SHOT_GRID = [64, 256, 1024]
TOLERANCES = [0.0, 0.01, 0.03, 0.05, 0.10]
RIDGE = 1.0


def node_matrix() -> np.ndarray:
    """Map bottom-level vector (6) to all nodes (9)."""
    a = np.zeros((N_NODES, N_BOTTOM))
    a[:N_BOTTOM] = np.eye(N_BOTTOM)
    for gi, members in enumerate(GROUPS):
        a[N_BOTTOM + gi, members] = 1.0
    a[-1, :] = 1.0
    return a


A = node_matrix()


def generate_series(seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Return node series [time, 9] and bottom capacities [6].

    Bottom series are positive seasonal/trending processes with correlated shocks
    and occasional near-bound values. Aggregates are exact sums.
    """
    rng = np.random.default_rng(seed)
    t = np.arange(LENGTH)
    base = rng.uniform(18, 42, N_BOTTOM)
    trend = rng.uniform(-0.0012, 0.0022, N_BOTTOM)
    phase = rng.uniform(0, 2 * np.pi, N_BOTTOM)
    amp = rng.uniform(0.10, 0.28, N_BOTTOM)
    ar = np.zeros((LENGTH, N_BOTTOM))
    common = rng.normal(0, 0.055, LENGTH)
    for i in range(1, LENGTH):
        ar[i] = 0.72 * ar[i - 1] + common[i] + rng.normal(0, 0.075, N_BOTTOM)
    log_y = (
        np.log(base)
        + trend * t[:, None]
        + amp * np.sin(2 * np.pi * t[:, None] / 7 + phase)
        + 0.45 * amp * np.sin(2 * np.pi * t[:, None] / 28 + phase / 2)
        + ar
    )
    bottom = np.exp(log_y)
    capacities = np.quantile(bottom, 0.995, axis=0) * 1.03
    bottom = np.minimum(bottom, capacities)
    nodes = bottom @ A.T
    return nodes, capacities


def features(series: np.ndarray, origin: int) -> np.ndarray:
    """Lag/window features for one node series at origin (last observed index)."""
    w = series[origin - WINDOW + 1 : origin + 1]
    lags = [w[-1], w[-2], w[-3], w[-7], w[-14], w[-21]]
    return np.array(
        lags
        + [
            w[-7:].mean(),
            w.mean(),
            w.std(),
            w[-1] - w[-7],
            w[-7:].mean() - w[-14:-7].mean(),
            np.sin(2 * np.pi * origin / 7),
            np.cos(2 * np.pi * origin / 7),
        ],
        dtype=float,
    )


def design(nodes: np.ndarray, node: int, origins: list[int], horizon: int):
    x = np.array([features(nodes[:, node], o) for o in origins])
    y = np.array([nodes[o + horizon, node] for o in origins])
    return x, y


def ridge_fit(x: np.ndarray, y: np.ndarray, lam: float = RIDGE):
    mu, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1.0
    xs = (x - mu) / sd
    xm = np.c_[np.ones(len(xs)), xs]
    beta = np.linalg.solve(xm.T @ xm + lam * np.eye(xm.shape[1]), xm.T @ y)
    return (mu, sd, beta)


def ridge_predict(model, x: np.ndarray) -> np.ndarray:
    mu, sd, beta = model
    xs = (x - mu) / sd
    return np.c_[np.ones(len(xs)), xs] @ beta


# --- exact 4-qubit statevector quantum reservoir / feature map ---
def _apply_1q(state: np.ndarray, gate: np.ndarray, qubit: int, n: int = 4) -> np.ndarray:
    s = state.reshape([2] * n)
    s = np.tensordot(gate, s, axes=([1], [qubit]))
    s = np.moveaxis(s, 0, qubit)
    return s.reshape(-1)


def _ry(theta: float) -> np.ndarray:
    c, s = math.cos(theta / 2), math.sin(theta / 2)
    return np.array([[c, -s], [s, c]], dtype=complex)


def _rz(theta: float) -> np.ndarray:
    return np.diag([np.exp(-0.5j * theta), np.exp(0.5j * theta)])


def _cnot(state: np.ndarray, control: int, target: int, n: int = 4) -> np.ndarray:
    s = state.reshape([2] * n).copy()
    idx = [slice(None)] * n
    idx[control] = 1
    sub = s[tuple(idx)]
    sub = np.flip(sub, axis=target - (1 if target > control else 0))
    s[tuple(idx)] = sub
    return s.reshape(-1)


def quantum_expectations(angles: np.ndarray, fixed: np.ndarray) -> np.ndarray:
    """4-qubit re-uploading circuit; return Z_i and Z_i Z_j expectations (10)."""
    state = np.zeros(16, dtype=complex)
    state[0] = 1.0
    for layer in range(2):
        for q in range(4):
            state = _apply_1q(state, _ry(float(angles[q]) + fixed[layer, q]), q)
            state = _apply_1q(state, _rz(float(angles[(q + 1) % 4]) * 0.7), q)
        for q in range(4):
            state = _cnot(state, q, (q + 1) % 4)
    probs = np.abs(state) ** 2
    bits = np.array([[int(b) for b in format(i, "04b")] for i in range(16)])
    z = 1 - 2 * bits  # eigenvalue of Z per qubit
    out = [float(probs @ z[:, q]) for q in range(4)]
    out += [float(probs @ (z[:, i] * z[:, j])) for i in range(4) for j in range(i + 1, 4)]
    return np.array(out)


@dataclass
class QuantumArm:
    projection: np.ndarray  # feature dim -> 4 angles
    fixed: np.ndarray
    mu: np.ndarray
    sd: np.ndarray

    def transform(self, x: np.ndarray) -> np.ndarray:
        xs = (x - self.mu) / self.sd
        angles = np.pi * np.tanh(xs @ self.projection)
        q = np.array([quantum_expectations(a, self.fixed) for a in angles])
        return np.c_[q, xs]  # hybrid readout: quantum features + lag features


def make_quantum(x_train: np.ndarray, seed: int) -> QuantumArm:
    rng = np.random.default_rng(seed + 999)
    mu, sd = x_train.mean(0), x_train.std(0)
    sd[sd == 0] = 1.0
    return QuantumArm(
        projection=rng.normal(0, 0.55, (x_train.shape[1], 4)),
        fixed=rng.uniform(-0.6, 0.6, (2, 4)),
        mu=mu,
        sd=sd,
    )


def finite_shot(exact: np.ndarray, shots: int, rng: np.random.Generator) -> np.ndarray:
    """Sample each expectation independently from its Bernoulli measurement law.

    Limitation: Z_i and Z_iZ_j estimates are sampled independently, whereas a real
    device estimates commuting observables from shared shots. Pilot only.
    """
    p = np.clip((1 + exact) / 2, 0, 1)
    return 2 * rng.binomial(shots, p) / shots - 1


def classical_reservoir_features(nodes: np.ndarray, node: int, origins: list[int], seed: int):
    rng = np.random.default_rng(seed + node * 17)
    w_in = rng.normal(0, 0.8, 16)
    w_rec = rng.normal(0, 0.55, (16, 16))
    scale = np.mean(nodes[:TRAIN_END, node])
    rows = []
    for o in origins:
        state = np.zeros(16)
        for v in nodes[o - WINDOW + 1 : o + 1, node] / scale:
            state = np.tanh(w_in * (v - 1) + w_rec @ state)
        rows.append(np.r_[state, features(nodes[:, node], o)])
    return np.array(rows)


def project(y: np.ndarray, capacities: np.ndarray) -> np.ndarray:
    """Nearest feasible vector: optimise bottom level, aggregates by summation."""
    res = lsq_linear(A, y, bounds=(np.zeros(N_BOTTOM), capacities), method="bvls")
    return A @ res.x


def violations(y: np.ndarray, capacities: np.ndarray) -> dict:
    scale = max(abs(y[-1]), 1.0)
    identity = max(
        abs(y[6] - y[0:3].sum()),
        abs(y[7] - y[3:6].sum()),
        abs(y[8] - y[6] - y[7]),
    ) / scale
    negative = float(np.sum(np.maximum(-y, 0)) / scale)
    node_caps = np.r_[capacities, capacities[0:3].sum(), capacities[3:6].sum(), capacities.sum()]
    bound = float(np.sum(np.maximum(y - node_caps, 0)) / scale)
    return {
        "identity": float(identity),
        "negative": negative,
        "bound": bound,
        "any": bool(identity > 1e-9 or negative > 0 or bound > 0),
        "magnitude": float(identity + negative + bound),
    }


def run() -> dict:
    started = time.time()
    records: list[dict] = []
    train_origins = list(range(WINDOW, TRAIN_END - max(HORIZONS)))
    for seed in SEEDS:
        nodes, capacities = generate_series(seed)
        for horizon in HORIZONS:
            # Train one independent model per node for each arm.
            models: dict[str, list] = {"ridge": [], "classical_reservoir": [], "quantum_exact": []}
            quantum_arms: list[QuantumArm] = []
            for node in range(N_NODES):
                x_tr, y_tr = design(nodes, node, train_origins, horizon)
                models["ridge"].append(ridge_fit(x_tr, y_tr))
                xr_tr = classical_reservoir_features(nodes, node, train_origins, seed)
                models["classical_reservoir"].append(ridge_fit(xr_tr, y_tr))
                qa = make_quantum(x_tr, seed + node * 131 + horizon)
                quantum_arms.append(qa)
                models["quantum_exact"].append(ridge_fit(qa.transform(x_tr), y_tr))

            rng_shot = np.random.default_rng(seed * 1000 + horizon)
            for origin in TEST_ORIGINS:
                truth = nodes[origin + horizon]
                forecasts: dict[str, np.ndarray] = {}
                forecasts["seasonal_naive"] = nodes[origin + horizon - 7].copy()
                for arm in ["ridge", "classical_reservoir", "quantum_exact"]:
                    pred = []
                    for node in range(N_NODES):
                        x, _ = design(nodes, node, [origin], horizon)
                        if arm == "ridge":
                            xf = x
                        elif arm == "classical_reservoir":
                            xf = classical_reservoir_features(nodes, node, [origin], seed)
                        else:
                            xf = quantum_arms[node].transform(x)
                        pred.append(float(ridge_predict(models[arm][node], xf)[0]))
                    forecasts[arm] = np.array(pred)
                # Bottom-up coherent control from ridge bottom level.
                forecasts["ridge_bottom_up"] = A @ forecasts["ridge"][:N_BOTTOM]
                # Finite-shot variants of the trained quantum arm.
                for shots in SHOT_GRID:
                    pred = []
                    for node in range(N_NODES):
                        x, _ = design(nodes, node, [origin], horizon)
                        exact = quantum_arms[node].transform(x)
                        sampled = finite_shot(exact, shots, rng_shot)
                        pred.append(float(ridge_predict(models["quantum_exact"][node], sampled)[0]))
                    forecasts[f"quantum_shots_{shots}"] = np.array(pred)

                for arm, y in forecasts.items():
                    yp = project(y, capacities)
                    v = violations(y, capacities)
                    records.append(
                        {
                            "seed": seed,
                            "horizon": horizon,
                            "origin": origin,
                            "arm": arm,
                            "truth_total": float(truth[-1]),
                            "raw_mae": float(np.mean(np.abs(y - truth))),
                            "projected_mae": float(np.mean(np.abs(yp - truth))),
                            "raw_rmse": float(np.sqrt(np.mean((y - truth) ** 2))),
                            "projected_rmse": float(np.sqrt(np.mean((yp - truth) ** 2))),
                            "projection_distance": float(np.linalg.norm(yp - y) / max(abs(y[-1]), 1)),
                            **{f"viol_{k}": v[k] for k in ["identity", "negative", "bound", "magnitude"]},
                            "viol_any": int(v["any"]),
                            "raw_vector": json.dumps([round(float(z), 6) for z in y]),
                            "projected_vector": json.dumps([round(float(z), 6) for z in yp]),
                            "truth_vector": json.dumps([round(float(z), 6) for z in truth]),
                        }
                    )

    summary = summarise(records)
    summary["runtime_seconds"] = round(time.time() - started, 3)
    summary["config"] = {
        "seeds": SEEDS,
        "length": LENGTH,
        "train_end": TRAIN_END,
        "test_origins": TEST_ORIGINS,
        "horizons": HORIZONS,
        "shot_grid": SHOT_GRID,
        "tolerances": TOLERANCES,
        "qubits": 4,
        "simulator": "exact NumPy statevector, independent finite-shot observable sampling",
        "foundation_model_arm": "not included in pilot",
        "hardware": "not used",
    }
    write_outputs(records, summary)
    return summary


def summarise(records: list[dict]) -> dict:
    arms = sorted({r["arm"] for r in records})
    by_arm = {}
    for arm in arms:
        rows = [r for r in records if r["arm"] == arm]
        by_arm[arm] = {
            "n_vectors": len(rows),
            "any_violation_rate": float(np.mean([r["viol_any"] for r in rows])),
            "identity_violation_rate": float(np.mean([r["viol_identity"] > 1e-9 for r in rows])),
            "negative_violation_rate": float(np.mean([r["viol_negative"] > 0 for r in rows])),
            "bound_violation_rate": float(np.mean([r["viol_bound"] > 0 for r in rows])),
            "median_magnitude": float(np.median([r["viol_magnitude"] for r in rows])),
            "p90_magnitude": float(np.quantile([r["viol_magnitude"] for r in rows], 0.9)),
            "raw_mae": float(np.mean([r["raw_mae"] for r in rows])),
            "projected_mae": float(np.mean([r["projected_mae"] for r in rows])),
            "mae_change_pct": float(
                100
                * (np.mean([r["projected_mae"] for r in rows]) - np.mean([r["raw_mae"] for r in rows]))
                / np.mean([r["raw_mae"] for r in rows])
            ),
            "median_projection_distance": float(np.median([r["projection_distance"] for r in rows])),
        }
    by_horizon = {}
    for arm in arms:
        by_horizon[arm] = {}
        for h in HORIZONS:
            rows = [r for r in records if r["arm"] == arm and r["horizon"] == h]
            by_horizon[arm][str(h)] = {
                "any_violation_rate": float(np.mean([r["viol_any"] for r in rows])),
                "median_identity": float(np.median([r["viol_identity"] for r in rows])),
                "raw_mae": float(np.mean([r["raw_mae"] for r in rows])),
                "projected_mae": float(np.mean([r["projected_mae"] for r in rows])),
            }
    # Abstention: quantum exact, fallback to ridge_bottom_up on same seed/origin/horizon.
    fallback = {
        (r["seed"], r["origin"], r["horizon"]): r
        for r in records
        if r["arm"] == "ridge_bottom_up"
    }
    abstention = {}
    for arm in ["quantum_exact"] + [f"quantum_shots_{s}" for s in SHOT_GRID]:
        abstention[arm] = {}
        rows = [r for r in records if r["arm"] == arm]
        for tol in TOLERANCES:
            emitted = [r for r in rows if r["viol_magnitude"] <= tol]
            maes = []
            for r in rows:
                maes.append(
                    r["projected_mae"]
                    if r["viol_magnitude"] <= tol
                    else fallback[(r["seed"], r["origin"], r["horizon"])]["raw_mae"]
                )
            abstention[arm][str(tol)] = {
                "coverage": len(emitted) / len(rows),
                "fallback_rate": 1 - len(emitted) / len(rows),
                "mae_with_fallback": float(np.mean(maes)),
            }
    return {"by_arm": by_arm, "by_horizon": by_horizon, "abstention": abstention}


def write_outputs(records: list[dict], summary: dict) -> None:
    with open(ROOT / "raw_records.csv.gz", "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
        import io
        f = io.TextIOWrapper(gz, newline="")
        writer = csv.DictWriter(f, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
        f.flush()
    (ROOT / "results.json").write_text(json.dumps(summary, indent=2) + "\n")
    digest = hashlib.sha256((ROOT / "raw_records.csv.gz").read_bytes()).hexdigest()
    summary["raw_records_sha256"] = digest
    (ROOT / "results.json").write_text(json.dumps(summary, indent=2) + "\n")
    (ROOT / "pilot-report.md").write_text(report(summary))


def pct(x: float) -> str:
    return f"{100*x:.1f}%"


def report(s: dict) -> str:
    lines = [
        "# QQM simulator pilot report",
        "",
        "Status: pilot generated programmatically 2026-12-16. Synthetic data, exact 4-qubit",
        "NumPy statevector simulation, no hardware, no foundation-model arm. These numbers test",
        "whether the endpoint discriminates; they are not confirmatory paper results and have",
        "not been applied to paper-draft.md.",
        "",
        f"Vectors per arm: {next(iter(s['by_arm'].values()))['n_vectors']} "
        f"({len(SEEDS)} seeds x {len(TEST_ORIGINS)} origins x {len(HORIZONS)} horizons). "
        f"Runtime {s['runtime_seconds']} s. Raw records SHA-256: `{s['raw_records_sha256']}`.",
        "",
        "| Arm | Any violation | Identity | Negative | Bound | Median magnitude | Raw MAE | Projected MAE | MAE change |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for arm, v in s["by_arm"].items():
        lines.append(
            f"| {arm} | {pct(v['any_violation_rate'])} | {pct(v['identity_violation_rate'])} | "
            f"{pct(v['negative_violation_rate'])} | {pct(v['bound_violation_rate'])} | "
            f"{v['median_magnitude']:.4f} | {v['raw_mae']:.3f} | {v['projected_mae']:.3f} | "
            f"{v['mae_change_pct']:+.2f}% |"
        )
    lines += ["", "## Horizon split (median identity residual)", ""]
    for arm, hv in s["by_horizon"].items():
        lines.append(
            f"- {arm}: h=1 {hv['1']['median_identity']:.4f}, h=7 {hv['7']['median_identity']:.4f}; "
            f"raw MAE h=1 {hv['1']['raw_mae']:.3f}, h=7 {hv['7']['raw_mae']:.3f}."
        )
    lines += ["", "## Abstention (quantum arms, fallback ridge_bottom_up)", ""]
    for arm, tv in s["abstention"].items():
        cells = "; ".join(
            f"tol {tol}: coverage {pct(v['coverage'])}, MAE {v['mae_with_fallback']:.3f}"
            for tol, v in tv.items()
        )
        lines.append(f"- {arm}: {cells}.")
    lines += [
        "",
        "## Limits",
        "",
        "- Synthetic hierarchy only; no public data, foundation model, variational training,",
        "  quantile/monotonicity endpoint, or hardware execution.",
        "- Finite-shot Z and ZZ expectations sampled independently; shared-shot device",
        "  estimation may differ.",
        "- Independent per-node models make identity violation likely by construction;",
        "  bottom-up control shows the by-construction coherent comparator.",
        "- Pilot variance can inform confirmatory sample size; pilot effect sizes must not",
        "  be reported as findings.",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    result = run()
    print(json.dumps(result["by_arm"], indent=2))
