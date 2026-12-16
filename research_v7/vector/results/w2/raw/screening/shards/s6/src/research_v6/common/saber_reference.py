# VERBATIM copy of spec/reference/saber_core.py (V6.0 package). Do not edit.
"""Reference SABER core: target-mass confidence set, robust LP, shift penalty,
and betting lower confidence sequence. Not a complete training pipeline.
"""
from dataclasses import dataclass
import numpy as np
from scipy.stats import beta
from scipy.special import logsumexp

class InvalidConfidenceSet(ValueError):
    pass

@dataclass(frozen=True)
class TargetMassSet:
    q_low: np.ndarray
    q_high: np.ndarray
    delta: float

def cp_interval(k: int, n: int, tail: float):
    if n <= 0 or not (0.0 < tail < 0.5) or not (0 <= k <= n):
        raise ValueError("invalid Clopper-Pearson arguments")
    lo = 0.0 if k == 0 else float(beta.ppf(tail, k, n-k+1))
    hi = 1.0 if k == n else float(beta.ppf(1.0-tail, k+1, n-k))
    return lo, hi

def build_target_mass_set(counts, delta: float = 0.025) -> TargetMassSet:
    c = np.asarray(counts, dtype=int)
    if c.ndim != 1 or len(c) < 2 or np.any(c < 0) or c.sum() <= 0:
        raise ValueError("counts must be a nonnegative 1-D vector with positive total")
    if not (0.0 < delta < 1.0):
        raise ValueError("delta must lie in (0,1)")
    J = len(c)
    tail = delta / (2.0 * J)
    lo, hi = [], []
    for k in c:
        a, b = cp_interval(int(k), int(c.sum()), tail)
        lo.append(a); hi.append(b)
    out = TargetMassSet(np.asarray(lo), np.asarray(hi), float(delta))
    qhat = c / c.sum()
    if np.any(qhat < out.q_low - 1e-12) or np.any(qhat > out.q_high + 1e-12):
        raise RuntimeError("CP intervals do not contain empirical mass vector")
    return out

def robust_mass_min(values, q_low, q_high):
    """Exact min q^T values subject to box constraints and sum(q)=1."""
    v = np.asarray(values, dtype=float)
    lo = np.asarray(q_low, dtype=float)
    hi = np.asarray(q_high, dtype=float)
    if v.ndim != 1 or lo.shape != v.shape or hi.shape != v.shape:
        raise ValueError("values and q bounds must be same-length vectors")
    if not np.all(np.isfinite(v)) or np.any(lo < 0) or np.any(hi > 1) or np.any(lo > hi):
        raise ValueError("invalid LP inputs")
    if lo.sum() > 1.0 + 1e-10 or hi.sum() < 1.0 - 1e-10:
        raise InvalidConfidenceSet("box/simplex intersection is empty")
    q = lo.copy()
    remaining = 1.0 - float(q.sum())
    for j in np.argsort(v, kind="stable"):
        add = min(float(hi[j] - q[j]), remaining)
        q[j] += add
        remaining -= add
        if remaining <= 1e-12:
            break
    if remaining > 1e-8:
        raise InvalidConfidenceSet("failed to allocate simplex remainder")
    return float(np.dot(q, v)), q

def shift_penalty(B: float, Lw: float, diameter: float) -> float:
    if B < 0 or Lw < 0 or diameter < 0:
        raise ValueError("B, Lw and diameter must be nonnegative")
    return 0.5 * B * float(np.expm1(Lw * diameter))

def log_betting_evalue(D, B: float, theta: float, lambdas, lambda_weights=None) -> float:
    """Log mixture e-value at fixed theta for one bin/scale stream."""
    x = np.asarray(D, dtype=float)
    lam = np.asarray(lambdas, dtype=float)
    if B <= 0 or theta <= -B or theta > B:
        raise ValueError("require B>0 and -B < theta <= B")
    if x.ndim != 1 or not np.all(np.isfinite(x)):
        raise ValueError("D must be a finite 1-D vector")
    if x.size and (float(x.min()) < -B - 1e-10 or float(x.max()) > B + 1e-10):
        raise ValueError("observed D violates registered absolute bound")
    if lam.ndim != 1 or len(lam) == 0 or np.any(lam < 0) or np.any(lam > 1):
        raise ValueError("lambdas must lie in [0,1]")
    if lambda_weights is None:
        pi = np.ones(len(lam), dtype=float) / len(lam)
    else:
        pi = np.asarray(lambda_weights, dtype=float)
        if pi.shape != lam.shape or np.any(pi <= 0) or not np.isclose(pi.sum(), 1.0):
            raise ValueError("lambda weights must be positive and sum to one")
    z = (x - theta) / (B + theta)
    if z.size and float(z.min()) < -1.0 - 1e-10:
        raise ValueError("Z < -1: lower-bound contract violated")
    factors = 1.0 + lam[:, None] * z[None, :]
    if np.any(factors < -1e-12):
        raise ValueError("negative betting factor")
    factors = np.maximum(factors, 0.0)
    logs = np.full_like(factors, -np.inf)
    np.log(factors, where=factors > 0, out=logs)
    log_m = np.sum(logs, axis=1)
    return float(logsumexp(np.log(pi) + log_m))

def betting_lower_cs(D, B: float, alpha: float,
                     lambdas=(0.05, 0.1, 0.2, 0.4, 0.6, 0.8, 1.0),
                     lambda_weights=None, iterations: int = 80) -> float:
    """Invert the monotone betting e-process for an anytime lower endpoint."""
    x = np.asarray(D, dtype=float)
    if B <= 0 or not (0.0 < alpha < 1.0):
        raise ValueError("require B>0 and alpha in (0,1)")
    if x.ndim != 1 or not np.all(np.isfinite(x)):
        raise ValueError("D must be finite and one-dimensional")
    if x.size == 0:
        return -float(B)
    if float(x.min()) < -B - 1e-10 or float(x.max()) > B + 1e-10:
        raise ValueError("observed D violates [-B,B]")
    lam = np.asarray(lambdas, dtype=float)
    log_threshold = float(np.log(1.0 / alpha))
    eps = max(1e-12, 1e-10 * B)
    lo, hi = -B + eps, B
    if log_betting_evalue(x, B, lo, lam, lambda_weights) < log_threshold:
        return -float(B)
    if log_betting_evalue(x, B, hi, lam, lambda_weights) >= log_threshold:
        return float(B)
    for _ in range(iterations):
        mid = 0.5 * (lo + hi)
        if log_betting_evalue(x, B, mid, lam, lambda_weights) >= log_threshold:
            lo = mid
        else:
            hi = mid
    return float(lo)

def choose_local_scale(scales, lower_bounds, penalties, tie_tolerance=1e-12):
    """Coordinatewise robust choice; scale 0 must have L=0 and penalty=0."""
    a = np.asarray(scales, dtype=float)
    L = np.asarray(lower_bounds, dtype=float)
    k = np.asarray(penalties, dtype=float)
    if a.ndim != 1 or L.shape != a.shape or k.shape != a.shape:
        raise ValueError("scale, lower-bound and penalty arrays must match")
    zero = np.flatnonzero(np.isclose(a, 0.0))
    if not len(zero):
        raise ValueError("scale grid must contain zero fallback")
    if np.any(k < 0) or not np.all(np.isfinite(L)) or not np.all(np.isfinite(k)):
        raise ValueError("invalid local-scale scores")
    score = L - k
    best = float(np.max(score))
    candidates = np.flatnonzero(score >= best - tie_tolerance)
    idx = candidates[np.argmin(a[candidates])]
    return float(a[idx]), float(score[idx])

def support_active(p_low, n_s, p_min=0.01, n_min=30):
    """Policy gate only; it is not proof of continuous support."""
    if p_low < 0 or p_low > 1 or n_s < 0 or p_min < 0 or n_min < 0:
        raise ValueError("invalid support inputs")
    return bool(p_low >= p_min and n_s >= n_min)
