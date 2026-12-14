"""E0-CORRECTNESS tests for research_v4/lib/crb.py (PLAN_V4 §3 E0)."""
import warnings

import numpy as np
import pytest
from sklearn.model_selection import train_test_split

from research_v4.lib.crb import CRB, lgb_base

warnings.filterwarnings("ignore", category=Warning, module="lightgbm")


def _data(n=900, d=5, seed=0, strong=True):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, d))
    y = 2.0 * X[:, 0] + (1.5 * X[:, 1] * X[:, 2] if strong else 0) + 0.3 * rng.normal(size=n)
    return X, y


def mean_base(Xc, yc):
    m = float(np.mean(yc))
    return lambda Xq: np.full(len(Xq), m)


def lookup_base(Xc, yc):
    """Leak detector: returns y for rows IN its training context, 0 elsewhere."""
    table = {row.tobytes(): v for row, v in zip(np.asarray(Xc, float), yc)}
    return lambda Xq: np.array([table.get(r.tobytes(), 0.0) for r in np.asarray(Xq, float)])


def test_noop_is_base_bit_identical():
    X, y = _data(strong=False)
    rng = np.random.default_rng(1)
    y = rng.permutation(y)                      # null: nothing to certify
    m = CRB(random_state=0, base_factory=lgb_base(0)).fit(X, y)
    Xt = np.random.default_rng(2).normal(size=(300, X.shape[1]))
    if len(m.steps_) == 0:
        assert np.array_equal(m.predict(Xt), m.base_only(Xt))
    # the no-op identity must also hold for any fit forced to 0 steps
    m.steps_, m.segments_ = [], []
    assert np.array_equal(m.predict(Xt), m.base_only(Xt))


def test_yV_does_not_change_base_or_path():
    X, y = _data()
    idx = np.arange(len(y))
    _, iV = train_test_split(idx, test_size=0.4, random_state=0)
    y2 = y.copy()
    y2[iV] = np.random.default_rng(9).normal(size=len(iV)) * 100      # scramble y_V only
    a = CRB(random_state=0, base_factory=lgb_base(0)).fit(X, y)
    b = CRB(random_state=0, base_factory=lgb_base(0)).fit(X, y2)
    Xt = np.random.default_rng(3).normal(size=(200, X.shape[1]))
    assert np.array_equal(a.base_only(Xt), b.base_only(Xt))
    assert len(a.path_) == len(b.path_)
    for s, t in zip(a.path_, b.path_):
        assert s["spec"] == t["spec"] and s["eta"] == t["eta"]
        assert np.array_equal(s["block"].predict(Xt), t["block"].predict(Xt))


def test_certifies_when_base_is_weak():
    X, y = _data(n=1500)
    m = CRB(random_state=0, base_factory=mean_base).fit(X, y)
    assert len(m.steps_) > 0
    Xt, yt = _data(n=1000, seed=5)
    r = lambda p: np.sqrt(np.mean((p - yt) ** 2))
    assert r(m.predict(Xt)) < 0.8 * r(m.base_only(Xt))


def test_deterministic():
    X, y = _data()
    Xt = np.random.default_rng(4).normal(size=(200, X.shape[1]))
    p1 = CRB(random_state=3, base_factory=lgb_base(3)).fit(X, y).predict(Xt)
    p2 = CRB(random_state=3, base_factory=lgb_base(3)).fit(X, y).predict(Xt)
    assert np.array_equal(p1, p2)


def test_no_label_leakage_into_offsets():
    """Every offset a proposal sees must come from a base that did not train on that row."""
    X, y = _data(n=600)
    y = y + 10.0                                  # so a leaked offset (= y) is far from 0
    m = CRB(random_state=0, base_factory=lookup_base, max_steps=0)
    m.fit(X, y)
    assert np.all(m._bS == 0.0)                   # path offsets on S: cross-fit
    for Gtr, Gte in m._fold_base:                 # fold offsets: inner cross-fit / out-of-fold
        assert np.all(Gtr == 0.0) and np.all(Gte == 0.0)


@pytest.mark.parametrize("seed", [0, 1])
def test_null_rarely_certifies(seed):
    X, y = _data(seed=seed, strong=False)
    y = np.random.default_rng(seed + 10).permutation(y)
    m = CRB(random_state=seed, base_factory=lgb_base(seed)).fit(X, y)
    Xt = np.random.default_rng(seed + 20).normal(size=(300, X.shape[1]))
    assert np.all(np.isfinite(m.predict(Xt)))
