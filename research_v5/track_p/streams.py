"""Track P data channels: an iid population (global) stream and iid group-conditional streams, kept separate."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class GroupDesign:
    prev: np.ndarray            # population prevalences (sum 1)
    mu: np.ndarray              # E[D | G=g]
    scale: np.ndarray | None    # None -> two-point D in {-1,+1}; else D = mu_g + scale_g * Rademacher (|mu|+scale<=1)

    def __post_init__(self):
        self.prev = np.asarray(self.prev, float)
        self.mu = np.asarray(self.mu, float)
        if abs(self.prev.sum() - 1) > 1e-9 or np.any(self.prev <= 0):
            raise ValueError("prevalences must be positive and sum to 1")
        if np.any(np.abs(self.mu) > 1):
            raise ValueError("|mu| must be <= B_P = 1")
        if self.scale is not None:
            self.scale = np.asarray(self.scale, float)
            if np.any(np.abs(self.mu) + self.scale > 1 + 1e-12) or np.any(self.scale < 0):
                raise ValueError("need |mu_g| + scale_g <= 1")

    @property
    def global_mean(self):
        return float(np.dot(self.prev, self.mu))

    def _draw(self, rng, g, n):
        if self.scale is None:
            return np.where(rng.uniform(size=n) < (1 + self.mu[g]) / 2, 1.0, -1.0)
        return self.mu[g] + self.scale[g] * np.where(rng.uniform(size=n) < 0.5, 1.0, -1.0)

    def group_stream(self, rng, g, n):
        """n fresh iid draws of D conditional on G = g."""
        return self._draw(rng, g, n)

    def global_stream(self, rng, n):
        """n fresh iid population draws: G ~ prev, then D | G."""
        g = rng.choice(len(self.prev), size=n, p=self.prev)
        D = np.empty(n)
        for k in range(len(self.prev)):
            idx = np.flatnonzero(g == k)
            D[idx] = self._draw(rng, k, len(idx))
        return D, g
