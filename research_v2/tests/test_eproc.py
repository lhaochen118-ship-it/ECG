"""S0 checks for research_v2/lib/eproc.py (run: python -m pytest -q research_v2/tests)."""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from research_v2.lib import eproc as E
from ecl.evalue import MixtureBettingEProcess


def test_grid_matches_ecl():
    z = np.random.default_rng(0).uniform(-1, 1, 300) * .9 + .05
    lw = E.log_wealth_grid(z[None])[0]
    m = MixtureBettingEProcess()
    ref = [m.update(v) for v in z]
    assert np.allclose(lw, ref, rtol=0, atol=1e-10)


def test_null_calibration():
    rng = np.random.default_rng(1)
    for Z in (rng.uniform(-1, 1, (20000, 200)), rng.choice([-1., 1.], (20000, 200))):
        for k, f in E.METHODS.items():
            r, _ = f(Z)
            assert r.mean() <= .05 + 3 * np.sqrt(.05 * .95 / 20000), (k, r.mean())


def test_power_positive():
    Z = np.clip(np.random.default_rng(2).normal(.2, .3, (2000, 200)), -1, 1)
    for k, f in E.METHODS.items():
        assert f(Z)[0].mean() > (.4 if k == "seqfix" else .9), k  # Hoeffding seqfix is weak by design


def test_predictable():
    """Changing Z_t must not change decisions before t."""
    rng = np.random.default_rng(3); Z = rng.uniform(-.5, 1, (50, 100)); Z2 = Z.copy(); Z2[:, 60:] = -1
    for k, f in E.METHODS.items():
        if k == "seqfix": continue
        r1, s1 = f(Z); r2, s2 = f(Z2)
        early = s1 <= 60
        assert np.all(s2[early] == s1[early]), k
