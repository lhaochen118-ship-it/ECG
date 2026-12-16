"""D1 — post-hoc EXPLORATORY diagnostic on V5 DEVELOPMENT tasks only (never a confirmation; no rule is changed by it).

Question: why does SABER (L_w=.25) certify 0/100 W3 units? Is the shift penalty kappa the bottleneck, and how much would
(a) a Cauchy-Schwarz penalty, (b) the sharp marginal-sensitivity (CVaR) penalty, and (c) a propensity-logit coordinate
change it? Re-creates the W3 unit exactly (same rng stream as w3_development.unit up to the plan), then per active bin j
and scale a reports:
  mu      = mean_V D,   L = betting lower CS at alpha/(nA*4) (as SABER),   B = delta*a*M_j,   h_j, Gamma = e^{.25 h_j}
  k_gruss = B/2 (Gamma-1)                           (SABER, T1)
  k_cs    = (Gamma-1)/(2 sqrt Gamma) * sd_V(D)        (Cauchy-Schwarz + Bhatia-Davis, plug-in sd)
  k_msm   = mu - min_{a'} [a' mu + (1-a') LCVaR_{tau(a')}(D)]   (sharp joint (x,y) adversary, plug-in)
  Gamma*_gruss / Gamma*_cs / Gamma*_msm = largest Gamma with L - k > 0 (breakdown radius)
Also: within-bin spread of a cross-fitted logit P(T|x) classifier (U_S^design vs U_T^mass), i.e. a plug-in estimate of
the real within-bin log density-ratio range (q05..q95), to compare with the assumed L_w*h_j.
usage: python -m research_v6.diagnostics.d1_penalty_anatomy <out.json> [task:design:seed ...]
"""
from __future__ import annotations

import json
import sys

import numpy as np

from research_v5.common.splits import check_isolation
from research_v5.experiments.e3_real import MAX_SHAPE, fit_es, load_task, to_numeric
from research_v6.common.betting_cs import lower_cs_batch
from research_v6.common.core import make_rng
from research_v6.experiments.w3_development import make_split
from research_v6.saber import pipeline as P
from research_v6.saber.local_patch import huber

SCALES = (0.25, 0.5, 0.75, 1.0)


def lcvar(d, tau):
    """mean of the lower tau-tail of the empirical law of d (fractional atom handled exactly)."""
    s = np.sort(d)
    n = len(s)
    k = tau * n
    i = int(np.floor(k))
    tot = s[:i].sum() + (k - i) * (s[i] if i < n else 0.0)
    return tot / k


def msm_lower(d, gamma):
    """min over normalised weights w in [a', gamma a'], E w = 1, of E[w d]  (sharp; two-level solution)."""
    mu = d.mean()
    if gamma <= 1 + 1e-12:
        return mu
    best = mu
    for ap in np.linspace(1 / gamma, 1, 201)[:-1]:
        tau = (1 - ap) / (gamma * ap - ap)
        tau = min(max(tau, 1e-9), 1.0)
        best = min(best, ap * mu + (1 - ap) * lcvar(d, tau))
    return best


def breakdown(L, pen_fn, gmax=50.0):
    """largest Gamma in [1, gmax] with L - pen(Gamma) > 0 (pen increasing in Gamma); 1.0 if none."""
    if L <= 0:
        return 1.0
    lo, hi = 1.0, gmax
    if L - pen_fn(hi) > 0:
        return gmax
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if L - pen_fn(mid) > 0 else (lo, mid)
    return lo


def propensity_spread(XS, XM, bS, bM, J, rng):
    import lightgbm as lgb
    X = np.vstack([XS, XM])
    z = np.r_[np.zeros(len(XS)), np.ones(len(XM))]
    b = np.r_[bS, bM]
    fold = rng.integers(0, 2, len(z))
    lo = np.zeros(len(z))
    for f in (0, 1):
        m = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.05, num_leaves=15, min_child_samples=50,
                               n_jobs=4, verbose=-1, random_state=int(rng.integers(2 ** 31 - 1)))
        m.fit(X[fold != f], z[fold != f])
        p = np.clip(m.predict_proba(X[fold == f])[:, 1], 1e-4, 1 - 1e-4)
        lo[fold == f] = np.log(p / (1 - p))
    from sklearn.metrics import roc_auc_score
    out = dict(auc=float(roc_auc_score(z, lo)), bins={})
    for j in range(J):
        s = lo[(b == j) & (z == 0)]
        if len(s) > 30:
            q05, q95 = np.quantile(s, [0.05, 0.95])
            out["bins"][j] = dict(n=int(len(s)), logratio_range_q05_q95=float(q95 - q05),
                                  Gamma_hat=float(np.exp(q95 - q05)))
    return out


def run(task, des, seed):
    tid = {"E3": "R3-01", "E3b": "R3-02", "IID": "R3-03"}[des]
    rng = make_rng(tid, seed, f"full|{des}|{task}")             # same stream as w3_development.unit at level full
    X, y, meta = load_task(task)
    Xn = to_numeric(X)
    sp = make_split(task, des, rng, Xn, y, meta)
    assert check_isolation(sp, None, meta.get("groups"))
    H, S, V, M = sp["H"], sp["S"], sp["V"], sp["M"]
    F, _ = fit_es(Xn[H], y[H], rng)
    imp = F.booster_.feature_importance("gain")
    top = [int(j) for j in np.argsort(-imp)[:MAX_SHAPE]] if Xn.shape[1] > MAX_SHAPE else None
    plan = P.build(F, Xn[S], Xn[S], y[S], seed=int(rng.integers(2 ** 31 - 1)), shape_features=top)
    J, act, caps, h, d = plan["partition"].J, plan["active"], plan["caps"], plan["h"], plan["huber_delta"]
    bV, bS, bM = plan["assign"](Xn[V]), plan["assign"](Xn[S]), plan["assign"](Xn[M])
    FV, GV, yV = F.predict(Xn[V]), plan["builder"].G(Xn[V]), y[V]
    nA = int(np.sum(act))
    aj = 0.025 / max(nA * len(SCALES), 1)
    rows = []
    for j in range(J):
        if not act[j]:
            continue
        m = bV == j
        for a in SCALES:
            B = float(d * a * caps[j])
            D = huber(yV[m], FV[m], d) - huber(yV[m], FV[m] + a * np.clip(GV[m], -caps[j], caps[j]), d)
            L = float(lower_cs_batch([D], [B], [aj])[0])
            sd = float(D.std(ddof=1))
            mu = float(D.mean())
            G = float(np.exp(0.25 * h[j]))
            kg = lambda g: 0.5 * B * (g - 1)                          # noqa: E731
            kc = lambda g: (g - 1) / (2 * np.sqrt(g)) * sd            # noqa: E731
            km = lambda g: mu - msm_lower(D, g)                       # noqa: E731
            rows.append(dict(bin=j, a=a, n=int(m.sum()), mu=mu, L=L, sd=sd, B=B, h=float(h[j]), Gamma_Lw25=G,
                             k_gruss=kg(G), k_cs=kc(G), k_msm=km(G),
                             l_gruss=L - kg(G), l_cs=L - kc(G), l_msm=L - km(G),
                             Gstar_gruss=breakdown(L, kg), Gstar_cs=breakdown(L, kc), Gstar_msm=breakdown(L, km)))
    prop = propensity_spread(Xn[S], Xn[M], bS, bM, J, np.random.default_rng(seed + 7))
    return dict(task=task, design=des, seed=seed, n_V=int(len(V)), J=J, active=act.tolist(), rows=rows,
                propensity=prop)


if __name__ == "__main__":
    out = sys.argv[1]
    specs = sys.argv[2:] or ["bike_sharing_dc:E3b:0", "wind_ireland:E3b:0", "california_housing:IID:0",
                             "diamonds:IID:0", "moneyball:IID:0"]
    res = []
    for i, s in enumerate(specs, 1):
        t, des, sd = s.split(":")
        res.append(run(t, des, int(sd)))
        print(f"\r[{'#' * (20 * i // len(specs)):<20}] {100 * i / len(specs):5.1f}% D1", end="", flush=True)
        json.dump(res, open(out, "w"), indent=1, default=float)
    print()
