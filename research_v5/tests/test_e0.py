"""E0-01..E0-14 — FrozenBaseCRB correctness suite (V5.1 §4.1). Counts follow the registry 'full' column."""
import os
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ecl.evalue import DEFAULT_GRID, MixtureBettingEProcess, log_threshold  # noqa: E402
from ecl.losses import HuberLoss  # noqa: E402
from research_v5.common.core import hash_array, hash_model, make_rng, normalize_gain, cp_upper  # noqa: E402
from research_v5.common.eproc import first_crossing  # noqa: E402
from research_v5.common.splits import check_isolation, split_hsvt  # noqa: E402
from research_v5.track_e.frozen_base_crb import FrozenBaseCRB  # noqa: E402
from research_v5.track_e.sim import (OracleF, f0, fit_lgb_on_H, lgb_base, make_hist_data,  # noqa: E402
                                     make_update_data)

LEVEL = os.environ.get("V5_LEVEL", "full")
N = {"smoke": 0, "screening": 1, "full": 2}[LEVEL]


def reps(smoke, screening, full):
    return (smoke, screening, full)[N]


def case(seed, kind="const", rms=0.5, nH=1000, nS=360, nV=240, oracle=False):
    rng = make_rng(51_000_000, "E", "E0-case", seed)
    if oracle:
        F = OracleF()
    else:
        XH, yH = make_hist_data(rng, nH)
        F = fit_lgb_on_H(XH, yH, rng)
    X, y = make_update_data(rng, kind, rms, nS + nV)
    return F, X[:nS], y[:nS], X[nS:], y[nS:], rng


# E0-01 ---------------------------------------------------------------------------------------------
def test_E0_01_frozen_base():
    for s in range(reps(1, 20, 20)):
        F, XS, yS, XV, yV, _ = case(s)
        h0, p0 = hash_model(F), F.predict(XS)
        m = FrozenBaseCRB(random_state=s).fit_frozen(F, XS, yS, XV, yV)
        assert hash_model(F) == h0 and hash_model(m.base_model_) == h0
        assert np.array_equal(F.predict(XS), p0)


# E0-02 ---------------------------------------------------------------------------------------------
def test_E0_02_split_isolation():
    for s in range(reps(1, 100, 100)):
        rng = make_rng(51_000_000, "E", "E0-02", s)
        n = 1000
        groups = rng.integers(0, 120, n)
        sp = split_hsvt(n, rng, groups=groups)
        assert check_isolation(sp, n, groups)
        times = rng.integers(0, 300, n)
        st = split_hsvt(n, rng, time_order=times)
        assert check_isolation(st, n, times)
        mx = [times[st[k]].max() for k in "HSVT" if len(st[k])]
        mn = [times[st[k]].min() for k in "HSVT" if len(st[k])]
        assert all(mx[i] < mn[i + 1] for i in range(len(mx) - 1))   # earlier H < S < V < T, no time unit split
        sr = split_hsvt(n, rng)
        assert check_isolation(sr, n)


# E0-03 ---------------------------------------------------------------------------------------------
def test_E0_03_zero_patch_identity():
    n_empty = 0
    for s in range(reps(1, 10, 100)):
        F, XS, yS, XV, yV, rng = case(s, kind="none", rms=0.0)
        for m in (FrozenBaseCRB(max_steps=0, random_state=s).fit_frozen(F, XS, yS, XV, yV),
                  FrozenBaseCRB(random_state=s).fit_frozen(F, XS, yS, XV, yV)):
            if m.selected_checkpoint_ == 0:
                n_empty += 1
                Xq = rng.uniform(size=(500, XS.shape[1]))
                assert np.array_equal(m.predict(Xq), F.predict(Xq))
                assert np.array_equal(m.predict(XV), F.predict(XV))
    assert n_empty >= reps(1, 10, 100)


# E0-04 ---------------------------------------------------------------------------------------------
def test_E0_04_v_label_mutation():
    changed_cert = 0
    for s in range(reps(1, 50, 50)):
        F, XS, yS, XV, yV, rng = case(s)
        a = FrozenBaseCRB(random_state=s).fit_frozen(F, XS, yS, XV, yV)
        yp = yV[np.random.default_rng(99 + s).permutation(len(yV))] + np.random.default_rng(s).normal(0, 3, len(yV))
        b = FrozenBaseCRB(random_state=s).fit_frozen(F, XS, yS, XV, yp)
        assert hash_model(a.base_model_) == hash_model(b.base_model_)
        assert a.path_signature() == b.path_signature()
        assert np.array_equal(a.M_by_checkpoint_, b.M_by_checkpoint_)
        changed_cert += int(a.selected_checkpoint_ != b.selected_checkpoint_)
    # certificates are allowed to change (they use y_V); nothing else may


# E0-05 / E0-06 -------------------------------------------------------------------------------------
def _forced(m):
    return [(st["spec"], st["eta"]) for st in m.path_] or None


def test_E0_05_full_learner_crossfit():
    from ecl.candidates import make_block
    checked = 0
    for s in range(reps(1, 20, 100)):
        F, XS, yS, XV, yV, _ = case(s)
        m = FrozenBaseCRB(random_state=s).fit_frozen(F, XS, yS, XV, yV)
        folds = m._folds
        allte = np.sort(np.concatenate([te for _, te in folds]))
        assert np.array_equal(allte, np.arange(len(yS)))                   # OOF rows partition S
        for tr, te in folds:
            assert np.intersect1d(tr, te).size == 0
        if not m.path_:
            continue
        # step-1 fold blocks re-fitted from scratch on S \ I_k only reproduce the stored OOF predictions on I_k
        sp = m.path_[0]["spec"]
        for k, (tr, te) in enumerate(folds):
            r = m.loss_.neg_gradient(yS[tr], F.predict(XS[tr]))
            blk = make_block(sp, len(tr), XS.shape[1], s).fit(XS[tr], r)
            H = float(np.quantile(np.abs(blk.predict(XS[tr])), m.h_quantile)) + 1e-12
            assert np.array_equal(np.clip(blk.predict(XS[te]), -H, H), m.fold_preds_[0][k])
        checked += 1
    assert checked >= 1


def test_E0_06_fold_leakage_sentinel():
    checked = 0
    for s in range(reps(1, 20, 100)):
        F, XS, yS, XV, yV, _ = case(s)
        m = FrozenBaseCRB(random_state=s).fit_frozen(F, XS, yS, XV, yV)
        fp = _forced(m)
        if fp is None:
            continue
        d0 = m.loss_.delta   # Huber delta is an S-wide statistic: hold it fixed to isolate the fold mechanics
        a = _fit_with_delta(FrozenBaseCRB(random_state=s, forced_path=fp), F, XS, yS, XV, yV, d0)
        for k, (tr, te) in enumerate(a._folds):
            yP = yS.copy()
            yP[te] = np.random.default_rng(1000 + s).normal(0, 50, len(te))   # poison held-out fold labels
            b = _fit_with_delta(FrozenBaseCRB(random_state=s, forced_path=fp), F, XS, yP, XV, yV, d0)
            assert len(b.fold_preds_) == len(a.fold_preds_)
            for t in range(len(a.fold_preds_)):
                assert np.array_equal(a.fold_preds_[t][k], b.fold_preds_[t][k])
            assert np.array_equal(a._fold_state[k]["u_te"], b._fold_state[k]["u_te"])
        checked += 1
    assert checked >= 1


def _fit_with_delta(m, F, XS, yS, XV, yV, delta):
    import research_v5.track_e.frozen_base_crb as mod
    orig = mod.HuberLoss.from_targets
    try:
        mod.HuberLoss.from_targets = classmethod(lambda cls, y, c=1.345: cls(delta))
        return m.fit_frozen(F, XS, yS, XV, yV)
    finally:
        mod.HuberLoss.from_targets = orig


# E0-07 ---------------------------------------------------------------------------------------------
def test_E0_07_predictor_certificate_equality():
    done = 0
    for s in range(200):
        F, XS, yS, XV, yV, _ = case(s, nV=reps(100, 1000, 10000))
        m = FrozenBaseCRB(random_state=s).fit_frozen(F, XS, yS, XV, yV)
        if not m.certified_:
            continue
        assert np.array_equal(m.predict(XV), m._cert_pred_V_)          # bit-for-bit
        done += 1
        if done >= 3:
            break
    assert done >= 1


# E0-08 ---------------------------------------------------------------------------------------------
def test_E0_08_huber_lower_bound():
    rng = make_rng(51_000_000, "E", "E0-08", 0)
    n = reps(10_000, 100_000, 1_000_000)
    for delta in (1e-3, 0.5, 1.345, 50.0):
        L = HuberLoss(delta)
        y = rng.standard_t(1, n) * rng.choice([1e-3, 1, 1e3], n)              # extreme y
        u = y + rng.standard_t(1, n) * rng.choice([1e-3, 1, 1e3], n)
        M = rng.choice([1e-6, 0.1, 1, 100, 1e4], n)
        move = np.clip(rng.normal(0, 1, n) * M * 2, -M, M)
        move[: n // 10] = M[: n // 10] * np.sign(rng.normal(size=n // 10))  # boundary moves
        D = L.loss(y, u) - L.loss(y, u + move)
        tol = 1e-9 * (1 + np.abs(L.loss(y, u)))
        assert np.all(D >= -L.diff_bound(M) - tol)


# E0-09 ---------------------------------------------------------------------------------------------
def test_E0_09_z_contract():
    rng = make_rng(51_000_000, "E", "E0-09", 0)
    for gamma in (0.0, 0.01, 0.1, 1.0):
        for B in (1e-6, 0.5, 3.0, 1e4):
            z = normalize_gain(np.array([-B, gamma, 1e6]), gamma, B)
            assert z[0] == pytest.approx(-1.0) and z[1] == pytest.approx(0.0) and z[2] > 0
            D = rng.uniform(-B, 10 * B, 10_000)
            z = normalize_gain(D, gamma, B)
            assert np.all(z >= -1.0) and (B + gamma) > 0
    with pytest.raises(ValueError):
        normalize_gain(np.array([-2.0]), 0.0, 1.0)
    with pytest.raises(ValueError):
        normalize_gain(np.array([0.0]), -1.0, 1.0)


# E0-10 ---------------------------------------------------------------------------------------------
def test_E0_10_eprocess_direct_product():
    rng = make_rng(51_000_000, "E", "E0-10", 0)
    nvec = reps(100, 1000, 10_000)
    Z = np.clip(rng.normal(0.05, 0.4, (nvec, 60)), -1, 5)
    Z[: nvec // 10] = rng.choice([-1.0, 1.0], (nvec // 10, 60))
    lw_class = np.empty(nvec)
    for i in range(nvec):
        p = MixtureBettingEProcess()
        for z in Z[i]:
            p.update(z)
        lw_class[i] = p.log_wealth
    direct = np.log(np.mean(np.prod(1 + DEFAULT_GRID[None, None, :] * Z[:, :, None], axis=1), axis=1))
    assert np.allclose(lw_class, direct, rtol=1e-9, atol=1e-9)
    # vectorised first-crossing helper == class .run()
    for i in range(min(nvec, 2000)):
        ok, n_used, lw = MixtureBettingEProcess().run(Z[i], log_threshold(0.05))
        c, nu, l2 = first_crossing(Z[i:i + 1], 0.05)
        assert ok == bool(c[0]) and n_used == int(nu[0]) and abs(lw - l2[0]) < 1e-9


# E0-11 ---------------------------------------------------------------------------------------------
def test_E0_11_checkpoint_multiplicity():
    from ecl.core import geometric_checkpoints
    rng = make_rng(51_000_000, "E", "E0-11", 0)
    alpha = 0.05
    for T in (1, 2, 4, 8):
        cps = geometric_checkpoints(T)
        lvl = alpha / len(cps)
        assert lvl * len(cps) <= alpha + 1e-15
    npaths, n, T = reps(100, 500, 5000), 400, 8
    cps = geometric_checkpoints(T)
    lvl = alpha / len(cps)
    shared = rng.uniform(-1, 1, (npaths, n))
    any_cross = np.zeros(npaths, bool)
    for j, c in enumerate(cps):                     # correlated null checkpoint streams, E[Z]=0, Z in [-1,1]
        w = 0.3 + 0.1 * j
        Zc = w * shared + (1 - w) * rng.uniform(-1, 1, (npaths, n))
        cr, _, _ = first_crossing(Zc, lvl)
        any_cross |= cr
    k = int(any_cross.sum())
    assert cp_upper(k, npaths) <= 0.06


# E0-12 ---------------------------------------------------------------------------------------------
def test_E0_12_no_cert_fallback():
    for s in range(reps(1, 100, 500)):
        rng = make_rng(51_000_000, "E", "E0-12", s)
        F = OracleF()
        X, y = make_update_data(rng, "none", 0.0, 400)
        XS, XV, yV = X[:240], X[240:], y[240:]
        yS = F.predict(XS)                         # zero residual signal on S: every candidate has mu <= 0
        m = FrozenBaseCRB(random_state=s).fit_frozen(F, XS, yS, XV, yV)
        assert m.path_ == [] and m.selected_checkpoint_ == 0 and not m.certified_
        assert np.array_equal(m.predict(XV), F.predict(XV))


# E0-13 ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("kind", ["constant", "duplicates", "nan_x", "extreme_scale", "nan_y", "inf_x"])
def test_E0_13_adversarial(kind):
    outcomes = []
    for s in range(reps(1, 20, 100)):
        rng = make_rng(51_000_000, "E", "E0-13-" + kind, s)
        F = OracleF()
        X, y = make_update_data(rng, "const", 0.5, 300)
        if kind == "constant":
            X[:, 2] = 7.0
        elif kind == "duplicates":
            X[100:200] = X[:100]
            y[100:200] = y[:100]
        elif kind == "nan_x":
            X[rng.uniform(size=X.shape) < 0.1] = np.nan
            F = _NanSafe()
        elif kind == "extreme_scale":
            X[:, 1] *= 1e12
            F = _NanSafe()
        elif kind == "nan_y":
            y[rng.integers(0, 300, 5)] = np.nan
        elif kind == "inf_x":
            X[rng.integers(0, 300, 5), 0] = np.inf
            F = _NanSafe()
        res = []
        for _ in range(2 if s < 5 else 1):
            m = FrozenBaseCRB(random_state=s).fit_frozen(F, X[:180], y[:180], X[180:], y[180:])
            p = m.predict(X[180:])
            if m.status_ == "ok":
                assert np.all(np.isfinite(p[np.all(np.isfinite(X[180:]), axis=1)])) or kind in ("inf_x",)
            else:
                assert m.status_.startswith("fail_closed") and m.selected_checkpoint_ == 0
                assert np.array_equal(p, F.predict(X[180:]), equal_nan=True)
            res.append((m.status_, m.path_signature()["specs"], hash_array(np.nan_to_num(p))))
        assert all(r == res[0] for r in res)                                       # deterministic
        outcomes.append(res[0][0])
    if kind == "nan_y":
        assert all(o == "fail_closed:nonfinite_y" for o in outcomes)


class _NanSafe:
    """Base that is defined for any X: f0 on finite rows, column-mean imputation otherwise."""

    def predict(self, X):
        X = np.array(X, float)
        X[~np.isfinite(X)] = 0.5
        X[:, 1] = np.clip(X[:, 1], 0, 1)
        return f0(X)


# E0-14 ---------------------------------------------------------------------------------------------
def test_E0_14_refit_not_certified():
    F, XS, yS, XV, yV, rng = case(0)
    m = FrozenBaseCRB(random_state=0).fit_frozen(F, XS, yS, XV, yV)
    before = m.predict(XV)
    h = hash_model(F)
    r = m.refit(np.vstack([XS, XV]), np.concatenate([yS, yV]), lambda: lgb_base(0))
    assert r.certified is False
    assert np.array_equal(m.predict(XV), before) and hash_model(F) == h
    assert m.base_model_ is F
