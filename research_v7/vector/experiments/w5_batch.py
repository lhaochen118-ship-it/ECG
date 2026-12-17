"""W5 — next-batch ideas after W3 (DEVELOPMENT, second use of the W3 dev tasks; no confirmatory claim).

Registered in results/w5/protocol.md BEFORE any W5 result. Ideas (NEXT_BATCH_VECTOR.md 1, 4, 5, 9 + W3b follow-up):
  A. Variance-adaptive population terms (T5-EB, new lemma below) replacing the range-1 Hoeffding T5.
  B. Structural features from F-quantile bins (piecewise-constant shift) instead of [1, d].
  C. Union geometry (two events at alpha/2) on clipped directions, batch mode.
  D. Diagnostics: sd(d_k) on M, EB vs range population constants, plug-in gain vs penalties.
  E. Reproduction: vec5_clip_batch must equal W3 full `w3b_arms.vecb_clip_batch` exactly (same code path, same data).

T5-EB lemma (population adjustment with clipped directions |d_k| <= M_k, outcome contrast |m_T - f| <= 1):
  g_k = d_k (m_T - f) in [-M_k, M_k], Var g_k <= E d_k^2;  h_kl = d_k d_l in [-M_k M_l, M_k M_l], Var h_kl <= E d_k^2 d_l^2.
  The variance bounds are covariate-only: upper Hoeffding bounds from the M covariates (d^2 in [0, M_k^2]).
  Bernstein (|X - EX| <= c): P(|mean - EX| >= t) <= 2 exp(-m t^2 / (2v + 2ct/3)), inverted exactly.
  N = 2K + K(K+1) events at delta/N each => w.p. >= 1 - delta: |b_U - b_pop| <= t_b (vector), |Q_U - Q_pop| <= T_Q
  (matrix), so Delta_pop(a) >= 2a'b_U - a'Q_U a - 2 a't_b - a'T_Q a for every a >= 0 simultaneously.
  Combined with the batch event (alpha) the population claim errs w.p. <= alpha + delta. Any proposal rule is valid.
"""
from __future__ import annotations

import time

import numpy as np

from research_v7.vector.core import certificate as VC
from research_v7.vector.experiments.common import make_rng
from research_v7.vector.experiments.w3_replay import (COST, EPS_PRIMARY, NONTEMP, R_PRIMARY, TEMPORAL, X3_ID,
                                                       _theta_S, _vec_real)

SEEDS = {"smoke": 1, "screening": 3, "full": 10}
LEMMA_REPS = {"smoke": 100, "screening": 500, "full": 2000}
LEMMA_BLOCKS = {"smoke": 1, "screening": 2, "full": 4}
ALPHA, DELTA, SIGMA = 0.04, 0.01, 0.5
J_BINS = 5


# ------------------------------------------------------------------------------------------------- T5-EB lemma
def _bern_t(v, c, m, L):
    """Smallest t with m t^2 = L (2v + 2ct/3): exact inversion of the two-sided Bernstein tail."""
    a = c * L / 3.0
    return (a + np.sqrt(a * a + 2.0 * v * L * m)) / m


def eb_pop_terms(Dc, Mk, delta):
    """Covariate-only population constants from the target sample's clipped directions Dc (m x K)."""
    m, K = Dc.shape
    N = 2 * K + K * (K + 1)
    de = delta / N
    hoef = np.sqrt(np.log(1.0 / de) / (2.0 * m))
    L = np.log(2.0 / de)
    d2 = Dc ** 2
    vb = np.minimum(d2.mean(0) + Mk ** 2 * hoef, Mk ** 2)
    tb = _bern_t(vb, 2.0 * Mk, m, L)
    MM = np.outer(Mk, Mk)
    vq = np.minimum((d2.T @ d2) / m + MM ** 2 * hoef, MM ** 2)
    TQ = _bern_t(vq, 2.0 * MM, m, L)
    return tb, TQ


def eb_pop_certify(p, yV, Mk, delta=DELTA):
    """Population claim on top of a BATCH-mode prepared certificate p (alpha) with T5-EB (delta)."""
    assert p.mode == "batch"
    K = p.Q.shape[0]
    assert np.all(np.abs(np.asarray(p.DT)) <= Mk + 1e-12)
    tb, TQ = eb_pop_terms(np.asarray(p.DT), Mk, delta)
    bh = VC.b_hat(p, yV)

    def L(a):
        return VC.lcb(p, bh, a) - 2.0 * float(tb @ a) - float(a @ TQ @ a)
    props = [VC.certify(p, yV)["a"]] + [np.eye(K)[i] for i in range(K)] + [np.full(K, 1.0 / K)]
    best, score = np.zeros(K), 0.0
    for v in props:
        if not np.any(v):
            continue
        v = v / v.sum()
        s = v @ bh - VC.penalties(p, v).sum() - float(tb @ v)
        q = v @ p.Q @ v + float(v @ TQ @ v)
        t = float(np.clip(s / q, 0, 1)) if q > 0 else float(s > 0)
        a = t * v
        val = L(a) if t > 0 else 0.0
        if val > score + 1e-8:
            best, score = a, val
    return best, dict(tb=[float(x) for x in tb], tq_diag=[float(x) for x in np.diag(TQ)], lcb=float(score))


# ------------------------------------------------------------------------------------------------- shared build
def _build(task, des, seed):
    """Split, base F and H+S candidates EXACTLY as W3/V7 X3 (same rng stream and order up to the candidates)."""
    from research_v5.common.splits import check_isolation
    from research_v5.experiments.e3_real import MAX_SHAPE, _lgb, fit_es, load_task, to_numeric
    from research_v6.common.core import make_rng as v6_rng
    from research_v6.experiments.w3_development import make_split
    from research_v6.saber import pipeline as P
    from research_v7.vector.core.contrast import make_transform
    from research_v7.vector.experiments.common import assert_disjoint
    import lightgbm as lgb

    rng = v6_rng(X3_ID[des], seed, f"full|{des}|{task}")
    X, y, meta = load_task(task)
    Xn = to_numeric(X)
    sp = make_split(task, des, rng, Xn, y, meta)
    assert check_isolation(sp, None, meta.get("groups"))
    H, S, V, M, TE = sp["H"], sp["S"], sp["V"], sp["M"], sp["TE"]
    assert_disjoint(dict(H=H, S=S, V=V, M=M, TE=TE))
    F, _ = fit_es(Xn[H], y[H], rng)
    imp = F.booster_.feature_importance("gain")
    top = [int(j) for j in np.argsort(-imp)[:MAX_SHAPE]] if Xn.shape[1] > MAX_SHAPE else None
    plan = P.build(F, Xn[S], Xn[S], y[S], seed=int(rng.integers(2 ** 31 - 1)), shape_features=top)
    cands = {"saber_global": lambda Z: F.predict(Z) + plan["builder"].G(Z)}
    R_HS, _ = fit_es(np.vstack([Xn[H], Xn[S]]), np.r_[y[H], y[S]], rng)
    R_S, _ = fit_es(Xn[S], y[S], rng)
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
    tr = make_transform(float(np.r_[y[H], y[S]].min()), float(np.r_[y[H], y[S]].max()))
    names = list(cands)

    def dirs(Z):
        fZ = tr(F.predict(Z))
        return fZ, np.column_stack([tr(cands[nm](Z)) for nm in names]) - fZ[:, None]
    return dict(Xn=Xn, y=y, sp=sp, F=F, tr=tr, names=names, dirs=dirs)


# ------------------------------------------------------------------------------------------------- real arms
def real_unit(u):
    t0 = time.time()
    B = _build(u["task"], u["design"], u["seed"])
    Xn, y, sp, tr, names, dirs = B["Xn"], B["y"], B["sp"], B["tr"], B["names"], B["dirs"]
    S, V, M, TE = sp["S"], sp["V"], sp["M"], sp["TE"]
    K = len(names)
    fS, DS = dirs(Xn[S])
    fV, DV = dirs(Xn[V])
    fM, DM = dirs(Xn[M])
    fT, DT_ = dirs(Xn[TE])
    yS, yVt, yTt = tr(y[S]), tr(y[V]), tr(y[TE])
    Mk = np.maximum(np.quantile(np.abs(DS), 0.995, axis=0), 1e-6)     # H+S information only (as W3b)
    cl = lambda Dz: np.clip(Dz, -Mk, Mk)                               # noqa: E731
    DSc, DVc, DMc, DTc = cl(DS), cl(DV), cl(DM), cl(DT_)

    def phi(D):
        return np.column_stack([np.ones(len(D)), D]) / np.sqrt(K + 1)
    edges = np.quantile(fS, np.linspace(0, 1, J_BINS + 1)[1:-1])           # S information only

    def phib(f):
        return np.eye(J_BINS)[np.searchsorted(edges, f, side="right")]
    PhiSc, PhiVc, PhiMc = phi(DSc), phi(DVc), phi(DMc)
    Rc = R_PRIMARY * float(np.linalg.norm(_theta_S(PhiSc, yS - fS))) + 1e-12
    Rb = R_PRIMARY * float(np.linalg.norm(_theta_S(phib(fS), yS - fS))) + 1e-12
    sig_d = float(min(0.5, 1.5 * np.std(yS - fS)))
    kw = dict(eps_s=EPS_PRIMARY, eps_t=EPS_PRIMARY, lambda0=1e-3, status="DECLARED_SENSITIVITY")
    arms, info = {}, {}
    p = VC.prepare(PhiVc, PhiMc, fM, fM[:, None] + DMc, fV, fM, R=Rc, sigma=SIGMA, alpha=ALPHA, geometry="coord", **kw)
    arms["vec5_eb_pop"], info["vec5_eb_pop"] = eb_pop_certify(p, yVt, Mk)              # PRIMARY (W5)
    pS = VC.prepare(PhiVc, PhiMc, fM, fM[:, None] + DMc, fV, fM, R=Rc, sigma=sig_d, alpha=ALPHA, geometry="coord", **kw)
    arms["vec5_eb_pop_sigS"], info["vec5_eb_pop_sigS"] = eb_pop_certify(pS, yVt, Mk)
    pb = VC.prepare(phib(fV), phib(fM), fM, fM[:, None] + DMc, fV, fM, R=Rb, sigma=SIGMA, alpha=ALPHA,
                    geometry="coord", **kw)
    arms["vec5_bins_eb_pop"], info["vec5_bins_eb_pop"] = eb_pop_certify(pb, yVt, Mk)
    pb5 = VC.prepare(phib(fV), phib(fM), fM, fM[:, None] + DMc, fV, fM, R=Rb, sigma=SIGMA, geometry="coord", **kw)
    arms["vec5_bins_batch"] = VC.certify(pb5, yVt)["a"]
    pu = VC.prepare_union(PhiVc, PhiMc, fM, fM[:, None] + DMc, fV, fM, R=Rc, sigma=SIGMA, **kw)
    ru = VC.certify_union(pu, yVt)
    arms["vec5_union_batch"], info["vec5_union_batch"] = ru["a"], dict(geometry=ru.get("geometry"))
    arms["vec5_clip_batch"] = _vec_real(PhiVc, PhiMc, fV, fM, DMc, yVt, Rc, EPS_PRIMARY, mode="batch")["a"]
    # diagnostics (D)
    bh = VC.b_hat(p, yVt)
    plug = [float(2 * bh[k] - p.Q[k, k]) for k in range(K)]
    t0r = np.sqrt(2 * np.log(4 * K / DELTA) / len(M))
    diag = dict(sd_d=[float(x) for x in DMc.std(0)], Mk=[float(x) for x in Mk], tb_range=float(t0r),
                tb_eb=info["vec5_eb_pop"]["tb"], plug_t1=plug, pen_t1=[float(2 * VC.penalties(p, np.eye(K)[k]).sum())
                                                                   for k in range(K)], Rc=Rc, Rb=Rb, sigma_S=sig_d)
    # m_needed (diagnostic): along e_k the T13 ray deploys in population mode iff b_hat_k - pen_k(e_k) > tb_k (the
    # quadratic T_Q only shortens the step); tb_k ~ 1/sqrt(m) (dominant term) => m_needed ~ m (tb_k / (b_hat_k - pen_k))^2
    marg = [float(bh[k] - VC.penalties(p, np.eye(K)[k]).sum()) for k in range(K)]
    diag["margin_batch"] = marg
    diag["m_needed"] = [float(len(M) * (diag["tb_eb"][k] / marg[k]) ** 2) if marg[k] > 0 else None for k in range(K)]
    out = dict(task=u["task"], design=u["design"], seed=u["seed"], cands=names, n=dict(V=len(V), M=len(M), TE=len(TE)),
               diag=diag, info=info, arms={})
    for k_, a_ in arms.items():
        pa = fT + DTc @ a_
        out["arms"][k_] = dict(a=[round(float(x), 7) for x in a_], deploy=int(bool(np.any(a_))),
                               gain_te=float(np.mean((yTt - fT) ** 2 - (yTt - pa) ** 2)))
    out["oracle_cand_gain_te"] = max(0.0, max(float(np.mean((yTt - fT) ** 2 - (yTt - fT - DTc[:, k]) ** 2))
                                              for k in range(K)))
    out["vec_time_s"] = time.time() - t0
    return out


# ------------------------------------------------------------------------------------------------- lemma coverage
def lemma_unit(u):
    """W5-01: coverage of the T5-EB event. Population = empirical distribution of ALL rows of the task (covariates and
    labels; the lemma holds for any bounded m_T, here m_T := y'), target samples of size m = |M| drawn iid from it."""
    B = _build(u["task"], u["design"], 0)
    Xn, y, sp, tr, dirs = B["Xn"], B["y"], B["sp"], B["tr"], B["dirs"]
    fS, DS = dirs(Xn[sp["S"]])
    Mk = np.maximum(np.quantile(np.abs(DS), 0.995, axis=0), 1e-6)
    f, D = dirs(Xn)
    Dc = np.clip(D, -Mk, Mk)
    g = Dc * (tr(y) - f)[:, None]
    b_pop, Q_pop = g.mean(0), Dc.T @ Dc / len(Dc)
    m = len(sp["M"])
    rng = make_rng("W5-01", u["design"], u["task"], u["block"])
    miss_b = miss_q = miss = 0
    wid = []
    for _ in range(u["reps"]):
        idx = rng.integers(0, len(Dc), m)
        tb, TQ = eb_pop_terms(Dc[idx], Mk, DELTA)
        eb = bool(np.any(np.abs(g[idx].mean(0) - b_pop) > tb))
        eq = bool(np.any(np.abs(Dc[idx].T @ Dc[idx] / m - Q_pop) > TQ))
        miss_b += eb
        miss_q += eq
        miss += eb or eq
        wid.append(float(tb.max()))
    return dict(task=u["task"], design=u["design"], m=m, reps=u["reps"], miss=miss, miss_b=miss_b, miss_q=miss_q,
                tb_eb_median=float(np.median(wid)), tb_range=float(np.sqrt(2 * np.log(4 * Dc.shape[1] / DELTA) / m)),
                sd_d=[float(x) for x in Dc.std(0)], Mk=[float(x) for x in Mk])


# ------------------------------------------------------------------------------------------------- units
def units(level):
    out = []
    if level == "smoke":
        plan = [("E3", "bike_sharing_dc"), ("E3b", "wind_ireland"), ("IID", "moneyball")]
    else:
        plan = [("E3", t) for t in TEMPORAL] + [("E3b", t) for t in TEMPORAL] + [("IID", t) for t in NONTEMP]
    for des, task in plan:
        for s in range(SEEDS[level]):
            out.append(dict(fam="real", design=des, task=task, seed=s, unit_id=f"real|{des}|{task}|{s}", level=level,
                            cost=COST.get(task, 2)))
    lplan = plan if level == "smoke" else [("E3b", t) for t in TEMPORAL] + [("IID", t) for t in NONTEMP]
    for des, task in lplan:
        for b in range(LEMMA_BLOCKS[level]):
            out.append(dict(fam="lemma", design=des, task=task, block=b,
                            reps=LEMMA_REPS[level] // LEMMA_BLOCKS[level], unit_id=f"lemma|{des}|{task}|{b}",
                            level=level, cost=COST.get(task, 2) + 2))
    return out


def unit(u):
    t0 = time.time()
    out = real_unit(u) if u["fam"] == "real" else lemma_unit(u)
    out["elapsed_s"] = round(time.time() - t0, 3)
    return out
