"""V2 invariants for EGC (fast). Run: pytest -q tests/test_egc.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ecl import EGC  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402


def _data(n=600, seed=0, sigma=1.0):
    rng = np.random.default_rng(seed)
    X = rng.random((n, 6))
    y = 3 * X[:, 0] + 2 * np.sin(2 * np.pi * X[:, 1]) + sigma * rng.normal(size=n)
    return X, y


def test_proposal_and_memory_do_not_read_V():
    X, y = _data()
    m1 = EGC(random_state=0, max_steps=8).fit(X, y)
    # replace y on V by noise: same split indices because train_test_split uses only n and seed
    idx = np.arange(len(y))
    _, iV = train_test_split(idx, test_size=0.4, random_state=0)
    y2 = y.copy(); y2[iV] = np.random.default_rng(9).normal(size=len(iV)) * 50
    m2 = EGC(random_state=0, max_steps=8).fit(X, y2)
    assert [s["spec"].name() for s in m1.path_] == [s["spec"].name() for s in m2.path_]
    assert m1.memory_.lam == m2.memory_.lam and m1.memory_.gamma == m2.memory_.gamma and m1.memory_.q == m2.memory_.q


def test_no_certified_step_equals_memory_only():
    rng = np.random.default_rng(3)
    X = rng.random((400, 6)); y = rng.normal(size=400)  # null
    m = EGC(random_state=0, max_steps=8).fit(X, y)
    if len(m.steps_) == 0:
        Xt = rng.random((200, 6))
        ref = m.f0_ + m.memory_.weights(Xt) @ (m._yS - m.f0_)
        assert np.max(np.abs(m.predict(Xt) - ref)) < 1e-10


def test_far_query_uses_only_certified_structure():
    X, y = _data(n=1000, sigma=0.5)
    m = EGC(random_state=0, max_steps=8).fit(X, y)
    Xf = np.full((5, X.shape[1]), 100.0)
    expect = np.full(5, m.f0_)
    for a, b, M in m.segments_:
        seg = sum(s["eta"] * np.clip(s["block"].predict(Xf), -s["H"], s["H"]) for s in m.steps_[a:b])
        expect = expect + np.clip(seg, -M, M)
    assert np.max(np.abs(m.predict(Xf) - expect)) < 1e-6
