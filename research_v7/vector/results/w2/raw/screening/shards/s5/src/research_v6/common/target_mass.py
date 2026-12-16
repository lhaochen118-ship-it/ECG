"""Target-mass confidence set Q and exact robust LP (spec §6) — thin wrappers over the verbatim reference."""
from __future__ import annotations

import itertools

import numpy as np

from research_v6.common.saber_reference import (InvalidConfidenceSet, TargetMassSet, build_target_mass_set,  # noqa
                                                cp_interval, robust_mass_min)


def lp_bruteforce(l, lo, hi):
    """Vertex enumeration: at an LP vertex all but one coordinate sit at a bound."""
    J = len(l)
    best = np.inf
    for free in range(J):
        others = [j for j in range(J) if j != free]
        for pat in itertools.product((0, 1), repeat=J - 1):
            q = np.empty(J)
            for j, b in zip(others, pat):
                q[j] = hi[j] if b else lo[j]
            q[free] = 1.0 - q[others].sum()
            if lo[free] - 1e-12 <= q[free] <= hi[free] + 1e-12:
                best = min(best, float(np.dot(q, l)))
    return best


def lp_scipy(l, lo, hi):
    from scipy.optimize import linprog
    r = linprog(np.asarray(l, float), A_eq=np.ones((1, len(l))), b_eq=[1.0],
                bounds=list(zip(lo, hi)), method="highs")
    if not r.success:
        raise InvalidConfidenceSet(r.message)
    return float(r.fun)
