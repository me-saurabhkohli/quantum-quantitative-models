#!/usr/bin/env python3
"""Confirmatory-study utilities extending the QQM pilot.

Adds shared-shot measurement sampling (all Z and ZZ expectations estimated from
the same sampled bitstrings), quantile-crossing and monotonicity endpoints, and
pinball/coverage scoring. Design-stage code: no confirmatory data are generated
or analysed here.
"""
from __future__ import annotations

import numpy as np


def shared_shot_expectations(
    probabilities: np.ndarray, shots: int, rng: np.random.Generator, n_qubits: int = 4
) -> np.ndarray:
    """Estimate Z_i and Z_iZ_j from one shared set of sampled bitstrings."""
    probs = np.asarray(probabilities, dtype=float)
    if probs.shape != (2**n_qubits,) or np.any(probs < 0) or not np.isclose(probs.sum(), 1):
        raise ValueError("probabilities must be a valid distribution over basis states")
    outcomes = rng.choice(len(probs), size=shots, p=probs)
    bits = np.array([[int(b) for b in format(i, f"0{n_qubits}b")] for i in outcomes])
    z = 1 - 2 * bits
    out = [float(z[:, q].mean()) for q in range(n_qubits)]
    out += [
        float((z[:, i] * z[:, j]).mean())
        for i in range(n_qubits)
        for j in range(i + 1, n_qubits)
    ]
    return np.array(out)


def quantile_crossing(quantiles: np.ndarray, scale: float) -> dict:
    """quantiles: [..., n_levels] ordered by increasing level."""
    q = np.asarray(quantiles, dtype=float)
    drops = np.maximum(q[..., :-1] - q[..., 1:], 0)
    return {
        "any": bool(np.any(drops > 0)),
        "rate": float(np.mean(np.any(drops > 0, axis=-1))),
        "mean_depth": float(np.mean(drops) / max(abs(scale), 1e-12)),
        "max_depth": float(np.max(drops) / max(abs(scale), 1e-12)) if drops.size else 0.0,
    }


def monotonicity_violation(values: np.ndarray, scale: float) -> dict:
    """Cumulative forecasts must not decrease along the last axis."""
    v = np.asarray(values, dtype=float)
    drops = np.maximum(v[..., :-1] - v[..., 1:], 0)
    return {
        "any": bool(np.any(drops > 0)),
        "rate": float(np.mean(np.any(drops > 0, axis=-1))),
        "mean_drop": float(np.mean(drops) / max(abs(scale), 1e-12)),
        "max_drop": float(np.max(drops) / max(abs(scale), 1e-12)) if drops.size else 0.0,
    }


def pinball_loss(truth: np.ndarray, quantile_forecast: np.ndarray, level: float) -> float:
    err = np.asarray(truth, dtype=float) - np.asarray(quantile_forecast, dtype=float)
    return float(np.mean(np.maximum(level * err, (level - 1) * err)))


def interval_coverage(truth: np.ndarray, lower: np.ndarray, upper: np.ndarray) -> dict:
    truth, lower, upper = map(lambda a: np.asarray(a, dtype=float), (truth, lower, upper))
    return {
        "coverage": float(np.mean((truth >= lower) & (truth <= upper))),
        "mean_width": float(np.mean(upper - lower)),
        "crossed_rate": float(np.mean(lower > upper)),
    }
