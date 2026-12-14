"""research_v2 shared anytime-valid tests for H0: E[Z_t | F_{t-1}] <= 0 with Z_t in [-1, 1] (vectorised over reps).

Every function takes Z of shape (R, T) (R independent replications, T sequential units, e.g. groups) and returns
(reject: bool[R], stop: int[R] = 1-based first crossing or T+1 if never). Bets at step t only use Z_{<t}
(predictable). Level alpha is one-sided.

grid   : D10 / ecl.evalue mixture of constant bets, lambda in geomspace(0.005, 0.9, 20)   (baseline)
fixed  : one constant bet lambda (pre-declared)
agrapa : Waudby-Smith & Ramdas (2024) aGRAPA predictable bet, lambda_t = clip(mu/(var+mu^2), 0, cmax)
ons    : online Newton step betting (Cutkosky & Orabona 2018; WSR 2024 sec. 5), lambda in [0, 1/2]
ebcs   : predictable plug-in empirical-Bernstein confidence sequence (WSR 2024 Thm 2) on X=(Z+1)/2 in [0,1]
seqfix : fixed-sample Hoeffding test at pre-declared looks T/4, T/2, T with alpha/3 each (valid at those looks only)
"""
from __future__ import annotations

import numpy as np

GRID = np.geomspace(0.005, 0.9, 20)


def _first(cross):
    """cross: bool (R, T) -> reject, stop (1-based; T+1 if never)."""
    rej = cross.any(1)
    stop = np.where(rej, cross.argmax(1) + 1, cross.shape[1] + 1)
    return rej, stop


def _check(Z):
    Z = np.asarray(Z, float)
    if Z.ndim == 1: Z = Z[None]
    if np.nanmin(Z) < -1 - 1e-9: raise ValueError("Z < -1: increment bound violated")
    return np.clip(Z, -1.0, None)


def log_wealth_grid(Z, grid=GRID):
    Z = _check(Z)
    lw = np.cumsum(np.log1p(grid[None, None, :] * Z[:, :, None]), axis=1)     # (R, T, K)
    m = lw.max(2, keepdims=True)
    return (m + np.log(np.mean(np.exp(lw - m), 2, keepdims=True)))[..., 0]


def grid(Z, alpha=.05, grid=GRID):
    return _first(log_wealth_grid(Z, grid) >= np.log(1 / alpha))


def fixed(Z, alpha=.05, lam=.2):
    Z = _check(Z)
    return _first(np.cumsum(np.log1p(lam * Z), 1) >= np.log(1 / alpha))


def _past_mean_var(Z, mu0=0.0, var0=.25):
    """Predictable running mean / variance with one pseudo-observation (mu0, var0)."""
    R, T = Z.shape
    cs = np.concatenate([np.zeros((R, 1)), np.cumsum(Z, 1)[:, :-1]], 1)
    t = np.arange(T)[None]
    mu = (mu0 + cs) / (t + 1)
    cs2 = np.concatenate([np.zeros((R, 1)), np.cumsum(Z ** 2, 1)[:, :-1]], 1)
    var = (var0 + cs2 - (t + 1) * mu ** 2 + mu0 ** 2) / (t + 1)
    return mu, np.maximum(var, 1e-6)


def agrapa(Z, alpha=.05, cmax=.9):
    Z = _check(Z)
    mu, var = _past_mean_var(Z)
    lam = np.clip(mu / (var + mu ** 2), 0, cmax)
    return _first(np.cumsum(np.log1p(lam * Z), 1) >= np.log(1 / alpha))


def ons(Z, alpha=.05):
    Z = _check(Z)
    R, T = Z.shape
    lam = np.zeros(R); A = np.ones(R); lw = np.zeros(R)
    out = np.zeros((R, T), bool); k = 2 / (2 - np.log(3))
    for t in range(T):
        z = Z[:, t]
        lw = lw + np.log1p(lam * z)
        out[:, t] = lw >= np.log(1 / alpha)
        g = -z / (1 + lam * z)                     # gradient of -log(1 + lam z)
        A = A + g ** 2
        lam = np.clip(lam - k * g / A, 0, .5)
    return _first(out)


def ebcs_lower(Z, alpha=.05, c=.5):
    """WSR PrPl-EB lower confidence sequence for E[X], X = (Z+1)/2 in [0,1]; returns L (R, T) (one-sided)."""
    X = (_check(Z) + 1) / 2
    R, T = X.shape
    t = np.arange(1, T + 1)[None]
    cs = np.concatenate([np.zeros((R, 1)), np.cumsum(X, 1)[:, :-1]], 1)
    mu_prev = (.5 + cs) / t                                                    # mu_hat_{i-1}
    cs2 = np.cumsum((X - (.5 + np.cumsum(X, 1)) / (t + 1)) ** 2, 1)
    sig2 = (.25 + np.concatenate([np.zeros((R, 1)), cs2[:, :-1]], 1)) / t   # sigma^2_{i-1}
    lam = np.minimum(np.sqrt(2 * np.log(1 / alpha) / (sig2 * t * np.log1p(t))), c)
    v = 4 * (X - mu_prev) ** 2
    psi = (-np.log1p(-lam) - lam) / 4
    return (np.cumsum(lam * X, 1) - np.log(1 / alpha) - np.cumsum(v * psi, 1)) / np.cumsum(lam, 1)


def ebcs(Z, alpha=.05):
    return _first(ebcs_lower(Z, alpha) > .5)


def seqfix(Z, alpha=.05, looks=(.25, .5, 1.)):
    Z = _check(Z)
    R, T = Z.shape
    cross = np.zeros((R, T), bool)
    a = alpha / len(looks)
    for f in looks:
        n = max(1, int(round(f * T)))
        thr = np.sqrt(2 * np.log(1 / a) / n)       # Hoeffding for mean of [-1,1] variables: P(mean >= thr) <= a
        cross[:, n - 1] |= Z[:, :n].mean(1) >= thr
    return _first(cross)


METHODS = dict(grid=grid, fixed=fixed, agrapa=agrapa, ons=ons, ebcs=ebcs, seqfix=seqfix)


def wilson(k, n, z=1.959963984540054):
    if n == 0: return (float("nan"), float("nan"))
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))
