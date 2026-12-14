import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "research_v3/jobs/A1-PARTICIPANT-CS")); sys.path.insert(0, str(ROOT))
import sim_a1 as A


def test_psi_catoni_inequality():
    x = np.linspace(-50, 50, 20001)
    assert np.all(A.psi(x) <= np.log1p(x + x * x / 2) + 1e-12) and np.all(np.diff(A.psi(x)) >= -1e-12)


def test_simulated_estimands_match_design():
    for d in ("reversal", "lognormal", "zipf", "geometric"):
        N, S, dP, dC = A.simulate(d, "nullP", 400, 200, 1)
        assert abs(S.sum() / N.sum() - dP) < .01 and abs((S / N).mean() - dC) < .02


def test_bounds_bracket_plugin():
    rng = np.random.default_rng(0); X = rng.normal(3, 2, (20, 60))
    lo, hi = A.catoni_bounds(X, 4.0, .05, "lower"), A.catoni_bounds(X, 4.0, .05, "upper")
    cm = np.cumsum(X, 1) / np.arange(1, 61)
    assert np.all(lo[:, 10:] <= cm[:, 10:] + 1e-9) and np.all(hi[:, 10:] >= cm[:, 10:] - 1e-9) and np.all(lo <= hi)
    N, S, dP, _ = A.simulate("lognormal", "alt", 20, 60, 2)
    rl, rh = A.ratio_bounds(N, S, A.moments("lognormal")[4], .05)
    r = np.cumsum(S, 1) / np.cumsum(N, 1)
    assert np.all(rl[:, -1] <= r[:, -1] + 1e-9) and np.all(rh[:, -1] >= r[:, -1] - 1e-9)


def test_cap_methods_scale_within_bounds():
    N, S, *_ = A.simulate("reversal", "nullP", 10, 50, 3)
    assert np.all(np.abs(S - .3 * N) <= 100 * 1.3 + 1e-9)
