"""Checks for research_v2/lib/sdr.py (OPG, MAVE, rMAVE, sMAVE). Run: python -m pytest -q research_v2/tests/test_sdr.py"""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from research_v2.lib import sdr  # noqa: E402

METHODS = {
    "opg": lambda x, y, r, s=0: sdr.opg(x, y, r, seed=s),
    "mave": lambda x, y, r, s=0: sdr.mave(x, y, r, seed=s),
    "rmave": lambda x, y, r, s=0: sdr.mave(x, y, r, seed=s, refined=True),
    "smave": lambda x, y, r, s=0: sdr.smave(x, y, r, seed=s),
}


def capture(B_true, B):
    P = B_true @ B_true.T
    return float(np.linalg.norm(P @ B) ** 2 / B.shape[1])


def multi_index(seed, n=600, d=10, dist="normal"):
    rng = np.random.default_rng(seed)
    Bt = np.linalg.qr(rng.normal(size=(d, 2)))[0]
    x = rng.standard_t(3, (n, d)) if dist == "t3" else rng.normal(size=(n, d))
    u = x @ Bt
    y = np.cos(2 * u[:, 0]) + 0.5 * np.tanh(2 * u[:, 1]) + 0.3 * rng.normal(size=n)
    return x, y, Bt


def single_index(seed, n=600, d=10):
    rng = np.random.default_rng(seed)
    bt = np.linalg.qr(rng.normal(size=(d, 1)))[0]
    x = rng.normal(size=(n, d))
    y = (x @ bt)[:, 0] ** 3 + 0.5 * rng.normal(size=n)
    return x, y, bt


@pytest.fixture(scope="module")
def mi_data():
    return multi_index(11)


@pytest.fixture(scope="module")
def si_data():
    return single_index(12)


@pytest.mark.parametrize("name", list(METHODS))
def test_multi_index_recovery(name, mi_data):
    x, y, Bt = mi_data
    B = METHODS[name](x, y, 2)
    assert B.shape == (10, 2)
    assert not sdr.LAST_INFO["fallback"], sdr.LAST_INFO
    assert capture(Bt, B) >= 0.8, (name, capture(Bt, B))


@pytest.mark.parametrize("name", list(METHODS))
def test_single_index_recovery(name, si_data):
    x, y, bt = si_data
    B = METHODS[name](x, y, 1)
    assert B.shape == (10, 1)
    assert capture(bt, B) >= 0.9, (name, capture(bt, B))


@pytest.mark.parametrize("name", list(METHODS))
def test_orthonormal_and_deterministic(name, mi_data):
    x, y, _ = mi_data
    B1 = METHODS[name](x, y, 2, 3)
    B2 = METHODS[name](x, y, 2, 3)
    assert np.allclose(B1.T @ B1, np.eye(2), atol=1e-10)
    assert np.array_equal(B1, B2)


@pytest.mark.parametrize("name", list(METHODS))
def test_no_nan_heavy_tails(name):
    x, y, _ = multi_index(13, dist="t3")
    B = METHODS[name](x, y, 2)
    assert np.all(np.isfinite(B))
    assert np.allclose(B.T @ B, np.eye(2), atol=1e-10)


def test_refined_not_worse_than_opg():
    """rMAVE should improve on (or match) its OPG start on the multi-index model, averaged over a few draws."""
    c_opg, c_r = [], []
    for s in range(3):
        x, y, Bt = multi_index(100 + s)
        c_opg.append(capture(Bt, sdr.opg(x, y, 2)))
        c_r.append(capture(Bt, sdr.mave(x, y, 2, refined=True)))
    assert np.mean(c_r) >= np.mean(c_opg) - 0.01


def test_smave_selects_sparse_support():
    rng = np.random.default_rng(7)
    n, d = 600, 20
    x = rng.normal(size=(n, d))
    Bt = np.zeros((d, 2)); Bt[0, 0] = Bt[1, 0] = 2 ** -0.5; Bt[2, 1] = 1.0
    u = x @ Bt
    y = np.cos(2 * u[:, 0]) + 0.5 * np.tanh(2 * u[:, 1]) + 0.3 * rng.normal(size=n)
    B = sdr.smave(x, y, 2)
    assert capture(Bt, B) >= 0.95
    sup = set(sdr.LAST_INFO["support"])
    assert {0, 1, 2} <= sup and len(sup) <= 8, sup
    assert np.all(B[sorted(set(range(d)) - sup)] == 0)


def test_last_info_and_input_checks():
    x, y, _ = single_index(14, n=200, d=5)
    sdr.mave(x, y, 1, max_iter=3)
    for k in ("iters", "fallback", "h", "n_anchor"):
        assert k in sdr.LAST_INFO
    assert sdr.LAST_INFO["iters"] <= 3
    with pytest.raises(ValueError):
        sdr.opg(x, y, 0)
    with pytest.raises(ValueError):
        sdr.opg(x, y[:-1], 1)
    xn = x.copy(); xn[0, 0] = np.nan
    with pytest.raises(ValueError):
        sdr.mave(xn, y, 1)


def test_constant_y_no_nan():
    """Degenerate response: all gradients ~ 0; output must still be a finite orthonormal basis."""
    x = np.random.default_rng(15).normal(size=(150, 6))
    for f in METHODS.values():
        B = f(x, np.ones(150), 2)
        assert np.all(np.isfinite(B)) and np.allclose(B.T @ B, np.eye(2), atol=1e-10)
