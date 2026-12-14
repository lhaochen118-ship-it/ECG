import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research_v3/jobs/D-ARD"))
import egc_ard
from ecl.egc import EGC


def _data(n=300, seed=0):
    rng = np.random.default_rng(seed); X = rng.normal(size=(n, 5))
    return X, np.sin(X[:, 0]) + (X[:, 1] > 0) * 1.5 + .3 * rng.normal(size=n)


def test_egcm_b0_equals_egc():
    X, y = _data(); Xq = _data(80, 1)[0]
    a = EGC(random_state=3).fit(X, y); b = egc_ard.EGCM(mem="B0", random_state=3).fit(X, y)
    assert np.array_equal(a.predict(Xq), b.predict(Xq)) and len(a.steps_) == len(b.steps_)


def test_noop_equivalence_and_no_yv_in_memory():
    X, y = _data(); Xq = _data(80, 2)[0]
    m = egc_ard.EGCM(mem="M2", random_state=1, max_steps=0).fit(X, y)
    assert len(m.steps_) == 0 and np.allclose(m.predict(Xq), m.memory_only(Xq))
    # memory depends on S only: changing y_V leaves memory predictions unchanged
    from sklearn.model_selection import train_test_split
    idx = np.arange(len(y)); _, iV = train_test_split(idx, test_size=.4, random_state=1)
    y2 = y.copy(); y2[iV] += 100.0
    m2 = egc_ard.EGCM(mem="M2", random_state=1, max_steps=0).fit(X, y2)
    assert np.array_equal(m.memory_only(Xq), m2.memory_only(Xq))
