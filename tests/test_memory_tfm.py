"""Real TFM integration (runbook G0-A-06; RC-09): TFMMemory's batched path vs the stock estimator.

No mocks: uses the real TabICL v2 regressor checkpoint. Skipped (not passed) when torch/tabicl or the weights
are unavailable; G0-A requires this test to have *run*, see research_v1/jobs/G0-A/run_g0a.py.
Tolerance 1e-5 (CPU), predeclared in ecl/memory_tfm.py's docstring.
"""
import numpy as np
import pytest

tabicl = pytest.importorskip("tabicl")
torch = pytest.importorskip("torch")

from ecl.memory_tfm import TFMMemory  # noqa: E402

TOL = 1e-5


def _data(n, d, seed):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, d))
    return X, rng


@pytest.mark.parametrize("n,d,m,seed", [(120, 4, 3, 0), (300, 7, 2, 1)])
def test_batched_equals_stock(n, d, m, seed):
    X, rng = _data(n, d, seed)
    Xq = rng.normal(size=(40, d))
    R = np.column_stack([np.sin(X[:, j % d]) + 0.2 * rng.normal(size=n) for j in range(m)])
    mem = TFMMemory(X, backend="tabicl", seed=seed, n_estimators=4, device="cpu")
    B = mem.predict_residual(Xq, R)
    assert B.shape == (len(Xq), m) and np.all(np.isfinite(B))
    for j in range(m):
        s = np.asarray(mem.stock_predict(Xq, R[:, j]), float)
        scale = max(1.0, float(np.max(np.abs(s))))
        assert np.max(np.abs(B[:, j] - s)) <= TOL * scale, (j, float(np.max(np.abs(B[:, j] - s))))
    assert mem.calls == m


def test_constant_label_column():
    X, rng = _data(100, 3, 5)
    Xq = rng.normal(size=(20, 3))
    R = np.column_stack([np.full(100, 2.5), rng.normal(size=100)])
    mem = TFMMemory(X, backend="tabicl", seed=0, n_estimators=2, device="cpu")
    B = mem.predict_residual(Xq, R)
    assert np.all(np.isfinite(B))
    # Integration contract = equivalence with the stock estimator (measured 4e-7). The stock TabICL itself returns
    # 2.4996-2.4998 for a constant 2.5 context (model behaviour, not integration): first draft's atol=1e-4 to the
    # constant was an unverified expectation, corrected 2026-12-12 before G0-A-06 was recorded.
    s = np.asarray(mem.stock_predict(Xq, R[:, 0]), float)
    assert np.max(np.abs(B[:, 0] - s)) <= TOL * 2.5
    assert np.allclose(B[:, 0], 2.5, atol=1e-3)
