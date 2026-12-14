"""H/S/V/T splits (spec §1.1, C0-03, E0-02): disjoint by row AND by group/time unit."""
from __future__ import annotations

import numpy as np


def split_hsvt(n, rng, frac=(0.5, 0.2, 0.15, 0.15), groups=None, time_order=None):
    """Return dict of index arrays H, S, V, T.
    groups: array of group IDs -> whole groups are assigned to one part.
    time_order: array of sortable times -> earlier H, then S, V, latest T (no shuffling across time)."""
    frac = np.asarray(frac, float)
    if np.any(frac < 0) or abs(frac.sum() - 1) > 1e-9:
        raise ValueError("fractions must be >= 0 and sum to 1")
    names = ("H", "S", "V", "T")
    if time_order is not None:
        t = np.asarray(time_order)
        uniq = np.unique(t)                      # sorted; equal timestamps form one unit
        units = [np.flatnonzero(t == u) for u in uniq]
    elif groups is not None:
        g = np.asarray(groups)
        uniq = np.unique(g)
        uniq = uniq[rng.permutation(len(uniq))]
        units = [np.flatnonzero(g == u) for u in uniq]
    else:
        units = [np.array([i]) for i in rng.permutation(n)]
    sizes = np.array([len(u) for u in units])
    cum = np.cumsum(sizes) / sizes.sum()
    edges = np.cumsum(frac)[:-1]
    # each unit goes wholly into the part containing the midpoint of its cumulative mass
    part = np.zeros(len(units), int)
    for i, c in enumerate(cum):
        part[i] = int(np.searchsorted(edges, c - sizes[i] / sizes.sum() / 2, side="right"))
    out = {nm: np.sort(np.concatenate([units[i] for i in np.flatnonzero(part == k)]) if np.any(part == k)
                       else np.array([], int)).astype(int) for k, nm in enumerate(names)}
    return out


def check_isolation(split, n=None, groups=None):
    parts = list(split.values())
    allidx = np.concatenate(parts)
    ok = len(allidx) == len(np.unique(allidx))
    if n is not None:
        ok = ok and len(allidx) == n
    if groups is not None:
        g = np.asarray(groups)
        sets = [set(g[p].tolist()) for p in parts]
        for i in range(len(sets)):
            for j in range(i + 1, len(sets)):
                ok = ok and not (sets[i] & sets[j])
    return bool(ok)
