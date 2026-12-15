"""S0-01..S0-07 — finite-bin ratio confidence set and robust certificate contracts (V5.1 §6.2)."""
import os
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import beta

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from research_v5.common.core import cp_lower, hash_array, make_rng  # noqa: E402
from research_v5.track_s.ratio_set import (UncertifiableSupport, build_hist_ratio_set, check_error_budget,  # noqa
                                           cp_interval, robust_certify, robust_lower_gain, robust_z)

LEVEL = os.environ.get("V5_LEVEL", "full")
N = {"smoke": 0, "screening": 1, "full": 2}[LEVEL]


def reps(a, b, c):
    return (a, b, c)[N]


def test_S0_01_cp_edges():
    lo, hi = cp_interval(0, 50, 0.01)
    assert lo == 0.0 and 0 < hi < 1 and hi == pytest.approx(1 - 0.01 ** (1 / 50))
    lo, hi = cp_interval(50, 50, 0.01)
    assert hi == 1.0 and lo == pytest.approx(0.01 ** (1 / 50))
    lo, hi = cp_interval(20, 50, 0.01)
    assert 0 < lo < 0.4 < hi < 1
    for bad in [(-1, 5, .1), (6, 5, .1), (1, 0, .1), (1, 5, 0.0), (1, 5, 0.5)]:
        with pytest.raises(ValueError):
            cp_interval(*bad)
    rng = make_rng(51_000_000, "S", "S0-01", 0)
    for _ in range(reps(100, 1000, 10_000)):
        n = int(rng.integers(1, 5000))
        k = int(rng.integers(0, n + 1))
        t = float(rng.uniform(1e-5, 0.2))
        lo, hi = cp_interval(k, n, t)
        assert 0 <= lo <= k / n <= hi <= 1
        if k < n:
            lo2, hi2 = cp_interval(k + 1, n, t)
            assert lo2 >= lo and hi2 >= hi                   # monotone in k
        lo3, hi3 = cp_interval(k, n, t / 2)
        assert lo3 <= lo and hi3 >= hi                       # wider at smaller tail
        if 0 < k < n:
            assert beta.cdf(lo, k, n - k + 1) == pytest.approx(t, rel=1e-6, abs=1e-12)


def _sim_cov(rng, p, q, n):
    src = rng.multinomial(n, p)
    tgt = rng.multinomial(n, q)
    return src, tgt


def test_S0_02_simultaneous_coverage():
    delta = 0.025
    R = reps(100, 1000, 5000)
    for J, n in ((2, 2000), (4, 2000), (8, 10_000)):
        p = np.full(J, 1.0 / J)
        w = np.linspace(0.4, 1.6, J)
        q = p * w / np.sum(p * w)
        wt = q / p
        cov = 0
        for r in range(R):
            rng = make_rng(51_000_000, "S", f"S0-02-J{J}", r)
            rs = build_hist_ratio_set(*_sim_cov(rng, p, q, n), delta=delta)
            cov += int(np.all(rs.w_lo <= wt) and np.all(wt <= rs.w_hi))
        assert cp_lower(cov, R) >= 1 - delta - 0.01, (J, cov, R)


def test_S0_03_pointwise_lower_envelope():
    rng = make_rng(51_000_000, "S", "S0-03", 0)
    p, q = np.array([.2, .3, .5]), np.array([.4, .4, .2])
    wt = q / p
    n_checked = 0
    target = reps(100, 10_000, 100_000)
    while n_checked < target:
        rs = build_hist_ratio_set(*_sim_cov(rng, p, q, 3000), delta=0.025)
        if not (np.all(rs.w_lo <= wt) and np.all(wt <= rs.w_hi)):
            continue
        m = 10_000
        D = rng.uniform(-1, 1, m)
        b = rng.integers(0, 3, m)
        Dl = robust_lower_gain(D, b, rs)
        assert np.all(Dl <= wt[b] * D + 1e-12)
        # it is the exact infimum over the rectangle: attained at an endpoint
        assert np.allclose(Dl, np.minimum(rs.w_lo[b] * D, rs.w_hi[b] * D))
        n_checked += m


def test_S0_04_robust_z_lower_bound():
    rs = build_hist_ratio_set([900, 100], [500, 500], delta=0.025)
    Dl = robust_lower_gain(np.array([-1.0]), np.array([1]), rs)
    z = robust_z(Dl, 0.0, 1.0, rs.w_max)
    assert z[0] >= -1.0 - 1e-12 and z[0] == pytest.approx(-1.0)        # D=-B at the bin attaining W_max
    rng = make_rng(51_000_000, "S", "S0-04", 0)
    n = reps(1000, 100_000, 1_000_000)
    for gamma in (0.0, 0.05):
        D = rng.uniform(-1, 1, n)
        b = rng.integers(0, 2, n)
        z = robust_z(robust_lower_gain(D, b, rs), gamma, 1.0, rs.w_max)
        assert np.all(z >= -1.0)


def test_S0_05_uv_independence():
    from research_v5.track_s.sim import ShiftDesign, replicate
    des = ShiftDesign.make(J=4, ratio=2.0, target_gain=0.0)
    for s in range(reps(1, 100, 1000)):
        a = replicate(des, make_rng(51_000_000, "S", "S0-05", s), n_U=2000, n_V=500, n_T=100, alpha=.025,
                      delta=.025, keep_W=True)
        b = replicate(des, make_rng(51_000_000, "S", "S0-05", s), n_U=2000, n_V=500, n_T=100, alpha=.025,
                      delta=.025, keep_W=True, mutate_V_labels=True)
        assert a["W_hash"] == b["W_hash"] and a["w_max"] == b["w_max"]


def test_S0_06_support_violation():
    rng = make_rng(51_000_000, "S", "S0-06", 0)
    for s in range(reps(20, 100, 1000)):
        J = int(rng.integers(2, 9))
        src = rng.integers(50, 500, J)
        src[rng.integers(0, J)] = 0                         # q > 0 where p = 0 (support violation)
        tgt = rng.integers(1, 500, J)
        with pytest.raises(UncertifiableSupport):
            build_hist_ratio_set(src, tgt, delta=0.025)
        D = rng.uniform(-1, 1, 100)
        out = robust_certify(D, rng.integers(0, J, 100), src, tgt)
        assert out["status"] == "ABSTAIN_UNBOUNDED_RATIO" and out["certified"] is False


def test_S0_07_alpha_delta_accounting():
    check_error_budget(0.025, 0.025, 0.05)
    with pytest.raises(ValueError):
        check_error_budget(0.03, 0.025, 0.05)
    with pytest.raises(ValueError):
        check_error_budget(0.0, 0.025, 0.05)
    with pytest.raises(ValueError):
        robust_certify(np.zeros(5), np.zeros(5, int), [10, 10], [10, 10], alpha=0.04, delta=0.025)
    rng = make_rng(51_000_000, "S", "S0-07", 0)
    for _ in range(1000):
        a, d = rng.uniform(1e-4, 0.06, 2)
        if a + d <= 0.05:
            check_error_budget(a, d, 0.05)
        else:
            with pytest.raises(ValueError):
                check_error_budget(a, d, 0.05)
