"""EGC-TFMc (fixed stock-classifier memory): 0 steps == base on all data; y_V does not move the path;
steps found when the base misses structure; probabilities valid."""
import numpy as np
from sklearn.linear_model import LogisticRegression

import ecl.egc_tfm_clf_offset as mod


def weak_base(Xc, yc):
    """Fake 'TFM': logistic regression on feature 1 only (misses the feature-0 structure)."""
    lr = LogisticRegression().fit(Xc[:, [1]], yc)
    return lambda Xq: lr.decision_function(Xq[:, [1]])


def _data(n=600, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 4))
    y = (rng.random(n) < 1 / (1 + np.exp(-(2.5 * X[:, 0] - X[:, 1])))).astype(float)
    return X, y


def _fit(monkeypatch, y, X, **kw):
    iS, iV = np.arange(360), np.arange(360, len(y))
    monkeypatch.setattr(mod, "train_test_split", lambda X, y, **k: (X[iS], X[iV], y[iS], y[iV]))
    return mod.EGCTFMOffsetClassifier(base_factory=weak_base, random_state=0, max_steps=6,
                                      familiarity=False, **kw).fit(X, y)


def test_zero_steps_equals_base():
    X, y = _data()
    m = mod.EGCTFMOffsetClassifier(base_factory=weak_base, random_state=0, max_steps=0).fit(X, y)
    m.refit(X, y)
    assert len(m.steps_) == 0
    np.testing.assert_allclose(m.decision_function(X[:50], refit=True), weak_base(X, y)(X[:50]), atol=1e-12)


def test_steps_and_probs(monkeypatch):
    X, y = _data()
    m = _fit(monkeypatch, y, X)
    assert len(m.steps_) > 0
    p = m.predict_proba(X[:100])[:, 1]
    assert np.all((p > 0) & (p < 1))
    m.refit(X, y)
    pr = m.predict_proba(X[:100], refit=True)[:, 1]
    assert np.all((pr > 0) & (pr < 1))


def test_yV_does_not_change_path(monkeypatch):
    X, y = _data()
    m1 = _fit(monkeypatch, y, X)
    y2 = y.copy()
    y2[360:] = 1 - y2[360:]
    m2 = _fit(monkeypatch, y2, X)
    a, b = m1._cert_data[0], m2._cert_data[0]
    assert [s["spec"] for s in a["path"]] == [s["spec"] for s in b["path"]]
    for u, v in zip(a["incV"], b["incV"]):
        np.testing.assert_array_equal(u, v)
