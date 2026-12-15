"""The ONE shared pure function used for certification and deployment (guide §6)."""
from __future__ import annotations

import numpy as np


def apply_local_patch(F_pred, G_pred, bin_id, scale_by_bin, cap_by_bin):
    out = np.asarray(F_pred, dtype=np.float64).copy()
    G = np.asarray(G_pred, dtype=np.float64)
    b = np.asarray(bin_id)
    for j in range(len(scale_by_bin)):
        mask = (b == j)
        if np.any(mask) and scale_by_bin[j] != 0.0:
            out[mask] += scale_by_bin[j] * np.clip(G[mask], -cap_by_bin[j], cap_by_bin[j])
    return out


def huber(y, u, delta):
    r = np.abs(np.asarray(y, float) - np.asarray(u, float))
    return np.where(r <= delta, 0.5 * r ** 2, delta * (r - 0.5 * delta))
