"""E3b-01 — E3 re-run with V drawn from the SAME period as T (fix for the E3 screening red flag, 2026-12-15).

Identical to E3 (experiments/e3_real.py: arms, CRB, retrain/tuned baselines, Huber estimand) except:
  * temporal tasks (bike_sharing_dc hourly, wind_ireland daily): time-ordered H (first 50%) -> S-pool (next 20%) ->
    deployment period D (last 30%). D is cut into contiguous blocks (bike: 24 h, wind: 7 days); blocks are assigned
    at random, half to the V-pool and half to T. V and T are therefore from the same period and exchangeable at the
    block level. S = most recent nS rows of the S-pool (as E3). V = nV rows from randomly ordered V-pool blocks,
    then row-shuffled before certification (the e-process consumes V in that random order).
  * iid / grouped tasks: same split rule as E3 (V and T already exchangeable), fresh seeds.
  * seeds: make_rng(MASTER, 'E', 'E3b-01', seed, level|task|size) -> independent of E3.
"""
from __future__ import annotations

import time

import numpy as np

from research_v5.common.core import MASTER_SEED, hash_array, hash_model, make_rng, peak_mb
from research_v5.common.splits import check_isolation, split_hsvt
from research_v5.experiments.e3_real import (MAX_SHAPE, TASKS, TUNE_GRID, crb_class, fit_es, load_task,
                                             to_numeric)

SIZES = {"smoke": (500,), "screening": (500, 2000, 5000, "full"), "full": (500, 2000, 5000, "full")}
SEEDS = {"smoke": 1, "screening": 5, "full": 10}
BLOCK = {"bike_sharing_dc": 24, "wind_ireland": 7}          # rows per block (time ranks are hourly / daily)


def split_same_period(t, rng, block):
    """Temporal split with V and T drawn from the same deployment period by random block assignment."""
    order = np.argsort(t, kind="stable")
    n = len(order)
    nH, nS = int(round(.5 * n)), int(round(.2 * n))
    H, Sp, D = order[:nH], order[nH:nH + nS], order[nH + nS:]
    blocks = [D[i:i + block] for i in range(0, len(D), block)]
    perm = rng.permutation(len(blocks))
    half = len(blocks) // 2
    Vb = [blocks[i] for i in perm[:half]]
    Tb = [blocks[i] for i in perm[half:]]
    return dict(H=np.sort(H), S=np.sort(Sp), V=np.concatenate(Vb), T=np.sort(np.concatenate(Tb))), Vb


def unit(u):
    t0 = time.time()
    task, size, seed, level = u["task"], u["n_update"], u["seed"], u["level"]
    rng = make_rng(MASTER_SEED, "E", "E3b-01", seed, f"{level}|{task}|{size}")
    X, y, meta = load_task(task)
    Xn = to_numeric(X)
    groups, tord = meta.get("groups"), meta.get("time")
    Vb = None
    if tord is not None:
        sp, Vb = split_same_period(np.asarray(tord), rng, BLOCK[task])
    else:
        sp = split_hsvt(len(y), rng, groups=groups)
    assert check_isolation(sp, len(y), groups)
    H, Sp, Vp, T = sp["H"], sp["S"], sp["V"], sp["T"]
    avail = len(Sp) + len(Vp)
    n = avail if size == "full" else int(size)
    base = dict(job_id="E3b-REAL", test_id="E3b-01", design_id=f"{task}|n={size}", replicate_id=seed, level=level,
                task=task, n_update_req=size, n_available=avail,
                regime=("temporal_same_period" if tord is not None else "grouped" if groups is not None else "iid"))
    if n > avail:
        return dict(base, status="ok", skipped="n_update exceeds available S+V pool")
    if size == "full":                       # amendment A1 (2026-12-15, before full): whole pools, no 20:15 rounding
        nS, nV = len(Sp), len(Vp)
    else:
        nS = int(round(n * 20 / 35))
        nV = n - nS
    if nS > len(Sp) or nV > len(Vp):
        return dict(base, status="ok", skipped="n_update exceeds S or V pool")
    if tord is not None:
        S = Sp[np.argsort(tord[Sp])][-nS:]
        V = np.concatenate([Vb[i] for i in rng.permutation(len(Vb))])[:nV]
        V = V[rng.permutation(len(V))]                       # random consumption order for the e-process
    else:
        S = rng.choice(Sp, nS, replace=False)
        V = rng.choice(Vp, nV, replace=False)
    XH, yH, XS, yS, XV, yV, XT, yT = Xn[H], y[H], Xn[S], y[S], Xn[V], y[V], Xn[T], y[T]
    out = dict(base, n_H=len(H), n_S=nS, n_V=nV, n_T=len(T), data_hash=hash_array(y),
               split_hash=hash_array(np.r_[H, -1, S, -1, V, -1, T]),
               period=None if tord is None else dict(
                   S=[float(tord[S].min()), float(tord[S].max())], V=[float(tord[V].min()), float(tord[V].max())],
                   T=[float(tord[T].min()), float(tord[T].max())]))
    ta = time.time()
    F, _ = fit_es(XH, yH, rng)
    t_F = time.time() - ta
    hF = hash_model(F)
    imp = F.booster_.feature_importance("gain")
    top = [int(j) for j in np.argsort(-imp)[:MAX_SHAPE]] if Xn.shape[1] > MAX_SHAPE else None
    ta = time.time()
    m = crb_class()(alpha=0.05, gamma=0.0, random_state=int(rng.integers(2 ** 31 - 1)))
    m.shape_features = top
    m.fit_frozen(F, XS, yS, XV, yV)
    t_crb = time.time() - ta
    assert hash_model(F) == hF
    L = m.loss_ if hasattr(m, "loss_") else None
    ta = time.time()
    R_HS, _ = fit_es(np.vstack([XH, XS]), np.r_[yH, yS], rng)
    t_hs = time.time() - ta
    ta = time.time()
    R_HSV, _ = fit_es(np.vstack([XH, XS, XV]), np.r_[yH, yS, yV], rng)
    t_hsv = time.time() - ta
    ta = time.time()
    best, best_s, best_cfg = None, np.inf, None
    for cfg in TUNE_GRID:
        mm, sc = fit_es(np.vstack([XH, XS]), np.r_[yH, yS], rng, **cfg)
        if sc < best_s:
            best, best_s, best_cfg = mm, sc, cfg
    t_tune = time.time() - ta
    # ---- sealed T opened only now
    preds = dict(F_frozen=F.predict(XT), CRB_cert=m.predict(XT), CRB_uncert=m.decision_function_uncert(XT)
                 if L is not None else F.predict(XT), LGB_retrain_HS=R_HS.predict(XT),
                 LGB_retrain_HSV=R_HSV.predict(XT), LGB_tuned_HS=best.predict(XT))
    if L is None:
        from ecl.losses import HuberLoss
        L = HuberLoss.from_targets(yS)
    lF = L.loss(yT, preds["F_frozen"])
    arms = {}
    for k, p in preds.items():
        la = L.loss(yT, p)
        arms[k] = dict(huber=float(la.mean()), huber_gain=float((lF - la).mean()),
                       huber_gain_rel=float((lF - la).mean() / lF.mean()),
                       rmse=float(np.sqrt(np.mean((yT - p) ** 2))), mae=float(np.mean(np.abs(yT - p))))
    out.update(arms=arms, crb_status=m.status_, certified=bool(m.certified_),
               selected_checkpoint=int(m.selected_checkpoint_), path_len=int(m.T_),
               selected_specs=[s["spec"].name() for s in m.steps_][:8],
               cert_rows=[dict(c=c["checkpoint"], ok=c["certified"], n_used=c["n_used"]) for c in m.certificate_],
               huber_delta=float(L.delta), tuned_cfg=best_cfg, shape_restricted=top is not None,
               time_s=dict(F=t_F, CRB=t_crb, retrain_HS=t_hs, retrain_HSV=t_hsv, tuned_HS=t_tune),
               status="ok", runtime_s=time.time() - t0, peak_memory_mb=peak_mb())
    return out


def units(level):
    tasks = ["bike_sharing_dc"] if level == "smoke" else TASKS
    return [dict(task=t, n_update=s, seed=r, level=level, test_id="E3b-01", design_id=f"{t}|n={s}", replicate_id=r)
            for t in tasks for s in SIZES[level] for r in range(SEEDS[level])]
