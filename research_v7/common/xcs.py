"""Expectile betting lower confidence sequences (Theorem X2, research_v6/RESEARCH_DIRECTIONS_V7.md §1.2).

For a stream D_i in [-B, B] and Gamma >= 1, the Gamma-expectile e_G of the law of D is the root of
psi(theta) = E[(D - theta)_+] - Gamma E[(theta - D)_+]. By Theorem X1, e_G = inf_{w in W_Gamma} E[w D], the sharp lower
bound of the mean of D under any (x, y)-shift whose within-bin density ratio has ess sup / ess inf <= Gamma.

Test of H_theta: e_G <= theta uses z_i(theta) = ((D_i - theta)_+ - Gamma (theta - D_i)_+) / (Gamma (B + theta)) in [-1, 1/Gamma]:
under H_theta, E z_i <= 0, so prod_i (1 + lambda z_i), lambda in [0, 1), mixed uniformly over the V6 lambda grid, is a
non-negative supermartingale (Ville). z is non-increasing in theta, so the rejection set is an interval and bisection inverts
it exactly as research_v6.common.betting_cs.lower_cs_batch. With Gamma = 1, z = (D - theta)/(B + theta) bit-for-bit
(test X1-02), i.e. the V6 mean CS is the special case.

Also: PrPl-EB lower CS (Waudby-Smith & Ramdas 2023, Thm 2, one-sided, anytime via running max) and the fixed-n Student-t
lower bound (reference only, NOT anytime-valid) for the CS efficiency audit (I-17).
"""
from __future__ import annotations

import numpy as np
from scipy import stats
from scipy.special import logsumexp

from research_v6.common.betting_cs import ITER, LAMBDAS, RTOL, TOL


def _z(Dp, B, G, theta):
    t = theta[:, None]
    up = np.maximum(Dp - t, 0.0)
    dn = np.maximum(t - Dp, 0.0)
    return (up - G[:, None] * dn) / (G * (B + theta))[:, None]


def _log_e(Dp, mask, B, G, theta, lam, logpi):
    z = np.where(mask, _z(Dp, B, G, theta), 0.0)
    if z.size and z.min() < -1.0 - TOL:
        raise ValueError("Z < -1: lower-bound contract violated")
    z = np.maximum(z, -1.0)
    f = 1.0 + lam[None, None, :] * z[:, :, None]
    with np.errstate(divide="ignore"):
        lf = np.log(np.maximum(f, 0.0))
    return logsumexp(lf.sum(axis=1) + logpi[None, :], axis=1)


def expectile_lower_cs_batch(streams, B, Gamma, alpha, lambdas=LAMBDAS, iterations=ITER):
    """Lower bounds (S,) for the Gamma_s-expectile of each stream. Same contract as lower_cs_batch:
    empty stream -> -B; B == 0 -> 0."""
    S = len(streams)
    B = np.asarray(B, float).reshape(S)
    G = np.broadcast_to(np.asarray(Gamma, float), (S,)).astype(float)
    if np.any(G < 1.0):
        raise ValueError("Gamma must be >= 1")
    alpha = np.broadcast_to(np.asarray(alpha, float), (S,)).astype(float)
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
        Dp[r, :len(d)] = np.clip(d, -B[s], B[s])
        mask[r, :len(d)] = True
    Bi, Gi, thr = B[idx], G[idx], np.log(1.0 / alpha[idx])
    eps = np.maximum(1e-12, 1e-10 * Bi)
    lo, hi = -Bi + eps, Bi.copy()
    ok_lo = _log_e(Dp, mask, Bi, Gi, lo, lam, logpi) >= thr
    ok_hi = _log_e(Dp, mask, Bi, Gi, hi, lam, logpi) >= thr
    res = np.where(ok_lo, np.nan, -Bi)
    res = np.where(ok_hi, Bi, res)
    act = ok_lo & ~ok_hi
    if act.any():
        a = np.flatnonzero(act)
        l, h = lo[a], hi[a]
        for _ in range(iterations):
            mid = 0.5 * (l + h)
            good = _log_e(Dp[a], mask[a], Bi[a], Gi[a], mid, lam, logpi) >= thr[a]
            l = np.where(good, mid, l)
            h = np.where(good, h, mid)
        res[a] = l
    out[idx] = res
    return out


def expectile(d, Gamma):
    """Population/plug-in Gamma-expectile of an empirical sample (root of psi, bisection to 1e-12 relative)."""
    d = np.asarray(d, float)
    lo, hi = float(d.min()), float(d.max())
    if hi - lo <= 0:
        return lo
    for _ in range(200):
        m = 0.5 * (lo + hi)
        psi = np.mean(np.maximum(d - m, 0)) - Gamma * np.mean(np.maximum(m - d, 0))
        lo, hi = (m, hi) if psi > 0 else (lo, m)
        if hi - lo <= 1e-13 * max(1.0, abs(m)):
            break
    return 0.5 * (lo + hi)


def expectile_weighted(vals, probs, Gamma):
    """Exact Gamma-expectile of a discrete law (vals, probs)."""
    v, p = np.asarray(vals, float), np.asarray(probs, float)
    lo, hi = float(v.min()), float(v.max())
    for _ in range(300):
        m = 0.5 * (lo + hi)
        psi = np.dot(p, np.maximum(v - m, 0)) - Gamma * np.dot(p, np.maximum(m - v, 0))
        lo, hi = (m, hi) if psi > 0 else (lo, m)
    return 0.5 * (lo + hi)


def prpl_eb_lower(D, B, alpha, c=0.5):
    """Predictable plug-in empirical-Bernstein lower CS (WSR 2023), running max over time; X = (D+B)/(2B) in [0,1]."""
    D = np.asarray(D, float)
    n = len(D)
    if n == 0 or B <= 0:
        return -B if B > 0 else 0.0
    x = (np.clip(D, -B, B) + B) / (2 * B)
    t = np.arange(1, n + 1)
    csum = np.cumsum(x)
    mu_hat = (0.5 + csum) / (t + 1)
    sig2 = (0.25 + np.cumsum((x - mu_hat) ** 2)) / (t + 1)
    mu_prev = np.r_[0.5, mu_hat[:-1]]
    sig_prev = np.r_[0.25, sig2[:-1]]
    lam = np.minimum(np.sqrt(2 * np.log(1 / alpha) / (sig_prev * t * np.log(1 + t))), c)
    v = 4 * (x - mu_prev) ** 2
    psi = (-np.log1p(-lam) - lam) / 4
    lb = (np.cumsum(lam * x) - np.log(1 / alpha) - np.cumsum(v * psi)) / np.cumsum(lam)
    lbx = float(np.max(lb))
    return float(np.clip(lbx, 0, 1) * 2 * B - B)


def t_lower(D, alpha):
    """Fixed-n one-sided Student-t lower bound (reference only; not anytime-valid, not finite-sample exact)."""
    D = np.asarray(D, float)
    n = len(D)
    if n < 2:
        return -np.inf
    return float(D.mean() - stats.t.ppf(1 - alpha, n - 1) * D.std(ddof=1) / np.sqrt(n))
