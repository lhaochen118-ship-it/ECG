"""VECTOR core algebra (T1): transformed clipped squared-loss contrast, predictor family, target moments.

Everything is on the transformed scale y' = clip((y-lo)/(hi-lo), 0, 1); f, candidates and labels live in [0,1].
For a in A = {a >= 0, 1^T a <= 1}: f_a = f + D a with D[:, k] = c_k - f, so f_a is a convex mixture of f and the c_k
(hence in [0,1]).  Paired contrast (T1): (y-f)^2 - (y-f_a)^2 = 2 (Da)(y-f) - (Da)^2, so for target covariates
Delta_U(a) = 2 a^T b - a^T Q a with Q = D^T D / m (PSD) and b = D^T (m_T - f) / m.
"""
from __future__ import annotations

import numpy as np

TOL_RANGE = 1e-12


def finite(x, name="array"):
    v = np.asarray(x, dtype=np.float64)
    if not np.all(np.isfinite(v)):
        raise ValueError(f"nonfinite {name}")
    return v


def bounded01(x, name="array"):
    v = finite(x, name)
    if v.size and (v.min() < 0.0 or v.max() > 1.0):
        raise ValueError(f"{name} outside [0,1]")
    return v


def make_transform(lo, hi):
    """Fixed outcome/prediction transform from externally known or H/S-only bounds (never V/U/T)."""
    lo, hi = float(lo), float(hi)
    if not (np.isfinite(lo) and np.isfinite(hi)):
        raise ValueError("nonfinite transform bounds")
    if hi <= lo:                                    # constant training outcome: pad symmetrically
        pad = max(abs(lo), 1.0) * 1e-6
        lo, hi = lo - pad, hi + pad
    span = hi - lo

    def tr(v):
        return np.clip((finite(v, "transform input") - lo) / span, 0.0, 1.0)
    tr.lo, tr.hi = lo, hi
    return tr


def project_capped_simplex(a):
    """Euclidean projection onto A = {a >= 0, sum(a) <= 1} (exact, O(K log K))."""
    a = finite(a, "a")
    if a.ndim != 1 or a.size == 0:
        raise ValueError("a must be a nonempty vector")
    x = np.maximum(a, 0.0)
    if x.max() <= 1.0 and x.sum() <= 1.0:           # max test first: the sum then cannot overflow
        return x
    # Over-sum case = projection onto the simplex {x >= 0, 1^T x = 1}, which is shift-invariant: work with
    # b = a - max(a) so huge finite inputs cannot overflow or lose the O(1) offsets (A0-03). Entries below max - 1
    # can never be in the support (threshold >= max - 1), so they are set to -2 without forming a - max.
    amax = float(a.max())
    b = np.full(a.shape, -2.0)
    keep = a >= amax - 2.0
    b[keep] = a[keep] - amax
    u = np.sort(b)[::-1]
    css = np.cumsum(u) - 1.0
    idx = np.arange(1, a.size + 1)
    pos = np.flatnonzero(u - css / idx > 0)
    rho = int(pos[-1]) if pos.size else 0           # u[0] = 0 always satisfies 0 - (-1)/1 > 0; guard only
    x = np.maximum(b - css[rho] / (rho + 1.0), 0.0)
    s = x.sum()
    return x / s if s > 1.0 else x                  # removes last-ulp excess; keeps exact feasibility


def check_a(a, K):
    a = finite(a, "a")
    if a.shape != (K,) or np.any(a < 0) or a.sum() > 1.0 + 1e-12:
        raise ValueError("a not in capped simplex")
    return a


def directions(f, cands):
    """D = c - f (rows = points, cols = candidates); validates ranges and shapes."""
    f = bounded01(f, "f")
    c = bounded01(cands, "candidates")
    if f.ndim != 1 or c.ndim != 2 or c.shape[0] != f.size:
        raise ValueError("prediction shapes")
    return c - f[:, None]


def predict(f, cands, a):
    """Deployed predictor; the SAME function is used for certification and inference (A0-04)."""
    f = bounded01(f, "f")
    D = directions(f, cands)
    a = check_a(a, D.shape[1])
    if not np.any(a):
        return f.copy()
    out = f + D @ a                                 # convex mixture of [0,1] values: no clipping (exact identity
    if out.min() < -TOL_RANGE or out.max() > 1.0 + TOL_RANGE:   # with the certified f_a); roundoff checked
        raise ValueError("mixture prediction outside [0,1]")
    return out


def target_moments(DT, m0T, fT):
    m = DT.shape[0]
    Q = DT.T @ DT / m
    Q = 0.5 * (Q + Q.T)
    b0 = DT.T @ (m0T - fT) / m
    return Q, b0


def contrast(y, f, fa):
    """Exact pointwise paired contrast (y-f)^2 - (y-f_a)^2."""
    return (y - f) ** 2 - (y - fa) ** 2


def oracle_gain(DT, fT, mT, a):
    """Exact Delta_U(a) from the known conditional mean at target covariates."""
    patch = DT @ a
    return float(np.mean(2.0 * patch * (mT - fT) - patch ** 2))
