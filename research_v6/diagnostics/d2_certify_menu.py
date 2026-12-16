"""D2 — post-hoc EXPLORATORY diagnostic on V5 DEVELOPMENT tasks only (not a confirmation; changes no rule).

Question: can the SABER certificate machinery be useful as a SAFETY LAYER FOR RETRAINING? Menu of candidates built
WITHOUT V (H+S only): F (incumbent), SABER patch F+clip(G) (a=1, global), retrain_HS, recent_only_S, recency_weighted_HS
(temporal). Each candidate c is written as a clipped residual vs F: c~ = F + clip(c - F, +-M_c), M_c = .995 quantile of
|c - F| on S rows (no V). D_c = huber(y,F) - huber(y,c~) in [-delta*M_c, delta*M_c]. Betting lower CS on V at alpha/K
(Bonferroni over K candidates, alpha=.025), no shift penalty (V-window regime). Selection = candidate with the largest
LCB among LCB>0; else keep F. Reports per unit: LCB, certified flags, selected, and the TRUE T_eval gain of every
candidate (T labels opened last), so safety (certified => true gain > 0) and regret vs the oracle can be read.
Also the PPI/control-variate variant (I-16): LCB on V of D - g(X) plus the exact unlabeled-target mean of g on U_T^mass,
g = candidate-free prediction of D fitted on S (here: g = 0, i.e. not run) -> left for the batch.
usage: python -m research_v6.diagnostics.d2_certify_menu <out.json> [workers]
"""
from __future__ import annotations

import json
import sys
from multiprocessing import get_context

import numpy as np

from research_v5.common.splits import check_isolation
from research_v5.experiments.e3_real import MAX_SHAPE, _lgb, fit_es, load_task, to_numeric
from research_v6.common.betting_cs import lower_cs_batch
from research_v6.common.core import make_rng
from research_v6.experiments.w3_development import make_split
from research_v6.saber import pipeline as P
from research_v6.saber.local_patch import huber

ALPHA = 0.025
SPECS = [(t, d, s) for s in range(3) for (t, d) in
         [("bike_sharing_dc", "E3"), ("bike_sharing_dc", "E3b"), ("wind_ireland", "E3"), ("wind_ireland", "E3b"),
          ("california_housing", "IID"), ("diamonds", "IID"), ("house_prices_ames", "IID"),
          ("employee_salaries", "IID"), ("moneyball", "IID")]]


def run(spec):
    task, des, seed = spec
    import lightgbm as lgb
    tid = {"E3": "R3-01", "E3b": "R3-02", "IID": "R3-03"}[des]
    rng = make_rng(tid, seed, f"full|{des}|{task}")
    X, y, meta = load_task(task)
    Xn = to_numeric(X)
    sp = make_split(task, des, rng, Xn, y, meta)
    assert check_isolation(sp, None, meta.get("groups"))
    H, S, V, TE = sp["H"], sp["S"], sp["V"], sp["TE"]
    F, _ = fit_es(Xn[H], y[H], rng)
    imp = F.booster_.feature_importance("gain")
    top = [int(j) for j in np.argsort(-imp)[:MAX_SHAPE]] if Xn.shape[1] > MAX_SHAPE else None
    plan = P.build(F, Xn[S], Xn[S], y[S], seed=int(rng.integers(2 ** 31 - 1)), shape_features=top)
    d = plan["huber_delta"]
    cands = {"saber_global_a1": lambda Z: F.predict(Z) + plan["builder"].G(Z)}
    R_HS, _ = fit_es(np.vstack([Xn[H], Xn[S]]), np.r_[y[H], y[S]], rng)
    R_S, _ = fit_es(Xn[S], y[S], rng)
    cands["retrain_HS"] = R_HS.predict
    cands["recent_only_S"] = R_S.predict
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
    K = len(cands)
    FS, FV, FT = F.predict(Xn[S]), F.predict(Xn[V]), F.predict(Xn[TE])
    res = {}
    for nm, f in cands.items():
        Mc = float(np.quantile(np.abs(f(Xn[S]) - FS), 0.995))
        cV = FV + np.clip(f(Xn[V]) - FV, -Mc, Mc)
        D = huber(y[V], FV, d) - huber(y[V], cV, d)
        B = d * Mc
        L = float(lower_cs_batch([D], [B], [ALPHA / K])[0]) if B > 0 else 0.0
        cT = FT + np.clip(f(Xn[TE]) - FT, -Mc, Mc)
        gT = float(np.mean(huber(y[TE], FT, d) - huber(y[TE], cT, d)))
        rel = gT / float(np.mean(huber(y[TE], FT, d)))
        res[nm] = dict(LCB=L, cert=L > 0, muV=float(D.mean()), B=B, gain_T=gT, rel_gain_T=rel)
    certd = {k: v for k, v in res.items() if v["cert"]}
    sel = max(certd, key=lambda k: certd[k]["LCB"]) if certd else "F"
    oracle = max(res, key=lambda k: res[k]["gain_T"])
    return dict(task=task, design=des, seed=seed, n_V=len(V), K=K, cands=res, selected=sel,
                selected_gain_T=res[sel]["gain_T"] if sel != "F" else 0.0,
                oracle=oracle, oracle_gain_T=max(0.0, res[oracle]["gain_T"]))


if __name__ == "__main__":
    out, w = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4
    res = []
    with get_context("spawn").Pool(w) as Pl:
        for i, r in enumerate(Pl.imap_unordered(run, SPECS), 1):
            res.append(r)
            json.dump(res, open(out, "w"), indent=1, default=float)
            print(f"\r[{'#' * (20 * i // len(SPECS)):<20}] {100 * i / len(SPECS):5.1f}% D2", end="", flush=True)
    print()
