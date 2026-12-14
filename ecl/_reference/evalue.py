"""Anytime-valid certification of a one-sided mean by betting (ECL v1.0).

Null hypothesis H0: E[Z] <= 0 for i.i.d. Z_i >= -1 (no upper bound is needed).
For each lambda in a fixed grid (0 < lambda < 1) the capital
W_m(lambda) = prod_{i<=m} (1 + lambda * Z_i) is a nonnegative supermartingale
under H0; the uniform mixture M_m = mean_k W_m(lambda_k) is one too (Lemma 1).
Ville's inequality gives P(sup_m M_m >= 1/a) <= a under H0.
"""
from __future__ import annotations

import numpy as np

# Geometric grid of constant bets; lambda_max = 0.9 keeps 1 + lambda*Z >= 0.1.
DEFAULT_GRID = np.geomspace(0.005, 0.9, 20)


class MixtureBettingEProcess:
    """Mixture-of-constant-bets e-process for H0: E[Z] <= 0 with Z >= -1."""

    def __init__(self, grid: np.ndarray | None = None):
        self.grid = np.asarray(DEFAULT_GRID if grid is None else grid, dtype=float)
        if np.any(self.grid <= 0) or np.any(self.grid >= 1):
            raise ValueError("every lambda must lie in (0, 1)")
        self.log_w = np.zeros_like(self.grid)
        self.n = 0

    @property
    def log_wealth(self) -> float:
        m = self.log_w.max()
        return float(m + np.log(np.mean(np.exp(self.log_w - m))))

    def update(self, z: float) -> float:
        if z < -1.0 - 1e-9:
            raise ValueError(f"z={z} < -1: the lower bound B is wrong")
        z = max(float(z), -1.0)
        self.log_w += np.log1p(self.grid * z)
        self.n += 1
        return self.log_wealth

    def run(self, z: np.ndarray, log_threshold: float, budget: int | None = None):
        """Feed z in order and stop at the first crossing of log_threshold.

        Returns (certified, n_used, log_wealth_at_stop). Stopping at the first
        crossing is valid at any stopping time by Ville's inequality.
        """
        budget = len(z) if budget is None else min(budget, len(z))
        for i in range(budget):
            if self.update(z[i]) >= log_threshold:
                return True, i + 1, self.log_wealth
        return False, budget, self.log_wealth


def expected_log_growth(z: np.ndarray, grid: np.ndarray | None = None) -> float:
    """Plug-in estimate of the best per-sample log growth over the grid.

    Used only on S-side (cross-fitted) values to *predict* how many V samples
    a certification needs; it never enters the test itself.
    """
    grid = DEFAULT_GRID if grid is None else grid
    z = np.maximum(np.asarray(z, float), -1.0)
    g = [np.mean(np.log1p(lam * z)) for lam in grid]
    return float(max(g))


def log_threshold(level: float) -> float:
    return float(np.log(1.0 / level))


def uniform_level(alpha: float, n_tests_max: int) -> float:
    """alpha_tau = alpha / T_max for tau <= T_max (P-FRESH)."""
    return alpha / float(n_tests_max)


def reuse_level(alpha: float, a: int, L: int, n_rounds_max: int) -> float:
    """alpha_{a,j} = alpha / (A_max * L^a): union over L^a (history, rank) pairs."""
    return alpha / (float(n_rounds_max) * float(L) ** a)


def min_samples_to_certify(level: float, lam_max: float = 0.9, z_max: float = 1.0) -> int:
    """Deterministic lower bound on samples needed when Z <= z_max (Prop. 4)."""
    return int(np.ceil(np.log(1.0 / level) / np.log1p(lam_max * z_max)))
