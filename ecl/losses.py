"""Bounded losses used for certification (ECL v1.0, Section 15 of the plan)."""
from __future__ import annotations

import numpy as np


def _golden(f, lo, hi, iters=25):
    g = (np.sqrt(5) - 1) / 2
    a, b = hi - g * (hi - lo), lo + g * (hi - lo)
    fa, fb = f(a), f(b)
    for _ in range(iters):
        if fa < fb:
            hi, b, fb = b, a, fa
            a = hi - g * (hi - lo)
            fa = f(a)
        else:
            lo, a, fa = a, b, fb
            b = lo + g * (hi - lo)
            fb = f(b)
    eta = 0.5 * (lo + hi)
    return eta if f(eta) < f(0.0) else 0.0


class HuberLoss:
    """Huber loss with threshold delta fixed from S (default certification loss
    for regression). It is delta-Lipschitz in the prediction, so a step of size
    |d| <= eta*H changes the loss by at most delta*eta*H (tight lower bound B)."""

    task = "regression"

    def __init__(self, delta: float):
        if not delta > 0:
            raise ValueError("delta must be positive")
        self.delta = float(delta)

    @classmethod
    def from_targets(cls, y: np.ndarray, c: float = 1.345):
        mad = 1.4826 * np.median(np.abs(y - np.median(y)))
        if mad <= 1e-12:
            mad = max(np.std(y), 1e-6)
        return cls(c * mad)

    def loss(self, y, u):
        r = np.abs(y - u)
        d = self.delta
        return np.where(r <= d, 0.5 * r ** 2, d * (r - 0.5 * d))

    def neg_gradient(self, y, u):
        return np.clip(y - u, -self.delta, self.delta)

    def diff_bound(self, eta_h_max: float) -> float:
        return self.delta * eta_h_max

    def line_search(self, y, u, h, eta_max: float = 1.0) -> float:
        return _golden(lambda e: float(np.mean(self.loss(y, u + e * h))), 0.0, eta_max)

    def init_score(self, y):
        return float(np.median(y))

    def output(self, u):
        return u


class ClippedSquaredLoss:
    """l(y, u) = (c(y) - c(u))^2 with c = clip to [lo, hi] fixed from S only."""

    task = "regression"

    def __init__(self, lo: float, hi: float):
        if not hi > lo:
            raise ValueError("hi must exceed lo")
        self.lo, self.hi = float(lo), float(hi)

    @classmethod
    def from_targets(cls, y: np.ndarray, q: float = 0.001, pad: float = 0.1):
        lo, hi = np.quantile(y, [q, 1 - q])
        span = max(hi - lo, 1e-12)
        return cls(lo - pad * span, hi + pad * span)

    def clip(self, v):
        return np.clip(v, self.lo, self.hi)

    def loss(self, y, u):
        return (self.clip(y) - self.clip(u)) ** 2

    def neg_gradient(self, y, u):
        return self.clip(y) - self.clip(u)  # pseudo-residual (up to factor 2)

    def diff_bound(self, eta_h_max: float) -> float:
        """sup of the loss increase l(y,u+d) - l(y,u) for |d| <= eta_h_max."""
        return 2.0 * (self.hi - self.lo) * eta_h_max

    def line_search(self, y, u, h, eta_max: float = 1.0) -> float:
        r = self.neg_gradient(y, u)
        den = float(np.dot(h, h))
        if den <= 1e-15:
            return 0.0
        return float(np.clip(np.dot(r, h) / den, 0.0, eta_max))

    def init_score(self, y):
        return float(np.mean(self.clip(y)))

    def output(self, u):
        return self.clip(u)


class ClippedLogLoss:
    """Binary log-loss on logits u with p clipped to [p_min, 1 - p_min]."""

    task = "classification"

    def __init__(self, p_min: float = 1e-3):
        self.p_min = float(p_min)

    def prob(self, u):
        p = 1.0 / (1.0 + np.exp(-np.clip(u, -35, 35)))
        return np.clip(p, self.p_min, 1 - self.p_min)

    def loss(self, y, u):
        p = self.prob(u)
        return -(y * np.log(p) + (1 - y) * np.log(1 - p))

    def neg_gradient(self, y, u):
        return y - self.prob(u)

    def diff_bound(self, eta_h_max: float) -> float:
        # log-sigmoid is 1-Lipschitz in the logit; clamping keeps it 1-Lipschitz
        return eta_h_max

    def line_search(self, y, u, h, eta_max: float = 2.0) -> float:
        return _golden(lambda e: float(np.mean(self.loss(y, u + e * h))), 0.0, eta_max)

    def init_score(self, y):
        p = np.clip(np.mean(y), self.p_min, 1 - self.p_min)
        return float(np.log(p / (1 - p)))

    def output(self, u):
        return self.prob(u)
