"""Frozen synthetic generator (protocols/DGP_MATRIX.json, generator_contract). Locked before any random seed is drawn.

phi(x) = basis(x)[:, :r] / sqrt(r), basis = [1, 2x1-1, 2x2-1, sin(pi x3), (2x4-1)(2x5-1), 2x6-1, sin(2 pi x2),
(2x1-1)(2x3-1)] + fixed bounded extensions (sin 2pi x_j for j=1,3,4,5,6; cos 2pi x_j j=1..6; 13 products
(2xi-1)(2xj-1)), 32 columns, every entry in [-1,1] -> ||phi|| <= 1 analytically.
Mean m = 0.45 + phi theta (+ e), theta[0] = sqrt(r) h, theta[1] = sqrt(r) s  =>  m = 0.45 + h + s (2x1-1) (+ e).
Base f = m0 = 0.45. Dictionary d = [0.20, -0.10, 0.25(2x1-1), 0.12+0.06(2x2-1)] + deterministic trig extras
0.2 sin(2 pi x_j + 0.7 k) (bounded 0.2) for K > 4; K = 2 keeps the first two.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
MATRIX = json.loads((HERE / "protocols" / "DGP_MATRIX.json").read_text())
CELLS = {c["id"]: c for c in MATRIX["cells"]}
BASE = 0.45

_PAIRS = [(1, 2), (1, 4), (1, 5), (1, 6), (2, 3), (2, 4), (2, 5), (2, 6), (3, 4), (3, 5), (3, 6), (4, 6), (5, 6)]


def basis(X):
    u = 2 * X - 1
    cols = [np.ones(len(X)), u[:, 0], u[:, 1], np.sin(np.pi * X[:, 2]), u[:, 3] * u[:, 4], u[:, 5],
            np.sin(2 * np.pi * X[:, 1]), u[:, 0] * u[:, 2]]
    cols += [np.sin(2 * np.pi * X[:, j]) for j in (0, 2, 3, 4, 5)]
    cols += [np.cos(2 * np.pi * X[:, j]) for j in range(6)]
    cols += [u[:, i - 1] * u[:, j - 1] for i, j in _PAIRS]
    B = np.column_stack(cols)
    assert B.shape[1] == 32
    return B


def phi(X, r):
    return basis(X)[:, :r] / np.sqrt(r) if r else np.zeros((len(X), 0))


def dictionary(X, K):
    u = 2 * X - 1
    d = [np.full(len(X), 0.20), np.full(len(X), -0.10), 0.25 * u[:, 0], 0.12 + 0.06 * u[:, 1]]
    for k in range(4, K):
        d.append(0.2 * np.sin(2 * np.pi * X[:, (k - 4) % 6] + 0.7 * k))
    return np.column_stack(d[:K])


def sample_x1(spec, rng, n):
    if spec == "uniform[0,1]":
        return rng.uniform(0, 1, n)
    if spec.startswith("uniform["):
        lo, hi = (float(v) for v in spec[len("uniform["):-1].split(","))
        return rng.uniform(lo, hi, n)
    if spec == "Beta(2,2)":
        return rng.beta(2, 2, n)
    if spec == "Beta(3,2)":
        return rng.beta(3, 2, n)
    if spec == "density (1+4*x)/3":                    # inverse CDF of F(x) = (x + 2 x^2)/3
        u = rng.uniform(0, 1, n)
        return (-1 + np.sqrt(1 + 24 * u)) / 4
    if spec.startswith("x1=0"):
        return np.zeros(n)
    if spec.startswith("x1=1"):
        return np.ones(n)
    raise ValueError(spec)


def density_x1(spec, x):
    """Marginal density of x1 (used only by the known-ratio comparators)."""
    x = np.asarray(x, float)
    if spec == "uniform[0,1]":
        return ((x >= 0) & (x <= 1)).astype(float)
    if spec.startswith("uniform["):
        lo, hi = (float(v) for v in spec[len("uniform["):-1].split(","))
        return ((x >= lo) & (x <= hi)) / (hi - lo)
    if spec == "Beta(2,2)":
        return 6 * x * (1 - x)
    if spec == "Beta(3,2)":
        return 12 * x ** 2 * (1 - x)
    if spec == "density (1+4*x)/3":
        return (1 + 4 * x) / 3
    raise ValueError(spec)


def sample_X(spec, rng, n):
    X = rng.uniform(0, 1, (n, 6))
    X[:, 0] = sample_x1(spec, rng, n)
    return X


def resolve(cell_id):
    c = dict(CELLS[cell_id])
    if "copy" in c:
        base = dict(CELLS[c["copy"]])
        base.update({k: v for k, v in c.items() if k != "copy"})
        c = base
    return c


def theta(c, r):
    th = np.zeros(r)
    if r >= 1:
        th[0] = np.sqrt(r) * c["h"]
    if r >= 2:
        th[1] = np.sqrt(r) * c["s"]
    return th


def misspec(c, X):
    if c.get("e") == "0.025*cos(2*pi*x6)":
        return 0.025 * np.cos(2 * np.pi * X[:, 5])
    return np.zeros(len(X))


def mean_source(c, X, r):
    return BASE + phi(X, r) @ theta(c, r) + misspec(c, X)


def mean_target(c, X, r):
    m = BASE + phi(X, r) @ theta(c, r) + misspec(c, X)
    if c.get("target_mean") == "0.45-0.2":           # S3 concept-shift stress (out of scope)
        m = m - 2 * c["h"]                              # source .45 + h, target .45 - h
    return m


def labels(c, m, rng):
    if c.get("Y") == "m_true + uniform[-.05,.05]":
        return m + rng.uniform(-0.05, 0.05, len(m))
    return rng.binomial(1, m).astype(float)


def check_feasible(m):
    lo, hi = MATRIX["common"]["conditional_mean_range"]
    if m.min() < lo - 1e-12 or m.max() > hi + 1e-12:
        raise AssertionError(f"conditional mean outside {lo, hi}: {m.min()}, {m.max()}")
