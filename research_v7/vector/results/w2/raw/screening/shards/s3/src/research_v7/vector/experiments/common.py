"""Shared run helpers: deterministic per-replicate RNG (SeedSequence over a SHA-256 of the key), JSON-safe rows."""
from __future__ import annotations

import hashlib
import json

import numpy as np

ROOT_SEED = 70_2026_12_16


def make_rng(*key):
    h = hashlib.sha256(repr(key).encode()).digest()
    return np.random.default_rng(np.random.SeedSequence([ROOT_SEED, *np.frombuffer(h[:16], dtype=np.uint32).tolist()]))


def jsonable(x):
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, np.ndarray):
        return jsonable(x.tolist())
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, float) and not np.isfinite(x):
        return None
    return x


def dumps(row):
    return json.dumps(jsonable(row), sort_keys=True, separators=(",", ":"))


def assert_disjoint(index_sets, groups=None):
    """A0-23: raise if any two splits share a row index, or (when group labels are given) a group/time block."""
    names = list(index_sets)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if np.intersect1d(index_sets[a], index_sets[b]).size:
                raise ValueError(f"row overlap between {a} and {b}")
    if groups:
        gn = list(groups)
        for i, a in enumerate(gn):
            for b in gn[i + 1:]:
                if np.intersect1d(np.asarray(groups[a]), np.asarray(groups[b])).size:
                    raise ValueError(f"group overlap between {a} and {b}")
