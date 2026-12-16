"""X5 — VARIANTS of the V7 directions that came out mildly negative (D-033: "hơi âm → thử biến thể / setup khác").
EXPLORATORY: development tasks (X3 units, identical rng/splits/F/candidates) + second use of the X4 tasks (labelled
"second-use", not a fresh confirmation). Coverage checks of every new CS are in the same job (design "COV").

Selectors (all use only V labels for certification; candidates built from H+S; clip M fixed before V):
  base_betting   : X3 CMM-betting (Bonferroni alpha/K, mixture betting CS, clip .995)           [sanity: == X3]
  fixseq_betting : fixed-sequence testing in the registered order retrain_HS, saber_global, recency_weighted_HS,
                   recent_only_S; each at full alpha; stop at the first non-certified; deploy max LCB among certified
                   (FWER alpha by the fixed-sequence principle).
  split_betting  : V split in halves (V order is already random); pick argmax mean D on half 1; certify it on half 2 at
                   full alpha (selection independent of the certifying half).
  fh_eb          : fixed-horizon predictable empirical-Bernstein lower bound (lambda tuned to the final n; valid at the
                   final n only, which is the only look we take), Bonferroni alpha/K.
  fixseq_fh_eb   : fixed-sequence + fh_eb.
  clip{95,90,75}_betting : menu clipped at the .95/.90/.75 quantile of |c-F| on S (smaller B = delta*M), alpha/K.
                   Motivation (code review of the X3 power loss): B/sd(D) ~ 20-30 on real tasks; the betting CS can bet at most
                   lambda = 1 relative to B, so a loose B wastes power. Tighter clips shrink c toward F (small gain cost).
  menu_clips     : all 4 clip levels in the menu (4K candidates), Bonferroni alpha/4K.
  fixseq_clip90  : fixed sequence at clip .90.
  split_menu     : half 1 of V picks (candidate, clip) with the largest half-1 betting LCB; certify it on half 2 at alpha.
  cv_alloc       : control variate with alpha split 1/20 (U_T term, n_M large) : 19/20 (V term), beta = 1.
  cv_beta.5      : same split, D - .5 g (range [-1.5B, B]) + .5 * LCB(g).
  probe{300,1000}_and : E3 only, probe of size m (<= |M|/2) from M AND V certificate (as X3 probe, larger m).
  probe{300,1000}_only: E3 only, deploy on the probe certificate alone (regime-B fix that needs m labels).
"""
from __future__ import annotations

import time

import numpy as np

from research_v5.common.splits import check_isolation
from research_v5.experiments.e3_real import MAX_SHAPE, _lgb, fit_es, load_task, to_numeric
from research_v6.common.betting_cs import lower_cs_batch
from research_v6.common.core import make_rng as v6_rng
from research_v6.experiments.w3_development import NONTEMP, TEMPORAL, make_split
from research_v6.saber import pipeline as P
from research_v6.saber.local_patch import huber
from research_v7.common.core import make_rng
from research_v7.saberx.cmm import clip_cand

CLIPS = (0.995, 0.95, 0.90, 0.75)
ORDER = ("retrain_HS", "saber_global", "recency_weighted_HS", "recent_only_S")
SEEDS = {"smoke": 1, "full": 10}
N_PROBE = 100
PROBE_SIZES = (300, 1000)
X4_TASKS = ("superconductivity", "physiochemical_protein", "grid_stability", "cpu_activity")
COV_N = (100, 1000, 5000)
COV_FAMS = ("sym", "skew", "unif", "beta", "rare")
COV_REPS = {"smoke": 50, "full": 1000}


# ---------------------------------------------------------------- new confidence bounds
def fh_eb_lower(D, B, alpha, c=0.75):
    """Fixed-horizon predictable-plug-in empirical-Bernstein lower bound on E D (WSR 2023, Thm 2 with lambda tuned to
    the known final n). X = (D+B)/2B in [0,1]. Valid at time n (single look)."""
    D = np.asarray(D, float)
    n = len(D)
    if n == 0 or B <= 0:
        return -B if B > 0 else 0.0
    x = (np.clip(D, -B, B) + B) / (2 * B)
    t = np.arange(1, n + 1)
    mu_hat = (0.5 + np.cumsum(x)) / (t + 1)
    sig2 = (0.25 + np.cumsum((x - mu_hat) ** 2)) / (t + 1)
    mu_prev = np.r_[0.5, mu_hat[:-1]]
    sig_prev = np.r_[0.25, sig2[:-1]]
    lam = np.minimum(np.sqrt(2 * np.log(1 / alpha) / (n * sig_prev)), c)
    v = 4 * (x - mu_prev) ** 2
    psi = (-np.log1p(-lam) - lam) / 4
    lb = (np.sum(lam * x) - np.log(1 / alpha) - np.sum(v * psi)) / np.sum(lam)
    return float(np.clip(lb, 0, 1) * 2 * B - B)


def bet_lower(D, B, alpha):
    return float(lower_cs_batch([np.asarray(D, float)], [B], [alpha])[0]) if B > 0 else 0.0


# ---------------------------------------------------------------- coverage laws on [-1, 1]
def draw(fam, rng, n):
    if fam == "sym":
        return rng.choice([-1.0, 1.0], n)
    if fam == "skew":
        return np.where(rng.random(n) < 0.9, 0.1, -0.9)
    if fam == "unif":
        return rng.uniform(-1, 1, n)
    if fam == "beta":
        return 2 * rng.beta(2, 5, n) - 1
    return np.where(rng.random(n) < 0.01, -1.0, 0.0101)        # rare large loss, tiny gain (mean ~ 0)


def mean_of(fam):
    return {"sym": 0.0, "skew": 0.0, "unif": 0.0, "beta": 2 * 2 / 7 - 1, "rare": 0.99 * 0.0101 - 0.01}[fam]


# ---------------------------------------------------------------- units
def units(level):
    out = []
    S = SEEDS[level]
    if level == "smoke":
        plan = [("R3-01", "E3", "bike_sharing_dc"), ("R3-02", "E3b", "wind_ireland"), ("R3-03", "IID", "moneyball"),
                ("X4-01", "IID", "cpu_activity")]
    else:
        plan = ([("R3-01", "E3", t) for t in TEMPORAL] + [("R3-02", "E3b", t) for t in TEMPORAL]
                + [("R3-03", "IID", t) for t in NONTEMP] + [("X4-01", "IID", t) for t in X4_TASKS])
    for tid, des, task in plan:
        for s in range(S):
            out.append(dict(test_id=tid, kind="real", design=des, task=task, seed=s, unit_id=f"{des}|{task}|{s}",
                            level=level, cost={"qsar_tid_11": 20, "diamonds": 3, "bike_sharing_dc": 3,
                                               "california_housing": 3, "superconductivity": 4,
                                               "physiochemical_protein": 4}.get(task, 1)))
    for fam in COV_FAMS:
        for n in COV_N:
            out.append(dict(test_id="X5-COV", kind="cov", fam=fam, n=n, unit_id=f"COV|{fam}|{n}", level=level,
                            reps=COV_REPS[level], cost=n / 1000))
    return out


def cov_unit(u):
    rng = make_rng("X5-COV", 0, f"{u['level']}|{u['fam']}|{u['n']}")
    mu, a = mean_of(u["fam"]), 0.025
    miss = dict(fh_eb=0, bet=0, cv_alloc=0, cv_beta5=0, fixseq_fwer=0)
    for _ in range(u["reps"]):
        d = draw(u["fam"], rng, u["n"])
        miss["fh_eb"] += fh_eb_lower(d, 1.0, a) > mu + 1e-12
        miss["bet"] += bet_lower(d, 1.0, a) > mu + 1e-12
        # control variate: g in [0,1] correlated proxy, D - beta g; truth E D = mu
        g = np.clip(0.5 + 0.5 * d + 0.3 * rng.standard_normal(u["n"]), 0, 1)
        gU = np.clip(0.5 + 0.5 * draw(u["fam"], rng, 10 * u["n"]) + 0.3 * rng.standard_normal(10 * u["n"]), 0, 1)
        for nm, beta in (("cv_alloc", 1.0), ("cv_beta5", 0.5)):
            Lg = bet_lower(gU - 0.5, 0.5, a / 20) + 0.5
            Lr = bet_lower(d - beta * g + beta * 0.5, 1 + beta * 0.5, 19 * a / 20) - beta * 0.5
            miss[nm] += (beta * Lg + Lr) > mu + 1e-12
        # fixed sequence over 3 null streams (all means = mu - .0 -> each H0: mean <= mu true): FWER
        Ls = [bet_lower(draw(u["fam"], rng, u["n"]), 1.0, a) for _ in range(3)]
        miss["fixseq_fwer"] += Ls[0] > mu + 1e-12   # fixed sequence rejects anything only if the first rejects
    return dict(miss=miss, reps=u["reps"])


def real_unit(u):
    import lightgbm as lgb
    task, des, seed = u["task"], u["design"], u["seed"]
    rng = v6_rng(u["test_id"], seed, f"full|{des}|{task}")
    if u["test_id"] == "X4-01":
        from research_v7.data.x4_tasks import load
        X, y, meta = load(task)
    else:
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
        va, tr = perm[:k], perm[k:]
        m = _lgb(int(rng.integers(2 ** 31 - 1)))
        m.fit(Xn[idx][tr], y[idx][tr], sample_weight=w[tr], eval_X=(Xn[idx][va],), eval_y=(y[idx][va],),
              eval_sample_weight=[w[va]], callbacks=[lgb.early_stopping(100, verbose=False)])
        cands["recency_weighted_HS"] = m.predict
    if des == "E3":
        _ = rng.permutation(len(M))[:N_PROBE]                     # X3 probe draw (keeps the rng stream aligned)
        pbig = rng.permutation(len(M))
    FS, FV, FM, FT = F.predict(XS), F.predict(XV), F.predict(XM), F.predict(XT)
    lossF_V, lossF_T = huber(yV, FV, d), huber(yT, FT, d)
    pred = {nm: (f(XS), f(XV), f(XM), f(XT)) for nm, f in cands.items()}
    names = [c for c in ORDER if c in cands]
    K = len(names)
    C = {}
    for clipq in CLIPS:
        for nm in names:
            pS, pV, pM, pT = pred[nm]
            Mc = float(np.quantile(np.abs(pS - FS), clipq))
            cV = clip_cand(FV, pV, Mc)
            D = lossF_V - huber(yV, cV, d)
            C[(nm, clipq)] = dict(M=Mc, B=d * Mc, D=D, gV=huber(cV, FV, d), gM=huber(clip_cand(FM, pM, Mc), FM, d),
                                  gain_T=float(np.mean(lossF_T - huber(yT, clip_cand(FT, pT, Mc), d))))
    sel = {}

    def pick(lcbs):
        ok = {k: v for k, v in lcbs.items() if v > 0}
        return max(ok, key=ok.get) if ok else None

    a = 0.025
    L_bet = {nm: bet_lower(C[(nm, .995)]["D"], C[(nm, .995)]["B"], a / K) for nm in names}
    sel["base_betting"] = (pick(L_bet), .995)
    fs = {}
    for nm in names:
        L = bet_lower(C[(nm, .995)]["D"], C[(nm, .995)]["B"], a)
        if L <= 0:
            break
        fs[nm] = L
    sel["fixseq_betting"] = (pick(fs), .995)
    h = len(V) // 2
    first = max(names, key=lambda nm: C[(nm, .995)]["D"][:h].mean())
    Lsp = bet_lower(C[(first, .995)]["D"][h:], C[(first, .995)]["B"], a)
    sel["split_betting"] = (first if Lsp > 0 else None, .995)
    L_fh = {nm: fh_eb_lower(C[(nm, .995)]["D"], C[(nm, .995)]["B"], a / K) for nm in names}
    sel["fh_eb"] = (pick(L_fh), .995)
    fs2 = {}
    for nm in names:
        L = fh_eb_lower(C[(nm, .995)]["D"], C[(nm, .995)]["B"], a)
        if L <= 0:
            break
        fs2[nm] = L
    sel["fixseq_fh_eb"] = (pick(fs2), .995)
    for q, tag in ((.95, "clip95"), (.90, "clip90"), (.75, "clip75")):
        sel[f"{tag}_betting"] = (pick({nm: bet_lower(C[(nm, q)]["D"], C[(nm, q)]["B"], a / K) for nm in names}), q)
    L4 = {(nm, q): bet_lower(C[(nm, q)]["D"], C[(nm, q)]["B"], a / (len(CLIPS) * K)) for nm in names for q in CLIPS}
    p4 = pick(L4)
    sel["menu_clips"] = (p4[0], p4[1]) if p4 else (None, .995)
    fs3 = {}
    for nm in names:
        L = bet_lower(C[(nm, .90)]["D"], C[(nm, .90)]["B"], a)
        if L <= 0:
            break
        fs3[nm] = L
    sel["fixseq_clip90"] = (pick(fs3), .90)
    h1 = {(nm, q): bet_lower(C[(nm, q)]["D"][:h], C[(nm, q)]["B"], a) for nm in names for q in CLIPS}
    bk = max(h1, key=h1.get)
    Lsm = bet_lower(C[bk]["D"][h:], C[bk]["B"], a)
    sel["split_menu"] = (bk[0] if Lsm > 0 else None, bk[1])
    for vn, beta in (("cv_alloc", 1.0), ("cv_beta.5", 0.5)):
        Lc = {}
        for nm in names:
            c = C[(nm, .995)]
            B = c["B"]
            if B <= 0:
                continue
            Lg = bet_lower(c["gM"] - B / 2, B / 2, a / (20 * K)) + B / 2
            Lr = bet_lower(c["D"] - beta * c["gV"] + beta * B / 2, (1 + beta / 2) * B, 19 * a / (20 * K)) - beta * B / 2
            Lc[nm] = beta * Lg + Lr
        sel[vn] = (pick(Lc), .995)
    probe = {}
    if des == "E3":
        for m in PROBE_SIZES:
            mm = min(m, len(M) // 2)
            pi = pbig[:mm]
            XP, yP = XM[pi], y[M][pi]
            FP = F.predict(XP)
            LP = {}
            for nm in names:
                Mc = C[(nm, .995)]["M"]
                DP = huber(yP, FP, d) - huber(yP, clip_cand(FP, cands[nm](XP), Mc), d)
                LP[nm] = bet_lower(DP, d * Mc, a / K)
            sel[f"probe{m}_only"] = (pick(LP), .995)
            sel[f"probe{m}_and"] = (pick({nm: min(LP[nm], L_bet[nm]) for nm in names}), .995)
            probe[m] = mm
    res = {k: dict(selected=v[0] or "F", clip=v[1], gain_T=C[(v[0], v[1])]["gain_T"] if v[0] else 0.0)
           for k, v in sel.items()}
    cg = {f"{nm}|{q}": C[(nm, q)]["gain_T"] for nm in names for q in CLIPS}
    return dict(sel=res, cand_gain=cg, oracle=max(0.0, max(C[(nm, .995)]["gain_T"] for nm in names)),
                oracle_any=max(0.0, max(cg.values())), n_V=len(V), n_M=len(M), probe_sizes=probe,
                B={nm: C[(nm, .995)]["B"] for nm in names},
                sd_D={nm: float(C[(nm, .995)]["D"].std()) for nm in names})


def unit(u):
    t0 = time.time()
    out = cov_unit(u) if u["kind"] == "cov" else real_unit(u)
    out.update({k: u[k] for k in u if k != "cost"})
    out["time_s"] = time.time() - t0
    return out
