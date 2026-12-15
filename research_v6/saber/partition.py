"""Registered partition + support gate (spec §3.2). Built from unlabeled source design covariates only.

Rule P-FSCORE (primary): score s(x) = F(x) standardised by mean/sd of F on U_S^design. Inner bins: J_in equal-mass
quantile bins of s on U_S^design, bounded by the U_S^design min/max; two out-of-support bins (s < min, s > max) are
always inactive. Metric: |s - s'|; diameter h_j = width of inner bin j in s-units (inf for OOS bins).
Rule P-META (R3-01 only): categorical metadata column (e.g. season); h_j = 0 is NOT assumed: h_j = 1 per category
with metric = "category indicator distance" (registered, so kappa = B/2 (e^{Lw} - 1)).
"""
from __future__ import annotations

import numpy as np

from research_v6.common.saber_reference import cp_interval


class FScorePartition:
    def __init__(self, J_in=4):
        self.J_in = J_in

    def fit(self, F_design):
        f = np.asarray(F_design, float)
        self.mu_, self.sd_ = float(f.mean()), float(f.std() + 1e-12)
        s = (f - self.mu_) / self.sd_
        qs = np.quantile(s, np.linspace(0, 1, self.J_in + 1))
        qs[0], qs[-1] = s.min(), s.max()
        self.edges_ = qs
        self.J = self.J_in + 2
        self.h_ = np.r_[np.diff(qs), np.inf, np.inf]
        return self

    def assign(self, F_pred):
        s = (np.asarray(F_pred, float) - self.mu_) / self.sd_
        b = np.clip(np.searchsorted(self.edges_, s, side="right") - 1, 0, self.J_in - 1)
        b = np.where(s < self.edges_[0], self.J_in, b)
        b = np.where(s > self.edges_[-1], self.J_in + 1, b)
        return b.astype(int)


class MetaPartition:
    def __init__(self, categories):
        self.cats = list(categories)
        self.J = len(self.cats) + 1               # last bin: unseen category (always inactive)
        self.h_ = np.r_[np.ones(len(self.cats)), np.inf]

    def assign(self, values):
        v = np.asarray(values)
        b = np.full(len(v), len(self.cats))
        for j, c in enumerate(self.cats):
            b[v == c] = j
        return b.astype(int)


def support_gate(design_bins, s_bins, J, p_min=0.01, n_min=30, delta_gate=0.025, h=None):
    """A_j = 1{CP lower bound of source design mass >= p_min and n_S,j >= n_min and h_j finite}.
    Policy gate only (not a proof of continuous support)."""
    m = len(design_bins)
    cnt = np.bincount(design_bins, minlength=J)
    nS = np.bincount(s_bins, minlength=J)
    A = np.zeros(J, bool)
    pl = np.zeros(J)
    for j in range(J):
        pl[j] = cp_interval(int(cnt[j]), m, delta_gate / (2 * J))[0]
        A[j] = pl[j] >= p_min and nS[j] >= n_min and (h is None or np.isfinite(h[j]))
    return A, pl, cnt, nS
