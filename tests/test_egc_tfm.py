"""EGC-TFM with a cheap NON-LINEAR fake memory (no torch): checks the telescoped certification and prediction
against the step-by-step general formula Delta_t = eta h_t + F(r_{t+1}) - F(r_t) (spec §15.3)."""
import numpy as np

from ecl import memory_tfm
from ecl.core import geometric_checkpoints
from ecl.egc import KernelMemory
from ecl.egc_tfm import EGCTFM


class FakeTFM:
    """F(x; ctx, r) = W(x) tanh(r / s) * s: non-linear in the labels, deterministic, shift-NON-equivariant."""
    linear = False

    def __init__(self, Xc, backend=None, seed=0, **kw):
        self.Xc = np.asarray(Xc, float)
        self.k = KernelMemory(self.Xc, np.zeros(len(self.Xc)), seed=seed, familiarity=False)
        self.calls = self.forwards = 0

    def predict_residual(self, Xq, R):
        R = np.asarray(R, float)
        R = R[:, None] if R.ndim == 1 else R
        self.calls += R.shape[1]
        self.forwards += 1
        return self.k.weights(Xq) @ (2.0 * np.tanh(R / 2.0))


def _fit(monkeypatch, mode="baseline"):
    monkeypatch.setattr(memory_tfm, "TFMMemory", FakeTFM)
    import ecl.egc_tfm as et
    monkeypatch.setattr(et, "TFMMemory", FakeTFM)
    rng = np.random.default_rng(0)
    X = rng.random((500, 4))
    y = 3 * X[:, 0] + np.sin(6 * X[:, 1]) + 0.3 * rng.normal(size=500)
    return EGCTFM(memory="fake", random_state=0, max_steps=12, mode=mode, familiarity=False).fit(X, y), X, y, rng


def _full_cum(m, Xq):
    steps = m.path_
    T = len(steps)
    F = m._F_at(Xq, steps, list(range(T + 1)))
    out, cum = {0: np.zeros(len(Xq))}, np.zeros(len(Xq))
    for t, s in enumerate(steps):
        h = np.clip(s["block"].predict(Xq), -s["H"], s["H"])
        cum = cum + s["eta"] * h + F[t + 1] - F[t]
        out[t + 1] = cum
    return out, F


def test_telescoped_certification_matches_stepwise(monkeypatch):
    m, X, y, _ = _fit(monkeypatch)
    bp = m._cert_data[0]
    T = len(bp["path"])
    assert T >= 2
    XV = m._XV if hasattr(m, "_XV") else None
    cumV = np.cumsum(np.vstack(bp["incV"]), axis=0)
    cumS = np.cumsum(np.vstack(bp["incS"]), axis=0)
    # rebuild V from the split used in fit
    from sklearn.model_selection import train_test_split
    XS, XV, _, _ = train_test_split(X, y, test_size=m.val_frac, random_state=m.random_state)
    fullV, FV = _full_cum(m, XV)
    fullS, _ = _full_cum(m, XS)
    for c in geometric_checkpoints(T):
        np.testing.assert_allclose(cumV[c - 1], fullV[c], atol=1e-10)
        np.testing.assert_allclose(cumS[c - 1], fullS[c], atol=1e-10)
    np.testing.assert_allclose(m._uV0, m.f0_ + FV[0], atol=1e-12)


def test_telescoped_prediction_matches_stepwise(monkeypatch):
    m, X, y, rng = _fit(monkeypatch)
    Xq = rng.random((300, 4))
    full, F = _full_cum(m, Xq)
    c = len(m.steps_)
    M = m.segments_[0][2] if m.segments_ else np.inf
    expect = m.f0_ + F[0] + np.clip(full[c], -M, M)
    np.testing.assert_allclose(m.predict(Xq), expect, atol=1e-10)
    np.testing.assert_allclose(m.predict(Xq, path=True), m.f0_ + F[0] + full[len(m.path_)], atol=1e-10)


def test_cost_is_logarithmic_in_path_length(monkeypatch):
    m, X, y, _ = _fit(monkeypatch)
    T = len(m.path_)
    assert m.memory_.calls == len({0, *geometric_checkpoints(T)})
    assert m.memory_.forwards == 1


def test_validity_inputs_never_see_yV(monkeypatch):
    """Changing y_V must not change the path, proposals or the S-side increments (I1/I2)."""
    m1, X, y, _ = _fit(monkeypatch)
    from sklearn.model_selection import train_test_split
    idx = np.arange(len(y))
    _, iV = train_test_split(idx, test_size=m1.val_frac, random_state=m1.random_state)
    y2 = y.copy()
    y2[iV] = y2[iV][::-1] + 5.0
    m2 = EGCTFM(memory="fake", random_state=0, max_steps=12, familiarity=False).fit(X, y2)
    assert [s["spec"].name() for s in m1.path_] == [s["spec"].name() for s in m2.path_]
    for a, b in zip(m1._cert_data[0]["incS"], m2._cert_data[0]["incS"]):
        np.testing.assert_array_equal(a, b)
