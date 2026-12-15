"""W3 — R3-01..R3-06 on the eight V5 DEVELOPMENT tasks (never called confirmation).

Unit = (design in {E3, E3b, IID}, task, seed). Data roles per unit:
  H (F only) | S-pool (= S labels; its X also = U_S^design) | V (labels only for the SABER CS / V-using baselines)
  | T split into U_T^mass (covariates only) and T_eval (labels sealed until every predictor is frozen).
  E3   (R3-01): temporal, time-ordered H 50 / S 20 / V 15 / T 15 (V before T: E3 support mismatch replay).
  E3b  (R3-02): temporal, H 50 / S 20 / deployment 30% cut into blocks (bike 24 h, wind 7 d), blocks -> V or T at random.
  IID  (R3-03): split_hsvt (whole groups for grouped tasks).
  T -> U_T^mass / T_eval: random half of T blocks (temporal) / groups / rows.
R3-04 (fair retraining), R3-05 (L_w curve), R3-06 (leakage audit) are computed inside the same units.
"""
from __future__ import annotations

import time

import numpy as np

from research_v5.common.splits import check_isolation, split_hsvt
from research_v5.experiments.e3_real import MAX_SHAPE, TUNE_GRID, crb_class, fit_es, load_task, to_numeric
from research_v5.common.eproc import first_crossing
from research_v5.track_s.ratio_set import UncertifiableSupport, build_hist_ratio_set, robust_lower_gain, robust_z
from research_v6.common.core import hash_array, hash_model, make_rng, peak_mb
from research_v6.saber import pipeline as P
from research_v6.saber.certificate import certify
from research_v6.saber.local_patch import apply_local_patch, huber

TEMPORAL = {"bike_sharing_dc": 24, "wind_ireland": 7}
NONTEMP = ["moneyball", "diamonds", "house_prices_ames", "employee_salaries", "qsar_tid_11", "california_housing"]
SEEDS = {"smoke": 1, "screening": 5, "full": 10}
LW_PRIMARY, LW_CURVE = 0.25, (0.0, 0.25, 0.5, 1.0)
ALPHA, DELTA, BUDGET = 0.025, 0.025, 0.05
GRID = (0.0, 0.25, 0.5, 0.75, 1.0)
CHI2_95 = 3.841458820694124


def units(level):
    out = []
    S = SEEDS[level]
    if level == "smoke":
        plan = [("R3-01", "E3", "bike_sharing_dc"), ("R3-02", "E3b", "bike_sharing_dc"), ("R3-03", "IID", "moneyball")]
    else:
        plan = ([("R3-01", "E3", t) for t in TEMPORAL] + [("R3-02", "E3b", t) for t in TEMPORAL]
                + [("R3-03", "IID", t) for t in NONTEMP])
    for tid, des, task in plan:
        for s in range(S):
            out.append(dict(test_id=tid, design=des, task=task, seed=s, unit_id=f"{des}|{task}|{s}", level=level,
                            cost={"qsar_tid_11": 5, "diamonds": 3, "bike_sharing_dc": 3,
                                  "california_housing": 3}.get(task, 1)))
    return out


# ---------------------------------------------------------------- splits
def _blocks(idx, size):
    idx = np.asarray(idx)
    return [idx[i:i + size] for i in range(0, len(idx), size)]


def make_split(task, design, rng, X, y, meta):
    tord, groups = meta.get("time"), meta.get("groups")
    if design in ("E3", "E3b"):
        t = np.asarray(tord)
        order = np.argsort(t, kind="stable")
        n = len(order)
        nH, nS = int(round(.5 * n)), int(round(.2 * n))
        H, Sp, Dp = order[:nH], order[nH:nH + nS], order[nH + nS:]
        blk = TEMPORAL[task]
        if design == "E3":
            nV = int(round(.15 * n))
            V, T = Dp[:nV], Dp[nV:]
            Tb = _blocks(T, blk)
        else:
            bl = _blocks(Dp, blk)
            perm = rng.permutation(len(bl))
            half = len(bl) // 2
            V = np.concatenate([bl[i] for i in perm[:half]])
            Tb = [bl[i] for i in perm[half:]]
        p2 = rng.permutation(len(Tb))
        h2 = len(Tb) // 2
        M = np.concatenate([Tb[i] for i in p2[:h2]])
        TE = np.concatenate([Tb[i] for i in p2[h2:]])
        V = V[rng.permutation(len(V))]                 # random consumption order (iid-within-period assumption)
    else:
        sp = split_hsvt(len(y), rng, groups=groups)
        H, Sp, V, T = sp["H"], sp["S"], sp["V"], sp["T"]
        if groups is not None:
            g = np.asarray(groups)
            ug = np.unique(g[T])
            ug = ug[rng.permutation(len(ug))]
            mg = set(ug[: len(ug) // 2].tolist())
            inM = np.array([x in mg for x in g[T]])
            M, TE = T[inM], T[~inM]
        else:
            T = T[rng.permutation(len(T))]
            M, TE = T[: len(T) // 2], T[len(T) // 2:]
        V = V[rng.permutation(len(V))]
    split = dict(H=np.sort(H), S=np.sort(Sp), V=V, M=np.sort(M), TE=np.sort(TE))
    return split


# ---------------------------------------------------------------- baselines
def scorestop(F, XS, yS, XV, yV, delta, seed):
    """ScoreStop (Hines & Hines 2026) on the update: LightGBM Huber boosting from init F(X_S) on S; before adding tree m
    test H0 (current f is the risk minimiser along h_m) on V with T = n E[h r]^2 / E[h^2 r^2], r = clip(y - f, ±delta);
    stop at the first m with T <= chi2_1(.95). Asymptotic, no certificate."""
    import lightgbm as lgb
    m = lgb.LGBMRegressor(n_estimators=500, learning_rate=0.05, num_leaves=31, min_child_samples=20,
                          objective="huber", alpha=float(delta), n_jobs=1, deterministic=True, force_row_wise=True,
                          random_state=seed, verbose=-1)
    m.fit(XS, yS, init_score=F.predict(XS))
    fV = F.predict(XV).copy()
    stop = 0
    for it in range(m.booster_.num_trees()):
        h = m.booster_.predict(XV, start_iteration=it, num_iteration=1, raw_score=True)
        r = np.clip(yV - fV, -delta, delta)
        s = h * r
        den = float(np.mean(s ** 2))
        T = len(s) * float(np.mean(s)) ** 2 / den if den > 0 else 0.0
        if T <= CHI2_95:
            break
        fV = fV + h
        stop = it + 1
    return m, stop


def scorestop_predict(F, m, stop, X):
    if stop == 0:
        return F.predict(X)
    return F.predict(X) + m.booster_.predict(X, num_iteration=stop, raw_score=True)


def global_patch_tests(plan, XV, yV, design_counts, mass_counts, bV):
    """S_pointwise (V5 S) and WLTT / LTT-global on the GLOBAL clipped patch F + a clip(G, ±M_g)."""
    F, Gb = plan["F"], plan["builder"]
    d = plan["huber_delta"]
    GS = Gb.G_S_ if hasattr(Gb, "G_S_") else None
    Mg = plan["M_global"]
    FV, GV = F.predict(XV), Gb.G(XV)
    out = {}
    if Mg <= 0:
        return dict(sp=False, sp_status="NO_PATCH", wltt_a=0.0, ltt_a=0.0)
    B = d * Mg

    def Dg(a):
        return huber(yV, FV, d) - huber(yV, FV + a * np.clip(GV, -Mg, Mg), d)
    try:
        rs = build_hist_ratio_set(design_counts, mass_counts, DELTA)
        z = robust_z(robust_lower_gain(Dg(1.0), bV, rs), 0.0, B, rs.w_max)
        out["sp"] = bool(first_crossing(z[None, :], ALPHA)[0][0])
        out["sp_status"], out["sp_wmax"] = "ok", rs.w_max
    except UncertifiableSupport:
        out["sp"], out["sp_status"], out["sp_wmax"] = False, "ABSTAIN_UNBOUNDED_RATIO", None
    src, tgt = np.asarray(design_counts, float), np.asarray(mass_counts, float)
    if np.any((src == 0) & (tgt > 0)):
        out["wltt_a"], out["wltt_status"] = 0.0, "ABSTAIN_UNBOUNDED_RATIO"
    else:
        w = np.where(src > 0, (tgt / tgt.sum()) / np.maximum(src / src.sum(), 1e-300), 0.0)
        best, ba = None, 0.0
        for a in GRID[1:]:
            z = w[bV] * Dg(a) / (w.max() * B * a)
            if first_crossing(np.maximum(z, -1)[None, :], BUDGET / 4)[0][0]:
                mu = float(np.mean(w[bV] * Dg(a)))
                if best is None or mu > best:
                    best, ba = mu, a
        out["wltt_a"], out["wltt_status"] = ba, "ok"
    best, ba = None, 0.0
    for a in GRID[1:]:                                  # LTT/aLTT-style global scale selection, no shift model
        if first_crossing((Dg(a) / (B * a))[None, :], BUDGET / 4)[0][0]:
            mu = float(np.mean(Dg(a)))
            if best is None or mu > best:
                best, ba = mu, a
    out["ltt_a"] = ba
    return out


def local_no_cert(plan, XV, yV, bV):
    """Lesion: per active bin pick the grid scale with the best EMPIRICAL mean D on V (no CS), always deploy."""
    F, G = plan["F"], plan["builder"]
    d = plan["huber_delta"]
    FV, GV = F.predict(XV), G.G(XV)
    a = np.zeros(plan["partition"].J)
    for j in range(len(a)):
        m = bV == j
        if not plan["active"][j] or m.sum() == 0:
            continue
        best, ba = 0.0, 0.0
        for s in GRID[1:]:
            mu = float(np.mean(huber(yV[m], FV[m], d) - huber(yV[m], FV[m] + s * np.clip(GV[m], -plan["caps"][j],
                                                                                          plan["caps"][j]), d)))
            if mu > best:
                best, ba = mu, s
        a[j] = ba
    return a


# ---------------------------------------------------------------- unit
def unit(u):
    t0 = time.time()
    task, des, seed, level = u["task"], u["design"], u["seed"], u["level"]
    rng = make_rng(u["test_id"], seed, f"{level}|{des}|{task}")
    X, y, meta = load_task(task)
    Xn = to_numeric(X)
    sp = make_split(task, des, rng, Xn, y, meta)
    assert check_isolation(sp, None, meta.get("groups"))
    H, S, V, M, TE = sp["H"], sp["S"], sp["V"], sp["M"], sp["TE"]
    XH, yH, XS, yS, XV, yV = Xn[H], y[H], Xn[S], y[S], Xn[V], y[V]
    XM, XT = Xn[M], Xn[TE]
    tord = meta.get("time")
    out = dict(u, n_H=len(H), n_S=len(S), n_V=len(V), n_mass=len(M), n_Teval=len(TE), data_hash=hash_array(y),
               split_hash=hash_array(np.r_[H, -1, S, -1, V, -1, M, -1, TE]),
               regime="temporal" if des != "IID" else ("grouped" if meta.get("groups") is not None else "iid"))
    tt = {}
    ta = time.time()
    F, _ = fit_es(XH, yH, rng)
    tt["F"] = time.time() - ta
    hF = hash_model(F)
    imp = F.booster_.feature_importance("gain")
    top = [int(j) for j in np.argsort(-imp)[:MAX_SHAPE]] if Xn.shape[1] > MAX_SHAPE else None
    # ---------------- SABER plan (no V/T labels)
    ta = time.time()
    plan = P.build(F, XS, XS, yS, seed=int(rng.integers(2 ** 31 - 1)), shape_features=top)
    tt["SABER_path"] = time.time() - ta
    G_S = plan["builder"].G(XS)
    plan["M_global"] = float(np.quantile(np.abs(G_S), 0.995)) if len(G_S) else 0.0
    plan_hash0 = (plan["plan_hash"], hash_array(plan["builder"].G(XV)), hash_array(plan["assign"](XV)))
    bV, bM, bT = plan["assign"](XV), plan["assign"](XM), plan["assign"](XT)
    mass = np.bincount(bM, minlength=plan["partition"].J)
    # ---------------- certificates (V labels enter here)
    ta = time.time()
    certs = {Lw: certify(yV, F.predict(XV), plan["builder"].G(XV), bV, plan["active"], plan["caps"],
                         plan["huber_delta"], mass, Lw, plan["h"]) for Lw in LW_CURVE}
    cfix = certify(yV, F.predict(XV), plan["builder"].G(XV), bV, plan["active"], plan["caps"], plan["huber_delta"],
                   mass, LW_PRIMARY, plan["h"], scales=(0.0, 1.0))
    tt["SABER_cert"] = time.time() - ta
    a_lnc = local_no_cert(plan, XV, yV, bV)
    # baselines with a density-ratio model use the 4 INNER bins (OOS rows merged into the edge bins), which is more
    # favourable to them than SABER's OOS bins (OOS source mass is 0 -> unbounded ratio -> automatic abstention)
    Jin = plan["partition"].J_in
    mrg = lambda b: np.where(b == Jin, 0, np.where(b == Jin + 1, Jin - 1, b))  # noqa: E731
    gp = global_patch_tests(plan, XV, yV, np.bincount(mrg(plan["assign"](XS)), minlength=Jin),
                            np.bincount(mrg(bM), minlength=Jin), mrg(bV))
    # R3-06 leakage audit: plan unchanged after V labels were used; certificate invariant to y_T (never passed)
    plan_hash1 = (plan["plan_hash"], hash_array(plan["builder"].G(XV)), hash_array(plan["assign"](XV)))
    audit = dict(plan_unchanged_after_V=plan_hash0 == plan_hash1)
    if seed == 0:
        yV_mut = rng.permutation(yV) + rng.normal(0, np.std(yV), len(yV))
        plan2 = P.build(F, XS, XS, yS, seed=plan["builder"].random_state, shape_features=top)
        audit["plan_rebuild_identical"] = plan2["plan_hash"] == plan["plan_hash"]
        c_mut = certify(yV_mut, F.predict(XV), plan["builder"].G(XV), bV, plan["active"], plan["caps"],
                        plan["huber_delta"], mass, LW_PRIMARY, plan["h"])
        audit["yV_mutation_changes_only_cert"] = (plan2["plan_hash"] == plan["plan_hash"])
        audit["cert_changed_under_yV_mut"] = bool(c_mut["state"] != certs[LW_PRIMARY]["state"]
                                                  or not np.array_equal(c_mut["L"], certs[LW_PRIMARY]["L"]))
    # ---------------- CRB global (V5) baseline
    ta = time.time()
    crb = crb_class()(alpha=0.05, gamma=0.0, random_state=int(rng.integers(2 ** 31 - 1)))
    crb.shape_features = top
    crb.fit_frozen(F, XS, yS, XV, yV)
    tt["CRB_global"] = time.time() - ta
    # ---------------- retraining baselines
    ta = time.time()
    preds_fit = {}
    R_HS, _ = fit_es(np.vstack([XH, XS]), np.r_[yH, yS], rng)
    R_HSV, _ = fit_es(np.vstack([XH, XS, XV]), np.r_[yH, yS, yV], rng)
    R_S, _ = fit_es(XS, yS, rng)
    R_SV, _ = fit_es(np.vstack([XS, XV]), np.r_[yS, yV], rng)
    rw = {}
    if des != "IID":
        t_all = np.asarray(tord, float)
        tau = max(float(t_all[S].max() - t_all[S].min()), 1.0)
        for nm, idx in (("HS", np.r_[H, S]), ("HSV", np.r_[H, S, V])):
            w = 0.5 ** ((t_all[idx].max() - t_all[idx]) / tau)
            import lightgbm as lgb  # noqa: F401
            from research_v5.experiments.e3_real import _lgb
            perm = rng.permutation(len(idx))
            k = max(1, int(.15 * len(idx)))
            va, tr = perm[:k], perm[k:]
            mdl = _lgb(int(rng.integers(2 ** 31 - 1)))
            mdl.fit(Xn[idx][tr], y[idx][tr], sample_weight=w[tr], eval_X=(Xn[idx][va],), eval_y=(y[idx][va],),
                    eval_sample_weight=[w[va]], callbacks=[lgb.early_stopping(100, verbose=False)])
            rw[nm] = mdl
    best, best_s, best_cfg = None, np.inf, None
    for cfg in TUNE_GRID:
        mm, sc = fit_es(np.vstack([XH, XS]), np.r_[yH, yS], rng, **cfg)
        if sc < best_s:
            best, best_s, best_cfg = mm, sc, cfg
    tt["retrain_all"] = time.time() - ta
    ta = time.time()
    ss, ss_stop = scorestop(F, XS, yS, XV, yV, plan["huber_delta"], int(rng.integers(2 ** 31 - 1)))
    tt["ScoreStop"] = time.time() - ta
    assert hash_model(F) == hF
    # ================= everything frozen; T_eval labels opened only now =================
    yT = y[TE]
    d = plan["huber_delta"]
    FT, GT = F.predict(XT), plan["builder"].G(XT)
    Mg = plan["M_global"]
    preds = dict(F_frozen=FT,
                 SABER=apply_local_patch(FT, GT, bT, _dep(certs[LW_PRIMARY]), plan["caps"]),
                 SABER_fixed=apply_local_patch(FT, GT, bT, _dep(cfix), plan["caps"]),
                 SABER_local_no_cert=apply_local_patch(FT, GT, bT, a_lnc, plan["caps"]),
                 SABER_global_uncert=FT + np.clip(GT, -Mg, Mg),
                 S_pointwise=FT + np.clip(GT, -Mg, Mg) if gp.get("sp") else FT,
                 WLTT=FT + gp.get("wltt_a", 0.0) * np.clip(GT, -Mg, Mg),
                 LTT_global=FT + gp.get("ltt_a", 0.0) * np.clip(GT, -Mg, Mg),
                 CRB_global_cert=crb.predict(XT),
                 CRB_global_uncert=crb.decision_function_uncert(XT) if hasattr(crb, "loss_") else FT,
                 LGB_retrain_HS=R_HS.predict(XT), LGB_retrain_HSV=R_HSV.predict(XT),
                 LGB_recent_only_S=R_S.predict(XT), LGB_recent_only_SV=R_SV.predict(XT),
                 LGB_tuned_HS=best.predict(XT), ScoreStop=scorestop_predict(F, ss, ss_stop, XT))
    for nm, mdl in rw.items():
        preds[f"LGB_recency_weighted_{nm}"] = mdl.predict(XT)
    for Lw in LW_CURVE:
        preds[f"SABER_Lw{Lw}"] = apply_local_patch(FT, GT, bT, _dep(certs[Lw]), plan["caps"])
    lF = huber(yT, FT, d)
    arms = {}
    for k, p in preds.items():
        la = huber(yT, p, d)
        arms[k] = dict(huber_gain=float((lF - la).mean()), huber_gain_rel=float((lF - la).mean() / lF.mean()),
                       rmse=float(np.sqrt(np.mean((yT - p) ** 2))), mae=float(np.mean(np.abs(yT - p))))
    # per-bin target diagnostics (for support analysis)
    J = plan["partition"].J
    c0 = certs[LW_PRIMARY]
    inact_T = float(np.mean(~plan["active"][bT]))
    out.update(arms=arms, huber_delta=d, J=J, active=plan["active"].tolist(), caps=plan["caps"].tolist(),
               n_S_bin=plan["n_S_bin"].tolist(), design_counts=plan["design_counts"].tolist(),
               mass_counts=mass.tolist(), Teval_bin_counts=np.bincount(bT, minlength=J).tolist(),
               frac_Teval_inactive=inact_T, path_len=int(plan["builder"].T_), M_global=Mg,
               saber={str(Lw): dict(state=c["state"], a=list(map(float, c["a"])), LCB=c.get("LCB"),
                                    l=None if c.get("l") is None else list(map(float, c["l"])),
                                    q_low=None if c.get("q_low") is None else list(map(float, c["q_low"])),
                                    q_high=None if c.get("q_high") is None else list(map(float, c["q_high"])),
                                    n_V_bin=None if c.get("n_V_bin") is None else list(map(int, c["n_V_bin"])))
                      for Lw, c in certs.items()},
               saber_fixed_state=cfix["state"], local_no_cert_a=a_lnc.tolist(), global_tests=gp,
               crb_certified=bool(crb.certified_), crb_status=crb.status_, scorestop_trees=int(ss_stop),
               tuned_cfg=best_cfg, audit=audit, labels_used=dict(H=len(H), S=len(S), V=len(V)),
               time_s=tt, runtime_s=time.time() - t0, peak_memory_mb=peak_mb(), status="ok",
               deployed_scales_primary=list(map(float, _dep(c0))))
    return out


def _dep(c):
    return np.asarray(c["a"], float) if c.get("deploy") else np.zeros(len(c["a"]))
