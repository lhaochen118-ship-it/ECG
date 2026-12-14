import numpy as np
import pytest
from ratio_set_reference import (
    build_hist_ratio_set, robust_lower_gain, robust_z, UncertifiableSupport
)

def test_ratio_bounds_contain_known_piecewise_ratio():
    rs = build_hist_ratio_set([5000, 5000], [2500, 7500], delta=.025)
    w_true = np.array([.5, 1.5])
    assert np.all(rs.w_lo <= w_true)
    assert np.all(w_true <= rs.w_hi)

def test_lower_envelope_uses_correct_endpoint_for_sign():
    rs = build_hist_ratio_set([5000, 5000], [2500, 7500], delta=.025)
    D = np.array([2.0, -3.0]); bins = np.array([0, 1])
    got = robust_lower_gain(D, bins, rs)
    expected = np.array([rs.w_lo[0]*2.0, rs.w_hi[1]*(-3.0)])
    assert np.allclose(got, expected)

def test_support_failure_abstains_not_epsilon_clips():
    with pytest.raises(UncertifiableSupport):
        build_hist_ratio_set([0, 1000], [100, 900], delta=.025)

def test_robust_z_respects_minus_one():
    z = robust_z(np.array([-10.0, 1.0]), gamma=.1, loss_gain_bound=2.0, w_max=5.0)
    assert np.min(z) >= -1.0 - 1e-12
