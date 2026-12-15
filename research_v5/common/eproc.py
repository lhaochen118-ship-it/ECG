"""Vectorised mixture-betting e-process, equivalent to ecl.evalue.MixtureBettingEProcess (tested in E0-10).

For many independent Z streams at once: returns first crossing index (1-based, 0 = never) and final/stop log-wealth.
"""
from __future__ import annotations

import numpy as np
from scipy.special import logsumexp

from ecl.evalue import DEFAULT_GRID, MixtureBettingEProcess, log_threshold  # noqa: F401  (read-only reuse)


def log_wealth_paths(Z, grid=None, max_bytes=3e8):
    """Z: (R, n) array with Z >= -1. Returns (R, n) log mixture wealth after each observation.
    Per-lambda log capital is a sequential cumulative sum (same accumulation order as the class)."""
    grid = DEFAULT_GRID if grid is None else np.asarray(grid, float)
    Z = np.asarray(Z, float)
    if Z.ndim == 1:
        Z = Z[None, :]
    if Z.size and np.min(Z) < -1.0 - 1e-9:
        raise ValueError("Z < -1")
    Z = np.maximum(Z, -1.0)
    R, n = Z.shape
    out = np.empty((R, n))
    step = max(1, int(max_bytes // max(1, n * len(grid) * 8)))
    for a in range(0, R, step):
        acc = np.cumsum(np.log1p(Z[a:a + step, :, None] * grid[None, None, :]), axis=1)
        out[a:a + step] = logsumexp(acc, axis=2) - np.log(len(grid))
    return out


def first_crossing(Z, level, grid=None, chunk=None):
    """Returns (crossed bool (R,), n_used int (R,), log_wealth_at_stop (R,)). Same semantics as .run()."""
    thr = log_threshold(level)
    lw = log_wealth_paths(Z, grid)
    hit = lw >= thr
    crossed = hit.any(axis=1)
    idx = np.where(crossed, hit.argmax(axis=1), lw.shape[1] - 1)
    return crossed, np.where(crossed, idx + 1, lw.shape[1]), lw[np.arange(len(lw)), idx]


def run_class(z, level):
    """Reference single-stream path through the repository class (used inside CRB certification)."""
    return MixtureBettingEProcess().run(np.asarray(z, float), log_threshold(level))
