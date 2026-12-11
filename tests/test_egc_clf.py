"""EGCClassifier (J2.6): telescoping of the memory-side increments, I2 (y_V never moves the path),
0-step joint system == memory-only reference, valid probabilities."""
import numpy as np

from ecl.egc_clf import EGCClassifier
from ecl.losses import ClippedLogLoss


def _data(n=500, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 4))
    logit = 2 * X[:, 0] - X[:, 1] + np.sin(2 * X[:, 2])
    y = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(float)
    return X, y


def _fit(X, y, **kw):
    return EGCClassifier(familiarity=False, max_steps=6, random_state=1, **kw).fit(X, y)


def test_telescoping_matches_joint_system():
    X, y = _data()
    m = _fit(X, y)
    bp, yS, yV, uV0 = m._cert_data
    assert len(bp["path"]) > 0
    GS = np.full(len(yS), m.f0_)
    GV = np.zeros(len(yV)) + m.f0_
    XV = None
    for s in bp["path"]:
        GS = GS + s["eta"] * np.clip(s["block"].predict(m._XS), -s["H"], s["H"])
    # V side: sum of increments = sum eta*h(XV) + W_VS [w(yS, G_T) - w(yS, f0)]
    cum = np.sum(np.vstack(bp["incV"]), 0)
    hV = cum - m._WVS @ (m._w(yS, GS) - m._w0)
    joint = uV0 + cum
    assert np.allclose(joint, m.f0_ + hV + m._WVS @ m._w(yS, GS), atol=1e-10)


def test_yV_does_not_change_path(monkeypatch):
    """I2: with S/V fixed, arbitrary changes of y_V leave the proposed path (blocks, eta) unchanged."""
    import ecl.egc_clf as mod
    X, y = _data()
    iS, iV = np.arange(300), np.arange(300, 500)
    monkeypatch.setattr(mod, "train_test_split", lambda X, y, **k: (X[iS], X[iV], y[iS], y[iV]))
    m1 = _fit(X, y)
    y2 = y.copy()
    y2[iV] = np.random.default_rng(5).integers(0, 2, len(iV))
    m2 = _fit(X, y2)
    assert len(m1.path_) > 0
    assert [s["spec"].name() for s in m1.path_] == [s["spec"].name() for s in m2.path_]
    assert np.array_equal([s["eta"] for s in m1.path_], [s["eta"] for s in m2.path_])
    assert np.array_equal(np.vstack(m1._cert_data[0]["incV"]), np.vstack(m2._cert_data[0]["incV"]))


def test_zero_steps_is_memory_only_and_probs_valid():
    X, y = _data(seed=3)
    m = EGCClassifier(familiarity=False, max_steps=0, random_state=0).fit(X, y)
    Xq = np.random.default_rng(9).normal(size=(50, 4))
    p = m.predict_proba(Xq)
    ref = ClippedLogLoss().prob(m.f0_ + m.memory_.weights(Xq) @ m._w0)
    assert np.allclose(p[:, 1], ref) and np.allclose(p.sum(1), 1) and (p > 0).all() and (p < 1).all()
