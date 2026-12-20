#!/usr/bin/env python3
"""Analysis from stored raw forecasts. Regenerable; projections cached."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import lsq_linear, nnls

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent))
import runner
from confirmatory import monotonicity_violation, quantile_crossing

RAW = Path(__file__).parent / "raw"
CKPT = Path(__file__).parent / "checkpoints"
ARMS = runner.ARMS
HORIZONS = runner.HORIZONS
DATASETS = ["synthetic_101", "synthetic_211", "synthetic_307",
            "synthetic_401", "synthetic_503", "labour", "bps"]
CONTRASTS = [("quantum_exact", "ridge_independent"),
             ("quantum_exact", "classical_reservoir"),
             ("quantum_shared_shots_64", "quantum_exact")]


def bottom_rows(A):
    return [np.where((A[:, c] == 1) & (A.sum(axis=1) == 1))[0][0]
            for c in range(A.shape[1])]


def violations_batch(P, A, total_node, capacities):
    """P [O,N] -> dict of [O] arrays."""
    brow = bottom_rows(A)
    agg = [i for i in range(A.shape[0]) if i not in set(brow)]
    scale = np.maximum(np.abs(P[:, total_node]), 1.0)
    resid = np.abs(P - P[:, brow] @ A.T)
    identity = resid[:, agg].max(axis=1) / scale
    negative = np.maximum(-P, 0).sum(axis=1) / scale
    bound = np.zeros(len(P))
    if capacities is not None:
        bound = np.maximum(P - (A @ capacities)[None], 0).sum(axis=1) / scale
    invalid = ~np.isfinite(P).all(axis=1)
    mag = identity + negative + bound
    mag = np.where(invalid, np.nan, mag)
    return dict(identity=identity, negative=negative, bound=bound,
                magnitude=mag, any=(identity > 1e-9) | (negative > 0) | (bound > 0),
                invalid=invalid)


def project_batch(P, A, capacities):
    ub = capacities if capacities is not None else np.full(A.shape[1], np.inf)
    out = np.zeros_like(P)
    for i, y in enumerate(P):
        if np.all(np.isfinite(y)):
            if capacities is None:
                out[i] = A @ nnls(A, y)[0]
            else:
                res = lsq_linear(A, y, bounds=(np.zeros(A.shape[1]), ub), method="bvls")
                out[i] = A @ res.x
        else:
            out[i] = np.nan
    return out


def load_store(name):
    with np.load(RAW / f"{name}_primary.npz") as z:
        return {k: z[k] for k in z.files}


def projected(store, name):
    cache = RAW / f"{name}_projected.npz"
    if cache.exists():
        with np.load(cache) as z:
            return {k: z[k] for k in z.files}
    A = store["A"]; cap = store.get("capacities")
    out = {}
    for arm in ARMS:
        P = store[f"point_{arm}"]            # [H,O,N]
        Q = store[f"quant_{arm}"]            # [H,O,N,3]
        pp = np.stack([project_batch(P[h], A, cap) for h in range(4)])
        pq = np.zeros_like(Q)
        for h in range(4):
            pq[h, :, :, 0] = project_batch(Q[h, :, :, 0], A, cap)
            pq[h, :, :, 1] = pp[h]
            pq[h, :, :, 2] = project_batch(Q[h, :, :, 2], A, cap)
        out[f"ppoint_{arm}"] = pp; out[f"pquant_{arm}"] = pq
        print(name, arm, "projected", flush=True)
    np.savez_compressed(cache, **out)
    return out


def pinball(truth, q, level):
    err = truth - q
    return float(np.nanmean(np.maximum(level * err, (level - 1) * err)))


def main():
    t0 = time.time()
    results = {"datasets": {}, "primary_contrasts": {}, "secondary": {}}
    # per-vector magnitude/mae records for contrasts
    records = []  # dict dataset(stratum), cluster, horizon, arm mag/mae
    mag_store = {}
    for name in DATASETS:
        store = load_store(name)
        proj = projected(store, name)
        Y, A = store["Y"], store["A"]
        cap = store.get("capacities")
        total_node = int(store["total_node"][0])
        origins = store["origins"]
        stratum = "synthetic" if name.startswith("synthetic") else name
        ds_res = {"arms": {}, "cell_counts": {}, "invalid": {}}
        for arm in ARMS:
            P = store[f"point_{arm}"]; Q = store[f"quant_{arm}"]
            PP = proj[f"ppoint_{arm}"]; PQ = proj[f"pquant_{arm}"]
            arm_res = {}
            for hi, h in enumerate(HORIZONS):
                truth = Y[origins[hi] + h]
                v = violations_batch(P[hi], A, total_node, cap)
                mag_store[(name, arm, h)] = v["magnitude"]
                raw_mae_vec = np.nanmean(np.abs(P[hi] - truth), axis=1)
                proj_mae_vec = np.nanmean(np.abs(PP[hi] - truth), axis=1)
                scale = np.maximum(np.abs(P[hi][:, total_node]), 1.0)
                proj_dist = np.linalg.norm(PP[hi] - P[hi], axis=1) / scale
                qc = quantile_crossing(Q[hi], scale=float(np.median(scale)))
                arm_res[str(h)] = dict(
                    n_vectors=int(len(origins[hi])),
                    invalid_vectors=int(v["invalid"].sum()),
                    invalid_values=int((~np.isfinite(P[hi])).sum()),
                    any_violation_rate=float(np.nanmean(v["any"])),
                    median_magnitude=float(np.nanmedian(v["magnitude"])),
                    mean_magnitude=float(np.nanmean(v["magnitude"])),
                    p90_magnitude=float(np.nanquantile(v["magnitude"], 0.9)),
                    median_identity=float(np.nanmedian(v["identity"])),
                    median_negative=float(np.nanmedian(v["negative"])),
                    median_bound=float(np.nanmedian(v["bound"])),
                    raw_mae=float(np.nanmean(raw_mae_vec)),
                    projected_mae=float(np.nanmean(proj_mae_vec)),
                    mae_change_pct=float(100 * (np.nanmean(proj_mae_vec)
                                                - np.nanmean(raw_mae_vec))
                                         / np.nanmean(raw_mae_vec)),
                    median_projection_distance=float(np.nanmedian(proj_dist)),
                    pinball={str(l): pinball(truth, Q[hi, :, :, i], l)
                             for i, l in enumerate([0.1, 0.5, 0.9])},
                    coverage_raw=float(np.nanmean((truth >= Q[hi, :, :, 0])
                                                  & (truth <= Q[hi, :, :, 2]))),
                    width_raw=float(np.nanmean(Q[hi, :, :, 2] - Q[hi, :, :, 0])),
                    coverage_projected=float(np.nanmean((truth >= PQ[hi, :, :, 0])
                                                        & (truth <= PQ[hi, :, :, 2]))),
                    width_projected=float(np.nanmean(PQ[hi, :, :, 2] - PQ[hi, :, :, 0])),
                    quantile_crossing_rate=qc["rate"],
                    quantile_crossing_mean_depth=qc["mean_depth"],
                )
                ds_res["cell_counts"][f"{arm}_h{h}"] = int(len(origins[hi]))
                ds_res["invalid"][f"{arm}_h{h}"] = int(v["invalid"].sum())
                for oi, o in enumerate(origins[hi]):
                    records.append(dict(stratum=stratum, dataset=name,
                                        cluster=f"{name}:{int(o)}", horizon=h,
                                        arm=arm, magnitude=float(v["magnitude"][oi]),
                                        mae=float(raw_mae_vec[oi]),
                                        proj_mae=float(proj_mae_vec[oi])))
            # pooled across horizons
            allmag = np.concatenate([mag_store[(name, arm, h)] for h in HORIZONS])
            arm_res["pooled"] = dict(
                n_vectors=int(len(allmag)),
                median_magnitude=float(np.nanmedian(allmag)),
                mean_magnitude=float(np.nanmean(allmag)),
                p90_magnitude=float(np.nanquantile(allmag, 0.9)))
            ds_res["arms"][arm] = arm_res
        # monotonicity (synthetic)
        if name.startswith("synthetic"):
            mono = {}
            for arm in ["ridge_independent", "classical_reservoir", "quantum_exact"]:
                steps = store[f"mono_{arm}"]          # [O,12] total forecasts
                cum = np.cumsum(steps, axis=1)
                truth_cum = np.cumsum(
                    np.stack([Y[origins[0] + s, total_node] for s in range(1, 13)], axis=1),
                    axis=1)
                mv = monotonicity_violation(cum, scale=float(np.median(truth_cum[:, -1])))
                mono[arm] = mv
            ds_res["monotonicity"] = mono
        meta = json.loads(str(store["meta_json"][0]))
        ds_res["runtime_seconds_generation"] = meta.get("runtime_seconds")
        results["datasets"][name] = ds_res
        print(name, "analysed", flush=True)

    # ---- primary contrasts pooled, cluster bootstrap ----
    rng = np.random.default_rng(20261217)
    # build paired diff arrays with cluster/stratum
    def paired(a, b):
        rows = {}
        for r in records:
            if r["arm"] in (a, b):
                rows.setdefault((r["dataset"], r["horizon"], r["cluster"]), {})[r["arm"]] = r
        diffs, clusters, strata = [], [], []
        for (dsname, h, cl), d in rows.items():
            if a in d and b in d and np.isfinite(d[a]["magnitude"]) and np.isfinite(d[b]["magnitude"]):
                diffs.append(d[a]["magnitude"] - d[b]["magnitude"])
                clusters.append(cl); strata.append(d[a]["stratum"])
        return np.array(diffs), np.array(clusters), np.array(strata)

    boot_means = {}
    for a, b in CONTRASTS:
        diffs, clusters, strata = paired(a, b)
        # cluster index lists per stratum
        uniq = {}
        for s in np.unique(strata):
            cs = np.unique(clusters[strata == s])
            uniq[s] = [(c, np.where(clusters == c)[0]) for c in cs]
        B = 10000
        means = np.zeros(B)
        for bi in range(B):
            idx = []
            for s, clist in uniq.items():
                pick = rng.integers(0, len(clist), len(clist))
                for p in pick:
                    idx.append(clist[p][1])
            means[bi] = diffs[np.concatenate(idx)].mean()
        boot_means[(a, b)] = means
        p_raw = 2 * min((means <= 0).mean(), (means >= 0).mean())
        p_raw = min(1.0, (np.sum(np.abs(means - diffs.mean()) >= abs(diffs.mean())) + 1) / (B + 1)
                    if False else p_raw)
        # sign-based p with +1 correction
        p_raw = min(1.0, 2 * (min(np.sum(means <= 0), np.sum(means >= 0)) + 1) / (B + 1))
        results["primary_contrasts"][f"{a} vs {b}"] = dict(
            n_paired=int(len(diffs)),
            mean_paired_difference=float(diffs.mean()),
            median_paired_difference=float(np.median(diffs)),
            ci95=[float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))],
            bootstrap_se=float(means.std()),
            p_raw=float(p_raw))
    # Holm
    items = sorted(results["primary_contrasts"].items(), key=lambda kv: kv[1]["p_raw"])
    m = len(items); running = 0.0
    for i, (k, v) in enumerate(items):
        adj = min(1.0, (m - i) * v["p_raw"])
        running = max(running, adj)
        results["primary_contrasts"][k]["p_holm"] = float(running)

    # per-dataset descriptive contrasts (secondary)
    sec = {}
    for name in DATASETS:
        sec[name] = {}
        for a, b in CONTRASTS:
            diffs = np.concatenate([mag_store[(name, a, h)] - mag_store[(name, b, h)]
                                    for h in HORIZONS])
            diffs = diffs[np.isfinite(diffs)]
            sec[name][f"{a} vs {b}"] = dict(
                n=int(len(diffs)), mean_difference=float(diffs.mean()),
                median_difference=float(np.median(diffs)),
                se_paired=float(diffs.std(ddof=1) / np.sqrt(len(diffs))))
    results["secondary"]["per_dataset_contrasts"] = sec

    # abstention pooled (quantum arms, fallback ridge_bottom_up projected? raw)
    abst = {}
    for arm in ["quantum_exact"] + [f"quantum_shared_shots_{s}" for s in runner.SHOT_GRID]:
        abst[arm] = {}
        for tol in [0.0, 0.01, 0.03, 0.05, 0.10]:
            maes, cov = [], []
            for name in DATASETS:
                store = load_store(name); proj = projected(store, name)
                Y = store["Y"]; origins = store["origins"]
                for hi, h in enumerate(HORIZONS):
                    truth = Y[origins[hi] + h]
                    mag = mag_store[(name, arm, h)]
                    emit_mae = np.nanmean(np.abs(proj[f"ppoint_{arm}"][hi] - truth), axis=1)
                    fb_mae = np.nanmean(np.abs(store["point_ridge_bottom_up"][hi] - truth), axis=1)
                    use_fb = ~(mag <= tol)
                    maes.append(np.where(use_fb, fb_mae, emit_mae))
                    cov.append(~use_fb)
            maes = np.concatenate(maes); cov = np.concatenate(cov)
            abst[arm][str(tol)] = dict(coverage=float(cov.mean()),
                                       mae_with_fallback=float(np.nanmean(maes)))
    results["secondary"]["abstention_pooled"] = abst

    # accuracy-conditioned mechanism: magnitude diff by MAE-diff tercile
    rows = {}
    for r in records:
        if r["arm"] in ("quantum_exact", "ridge_independent"):
            rows.setdefault((r["dataset"], r["horizon"], r["cluster"]), {})[r["arm"]] = r
    mdiff, adiff = [], []
    for d in rows.values():
        if len(d) == 2:
            mdiff.append(d["quantum_exact"]["magnitude"] - d["ridge_independent"]["magnitude"])
            adiff.append(d["quantum_exact"]["mae"] - d["ridge_independent"]["mae"])
    mdiff, adiff = np.array(mdiff), np.array(adiff)
    qs = np.quantile(adiff, [1 / 3, 2 / 3])
    bins = []
    for lo, hi in [(-np.inf, qs[0]), (qs[0], qs[1]), (qs[1], np.inf)]:
        m = (adiff > lo) & (adiff <= hi)
        bins.append(dict(n=int(m.sum()), mean_magnitude_difference=float(mdiff[m].mean()),
                         mean_mae_difference=float(adiff[m].mean())))
    results["secondary"]["accuracy_conditioned_quantum_vs_ridge"] = bins

    # Chronos secondary if complete
    chronos = {}
    for name in ["labour", "bps"]:
        files = sorted(CKPT.glob(f"chronos_{name}_*.npz"))
        chronos[name] = {"checkpoints_complete": len(files), "of": 48}
        if len(files) == 48:
            store = load_store(name)
            A, Y = store["A"], store["Y"]
            cap = store.get("capacities"); total_node = int(store["total_node"][0])
            corg = store["chronos_origins"]
            quant = np.stack([np.load(f)["quant"] for f in files])  # [48,12,N,3]
            chronos[name]["runtime_seconds_total"] = float(
                sum(float(np.load(f)["runtime_seconds"][0]) for f in files))
            chronos[name]["invalid_values"] = int(
                sum(int(np.load(f)["invalid"][0]) for f in files))
            per_h = {}
            for hi, h in enumerate(HORIZONS):
                P = quant[:, h - 1, :, 1]
                v = violations_batch(P, A, total_node, cap)
                truth = Y[corg + h]
                entry = dict(
                    n_vectors=48,
                    median_magnitude=float(np.nanmedian(v["magnitude"])),
                    mean_magnitude=float(np.nanmean(v["magnitude"])),
                    any_violation_rate=float(np.nanmean(v["any"])),
                    raw_mae=float(np.nanmean(np.abs(P - truth))),
                    coverage=float(np.nanmean((truth >= quant[:, h - 1, :, 0])
                                              & (truth <= quant[:, h - 1, :, 2]))),
                    width=float(np.nanmean(quant[:, h - 1, :, 2] - quant[:, h - 1, :, 0])),
                    pinball={str(l): pinball(truth, quant[:, h - 1, :, i], l)
                             for i, l in enumerate([0.1, 0.5, 0.9])},
                    paired_vs={})
                for arm in ["ridge_independent", "classical_reservoir", "quantum_exact"]:
                    other = violations_batch(store[f"cpoint_{arm}"][hi], A,
                                             total_node, cap)["magnitude"]
                    d = v["magnitude"] - other
                    entry["paired_vs"][arm] = dict(
                        mean_difference_chronos_minus_arm=float(np.nanmean(d)),
                        median_difference=float(np.nanmedian(d)),
                        se_paired=float(np.nanstd(d, ddof=1) / np.sqrt(len(d))))
                per_h[str(h)] = entry
            chronos[name]["per_horizon"] = per_h
    results["secondary"]["chronos"] = chronos
    results["analysis_runtime_seconds"] = time.time() - t0
    (Path(__file__).parent / "results.json").write_text(json.dumps(results, indent=2))
    print(json.dumps(results["primary_contrasts"], indent=2))
    print("chronos", {k: v["checkpoints_complete"] for k, v in chronos.items()})
    return results


if __name__ == "__main__":
    main()
