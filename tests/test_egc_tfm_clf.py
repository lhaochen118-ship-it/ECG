"""EGC-TFM classifier with a non-linear fake memory: telescoped certification == step-by-step formula,
y_V does not move the path, probabilities valid, refit runs."""
import numpy as np

from ecl import memory_tfm
from ecl.core import geometric_checkpoints
from tests.test_egc_tfm import FakeTFM


def _fit(monkeypatch, y_override=None):
    import ecl.egc_tfm_clf as mod
    monkeypatch.setattr(memory_tfm, "TFMMemory", FakeTFM)
    monkeypatch.setattr(mod, "TFMMemory", FakeTFM)
    rng = np.random.default_rng(0)
    X = rng.normal(size=(500, 4))
    y = (rng.random(500) < 1 / (1 + np.exp(-(2 * X[:, 0] - X[:, 1] + np.sin(2 * X[:, 2]))))).astype(float)
    if y_override is not None:
        y = y_override(y)
    iS, iV = np.arange(300), np.arange(300, 500)
    monkeypatch.setattr(mod, "train_test_split", lambda X, y, **k: (X[iS], X[iV], y[iS], y[iV]))
    m = mod.EGCTFMClassifier(memory="fake", random_state=0, max_steps=8, familiarity=False).fit(X, y)
    return m, X, y, iV


def test_telescoped_equals_stepwise(monkeypatch):
    m, X, y, iV = _fit(monkeypatch)
    bp = m._cert_data[0]
    T = len(bp["path"])
    assert T > 0
    XV = X[iV]
    F = m._F_at(XV, bp["path"], list(range(T + 1)))
    cum = np.zeros(len(iV))
    cums = {0: cum.copy()}
    for t, s in enumerate(bp["path"]):
        h = np.clip(s["block"].predict(XV), -s["H"], s["H"])
        cum = cum + s["eta"] * h + F[t + 1] - F[t]
        cums[t + 1] = cum.copy()
    tele = np.cumsum(np.vstack(bp["incV"]), 0)
    for c in geometric_checkpoints(T):
        assert np.allclose(tele[c - 1], cums[c], atol=1e-10)
    assert np.allclose(m._uV0, m.f0_ + F[0])


def test_yV_does_not_change_path(monkeypatch):
    m1, X, y, iV = _fit(monkeypatch)
    def flip(y):
        y = y.copy()
        y[300:] = np.random.default_rng(3).integers(0, 2, 200)
        return y
    m2, *_ = _fit(monkeypatch, flip)
    assert [s["spec"].name() for s in m1.path_] == [s["spec"].name() for s in m2.path_]
    assert np.array_equal([s["eta"] for s in m1.path_], [s["eta"] for s in m2.path_])


def test_probs_and_refit(monkeypatch):
    m, X, y, _ = _fit(monkeypatch)
    p = m.predict_proba(X[:50])
    assert np.allclose(p.sum(1), 1) and (p > 0).all() and (p < 1).all()
    m.refit(X, y)
    q = m.predict_proba(X[:50], refit=True)
    assert np.isfinite(q).all()
