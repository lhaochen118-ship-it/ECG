"""Shared pieces for job modules. Defaults come from configs/egc_default.yaml (= EXECUTION_PLAN defaults_egc)."""
from __future__ import annotations

import hashlib
import json
import os
import time

import numpy as np

from ecl import ECL, EGC, KernelMemory

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULTS_F = os.path.join(ROOT, "configs", "egc_default.json")


def defaults():
    with open(DEFAULTS_F) as fh:
        return json.load(fh)


def defaults_hash():
    return hashlib.sha256(open(DEFAULTS_F, "rb").read()).hexdigest()[:12]


def egc_kwargs(**over):
    d = defaults()
    kw = dict(alpha=d["alpha"], gamma=d["gamma"], mode=d["mode"], val_frac=d["val_frac"],
              n_folds=d["n_folds"], max_steps=d["max_steps"], beta=d["beta"],
              familiarity=d["memory"]["novelty_gate"], h_quantile=d["h_quantile"],
              m_quantile=d["m_quantile"], n_top_pair_features=d["n_top_pair_features"])
    kw.update(over)
    return kw


def fit_egc(X, y, seed, **over):
    t0 = time.time()
    m = EGC(random_state=seed, **egc_kwargs(**over)).fit(X, y)
    m.wall_fit_ = time.time() - t0
    return m


def chunked(fn, X, size=4096):
    return np.concatenate([fn(X[i:i + size]) for i in range(0, len(X), size)]) if len(X) else np.zeros(0)


def memory_only_pred(m, X):
    """Reference system of the certificate: f0 + W_S(x) (y_S - f0)."""
    return chunked(lambda Z: m.f0_ + m.memory_.weights(Z) @ (m._yS - m.f0_), X)


def checkpoint_preds(m, X, cps):
    """Joint-system predictions at path checkpoints c (each clipped at its own M_c), as certified on V."""
    Ms = {c["segment"][1]: c["M"] for c in m.certificate_ if "segment" in c}
    out = {}
    for lo in range(0, len(X), 4096):
        Z = X[lo:lo + 4096]
        W = m.memory_.weights(Z)
        base = m.f0_ + W @ (m._yS - m.f0_)
        cum = np.zeros(len(Z))
        t = 0
        for c in sorted(cps):
            while t < c:
                cum = cum + m._delta(m.path_[t], Z, W)
                t += 1
            out.setdefault(c, []).append(base + np.clip(cum, -Ms[c], Ms[c]))
    return {c: np.concatenate(v) for c, v in out.items()}


def certified_checkpoints(m):
    return [c["segment"][1] for c in m.certificate_ if c.get("certified")]


def hgb(X, y, seed):
    from sklearn.ensemble import HistGradientBoostingRegressor
    return HistGradientBoostingRegressor(random_state=seed).fit(X, y)


def ecl_v1(X, y, seed):
    m = ECL(random_state=seed, families={"additive": ("CONST", "LIN", "SHAPE", "PAIR")}).fit(X, y)
    m.refit(X, y)
    return m


def memory_baseline(X, y, seed, familiarity=True):
    f0 = float(np.median(y))
    mem = KernelMemory(X, y, seed=seed, familiarity=familiarity)
    return lambda Z: chunked(lambda A: f0 + mem.weights(A) @ (y - f0), Z)


def rmse(p, f):
    return float(np.sqrt(np.mean((np.asarray(p) - np.asarray(f)) ** 2)))
