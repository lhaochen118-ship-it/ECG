"""Every optimisation must reproduce the reference implementation bit for bit (lesson HMM-OPS-72 / L72).

Compares ecl (optimised) with ecl._reference (verbatim V2.0 code) on null, signal and NaN data.
"""
import numpy as np
import pytest

from ecl import ECL, EGC
from ecl import _reference as R


def _data(n, seed, kind):
    rng = np.random.default_rng(seed)
    X = rng.random((n, 8))
    if kind == "null":
        y = rng.normal(size=n)
    else:
        y = 3 * X[:, 0] + 2 * np.sin(2 * np.pi * X[:, 1]) + 2.5 * np.sin(2 * np.pi * X[:, 2] * X[:, 3]) + rng.normal(size=n)
    if kind == "nan":
        X[rng.random(X.shape) < 0.05] = np.nan
    return X, y


def _same_model(a, b, Xt):
    assert [s["spec"].name() for s in a.path_] == [s["spec"].name() for s in b.path_]
    assert [s["eta"] for s in a.path_] == [s["eta"] for s in b.path_]
    assert a.segments_ == b.segments_
    ca = [{k: v for k, v in c.items()} for c in a.certificate_]
    cb = [{k: v for k, v in c.items()} for c in b.certificate_]
    assert ca == cb
    assert np.array_equal(a.predict(Xt), b.predict(Xt))


@pytest.mark.parametrize("kind,n,seed", [("signal", 400, 0), ("signal", 900, 1), ("null", 400, 2), ("nan", 500, 3)])
def test_egc_bitwise_equal_to_reference(kind, n, seed):
    X, y = _data(n, seed, kind)
    Xt = _data(300, seed + 100, kind)[0]
    kw = dict(random_state=seed, max_steps=10)
    a, b = EGC(**kw).fit(X, y), R.EGC(**kw).fit(X, y)
    _same_model(a, b, Xt)
    assert np.array_equal(a.predict(Xt, memory=False), b.predict(Xt, memory=False))
    assert np.array_equal(a.predict(Xt, path=True), b.predict(Xt, path=True))
    a.refit(X, y), b.refit(X, y)
    assert np.array_equal(a.predict(Xt, refit=True), b.predict(Xt, refit=True))


def test_ecl_v1_bitwise_equal_to_reference():
    X, y = _data(500, 5, "signal")
    Xt = _data(200, 6, "signal")[0]
    kw = dict(random_state=0, max_steps=8, families={"additive": ("CONST", "LIN", "SHAPE", "PAIR")})
    a, b = ECL(**kw).fit(X, y), R.ECL(**kw).fit(X, y)
    _same_model(a, b, Xt)
