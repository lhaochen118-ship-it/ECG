"""S2-01 — real source/target pairs for shift-robust target-risk certification (V5.1 §6.4). Development tasks only.

Pairs (bins pre-declared from covariates only):
  diamonds_carat   — covariate-selection pair: each row goes to source w.p. a_b, to target w.p. c_b (exclusive),
                     b = carat bin (edges .4/.7/1.04).  P_T(Y|X) = P_S(Y|X) and the ratio is exactly piecewise
                     constant on the bins BY CONSTRUCTION (theorem assumptions hold).
  california_income — same construction on medianIncome bins (edges 2.56/3.53/4.74).
  bike_year        — natural pair: source = first half of the time order (~2011), target = second half (~2012); bins = season. Covariate shift is
                     doubtful (demand trend): assumption only assumed -> stress / illustration.
  wind_decade      — natural pair: first vs second half of the time order (~1961-69 vs ~1970-78); bins = quarter. Assumption doubtful.
Source pool -> H 50 / S 20 / V 15 / U_S 15 (labels dropped); target pool -> U_T 50 (labels dropped) / T_T 50 (sealed).
F = LightGBM on source H; ONE patch from S (S-selected FrozenBaseCRB path, S-only clip M); D = Huber(F)-Huber(F+patch)
with delta from y_S, normalised by B = delta*M (B_S = 1). W from U_S/U_T bin counts only.
"""
from __future__ import annotations

import time

import numpy as np

from research_v5.common.core import MASTER_SEED, hash_array, hash_model, make_rng, peak_mb
from research_v5.common.eproc import first_crossing
from research_v5.experiments.e3_real import MAX_SHAPE, fit_es, load_task, to_numeric
from research_v5.experiments.p2_real import patch_from_S
from research_v5.track_s.ratio_set import (UncertifiableSupport, build_hist_ratio_set, check_error_budget,
                                           robust_lower_gain, robust_z)

ALPHA, DELTA, GAMMA = 0.025, 0.025, 0.0
A_SRC = np.array([0.6, 0.45, 0.3, 0.15])        # selection probabilities per bin (source / target), exclusive
C_TGT = np.array([0.15, 0.3, 0.45, 0.6])
PAIRS = ("diamonds_carat", "california_income", "bike_year", "wind_decade")
SEEDS = {"smoke": 1, "screening": 3, "full": 10}


def build_pair(pair, rng):
    if pair in ("diamonds_carat", "california_income"):
        task, col, edges = (("diamonds", "carat", [0.4, 0.7, 1.04]) if pair == "diamonds_carat"
                            else ("california_housing", "medianIncome", [2.5634, 3.5348, 4.74325]))
        X, y, meta = load_task(task)
        b = np.digitize(X[col].to_numpy(float), edges)
        u = rng.uniform(size=len(y))
        src = u < A_SRC[b]
        tgt = u >= 1 - C_TGT[b]
        w_true = (C_TGT / C_TGT[b].sum() * len(y)) / (A_SRC / A_SRC[b].sum() * len(y))   # q_j/p_j up to bin mass
        # exact bin ratio: q_j/p_j = (C_j / sum_i C_b(i)) / (A_j / sum_i A_b(i))
        return X, y, b, src, tgt, w_true, "selection_on_X (assumption holds by construction)"
    if pair in ("bike_year", "wind_decade"):
        X, y, meta = load_task("bike_sharing_dc" if pair == "bike_year" else "wind_ireland")
        t = meta["time"]                                   # time rank; source = first half, target = second half
        src, tgt = t < np.median(t), t >= np.median(t)
        if pair == "bike_year":
            b = np.array([{"spring": 0, "summer": 1, "fall": 2, "winter": 3}[s] for s in X["season"].astype(str)])
        else:
            b = ((X["month"].to_numpy(float).astype(int) - 1) // 3).astype(int)
        return X, y, b, src, tgt, None, "natural temporal pair (covariate shift assumed, doubtful)"
    raise ValueError(pair)


def unit(u):
    t0 = time.time()
    pair, seed, level = u["pair"], u["seed"], u["level"]
    check_error_budget(ALPHA, DELTA, 0.05)
    rng = make_rng(MASTER_SEED, "S", "S2-01", seed, f"{level}|{pair}")
    X, y, b, src, tgt, w_true, plaus = build_pair(pair, rng)
    Xn = to_numeric(X)
    J = int(b.max()) + 1
    si = rng.permutation(np.flatnonzero(src))
    ti = rng.permutation(np.flatnonzero(tgt))
    n = len(si)
    H, S, V, US = si[: n // 2], si[n // 2: int(n * .7)], si[int(n * .7): int(n * .85)], si[int(n * .85):]
    UT, TT = ti[: len(ti) // 2], ti[len(ti) // 2:]
    out = dict(job_id="S2-REAL", test_id="S2-01", design_id=pair, replicate_id=seed, level=level, pair=pair,
               plausibility=plaus, J=J, n_H=len(H), n_S=len(S), n_V=len(V), n_U_S=len(US), n_U_T=len(UT),
               n_T_T=len(TT), data_hash=hash_array(y), alpha=ALPHA, delta_ratio=DELTA)
    F, _ = fit_es(Xn[H], y[H], rng)
    hF = hash_model(F)
    imp = F.booster_.feature_importance("gain")
    top = [int(j) for j in np.argsort(-imp)[:MAX_SHAPE]] if Xn.shape[1] > MAX_SHAPE else None
    m, pm = patch_from_S(F, Xn[S], y[S], Xn[V], rng, top)
    assert hash_model(F) == hF
    if pm is None:
        return dict(out, status="ok", decision="NO_PATCH_FROM_S", robust_cert=False, runtime_s=time.time() - t0)
    patch, M = pm
    L = m.loss_
    B = L.delta * M
    # ---- ratio set from unlabeled bin counts only
    sc = np.bincount(b[US], minlength=J)
    tc = np.bincount(b[UT], minlength=J)
    fV = F.predict(Xn[V])
    D = (L.loss(y[V], fV) - L.loss(y[V], fV + patch(Xn[V]))) / B
    try:
        rs = build_hist_ratio_set(sc, tc, DELTA)
        z = robust_z(robust_lower_gain(D, b[V], rs), GAMMA, 1.0, rs.w_max)
        c, nu, _ = first_crossing(z[None, :], ALPHA)
        rob = dict(robust_status="CERTIFIED" if c[0] else "NOT_CERTIFIED", robust_cert=bool(c[0]),
                   robust_n_used=int(nu[0]), w_lo=rs.w_lo.tolist(), w_hi=rs.w_hi.tolist(), w_max=rs.w_max,
                   p_lo=rs.p_lo.tolist(), p_hi=rs.p_hi.tolist(), q_lo=rs.q_lo.tolist(), q_hi=rs.q_hi.tolist())
        if w_true is not None:
            rob["covered"] = bool(np.all(rs.w_lo <= w_true) and np.all(w_true <= rs.w_hi))
    except UncertifiableSupport:
        rob = dict(robust_status="ABSTAIN_UNBOUNDED_RATIO", robust_cert=False, w_max=None)
    unw = bool(first_crossing(np.maximum(D, -1)[None, :], 0.05)[0][0])
    plug = None
    if np.all(sc > 0):
        wh = (tc / tc.sum()) / (sc / sc.sum())
        plug = bool(first_crossing(((wh[b[V]] * D) / wh.max())[None, :], 0.05)[0][0])
    orc = None
    if w_true is not None:
        orc = bool(first_crossing(((w_true[b[V]] * D) / w_true.max())[None, :], 0.05)[0][0])
    # ---- sealed target test opened only now
    fT = F.predict(Xn[TT])
    lF = L.loss(y[TT], fT)
    dT = lF - L.loss(y[TT], fT + patch(Xn[TT]))
    out.update(rob, status="ok", decision=rob["robust_status"], unweighted_cert=unw, plugin_cert=plug,
               oracle_cert=orc, src_counts=sc.tolist(), tgt_counts=tc.tolist(),
               w_true=None if w_true is None else w_true.tolist(), M=M, B=B, path_len=int(m.T_),
               V_mean_Dnorm=float(D.mean()), target_gain_norm=float(dT.mean() / B),
               target_gain_rel=float(dT.mean() / lF.mean()), source_V_gain_rel=float((D * B).mean() /
                                                                                   L.loss(y[V], fV).mean()),
               false_cert_T=bool(rob["robust_cert"] and dT.mean() <= GAMMA),
               runtime_s=time.time() - t0, peak_memory_mb=peak_mb())
    return out


def units(level):
    pairs = PAIRS[:1] if level == "smoke" else PAIRS
    return [dict(pair=p, seed=r, level=level, test_id="S2-01", design_id=p, replicate_id=r)
            for p in pairs for r in range(SEEDS[level])]
