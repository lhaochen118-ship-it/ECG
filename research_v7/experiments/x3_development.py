"""X3 — V7 development replay on the eight V5 DEVELOPMENT tasks (same designs, seeds, splits, F and SABER plan as V6 W3:
the rng stream is research_v6.common.core.make_rng(test_id, seed, "full|design|task") consumed in the same order up to
the plan). Never called confirmation.

Per unit:
  SABER-X (expectile, Gamma_j = exp(L_w h_j)) for L_w in {0,.25,.5,1}; Gamma* on the registered grid; V6 SABER (L_w=.25)
  reference. Candidates built on H+S only: saber_global (F + G), retrain_HS, recent_only_S, recency_weighted_HS (temporal).
  CMM variants: betting (PRIMARY), prpl, cv, ttest (reference), probe (E3 only: 100 labelled rows drawn from U_T^mass,
  removed from nothing — their X stay in the mass counts; labels used only by the probe CS).
  T_eval labels are opened last: gain of every arm = mean Huber(F) - mean Huber(arm) on T_eval (delta = plan delta).
"""
from __future__ import annotations

import time

import numpy as np

from research_v5.common.splits import check_isolation
from research_v5.experiments.e3_real import MAX_SHAPE, _lgb, fit_es, load_task, to_numeric
from research_v6.common.core import make_rng as v6_rng
from research_v6.experiments.w3_development import NONTEMP, TEMPORAL, make_split
from research_v6.saber import pipeline as P
from research_v6.saber.certificate import certify
from research_v6.saber.local_patch import apply_local_patch, huber
from research_v7.saberx.certificate_x import certify_x, gamma_star
from research_v7.saberx.cmm import clip_cand, cmm

SEEDS = {"smoke": 1, "full": 10}
LW_CURVE, LW_PRIMARY = (0.0, 0.25, 0.5, 1.0), 0.25
GSTAR_GRID = (1.0, 1.25, 1.5, 2.0, 3.0, 5.0, 10.0, 25.0)
N_PROBE = 100


def units(level):
    if level == "smoke":
        plan = [("R3-01", "E3", "bike_sharing_dc"), ("R3-02", "E3b", "wind_ireland"), ("R3-03", "IID", "moneyball")]
    else:
        plan = ([("R3-01", "E3", t) for t in TEMPORAL] + [("R3-02", "E3b", t) for t in TEMPORAL]
                + [("R3-03", "IID", t) for t in NONTEMP])
    return [dict(test_id=tid, design=des, task=task, seed=s, unit_id=f"{des}|{task}|{s}", level=level,
                 cost={"qsar_tid_11": 5, "diamonds": 3, "bike_sharing_dc": 3, "california_housing": 3}.get(task, 1))
            for tid, des, task in plan for s in range(SEEDS[level])]


def unit(u):
    t0 = time.time()
    task, des, seed = u["task"], u["design"], u["seed"]
    import lightgbm as lgb
    rng = v6_rng(u["test_id"], seed, f"full|{des}|{task}")
    X, y, meta = load_task(task)
    Xn = to_numeric(X)
    sp = make_split(task, des, rng, Xn, y, meta)
    assert check_isolation(sp, None, meta.get("groups"))
    H, S, V, M, TE = sp["H"], sp["S"], sp["V"], sp["M"], sp["TE"]
    XH, yH, XS, yS, XV, yV, XM, XT, yT = Xn[H], y[H], Xn[S], y[S], Xn[V], y[V], Xn[M], Xn[TE], y[TE]
    F, _ = fit_es(XH, yH, rng)
    imp = F.booster_.feature_importance("gain")
    top = [int(j) for j in np.argsort(-imp)[:MAX_SHAPE]] if Xn.shape[1] > MAX_SHAPE else None
    plan = P.build(F, XS, XS, yS, seed=int(rng.integers(2 ** 31 - 1)), shape_features=top)
    d, J = plan["huber_delta"], plan["partition"].J
    bV, bM, bT = plan["assign"](XV), plan["assign"](XM), plan["assign"](XT)
    mass = np.bincount(bM, minlength=J)
    FV, GV, FT, GT = F.predict(XV), plan["builder"].G(XV), F.predict(XT), plan["builder"].G(XT)
    lossF_T = huber(yT, FT, d)
    base = float(lossF_T.mean())

    def gain(pred):
        return float(np.mean(lossF_T - huber(yT, pred, d)))

    out = dict(u, n_H=len(H), n_S=len(S), n_V=len(V), n_M=len(M), n_TE=len(TE), huber_delta=d, base_loss=base,
               active=plan["active"].tolist(), h=[float(x) for x in plan["h"]])
    # ---------------- SABER-X curve, Gamma*, V6 reference
    hx = np.where(np.isfinite(plan["h"]), plan["h"], np.inf)
    sx = {}
    for Lw in LW_CURVE:
        G = np.where(np.isfinite(hx), np.exp(Lw * np.where(np.isfinite(hx), hx, 0.0)), np.inf)
        c = certify_x(yV, FV, GV, bV, plan["active"], plan["caps"], d, mass, G)
        a = np.asarray(c["a"], float) if c.get("deploy") else np.zeros(J)
        sx[str(Lw)] = dict(state=c["state"], deploy=bool(c.get("deploy")), LCB=c.get("LCB"), a=a.tolist(),
                           l=np.asarray(c.get("l", np.zeros(J))).tolist(),
                           gain_T=gain(apply_local_patch(FT, GT, bT, a, plan["caps"])))
    out["saberx"] = sx
    out["gamma_star"] = gamma_star(yV, FV, GV, bV, plan["active"], plan["caps"], d, mass, GSTAR_GRID)
    c6 = certify(yV, FV, GV, bV, plan["active"], plan["caps"], d, mass, LW_PRIMARY, plan["h"])
    out["saber_v6_state"] = c6["state"]
    # ---------------- candidates (H+S only; V never used)
    cands = {"saber_global": lambda Z: F.predict(Z) + plan["builder"].G(Z)}
    R_HS, _ = fit_es(np.vstack([XH, XS]), np.r_[yH, yS], rng)
    R_S, _ = fit_es(XS, yS, rng)
    cands["retrain_HS"], cands["recent_only_S"] = R_HS.predict, R_S.predict
    if des != "IID":
        t_all = np.asarray(meta["time"], float)
        tau = max(float(t_all[S].max() - t_all[S].min()), 1.0)
        idx = np.r_[H, S]
        w = 0.5 ** ((t_all[idx].max() - t_all[idx]) / tau)
        perm = rng.permutation(len(idx))
        k = max(1, int(.15 * len(idx)))
        va, tr = perm[:k], perm[k:]
        m = _lgb(int(rng.integers(2 ** 31 - 1)))
        m.fit(Xn[idx][tr], y[idx][tr], sample_weight=w[tr], eval_X=(Xn[idx][va],), eval_y=(y[idx][va],),
              eval_sample_weight=[w[va]], callbacks=[lgb.early_stopping(100, verbose=False)])
        cands["recency_weighted_HS"] = m.predict
    probe = None
    if des == "E3":
        pi = rng.permutation(len(M))[:N_PROBE]
        probe = (XM[pi], y[M][pi])
    res = cmm(cands, F, yV, XV, XS, XM, d, probe=probe)
    FS = F.predict(XS)
    cg = {}
    for nm, f in cands.items():
        Mc = res["cands"][nm]["M"]
        cg[nm] = gain(clip_cand(FT, f(XT), Mc))
        res["cands"][nm]["gain_T"] = cg[nm]
        res["cands"][nm]["gain_T_unclipped"] = gain(f(XT))
    out["cands"] = res["cands"]
    out["cmm"] = {v: dict(selected=res[v], gain_T=cg.get(res[v], 0.0))
                  for v in ("betting", "prpl", "cv", "ttest", "probe") if v in res}
    out["oracle_gain_T"] = max(0.0, max(cg.values()))
    out["time_s"] = time.time() - t0
    _ = FS
    return out
