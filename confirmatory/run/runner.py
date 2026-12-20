#!/usr/bin/env python3
"""QQM confirmatory runner. Frozen design: see ../preregistration-draft.md and
../deviation-log.md (implementation choices settled before outcome generation).

Checkpointing: raw/{dataset}_primary.npz is rewritten after each arm completes;
rerunning skips arms already present. Chronos is a separate resumable script.
"""
from __future__ import annotations

import ast
import csv
import hashlib
import json
import math
import time
from pathlib import Path

import numpy as np

CONF = Path(__file__).resolve().parent.parent
RUN = Path(__file__).resolve().parent
RAW = RUN / "raw"
HORIZONS = [1, 3, 6, 12]
SHOT_GRID = [64, 256, 1024]
RIDGE_LAM = 1.0
ARMS = ["seasonal_naive", "ridge_independent", "ridge_bottom_up",
        "classical_reservoir", "quantum_exact"] + \
       [f"quantum_shared_shots_{s}" for s in SHOT_GRID]

ZMAT = None  # [16,10] Z and ZZ eigenvalues


def zmat() -> np.ndarray:
    global ZMAT
    if ZMAT is None:
        bits = np.array([[int(b) for b in format(i, "04b")] for i in range(16)])
        z = 1 - 2 * bits
        cols = [z[:, q] for q in range(4)] + \
               [z[:, i] * z[:, j] for i in range(4) for j in range(i + 1, 4)]
        ZMAT = np.stack(cols, axis=1).astype(float)
    return ZMAT


# ---------------- datasets ----------------

def load_labour():
    base = CONF / "acquisition/data/extracted/Labour"
    with open(base / "data.csv") as fh:
        rows = list(csv.reader(fh))
    names = [ast.literal_eval(c)[0] if c.startswith("[") else c for c in rows[0][1:]]
    dates = [r[0] for r in rows[1:]]
    Y = np.array([[float(v) for v in r[1:]] for r in rows[1:]])
    with open(base / "agg_mat.csv") as fh:
        arows = list(csv.reader(fh))
    bottom_names = [ast.literal_eval(c)[-1] if False else c for c in arows[0][1:]]
    # agg columns are full bottom paths; agg rows are node paths. Match bottom
    # node rows by checking which data columns the identity uses: bottom rows
    # are those whose agg row is a unit vector.
    A = np.array([[float(v) for v in r[1:]] for r in arows[1:]])
    assert Y.shape == (514, 57) and A.shape == (57, 32), (Y.shape, A.shape)
    return dict(name="labour", Y=Y, A=A, node_names=names, dates=dates,
                period=12, window=25, total_node=names.index("Total"),
                capacities=None, seed_base=20261217)


# Census geography: state FIPS -> (region, division)
BPS_STATES = [  # (fips, region, division) in file order
    ("01",3,6),("02",4,9),("04",4,8),("05",3,7),("06",4,9),("08",4,8),
    ("09",1,1),("10",3,5),("11",3,5),("12",3,5),("13",3,5),("15",4,9),
    ("16",4,8),("17",2,3),("18",2,3),("19",2,4),("20",2,4),("21",3,6),
    ("22",3,7),("23",1,1),("24",3,5),("25",1,1),("26",2,3),("27",2,4),
    ("28",3,6),("29",2,4),("30",4,8),("31",2,4),("32",4,8),("33",1,1),
    ("34",1,2),("35",4,8),("36",1,2),("37",3,5),("38",2,4),("39",2,3),
    ("40",3,7),("41",4,9),("42",1,2),("44",1,1),("45",3,5),("46",2,4),
    ("47",3,6),("48",3,7),("49",4,8),("50",1,1),("51",3,5),("53",4,9),
    ("54",3,5),("55",2,3),("56",4,8),
]
assert len(BPS_STATES) == 51


def load_bps():
    # verify vintage manifest first
    man = CONF / "acquisition/bps/manifest-2000-2026.sha256"
    digest = hashlib.sha256(man.read_bytes()).hexdigest()
    assert digest == "a53920a11b1e7a6305d4f781acc24230e1e03afff097bed0e9e96a99eb8ddb63", digest
    months = []
    y, m = 2000, 1
    while (y, m) <= (2026, 10):
        months.append((y, m))
        m += 1
        if m == 13:
            y, m = y + 1, 1
    assert len(months) == 322
    # geography order: 51 states, 9 divisions, 4 regions, US = 65
    geo_keys = [("S", f) for f, _, _ in BPS_STATES] + \
               [("D", d) for d in range(1, 10)] + \
               [("R", r) for r in range(1, 5)] + [("US", 0)]
    geo_idx = {k: i for i, k in enumerate(geo_keys)}
    Y = np.zeros((322, 65 * 5))
    dates = []
    unit_cols = [6, 9, 12, 15]  # imputed units: 1, 2, 3-4, 5+
    for ti, (yy, mm) in enumerate(months):
        path = CONF / f"acquisition/bps/state/st{yy % 100:02d}{mm:02d}c.txt"
        dates.append(f"{yy}-{mm:02d}-01")
        seen = 0
        for line in path.read_text().splitlines()[3:]:
            parts = line.split(",")
            if len(parts) < 17 or not parts[0].strip().isdigit():
                continue
            fips = parts[1].strip()
            if fips == "US":
                g = geo_idx[("US", 0)]
            elif fips.startswith("R"):
                g = geo_idx[("R", int(fips[1]))]
            elif fips.startswith("D"):
                g = geo_idx[("D", int(fips[1]))]
            else:
                g = geo_idx[("S", fips)]
            vals = [float(parts[c]) for c in unit_cols]
            Y[ti, g * 5:g * 5 + 4] = vals
            Y[ti, g * 5 + 4] = sum(vals)
            seen += 1
        assert seen == 65, (path, seen)
    # summing matrix: bottom = state x structure(4)
    bottom = [(si, s) for si in range(51) for s in range(4)]
    A = np.zeros((65 * 5, 204))
    for gi, (kind, key) in enumerate(geo_keys):
        if kind == "S":
            members = [i for i, (f, _, _) in enumerate(BPS_STATES) if f == key]
        elif kind == "D":
            members = [i for i, (_, _, d) in enumerate(BPS_STATES) if d == key]
        elif kind == "R":
            members = [i for i, (_, r, _) in enumerate(BPS_STATES) if r == key]
        else:
            members = list(range(51))
        for s in range(5):
            row = gi * 5 + s
            for bi, (si, bs) in enumerate(bottom):
                if si in members and (s == 4 or bs == s):
                    A[row, bi] = 1.0
    names = [f"{k}{key}_s{s}" for k, key in geo_keys for s in range(5)]
    return dict(name="bps", Y=Y, A=A, node_names=names, dates=dates,
                period=12, window=25, total_node=64 * 5 + 4,
                capacities=None, seed_base=20261218)


def synthetic(seed: int):
    # pilot generator exactly, length 300
    rng = np.random.default_rng(seed)
    length, n_bottom = 300, 6
    groups = [[0, 1, 2], [3, 4, 5]]
    A = np.zeros((9, 6)); A[:6] = np.eye(6)
    for gi, mem in enumerate(groups):
        A[6 + gi, mem] = 1.0
    A[-1] = 1.0
    t = np.arange(length)
    base = rng.uniform(18, 42, n_bottom)
    trend = rng.uniform(-0.0012, 0.0022, n_bottom)
    phase = rng.uniform(0, 2 * np.pi, n_bottom)
    amp = rng.uniform(0.10, 0.28, n_bottom)
    ar = np.zeros((length, n_bottom))
    common = rng.normal(0, 0.055, length)
    for i in range(1, length):
        ar[i] = 0.72 * ar[i - 1] + common[i] + rng.normal(0, 0.075, n_bottom)
    log_y = (np.log(base) + trend * t[:, None]
             + amp * np.sin(2 * np.pi * t[:, None] / 7 + phase)
             + 0.45 * amp * np.sin(2 * np.pi * t[:, None] / 28 + phase / 2) + ar)
    bottom = np.exp(log_y)
    capacities = np.quantile(bottom, 0.995, axis=0) * 1.03
    bottom = np.minimum(bottom, capacities)
    Y = bottom @ A.T
    return dict(name=f"synthetic_{seed}", Y=Y, A=A,
                node_names=[f"node{i}" for i in range(9)],
                dates=[str(i) for i in range(length)], period=7, window=21,
                total_node=8, capacities=capacities, seed_base=seed)


# ---------------- features ----------------

def lag_features(ds) -> np.ndarray:
    """X[t,node,13] for t >= window-1, else NaN. Feature at origin t uses
    observations up to and including t."""
    Y, period, window = ds["Y"], ds["period"], ds["window"]
    T, N = Y.shape
    X = np.full((T, N, 13), np.nan)
    if period == 7:  # pilot features exactly
        for o in range(window - 1, T):
            w = Y[o - window + 1:o + 1]
            X[o, :, 0] = w[-1]; X[o, :, 1] = w[-2]; X[o, :, 2] = w[-3]
            X[o, :, 3] = w[-7]; X[o, :, 4] = w[-14]; X[o, :, 5] = w[-21]
            X[o, :, 6] = w[-7:].mean(0); X[o, :, 7] = w.mean(0)
            X[o, :, 8] = w.std(0); X[o, :, 9] = w[-1] - w[-7]
            X[o, :, 10] = w[-7:].mean(0) - w[-14:-7].mean(0)
            X[o, :, 11] = np.sin(2 * np.pi * o / 7)
            X[o, :, 12] = np.cos(2 * np.pi * o / 7)
    else:
        for o in range(window - 1, T):
            w = Y[o - window + 1:o + 1]  # 25 months, w[-1]=Y[o]
            X[o, :, 0] = w[-1]; X[o, :, 1] = w[-2]; X[o, :, 2] = w[-3]
            X[o, :, 3] = w[-6]; X[o, :, 4] = w[-12]; X[o, :, 5] = w[-13]
            X[o, :, 6] = w[-24]
            X[o, :, 7] = w[-3:].mean(0); X[o, :, 8] = w[-12:].mean(0)
            X[o, :, 9] = w.std(0); X[o, :, 10] = w[-1] - w[-12]
            X[o, :, 11] = w[-12:].mean(0) - w[-24:-12].mean(0)
            X[o, :, 12] = np.sin(2 * np.pi * (o % 12) / 12)
    return X


def reservoir_features(ds, Xlag) -> np.ndarray:
    Y, window = ds["Y"], ds["window"]
    T, N = Y.shape
    init = 170 if ds["period"] == 7 else 60
    scale = Y[:init].mean(0)
    scale[scale == 0] = 1.0
    W_in = np.zeros((N, 16)); W_rec = np.zeros((N, 16, 16))
    for node in range(N):
        r = np.random.default_rng(ds["seed_base"] + node * 17)
        W_in[node] = r.normal(0, 0.8, 16)
        W_rec[node] = r.normal(0, 0.55, (16, 16))
    state = np.zeros((T, N, 16))
    cur = np.zeros((N, 16))
    # pilot resets state at window start for each origin; equivalent running
    # state from window start with zero initialisation at t=window-1-window
    # differs. Implement exact pilot semantics vectorised over origins:
    cur = np.zeros((T, N, 16))
    for k in range(window):
        # origin o uses Y[o-window+1+k]; valid o>=window-1
        v = np.zeros((T, N))
        v[window - 1:] = Y[k:T - window + 1 + k]
        inp = (v / scale[None, :] - 1.0)[:, :, None] * W_in[None, :, :]
        cur = np.tanh(inp + np.einsum("tnj,nij->tni", cur, W_rec))
    state = cur
    return np.concatenate([state, Xlag], axis=2)


def quantum_features(ds, Xlag):
    """Return (features[T,N,23], probs[T,N,16], xs[T,N,13])."""
    Y = ds["Y"]; T, N = Y.shape
    init_end = 170 if ds["period"] == 7 else 60
    seg = Xlag[ds["window"] - 1:init_end]
    mu = np.nanmean(seg, axis=0); sd = np.nanstd(seg, axis=0)
    sd[sd == 0] = 1.0
    xs = (Xlag - mu[None]) / sd[None]
    proj = np.zeros((N, 13, 4)); fixed = np.zeros((N, 2, 4))
    for node in range(N):
        r = np.random.default_rng(ds["seed_base"] + node * 131 + 999)
        proj[node] = r.normal(0, 0.55, (13, 4))
        fixed[node] = r.uniform(-0.6, 0.6, (2, 4))
    angles = np.pi * np.tanh(np.einsum("tnd,ndq->tnq", np.nan_to_num(xs), proj))
    M = T * N
    ang = angles.reshape(M, 4)
    fx = np.broadcast_to(fixed[None], (T, N, 2, 4)).reshape(M, 2, 4)
    state = np.zeros((M, 16), dtype=complex); state[:, 0] = 1.0
    cnot_perm = {}
    for c in range(4):
        tgt = (c + 1) % 4
        perm = np.arange(16)
        for i in range(16):
            bits = [(i >> (3 - q)) & 1 for q in range(4)]
            if bits[c]:
                bits[tgt] ^= 1
            perm[i] = sum(b << (3 - q) for q, b in enumerate(bits))
        cnot_perm[c] = perm

    def apply_ry(st, theta, q):
        s = st.reshape(-1, 2, 2, 2, 2)
        s = np.moveaxis(s, q + 1, 1).reshape(-1, 2, 8)
        c = np.cos(theta / 2)[:, None]; sn = np.sin(theta / 2)[:, None]
        out = np.empty_like(s)
        out[:, 0] = c * s[:, 0] - sn * s[:, 1]
        out[:, 1] = sn * s[:, 0] + c * s[:, 1]
        out = out.reshape(-1, 2, 2, 2, 2)
        return np.moveaxis(out, 1, q + 1).reshape(-1, 16)

    def apply_rz(st, theta, q):
        s = st.reshape(-1, 2, 2, 2, 2)
        s = np.moveaxis(s, q + 1, 1).reshape(-1, 2, 8)
        out = s.copy()
        out[:, 0] *= np.exp(-0.5j * theta)[:, None]
        out[:, 1] *= np.exp(0.5j * theta)[:, None]
        out = out.reshape(-1, 2, 2, 2, 2)
        return np.moveaxis(out, 1, q + 1).reshape(-1, 16)

    for layer in range(2):
        for q in range(4):
            state = apply_ry(state, ang[:, q] + fx[:, layer, q], q)
            state = apply_rz(state, ang[:, (q + 1) % 4] * 0.7, q)
        for q in range(4):
            state = state[:, cnot_perm[q]]
    probs = (np.abs(state) ** 2).reshape(T, N, 16)
    probs = probs / probs.sum(axis=2, keepdims=True)
    qexp = probs @ zmat()
    feats = np.concatenate([qexp, xs], axis=2)
    return feats, probs, xs


# ---------------- ridge readout with cumulative statistics ----------------

def readout_predict(ds, feats, horizon, origins):
    """Exact per-origin ridge refit. Returns point[O,N], offsets[O,N,2]
    (residual q10/q90), beta[O,N,d+1], mu/sd per origin for shot arms."""
    Y = ds["Y"]; T, N = Y.shape
    d = feats.shape[2]
    tmin = ds["window"] - 1
    label_t = np.arange(tmin, T - horizon)  # t+horizon <= T-1
    X = feats[label_t]                      # [Tt,N,d]
    ylab = Y[label_t + horizon]             # [Tt,N]
    origins = np.asarray(origins)
    # cutoff index into label_t: last t <= origin-horizon
    cut = np.searchsorted(label_t, origins - horizon, side="right") - 1
    assert np.all(cut >= 30), (ds["name"], horizon, cut.min())
    point = np.zeros((len(origins), N))
    offsets = np.zeros((len(origins), N, 2))
    betas = np.zeros((len(origins), N, d + 1))
    mus = np.zeros((len(origins), N, d)); sds = np.zeros((len(origins), N, d))
    chunk = 64
    for n0 in range(0, N, chunk):
        n1 = min(N, n0 + chunk); nc = n1 - n0
        Xc = X[:, n0:n1]                    # [Tt,nc,d]
        yc = ylab[:, n0:n1]
        XtX = np.einsum("tnd,tne->tnde", Xc, Xc)
        cumXtX = np.cumsum(XtX, axis=0)
        cumXty = np.cumsum(Xc * yc[:, :, None], axis=0)
        cumX = np.cumsum(Xc, axis=0)
        cumy = np.cumsum(yc, axis=0)
        n_train = (cut + 1).astype(float)   # [O]
        G = cumXtX[cut]                     # [O,nc,d,d]
        g = cumXty[cut]                     # [O,nc,d]
        sx = cumX[cut]; sy = cumy[cut]      # [O,nc,d], [O,nc]
        mu = sx / n_train[:, None, None]
        var = np.maximum(np.diagonal(G, axis1=2, axis2=3) / n_train[:, None, None]
                         - mu ** 2, 0.0)
        sd = np.sqrt(var); sd[sd == 0] = 1.0
        # standardised XtX: (G - n mu mu^T)/(sd sd^T)
        Gs = (G - n_train[:, None, None, None] * mu[:, :, :, None] * mu[:, :, None, :]) \
            / (sd[:, :, :, None] * sd[:, :, None, :])
        gs = (g - mu * sy[:, :, None]) / sd
        # augment intercept (penalised, pilot convention)
        A_sys = np.zeros((len(origins), nc, d + 1, d + 1))
        A_sys[:, :, 0, 0] = n_train[:, None]
        A_sys[:, :, 1:, 1:] = Gs
        A_sys += RIDGE_LAM * np.eye(d + 1)[None, None]
        b_sys = np.concatenate([sy[:, :, None], gs], axis=2)
        beta = np.linalg.solve(A_sys.reshape(-1, d + 1, d + 1),
                               b_sys.reshape(-1, d + 1, 1)).reshape(len(origins), nc, d + 1)
        betas[:, n0:n1] = beta; mus[:, n0:n1] = mu; sds[:, n0:n1] = sd
        xo = feats[origins][:, n0:n1]
        xs_o = (xo - mu) / sd
        point[:, n0:n1] = beta[:, :, 0] + np.einsum("ond,ond->on", xs_o, beta[:, :, 1:])
        # residual offsets over last up-to-60 label times
        for oi in range(len(origins)):
            lo = max(0, cut[oi] - 59)
            Xw = Xc[lo:cut[oi] + 1]         # [w,nc,d]
            xsw = (Xw - mu[oi][None]) / sd[oi][None]
            pred = beta[oi][None, :, 0] + np.einsum("wnd,nd->wn", xsw, beta[oi][:, 1:])
            resid = yc[lo:cut[oi] + 1] - pred
            offsets[oi, n0:n1, 0] = np.quantile(resid, 0.1, axis=0)
            offsets[oi, n0:n1, 1] = np.quantile(resid, 0.9, axis=0)
    return point, offsets, betas, mus, sds


def seasonal_naive(ds, horizon, origins):
    Y, period = ds["Y"], ds["period"]
    origins = np.asarray(origins)
    point = Y[origins + horizon - period]
    offsets = np.zeros((len(origins), Y.shape[1], 2))
    for oi, o in enumerate(origins):
        # historical seasonal errors for targets <= o
        targets = np.arange(period, o + 1)
        err = Y[targets] - Y[targets - period]
        err = err[-60:]
        offsets[oi, :, 0] = np.quantile(err, 0.1, axis=0)
        offsets[oi, :, 1] = np.quantile(err, 0.9, axis=0)
    return point, offsets


def quantiles_from(point, offsets):
    q = np.stack([point + offsets[:, :, 0], point, point + offsets[:, :, 1]], axis=2)
    return q


# ---------------- violation / projection (analysis + tests) ----------------

def violation_magnitude(y, A, total_node, capacities=None):
    y = np.asarray(y, dtype=float)
    if not np.all(np.isfinite(y)):
        return dict(identity=np.nan, negative=np.nan, bound=np.nan,
                    magnitude=np.nan, any=True, invalid=True)
    scale = max(abs(y[total_node]), 1.0)
    bottom_rows = [i for i in range(A.shape[0])
                   if np.count_nonzero(A[i]) == 1 and A[i].max() == 1.0]
    # bottom values in A column order: find row for each column
    brow = []
    for c in range(A.shape[1]):
        rows = np.where((A[:, c] == 1) & (A.sum(axis=1) == 1))[0]
        brow.append(rows[0])
    agg_resid = np.abs(y - A @ y[brow])
    agg_rows = [i for i in range(A.shape[0]) if i not in set(brow)]
    identity = float(agg_resid[agg_rows].max() / scale) if agg_rows else 0.0
    negative = float(np.maximum(-y, 0).sum() / scale)
    bound = 0.0
    if capacities is not None:
        node_caps = A @ capacities
        bound = float(np.maximum(y - node_caps, 0).sum() / scale)
    return dict(identity=identity, negative=negative, bound=bound,
                magnitude=identity + negative + bound,
                any=bool(identity > 1e-9 or negative > 0 or bound > 0),
                invalid=False)


def project(y, A, capacities=None):
    from scipy.optimize import lsq_linear
    ub = capacities if capacities is not None else np.full(A.shape[1], np.inf)
    res = lsq_linear(A, y, bounds=(np.zeros(A.shape[1]), ub), method="bvls")
    return A @ res.x


# ---------------- dataset run ----------------

def origins_for(ds, horizon):
    T = ds["Y"].shape[0]
    if ds["name"].startswith("synthetic"):
        return np.arange(240, 288)
    return np.arange(T - horizon - 240, T - horizon)


def chronos_origins(ds):
    return origins_for(ds, 12)[::5]


def run_dataset(ds, smoke=False):
    RAW.mkdir(parents=True, exist_ok=True)
    out_path = RAW / f"{ds['name']}_primary.npz"
    store = {}
    if out_path.exists() and not smoke:
        with np.load(out_path) as z:
            store = {k: z[k] for k in z.files}
    horizons = HORIZONS
    org = {h: origins_for(ds, h) for h in horizons}
    if smoke:
        org = {h: o[:6] for h, o in org.items()}
    is_public = not ds["name"].startswith("synthetic")
    corg = chronos_origins(ds) if is_public else np.array([], dtype=int)
    if smoke and is_public:
        corg = corg[:3]
    t0 = time.time()
    Xlag = lag_features(ds)
    feats = {"ridge_independent": Xlag}
    need = [a for a in ARMS if f"point_{a}" not in store]
    if any(a in need for a in ["classical_reservoir"]):
        feats["classical_reservoir"] = reservoir_features(ds, Xlag)
    probs = xs_q = None
    if any(a.startswith("quantum") for a in need):
        qfeats, probs, xs_q = quantum_features(ds, Xlag)
        feats["quantum_exact"] = qfeats
    # readout arms
    quantum_ctx = {}
    for arm in ["ridge_independent", "classical_reservoir", "quantum_exact"]:
        if arm not in need:
            continue
        pts, qts, cpts, cqts = [], [], [], []
        for h in horizons:
            p, off, beta, mu, sd = readout_predict(ds, feats[arm], h, org[h])
            pts.append(p); qts.append(quantiles_from(p, off))
            if arm == "quantum_exact":
                quantum_ctx[h] = (beta, mu, sd, off)
            if is_public:
                cp, coff, _, _, _ = readout_predict(ds, feats[arm], h, corg)
                cpts.append(cp); cqts.append(quantiles_from(cp, coff))
        store[f"point_{arm}"] = np.stack(pts)
        store[f"quant_{arm}"] = np.stack(qts)
        if is_public:
            store[f"cpoint_{arm}"] = np.stack(cpts)
            store[f"cquant_{arm}"] = np.stack(cqts)
        print(f"{ds['name']} {arm} done {time.time()-t0:.1f}s", flush=True)
        if not smoke:
            np.savez_compressed(out_path, **store)
    # seasonal naive
    if "seasonal_naive" in need:
        pts, qts, cpts, cqts = [], [], [], []
        for h in horizons:
            p, off = seasonal_naive(ds, h, org[h])
            pts.append(p); qts.append(quantiles_from(p, off))
            if is_public:
                cp, coff = seasonal_naive(ds, h, corg)
                cpts.append(cp); cqts.append(quantiles_from(cp, coff))
        store["point_seasonal_naive"] = np.stack(pts)
        store["quant_seasonal_naive"] = np.stack(qts)
        if is_public:
            store["cpoint_seasonal_naive"] = np.stack(cpts)
            store["cquant_seasonal_naive"] = np.stack(cqts)
        if not smoke:
            np.savez_compressed(out_path, **store)
    # ridge bottom-up from ridge bottom rows
    if "ridge_bottom_up" in need:
        brow = []
        for c in range(ds["A"].shape[1]):
            brow.append(np.where((ds["A"][:, c] == 1) & (ds["A"].sum(axis=1) == 1))[0][0])
        rp = store["point_ridge_independent"]; rq = store["quant_ridge_independent"]
        store["point_ridge_bottom_up"] = np.einsum("nb,hob->hon", ds["A"], rp[:, :, brow])
        store["quant_ridge_bottom_up"] = np.einsum("nb,hobq->honq", ds["A"], rq[:, :, brow, :])
        if is_public:
            crp = store["cpoint_ridge_independent"]; crq = store["cquant_ridge_independent"]
            store["cpoint_ridge_bottom_up"] = np.einsum("nb,hob->hon", ds["A"], crp[:, :, brow])
            store["cquant_ridge_bottom_up"] = np.einsum("nb,hobq->honq", ds["A"], crq[:, :, brow, :])
        if not smoke:
            np.savez_compressed(out_path, **store)
    # shared-shot arms
    shot_need = [a for a in need if a.startswith("quantum_shared_shots")]
    if shot_need:
        if not quantum_ctx:  # quantum_exact was checkpointed earlier; rebuild ctx
            if probs is None:
                qfeats, probs, xs_q = quantum_features(ds, Xlag)
                feats["quantum_exact"] = qfeats
            for h in horizons:
                _, off, beta, mu, sd = readout_predict(ds, feats["quantum_exact"], h, org[h])
                quantum_ctx[h] = (beta, mu, sd, off)
        ds_code = {"labour": 1, "bps": 2}.get(ds["name"], 100 + ds["seed_base"] % 1000)
        for shots in SHOT_GRID:
            arm = f"quantum_shared_shots_{shots}"
            if arm not in shot_need:
                continue
            pts, qts, cpts, cqts = [], [], [], []
            for hi, h in enumerate(horizons):
                beta, mu, sd, off = quantum_ctx[h]
                for origins, plist, qlist in [(org[h], pts, qts)] + \
                        ([(corg, cpts, cqts)] if is_public else []):
                    if origins is corg:
                        _, coff, cbeta, cmu, csd = readout_predict(
                            ds, feats["quantum_exact"], h, corg)
                        b, m, s, of = cbeta, cmu, csd, coff
                    else:
                        b, m, s, of = beta, mu, sd, off
                    rng = np.random.default_rng(
                        np.random.SeedSequence([20261216, ds_code, h, shots,
                                                1 if origins is corg else 0]))
                    pr = probs[origins]              # [O,N,16]
                    O, N, _ = pr.shape
                    counts = np.stack([rng.multinomial(shots, pr[o, n])
                                       for o in range(O) for n in range(N)])
                    qexp = (counts @ zmat() / shots).reshape(O, N, 10)
                    xf = np.concatenate([qexp, xs_q[origins]], axis=2)
                    xsf = (xf - m) / s
                    p = b[:, :, 0] + np.einsum("ond,ond->on", xsf, b[:, :, 1:])
                    plist.append(p); qlist.append(quantiles_from(p, of))
            store[f"point_{arm}"] = np.stack(pts)
            store[f"quant_{arm}"] = np.stack(qts)
            if is_public:
                store[f"cpoint_{arm}"] = np.stack(cpts)
                store[f"cquant_{arm}"] = np.stack(cqts)
            print(f"{ds['name']} {arm} done {time.time()-t0:.1f}s", flush=True)
            if not smoke:
                np.savez_compressed(out_path, **store)
    # synthetic monotonicity: total node steps 1..12
    if ds["name"].startswith("synthetic") and "mono_ridge_independent" not in store:
        for arm in ["ridge_independent", "classical_reservoir", "quantum_exact"]:
            if arm not in feats:
                if arm == "classical_reservoir":
                    feats[arm] = reservoir_features(ds, Xlag)
                else:
                    feats[arm], probs, xs_q = quantum_features(ds, Xlag)
            steps = []
            for h in range(1, 13):
                p, _, _, _, _ = readout_predict(ds, feats[arm], h, org[1])
                steps.append(p[:, ds["total_node"]])
            store[f"mono_{arm}"] = np.stack(steps, axis=1)  # [O,12]
        if not smoke:
            np.savez_compressed(out_path, **store)
    # metadata
    store["Y"] = ds["Y"]; store["A"] = ds["A"]
    store["origins"] = np.stack([org[h] for h in horizons])
    store["horizons"] = np.array(horizons)
    store["chronos_origins"] = corg
    store["total_node"] = np.array([ds["total_node"]])
    if ds["capacities"] is not None:
        store["capacities"] = ds["capacities"]
    meta = dict(name=ds["name"], dates=ds["dates"], node_names=ds["node_names"],
                period=ds["period"], runtime_seconds=time.time() - t0)
    store["meta_json"] = np.array([json.dumps(meta)])
    if not smoke:
        np.savez_compressed(out_path, **store)
    print(f"{ds['name']} complete {time.time()-t0:.1f}s shapes:",
          {k: v.shape for k, v in store.items() if k.startswith("point_")}, flush=True)
    return store


if __name__ == "__main__":
    import sys
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "smoke":
        run_dataset(synthetic(999), smoke=True)
        run_dataset(load_labour(), smoke=True)
        print("SMOKE OK")
    elif mode == "synthetic":
        for seed in [101, 211, 307, 401, 503]:
            run_dataset(synthetic(seed))
    elif mode == "labour":
        run_dataset(load_labour())
    elif mode == "bps":
        run_dataset(load_bps())
    elif mode == "all":
        for seed in [101, 211, 307, 401, 503]:
            run_dataset(synthetic(seed))
        run_dataset(load_labour())
        run_dataset(load_bps())
