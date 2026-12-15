import numpy as np
import pytest
from saber_core import (
    cp_interval, build_target_mass_set, robust_mass_min,
    shift_penalty, log_betting_evalue, betting_lower_cs,
    choose_local_scale, support_active, InvalidConfidenceSet
)

def test_cp_interval_edges():
    assert cp_interval(0, 100, .01)[0] == 0.0
    assert cp_interval(100, 100, .01)[1] == 1.0
    lo, hi = cp_interval(50, 100, .01)
    assert lo < .5 < hi

def test_target_mass_set_contains_empirical_vector():
    c = np.array([20, 30, 50])
    Q = build_target_mass_set(c, .025)
    qhat = c / c.sum()
    assert np.all(Q.q_low <= qhat)
    assert np.all(qhat <= Q.q_high)

def test_robust_mass_lp_simple_case():
    val, q = robust_mass_min([-1.0, .2, 1.0], [.1,.1,.1], [.6,.7,.8])
    assert np.isclose(q.sum(), 1.0)
    assert np.all(q >= np.array([.1,.1,.1])-1e-12)
    assert np.all(q <= np.array([.6,.7,.8])+1e-12)
    assert np.isclose(val, np.dot(q, [-1.0,.2,1.0]))
    assert q[0] == pytest.approx(.6)

def test_robust_mass_lp_rejects_empty_set():
    with pytest.raises(InvalidConfidenceSet):
        robust_mass_min([1,2], [.7,.7], [.8,.8])

def test_shift_penalty_zero_and_monotone():
    assert shift_penalty(2.0, 0.0, 10.0) == 0.0
    a = shift_penalty(2.0, .1, 1.0)
    b = shift_penalty(2.0, .2, 1.0)
    assert 0 < a < b

def test_betting_evalue_monotone_in_theta():
    D = np.array([.2,.4,-.1,.3])
    e1 = log_betting_evalue(D, 1.0, -.2, [.1,.3,.6])
    e2 = log_betting_evalue(D, 1.0, .1, [.1,.3,.6])
    assert e1 >= e2

def test_betting_z_contract_at_lower_boundary():
    D = np.array([-1.0,-.5,.2])
    assert np.isfinite(log_betting_evalue(D, 1.0, 0.0, [.1,.5,1.0]))

def test_betting_lower_cs_detects_strong_positive_mean():
    D = np.full(80, .5)
    lower = betting_lower_cs(D, 1.0, .05)
    assert lower > 0.0
    assert lower <= .5 + 1e-10

def test_empty_stream_returns_lower_support():
    assert betting_lower_cs([], 1.0, .05) == -1.0

def test_local_scale_selects_best_robust_lower_bound():
    a, score = choose_local_scale(
        [0,.25,.5,1], [0,-.1,.15,.19], [0,.02,.04,.1]
    )
    assert a == .5
    assert score == pytest.approx(.11)

def test_local_scale_falls_back_to_zero_when_all_patch_scales_bad():
    a, score = choose_local_scale(
        [0,.25,.5], [0,-.1,-.2], [0,.01,.02]
    )
    assert a == 0.0
    assert score == 0.0

def test_support_gate():
    assert support_active(.2, 100, .05, 30)
    assert not support_active(.001, 100, .05, 30)
    assert not support_active(.2, 10, .05, 30)
