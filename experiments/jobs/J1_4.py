"""J1.4 — novelty gating and extrapolation (decides defaults: familiarity). Not blocking.

SYN-MIX / SYN-SHIFT (x0 in [1,1.25] and [1,1.5]), n=2000, 5 seeds. OFAT familiarity on/off; baselines ECL-v1, HGB.
All methods see the same draw per seed (paired). Success: familiarity=True lowers extrapolation RMSE by >=10% and
does not worsen in-support RMSE by >2%.
"""
import numpy as np

from bench import synth
from experiments.jobs.common import ecl_v1, fit_egc, hgb, rmse

SEEDS = 5


def units(cfg):
    return [dict(uid=f"seed{s}", seed=s, est_s=30.0) for s in range(SEEDS)]


def run(u):
    rng = np.random.default_rng(14_000 + u["seed"])
    X = synth.draw_mix(2000, rng); y = synth.f_mix(X) + rng.normal(size=2000)
    Xt = synth.draw_mix(10_000, rng); ft = synth.f_mix(Xt)
    ex = {sh: synth.draw_mix(4000, rng, shift=sh) for sh in (0.25, 0.5)}
    preds = {}
    for fam in (True, False):
        m = fit_egc(X, y, u["seed"], familiarity=fam)
        m.refit(X, y)
        preds[f"EGC(fam={fam})"] = (lambda Z, m=m: m.predict(Z, refit=True), len(m.steps_))
    e = ecl_v1(X, y, u["seed"])
    preds["ECL-v1"] = (lambda Z: e.predict(Z, refit=True), len(e.steps_))
    h = hgb(X, y, u["seed"])
    preds["HGB"] = (h.predict, None)
    rows = []
    for name, (p, k) in preds.items():
        r = dict(method=name, seed=u["seed"], n_certified_steps=k, rmse_in_support=rmse(p(Xt), ft))
        for sh, Xe in ex.items():
            r[f"rmse_extrapolation_{sh}"] = rmse(p(Xe), synth.f_mix(Xe))
        rows.append(r)
    return rows


def reduce(rows, cfg):
    m = lambda meth, k: float(np.mean([r[k] for r in rows if r["method"] == meth]))
    on, off = "EGC(fam=True)", "EGC(fam=False)"
    rel_ex = {sh: 1 - m(on, f"rmse_extrapolation_{sh}") / m(off, f"rmse_extrapolation_{sh}") for sh in (0.25, 0.5)}
    rel_in = m(on, "rmse_in_support") / m(off, "rmse_in_support") - 1
    ok = all(v >= 0.10 for v in rel_ex.values()) and rel_in <= 0.02
    table = {meth: {k: m(meth, k) for k in ("rmse_in_support", "rmse_extrapolation_0.25", "rmse_extrapolation_0.5")}
             for meth in sorted({r["method"] for r in rows})}
    return dict(gate=None, decision="familiarity=True" if ok else "REVIEW familiarity default (log in DECISIONS)",
                result="SUPPORT" if ok else "NOT_SUPPORTED", extrap_gain=rel_ex, in_support_cost=rel_in, table=table,
                rule="familiarity=True: extrapolation RMSE -10% or better, in-support RMSE worse by <= 2%")
