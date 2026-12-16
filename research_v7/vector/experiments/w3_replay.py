"""W3 — development replay (R3-01..R3-08). DEVELOPMENT ONLY: every task here was used by V3–V7; no confirmatory claim.

Family 'real' (R3-01 E3 temporal, R3-02 E3b same-window, R3-03 six non-temporal V5 tasks; 10 seeds): the split,
base F and the H+S candidates are rebuilt EXACTLY as V7 X3 (same rng stream research_v6 make_rng(test_id, seed,
"full|design|task") consumed in the same order), so the V7 CMM selection is recomputed on the same data and
cross-checked against the stored X3 rows (R3-08 reproducibility).
VECTOR on real data (no theorem: the structural radius is DECLARED, status DECLARED_SENSITIVITY):
  scale y' = clip((y - lo)/(hi - lo), 0, 1), lo/hi = min/max of y over H u S (never V/U/T);
  f = tr(F), candidates c_k = tr(candidate_k) (H+S fits), D = c - f;
  structural features phi = [1, d_1..d_K]/sqrt(K+1) (feature-only, ||phi|| <= 1), m0 = f;
  declared radius R = R_MULT * ||theta_S||, theta_S = ridge fit of (y'_S - f_S) on phi_S; eps_S = eps_T = EPS;
  PRIMARY: population mode (alpha .04 + delta .01, U = the unlabeled target mass split M, evaluation on TE labels
  opened last), coordinate geometry, R_MULT = 2, EPS = .02. Sensitivity grid R3-06: R_MULT x EPS. Ablations R3-07.
Outcome = gain on TE in the primary loss (clipped squared loss on the transformed scale) of every arm, plus raw MSE.
Family 'semi' (R3-04): real X (california_housing, 6 features rank-transformed to [0,1] on all rows, features only),
generated Y from the frozen W2 law; four shift types; the full W2 method set via w2_synth.one_rep.
"""
from __future__ import annotations

import time

import numpy as np

from research_v7.vector.core import certificate as VC
from research_v7.vector.core.contrast import oracle_gain
from research_v7.vector.experiments import w2_synth as W2

SEEDS = {"smoke": 1, "screening": 3, "full": 10}
R_MULTS, EPSS = (0.5, 1.0, 2.0, 4.0), (0.0, 0.02, 0.05)
R_PRIMARY, EPS_PRIMARY = 2.0, 0.02
SEMI_TYPES = {"none": ("M1", "uniform[0,1]", "uniform[0,1]"), "select": ("M2", "uniform[0,.6]", "uniform[.4,1]"),
              "gap": ("M4", "uniform[0,.4]", "uniform[.6,1]"), "null_shift": ("N2", "uniform[0,.6]", "uniform[.4,1]")}
SEMI_REPS = {"smoke": 20, "screening": 100, "full": 500}
SEMI_NV = (250, 500, 1000)
SEMI_COLS = ("medianIncome", "housingMedianAge", "totalRooms", "population", "households", "latitude")


# ------------------------------------------------------------------------------------------------- real tasks
def _theta_S(PhiS, rS, lam=1e-3):
    n, r = PhiS.shape
    return np.linalg.solve(PhiS.T @ PhiS + n * lam * np.eye(r), PhiS.T @ rS)


def _vec_real(PhiV, PhiT, fV, fT, DT, yVt, R, eps, mode="population", geometry="coord"):
    kw = dict(R=R, eps_s=eps, eps_t=eps, sigma=0.5, lambda0=1e-3, status="DECLARED_SENSITIVITY", geometry=geometry)
    if mode == "population":
        kw.update(alpha=0.04, delta=0.01, mode="population")
    p = VC.prepare(PhiV, PhiT, fT, fT[:, None] + DT, fV, fT, **kw)
    res = VC.certify(p, yVt)
    return res


def pop_range_certify(PhiV, PhiT, fV, fT, DT, yVt, R, eps, Mk, sigma, alpha=0.04, delta=0.01):
    """T5' (range-scaled population terms): if |d_k| <= M_k everywhere (true by clipping) then Hoeffding gives
    |b_k - b_k^pop| <= M_k t0 and |Q_jk - Q_jk^pop| <= M_j M_k t1 (t0 = sqrt(2 log(4K/delta)/m), t1 = sqrt(2 log(4K^2/delta)/m))
    w.p. >= 1 - delta, so L_T(a) = L_U(a) - 2 t0 (M.a) - t1 (M.a)^2 <= Delta_T(a) on the joint event (alpha + delta).
    The bound holds for every a simultaneously, so any proposal rule is valid; proposals: the batch optimum, every
    vertex and the centroid with the closed-form T13 ray under the modified (s, q). Returns the deployed a."""
    m, K = DT.shape
    assert np.all(np.abs(DT) <= Mk + 1e-12)
    t0, t1 = np.sqrt(2 * np.log(4 * K / delta) / m), np.sqrt(2 * np.log(4 * K * K / delta) / m)
    p = VC.prepare(PhiV, PhiT, fT, fT[:, None] + DT, fV, fT, R=R, eps_s=eps, eps_t=eps, sigma=sigma, lambda0=1e-3,
                   alpha=alpha, status="DECLARED_SENSITIVITY", geometry="coord")
    bh = VC.b_hat(p, yVt)

    def L(a):
        return VC.lcb(p, bh, a) - 2 * t0 * float(Mk @ a) - t1 * float(Mk @ a) ** 2
    props = [VC.certify(p, yVt)["a"]] + [np.eye(K)[i] for i in range(K)] + [np.full(K, 1.0 / K)]
    best, score = np.zeros(K), 0.0
    for v in props:
        if not np.any(v):
            continue
        v = v / v.sum()
        sv = v @ bh - VC.penalties(p, v).sum() - t0 * float(Mk @ v)
        qv = v @ p.Q @ v + t1 * float(Mk @ v) ** 2
        t = float(np.clip(sv / qv, 0, 1)) if qv > 0 else float(sv > 0)
        a = t * v
        val = L(a) if t > 0 else 0.0
        if val > score + 1e-8:
            best, score = a, val
    return best


def real_unit(u):
    from research_v5.common.splits import check_isolation
    from research_v5.experiments.e3_real import MAX_SHAPE, _lgb, fit_es, load_task, to_numeric
    from research_v6.common.core import make_rng as v6_rng
    from research_v6.experiments.w3_development import make_split
    from research_v6.saber import pipeline as P
    from research_v7.saberx.cmm import clip_cand, cmm
    from research_v7.vector.baselines import comparators as CP
    from research_v7.vector.core.contrast import make_transform
    from research_v7.vector.experiments.common import assert_disjoint
    import lightgbm as lgb

    task, des, seed = u["task"], u["design"], u["seed"]
    # ---- identical to V7 X3 up to the candidates (same rng consumption order) ----
    rng = v6_rng(u["test_id_x3"], seed, f"full|{des}|{task}")
    X, y, meta = load_task(task)
    Xn = to_numeric(X)
    sp = make_split(task, des, rng, Xn, y, meta)
    assert check_isolation(sp, None, meta.get("groups"))
    H, S, V, M, TE = sp["H"], sp["S"], sp["V"], sp["M"], sp["TE"]
    assert_disjoint(dict(H=H, S=S, V=V, M=M, TE=TE))
    XH, yH, XS, yS, XV, yV, XM, XT, yT = Xn[H], y[H], Xn[S], y[S], Xn[V], y[V], Xn[M], Xn[TE], y[TE]
    F, _ = fit_es(XH, yH, rng)
    imp = F.booster_.feature_importance("gain")
    top = [int(j) for j in np.argsort(-imp)[:MAX_SHAPE]] if Xn.shape[1] > MAX_SHAPE else None
    plan = P.build(F, XS, XS, yS, seed=int(rng.integers(2 ** 31 - 1)), shape_features=top)
    d = plan["huber_delta"]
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
        va, tr_ = perm[:k], perm[k:]
        m = _lgb(int(rng.integers(2 ** 31 - 1)))
        m.fit(Xn[idx][tr_], y[idx][tr_], sample_weight=w[tr_], eval_X=(Xn[idx][va],), eval_y=(y[idx][va],),
              eval_sample_weight=[w[va]], callbacks=[lgb.early_stopping(100, verbose=False)])
        cands["recency_weighted_HS"] = m.predict
    probe = None
    if des == "E3":
        pi = rng.permutation(len(M))[:100]
        probe = (XM[pi], y[M][pi])
    res_cmm = cmm(cands, F, yV, XV, XS, XM, d, probe=probe)
    # ---- VECTOR (labels of V only through b_hat; TE labels opened last) ----
    t0 = time.time()
    yHS = np.r_[yH, yS]
    tr = make_transform(float(yHS.min()), float(yHS.max()))
    names = list(cands)
    K = len(names)

    def dirs(Z, fZ):
        return np.column_stack([tr(cands[nm](Z)) for nm in names]) - fZ[:, None]
    fS, fV, fM, fT = tr(F.predict(XS)), tr(F.predict(XV)), tr(F.predict(XM)), tr(F.predict(XT))
    DS, DV, DM, DTE = dirs(XS, fS), dirs(XV, fV), dirs(XM, fM), dirs(XT, fT)

    def phi(D):
        return np.column_stack([np.ones(len(D)), D]) / np.sqrt(K + 1)
    PhiS, PhiV, PhiM, PhiTE = phi(DS), phi(DV), phi(DM), phi(DTE)
    thS = _theta_S(PhiS, tr(yS) - fS)
    yVt, yTt = tr(yV), tr(yT)

    def gain_te(a):                                   # primary loss on TE: clipped squared on transformed scale
        pa = fT + DTE @ a
        return float(np.mean((yTt - fT) ** 2 - (yTt - pa) ** 2))

    def raw_gain(a):
        pa = fT + DTE @ a
        lo, hi = tr.lo, tr.hi
        return float(np.mean((yT - (lo + (hi - lo) * fT)) ** 2 - (yT - (lo + (hi - lo) * pa)) ** 2))
    out = dict(task=task, design=des, seed=seed, n=dict(H=len(H), S=len(S), V=len(V), M=len(M), TE=len(TE)),
               cands=names, theta_S_norm=float(np.linalg.norm(thS)))
    arms = {}
    for rm in R_MULTS:
        for ep in EPSS:
            r_ = _vec_real(PhiV, PhiM, fV, fM, DM, yVt, rm * float(np.linalg.norm(thS)) + 1e-12, ep)
            arms[f"vec_R{rm}_e{ep}"] = r_["a"]
    R0 = R_PRIMARY * float(np.linalg.norm(thS)) + 1e-12
    arms["vec_batch"] = _vec_real(PhiV, PhiM, fV, fM, DM, yVt, R0, EPS_PRIMARY, mode="batch")["a"]
    arms["vec_ball"] = _vec_real(PhiV, PhiM, fV, fM, DM, yVt, R0, EPS_PRIMARY, geometry="ball_opt")["a"]
    p1 = VC.prepare(PhiV[:, :1] * np.sqrt(K + 1), PhiM[:, :1] * np.sqrt(K + 1), fM, fM[:, None] + DM, fV, fM,
                    R=float(abs(np.mean(tr(yS) - fS))) * R_PRIMARY + 1e-12, eps_s=EPS_PRIMARY, eps_t=EPS_PRIMARY,
                    alpha=0.04, delta=0.01, mode="population", status="DECLARED_SENSITIVITY", geometry="coord")
    arms["vec_const_phi"] = VC.certify(p1, yVt)["a"]                  # ablation: shared intercept only
    key, _ = CP.scalar_select(yVt, fV, DV, 0.05)
    arms["scalar_V5"] = CP.a_from_key(key, K)
    # ---- W3b variants (registered after the W3 screening, D-033 MILD_NEG follow-up; DEVELOPMENT only) ----
    Mk = np.maximum(np.quantile(np.abs(DS), 0.995, axis=0), 1e-6)       # H+S information only
    cl = lambda Dz: np.clip(Dz, -Mk, Mk)                                  # clipped candidate f + clip(c - f)
    DVc, DMc, DTEc, DSc = cl(DV), cl(DM), cl(DTE), cl(DS)
    PhiVc, PhiMc, PhiSc = phi(DVc), phi(DMc), phi(DSc)
    Rc = R_PRIMARY * float(np.linalg.norm(_theta_S(PhiSc, tr(yS) - fS))) + 1e-12
    sig_d = float(min(0.5, 1.5 * np.std(tr(yS) - fS)))                   # DECLARED noise scale (sensitivity)
    vb = {}
    vb["vecb_clip_batch"] = _vec_real(PhiVc, PhiMc, fV, fM, DMc, yVt, Rc, EPS_PRIMARY, mode="batch")["a"]
    vb["vecb_clip_pop"] = pop_range_certify(PhiVc, PhiMc, fV, fM, DMc, yVt, Rc, EPS_PRIMARY, Mk, sigma=0.5)
    pS = VC.prepare(PhiVc, PhiMc, fM, fM[:, None] + DMc, fV, fM, R=Rc, eps_s=EPS_PRIMARY, eps_t=EPS_PRIMARY,
                    sigma=sig_d, lambda0=1e-3, status="DECLARED_SENSITIVITY", geometry="coord")
    vb["vecb_sig_clip_batch"] = VC.certify(pS, yVt)["a"]
    vb["vecb_sig_clip_pop"] = pop_range_certify(PhiVc, PhiMc, fV, fM, DMc, yVt, Rc, EPS_PRIMARY, Mk, sigma=sig_d)
    out["w3b"] = dict(Mk=[float(x) for x in Mk], sigma_declared=sig_d)
    for k_, a_ in vb.items():                                 # evaluated with the CLIPPED directions on TE
        pa = fT + DTEc @ a_
        out.setdefault("w3b_arms", {})[k_] = dict(
            a=[round(float(x), 7) for x in a_], deploy=int(bool(np.any(a_))),
            gain_te=float(np.mean((yTt - fT) ** 2 - (yTt - pa) ** 2)),
            raw_gain=float(np.mean((yT - (tr.lo + (tr.hi - tr.lo) * fT)) ** 2 - (yT - (tr.lo + (tr.hi - tr.lo) * pa)) ** 2)))
    sel = res_cmm["betting"]
    a_cmm = np.zeros(K)
    out["cmm_betting_selected"] = sel
    if sel in names:                                   # CMM deploys the clipped candidate: evaluate it exactly
        Mc = res_cmm["cands"][sel]["M"]
        pc = tr(clip_cand(F.predict(XT), cands[sel](XT), Mc))
        out["cmm_gain_te"] = float(np.mean((yTt - fT) ** 2 - (yTt - pc) ** 2))
    else:
        out["cmm_gain_te"] = 0.0
    from research_v6.saber.local_patch import huber      # exact X3 quantity (R3-08 cross-check with stored X3 rows)
    FTr = F.predict(XT)
    hF = huber(yT, FTr, d)
    out["cmm_huber_gain_te"] = (float(np.mean(hF - huber(yT, clip_cand(FTr, cands[sel](XT),
                                                                      res_cmm["cands"][sel]["M"]), d)))
                                if sel in names else 0.0)
    for nm in names:
        e = np.zeros(K)
        e[names.index(nm)] = 1.0
        arms[f"cand_{nm}"] = e                          # unconditional deployment (R3-05 strong retraining arm)
    out["arms"] = {k: dict(a=[round(float(x), 7) for x in a], gain_te=gain_te(a), raw_gain=raw_gain(a),
                           deploy=int(bool(np.any(a)))) for k, a in arms.items()}
    out["oracle_cand_gain_te"] = max(0.0, max(out["arms"][f"cand_{nm}"]["gain_te"] for nm in names))
    out["vec_time_s"] = time.time() - t0
    return out


# ------------------------------------------------------------------------------------------------- semi-synthetic
class _RealG:
    """Delegates to the frozen generator, but draws X from a real covariate pool (ranks in [0,1]); the x1 marginal of
    the source/target pools follows the cell's spec because x1 is the rank of medianIncome restricted by spec."""

    def __init__(self, G, R6):
        self._G, self._R = G, R6

    def __getattr__(self, k):
        return getattr(self._G, k)

    def sample_X(self, spec, rng, n):
        lo, hi = (0.0, 1.0) if spec == "uniform[0,1]" else tuple(float(v) for v in spec[len("uniform["):-1].split(","))
        pool = np.flatnonzero((self._R[:, 0] >= lo) & (self._R[:, 0] <= hi))
        return self._R[pool[rng.integers(0, len(pool), n)]]


_R6 = None


def _ranks():
    global _R6
    if _R6 is None:
        from research_v5.experiments.e3_real import load_task
        X, _, _ = load_task("california_housing")
        A = X[list(SEMI_COLS)].to_numpy(float)
        R = np.empty_like(A)
        for j in range(A.shape[1]):
            o = np.argsort(A[:, j], kind="stable")
            R[o, j] = (np.arange(len(o)) + 0.5) / len(o)
        _R6 = R
    return _R6


def semi_unit(u):
    from research_v7.vector.experiments.common import make_rng
    cell, src, tgt = SEMI_TYPES[u["stype"]]
    c0, r, K = W2.cell_params(cell, {})
    c = dict(c0)
    c["source"], c["target"] = src, tgt
    old = W2.G
    W2.G = _RealG(old, _ranks())
    try:
        reps = [W2.one_rep(c, r, K, u["nV"], 2000, make_rng("W3", "SEMI", u["stype"], u["nV"], i, u["level"]), {})
                for i in range(u["reps"])]
    finally:
        W2.G = old
    keys = ("vec", "vec_sel", "vec_union", "vec_t3", "scalar_V5", "wltt", "saber_sharp", "saber_gruss",
            "direct_target")
    return dict(methods={k: dict(d=[o[k]["d"] for o in reps], g=[round(o[k]["g"], 7) for o in reps],
                                 l=[round(float(o[k]["l"]), 7) for o in reps]) for k in keys},
                oracle=[round(o["_oracle"], 7) for o in reps], kind="null" if cell.startswith("N") else "alt")


# ------------------------------------------------------------------------------------------------- units
TEMPORAL = ("bike_sharing_dc", "wind_ireland")
NONTEMP = ("moneyball", "diamonds", "house_prices_ames", "employee_salaries", "qsar_tid_11", "california_housing")
X3_ID = {"E3": "R3-01", "E3b": "R3-02", "IID": "R3-03"}          # V7 X3 rng test ids (same numbering)
COST = {"qsar_tid_11": 20, "diamonds": 6, "bike_sharing_dc": 5, "california_housing": 5}


def units(level):
    out = []
    if level == "smoke":
        plan = [("E3", "bike_sharing_dc"), ("E3b", "wind_ireland"), ("IID", "moneyball")]
    else:
        plan = [("E3", t) for t in TEMPORAL] + [("E3b", t) for t in TEMPORAL] + [("IID", t) for t in NONTEMP]
    for des, task in plan:
        for s in range(SEEDS[level]):
            out.append(dict(fam="real", test_id=X3_ID[des], test_id_x3=X3_ID[des], design=des, task=task, seed=s,
                            unit_id=f"real|{des}|{task}|{s}", level=level, cost=COST.get(task, 2)))
    for st in SEMI_TYPES:
        for nV in SEMI_NV:
            out.append(dict(fam="semi", test_id="R3-04", stype=st, nV=nV, reps=SEMI_REPS[level],
                            unit_id=f"semi|{st}|{nV}", level=level, cost=SEMI_REPS[level] * 0.02))
    return out


def unit(u):
    t0 = time.time()
    out = real_unit(u) if u["fam"] == "real" else semi_unit(u)
    out["elapsed_s"] = round(time.time() - t0, 3)
    return out
