"""Feature-only weight matrices W (n x K). Never take labels as input (A0-09).

ridge (spec 3.1):   W = Phi (Phi^T Phi + n lambda0 I)^{-1} C^T          rank(W) <= min(n, r, K) algebraically.
colopt (T8 / AML-type, spec 5.3): column k minimises  R ||C_k - Phi^T w||_2 + c ||w||_2  (eps_S = 0 case) over w.
  The minimiser of a sum of two norms lies on the ridge path w(mu) = Phi (Phi^T Phi + mu I)^{-1} C_k (KKT), so a
  1-D search over mu (SVD of Phi, no n x n matrices) is exact up to the line-search tolerance; every column stays in
  col(Phi) => rank(W) <= min(n, r, K) still holds. The noise constant c used inside the objective is the frozen
  rank-bound constant (feature-only). Any mu gives a valid W; the search only affects power.
All solves use SVD / linear solves, never explicit inverses (spec 3.1).
"""
from __future__ import annotations

import numpy as np


def rank_bound(n, r, K):
    return int(min(n, r, K))


def ridge_W(Phi, C, lambda0):
    n, r = Phi.shape
    K = C.shape[0]
    if r == 0:
        return np.zeros((n, K)), np.zeros((0, K))
    if not (np.isfinite(lambda0) and lambda0 > 0):
        raise ValueError("ridge requires lambda0 > 0 (A0-22: no lambda = 0 fallback)")
    G = Phi.T @ Phi + n * lambda0 * np.eye(r)
    A = np.linalg.solve(G, C.T)                   # r x K
    W = Phi @ A
    if not np.all(np.isfinite(W)):
        raise ValueError("nonfinite W")
    return W, A


def colopt_W(Phi, C, R, c_noise, mu_grid=None):
    """Per-column bias+noise optimal weights on the ridge path (T8 restricted to eps_S = 0)."""
    n, r = Phi.shape
    K = C.shape[0]
    if r == 0:
        return np.zeros((n, K)), np.zeros(K)
    U, s, Vt = np.linalg.svd(Phi, full_matrices=False)         # Phi = U diag(s) Vt
    if mu_grid is None:
        smax2 = float(s.max() ** 2) if s.size else 1.0
        mu_grid = smax2 * np.logspace(-8, 4, 97)
    W = np.empty((n, K))
    mus = np.empty(K)
    for k in range(K):
        z = Vt @ C[k]                                         # coordinates of C_k in row space
        resid_out = float(max(C[k] @ C[k] - z @ z, 0.0))      # part of C_k outside row(Phi) (unbiasable)

        def obj(mu):
            g = s / (s ** 2 + mu)                             # w = U diag(g) z ;  Phi^T w = Vt^T diag(s g) z
            bias_in = z * (1.0 - s * g)
            bias = np.sqrt(bias_in @ bias_in + resid_out)
            wn = np.linalg.norm(g * z)
            return R * bias + c_noise * wn
        vals = np.array([obj(m) for m in mu_grid])
        j = int(np.argmin(vals))
        lo, hi = mu_grid[max(j - 1, 0)], mu_grid[min(j + 1, len(mu_grid) - 1)]
        for _ in range(60):                                   # golden-section refinement on log scale
            a1, a2 = np.exp(np.log(lo) + 0.382 * (np.log(hi) - np.log(lo))), np.exp(np.log(lo) + 0.618 * (np.log(hi) - np.log(lo)))
            if obj(a1) <= obj(a2):
                hi = a2
            else:
                lo = a1
        mu = float(np.sqrt(lo * hi))
        if obj(mu) > vals[j]:
            mu = float(mu_grid[j])
        g = s / (s ** 2 + mu)
        W[:, k] = U @ (g * z)
        mus[k] = mu
    if not np.all(np.isfinite(W)):
        raise ValueError("nonfinite W")
    return W, mus
