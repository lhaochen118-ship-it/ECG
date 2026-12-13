"""Grouped regression data + simple learners for Track A model-based simulations (A1, A4)."""
from __future__ import annotations

import numpy as np
from sklearn.neighbors import KNeighborsRegressor

P = 10          # features
ICC = .3


def sizes(kind, G, rng):
    if kind == "bal": return np.full(G, 10)
    lo, hi = (2, 100) if kind == "1to50" else (3, 30)                                  # 1:50 or 1:10
    m = np.r_[np.full(G // 2, lo), np.full(G - G // 2, hi)]; rng.shuffle(m); return m


def draw(G, kind, rng, beta=None, shift_sign=1.0):
    """y = shift_sign * x @ beta + b_g + e ; returns X, y, g (group ids 0..G-1)."""
    m = sizes(kind, G, rng); n = m.sum(); g = np.repeat(np.arange(G), m)
    X = rng.normal(0, 1, (n, P))
    f = np.zeros(n) if beta is None else shift_sign * X @ beta
    y = f + np.repeat(rng.normal(0, np.sqrt(ICC), G), m) + rng.normal(0, np.sqrt(1 - ICC), n)
    return X, y, g


def ridge(X, y, lam, cols=None):
    cols = np.arange(X.shape[1]) if cols is None else np.asarray(cols)
    Xc = X[:, cols]; mx, my = Xc.mean(0), y.mean()
    A = (Xc - mx).T @ (Xc - mx) + lam * np.eye(len(cols))
    w = np.linalg.solve(A, (Xc - mx).T @ (y - my))
    return lambda Q: my + (Q[:, cols] - mx) @ w


def knn(X, y, k=1, cols=None):
    cols = np.arange(X.shape[1]) if cols is None else np.asarray(cols)
    m = KNeighborsRegressor(n_neighbors=k).fit(X[:, cols], y)
    return lambda Q: m.predict(Q[:, cols])


def anchor(y):
    mu = float(np.mean(y)); return lambda Q: np.full(len(Q), mu)


def group_Z(pred_ref, pred_cand, y, g, L):
    """Z_g = mean_i (l_ref - l_cand)/L with squared loss clipped to [0, L]; returns per-group Z in group-id order."""
    lr = np.minimum((y - pred_ref) ** 2, L); lc = np.minimum((y - pred_cand) ** 2, L)
    d = (lr - lc) / L
    G = g.max() + 1
    return np.bincount(g, weights=d, minlength=G) / np.bincount(g, minlength=G)


def row_Z(pred_ref, pred_cand, y, L):
    return (np.minimum((y - pred_ref) ** 2, L) - np.minimum((y - pred_cand) ** 2, L)) / L
