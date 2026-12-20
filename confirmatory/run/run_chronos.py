#!/usr/bin/env python3
"""Chronos secondary subset, resumable per dataset-origin.

Frozen scope: every 5th origin of horizon-12 list (48/dataset), all series,
context cap 120, 20 samples, batch <=8, seed 20261216 (+ origin position).
Checkpoint: checkpoints/chronos_{dataset}_{pos:02d}.npz with quantiles
[12 steps, N, 3], median, mean. Rerunning skips completed origins.
Run with ../.venv-chronos/bin/python and HF_HOME=../.hf
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import runner

CONF = Path(__file__).resolve().parent.parent
CKPT = Path(__file__).parent / "checkpoints"
REV = "ad294eaacead15db499b740ea4122266dd2a81a2"
EXPECT_SHA = "44a2eef44aa13d9048a625ea289beb1ea5d709d7b2044f72134c974132644bf2"


def main():
    snap = CONF / f".hf/hub/models--amazon--chronos-t5-base/snapshots/{REV}"
    digest = hashlib.sha256((snap / "model.safetensors").read_bytes()).hexdigest()
    assert digest == EXPECT_SHA, digest
    print("safetensors hash verified", digest, flush=True)
    import torch
    from chronos import ChronosPipeline
    torch.set_num_threads(max(1, os.cpu_count() or 1))
    pipe = ChronosPipeline.from_pretrained(str(snap), device_map="cpu",
                                           dtype=torch.float32)
    CKPT.mkdir(exist_ok=True)
    for loader in [runner.load_labour, runner.load_bps]:
        ds = loader()
        origins = runner.chronos_origins(ds)
        assert len(origins) == 48
        for pos, origin in enumerate(origins):
            out = CKPT / f"chronos_{ds['name']}_{pos:02d}.npz"
            if out.exists():
                print(ds["name"], pos, "skip (checkpoint)", flush=True)
                continue
            t0 = time.time()
            seed = 20261216 + pos
            torch.manual_seed(seed); np.random.seed(seed % (2 ** 32))
            ctx = ds["Y"][max(0, origin - 119):origin + 1]  # [<=120,N]
            N = ctx.shape[1]
            samples = np.zeros((N, 20, 12), dtype=np.float32)
            for n0 in range(0, N, 4):
                batch = [torch.tensor(ctx[:, n], dtype=torch.float32)
                         for n in range(n0, min(N, n0 + 4))]
                fc = pipe.predict(batch, prediction_length=12, num_samples=20)
                samples[n0:n0 + len(batch)] = fc.numpy()
                del fc, batch
                import gc; gc.collect()
            quant = np.quantile(samples, [0.1, 0.5, 0.9], axis=1)  # [3,N,12]
            quant = np.transpose(quant, (2, 1, 0))                 # [12,N,3]
            tmp = out.with_suffix(".tmp.npz")
            np.savez_compressed(
                tmp, quant=quant, median=quant[:, :, 1],
                mean=samples.mean(axis=1).T,  # [12,N]
                origin=np.array([origin]), pos=np.array([pos]),
                seed=np.array([seed]),
                invalid=np.array([int((~np.isfinite(samples)).sum())]),
                runtime_seconds=np.array([time.time() - t0]))
            tmp.replace(out)
            print(ds["name"], pos, "origin", int(origin),
                  f"{time.time()-t0:.1f}s", flush=True)
    print("CHRONOS COMPLETE")


if __name__ == "__main__":
    main()
