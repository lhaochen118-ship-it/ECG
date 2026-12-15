"""Batched betting lower confidence sequences (spec §5), numerically identical in contract to
common/saber_reference.betting_lower_cs: lo is always a theta with log E(theta) >= log(1/alpha) (so the returned
bound is never larger than the reference's), bisection with ITER halvings (width 2B * 2^-ITER).

Many streams (bin/scale pairs, replicates) are inverted at once: streams are padded to a common length and
masked, so each bisection step is one numpy pass.
"""
from __future__ import annotations

import numpy as np
from scipy.special import logsumexp

LAMBDAS = np.array([0.05, 0.1, 0.2, 0.4, 0.6, 0.8, 1.0])      # fixed (reference default), uniform weights
ITER = 48
TOL = 1e-10
RTOL = 1e-9   # amendment W3-A1: round-off of Huber-loss differences grows with |y|; tolerance is relative to B


def _log_e(Dp, mask, B, theta, lam, logpi):
    """Dp (S,n) padded, mask (S,n) bool, B/theta (S,) -> log mixture e-value (S,)."""
    z = (Dp - theta[:, None]) / (B + theta)[:, None]
    z = np.where(mask, z, 0.0)
    if z.size and z.min() < -1.0 - TOL:
        raise ValueError("Z < -1: lower-bound contract violated")
    z = np.maximum(z, -1.0)
    f = 1.0 + lam[None, None, :] * z[:, :, None]            # (S,n,K)
    with np.errstate(divide="ignore"):
        lf = np.log(np.maximum(f, 0.0))
    logm = lf.sum(axis=1)                                     # (S,K)
    return logsumexp(logm + logpi[None, :], axis=1)


def lower_cs_batch(streams, B, alpha, lambdas=LAMBDAS, iterations=ITER):
    """streams: list of 1-D arrays D (|D| <= B). B, alpha: array-like (S,). Returns lower bounds (S,).
    Empty stream -> -B. B == 0 -> 0 (scale 0 / no displacement: exact zero gain)."""
    S = len(streams)
    B = np.asarray(B, float).reshape(S)
    alpha = np.asarray(alpha, float).reshape(S) if np.ndim(alpha) else np.full(S, float(alpha))
    out = np.zeros(S)
    lam = np.asarray(lambdas, float)
    logpi = np.full(len(lam), -np.log(len(lam)))
    idx = [s for s in range(S) if B[s] > 0 and len(streams[s]) > 0]
    for s in range(S):
        if B[s] > 0 and len(streams[s]) == 0:
            out[s] = -B[s]
    if not idx:
        return out
    n = max(len(streams[s]) for s in idx)
    Dp = np.zeros((len(idx), n))
    mask = np.zeros((len(idx), n), bool)
    for r, s in enumerate(idx):
        d = np.asarray(streams[s], float)
        if not np.all(np.isfinite(d)):
            raise ValueError("non-finite D")
        tol = TOL + RTOL * max(1.0, float(B[s]))
        if d.min() < -B[s] - tol or d.max() > B[s] + tol:
            raise ValueError("observed D violates [-B,B]")
        Dp[r, :len(d)] = np.clip(d, -B[s], B[s])          # float round-off only (|excess| <= tol checked above)
        mask[r, :len(d)] = True
    Bi, thr = B[idx], np.log(1.0 / alpha[idx])
    eps = np.maximum(1e-12, 1e-10 * Bi)
    lo, hi = -Bi + eps, Bi.copy()
    ok_lo = _log_e(Dp, mask, Bi, lo, lam, logpi) >= thr
    ok_hi = _log_e(Dp, mask, Bi, hi, lam, logpi) >= thr
    res = np.where(ok_lo, np.nan, -Bi)
    res = np.where(ok_hi, Bi, res)
    act = ok_lo & ~ok_hi
    if act.any():
        a = np.flatnonzero(act)
        l, h = lo[a], hi[a]
        for _ in range(iterations):
            mid = 0.5 * (l + h)
            good = _log_e(Dp[a], mask[a], Bi[a], mid, lam, logpi) >= thr[a]
            l = np.where(good, mid, l)
            h = np.where(good, h, mid)
        res[a] = l
    out[idx] = res
    return out


def log_e_path_at(D, B, theta, lambdas=LAMBDAS):
    """log mixture e-value after each observation at fixed theta (for optional-stopping checks)."""
    z = (np.asarray(D, float) - theta) / (B + theta)
    with np.errstate(divide="ignore"):
        acc = np.cumsum(np.log1p(np.maximum(z, -1.0)[:, None] * np.asarray(lambdas)[None, :]), axis=0)
    return logsumexp(acc, axis=1) - np.log(len(lambdas))
