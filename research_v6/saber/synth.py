"""W2 synthetic generator with EXACT analytic truth (registered in protocol W2).

Covariate x = (bin j, within-bin position u in [0,1]); metric = |u - u'| within a bin, so h_j = 1.
Source: P(j) = p_j, u ~ U(0,1).  Target: P(j) = q_j, u density ∝ exp(c_j u)  (log-ratio oscillation |c_j| = L_w,true).
F(x) = 0 (frozen), G(x) = g_j (constant per bin, cap M_j = |g_j|).
y = beta_j + s_j (u - 1/2) + sigma_j * e,  e = ±1 (Rademacher); target bins may add concept drift -d_j.
Huber delta >= max|y| + max|g|, so every loss is in the quadratic region and
  D_{j,a} = a g_j y - a^2 g_j^2 / 2 exactly, with conditional mean a g_j m(u) - a^2 g_j^2/2.
mu_S,j(a) = a g_j beta_j - a^2 g_j^2/2;   mu_T,j(a) = a g_j (beta_j + s_j (E_T[u|j]-1/2) - d_j) - a^2 g_j^2/2.
Huber is delta-Lipschitz so B_{j,a} = delta * a * M_j (T3) holds.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


def mean_u_tilt(c):
    c = float(c)
    if abs(c) < 1e-9:
        return 0.5
    return 1.0 / (1.0 - np.exp(-c)) - 1.0 / c


def sample_u_tilt(rng, c, n):
    if abs(c) < 1e-9:
        return rng.uniform(size=n)
    v = rng.uniform(size=n)
    return np.log1p(v * np.expm1(c)) / c


@dataclass
class Design:
    p: np.ndarray
    q: np.ndarray
    g: np.ndarray
    beta: np.ndarray
    sigma: np.ndarray
    s: np.ndarray = None
    c: np.ndarray = None
    drift: np.ndarray = None
    name: str = ""
    extra: dict = field(default_factory=dict)

    def __post_init__(self):
        J = len(self.p)
        f = lambda v, d: np.zeros(J) + (d if v is None else np.asarray(v, float))  # noqa: E731
        self.p, self.q = np.asarray(self.p, float), np.asarray(self.q, float)
        self.g, self.beta, self.sigma = f(self.g, 0), f(self.beta, 0), f(self.sigma, 1)
        self.s, self.c, self.drift = f(self.s, 0), f(self.c, 0), f(self.drift, 0)
        ymax = np.max(np.abs(self.beta) + np.abs(self.s) / 2 + self.sigma + np.abs(self.drift))
        self.huber_delta = float(ymax + np.max(np.abs(self.g)) + 0.01)
        self.caps = np.abs(self.g)

    @property
    def J(self):
        return len(self.p)

    def mu_S(self, a):
        a = np.asarray(a, float)
        return a * self.g * self.beta - 0.5 * a ** 2 * self.g ** 2

    def mu_T(self, a):
        a = np.asarray(a, float)
        mt = self.beta + self.s * (np.array([mean_u_tilt(c) for c in self.c]) - 0.5) - self.drift
        return a * self.g * mt - 0.5 * a ** 2 * self.g ** 2

    def target_gain(self, a_vec):
        return float(np.dot(self.q, self.mu_T(a_vec)))

    def source_rows(self, rng, n, p=None):
        p = self.p if p is None else p
        b = rng.choice(self.J, size=n, p=p)
        return self.rows_in_bins(rng, b)

    def rows_in_bins(self, rng, b):
        u = rng.uniform(size=len(b))
        e = np.where(rng.uniform(size=len(b)) < 0.5, 1.0, -1.0)
        y = self.beta[b] + self.s[b] * (u - 0.5) + self.sigma[b] * e
        return b, y

    def target_rows(self, rng, n):
        b = rng.choice(self.J, size=n, p=self.q)
        u = np.empty(n)
        for j in range(self.J):
            m = b == j
            u[m] = sample_u_tilt(rng, self.c[j], int(m.sum()))
        e = np.where(rng.uniform(size=n) < 0.5, 1.0, -1.0)
        y = self.beta[b] + self.s[b] * (u - 0.5) - self.drift[b] + self.sigma[b] * e
        return b, y
