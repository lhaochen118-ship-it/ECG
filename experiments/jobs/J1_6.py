"""J1.6 — proposal ranking weight beta in {0, 0.5, 1} (decides defaults: beta). Not blocking.

SYN-MIX / SYN-SHIFT, n=2000, 5 seeds; same draw for all beta (paired). Success: beta=0.5 not worse than beta=0 in
support and better out of support. Failure (beta=0 wins both) -> drop the beta term.
"""
import numpy as np

from bench import synth
from experiments.jobs.common import fit_egc, rmse

SEEDS, BETAS = 5, (0.0, 0.5, 1.0)


def units(cfg):
    return [dict(uid=f"seed{s}-b{b}", seed=s, beta=b, est_s=12.0) for s in range(SEEDS) for b in BETAS]


def run(u):
    rng = np.random.default_rng(16_000 + u["seed"])
    X = synth.draw_mix(2000, rng); y = synth.f_mix(X) + rng.normal(size=2000)
    Xt = synth.draw_mix(10_000, rng); ft = synth.f_mix(Xt)
    ex = {sh: synth.draw_mix(4000, rng, shift=sh) for sh in (0.25, 0.5)}
    m = fit_egc(X, y, u["seed"], beta=u["beta"])
    m.refit(X, y)
    r = dict(beta=u["beta"], seed=u["seed"], n_certified_steps=len(m.steps_),
             rmse_in_support=rmse(m.predict(Xt, refit=True), ft), fit_s=round(m.wall_fit_, 3))
    for sh, Xe in ex.items():
        r[f"rmse_extrapolation_{sh}"] = rmse(m.predict(Xe, refit=True), synth.f_mix(Xe))
    return [r]


def reduce(rows, cfg):
    m = lambda b, k: float(np.mean([r[k] for r in rows if r["beta"] == b]))
    keys = ("rmse_in_support", "rmse_extrapolation_0.25", "rmse_extrapolation_0.5", "n_certified_steps")
    table = {str(b): {k: m(b, k) for k in keys} for b in BETAS}
    in_ok = m(0.5, "rmse_in_support") <= m(0.0, "rmse_in_support")
    ex_ok = all(m(0.5, f"rmse_extrapolation_{s}") < m(0.0, f"rmse_extrapolation_{s}") for s in (0.25, 0.5))
    b0_wins = (m(0.0, "rmse_in_support") < m(0.5, "rmse_in_support")
               and all(m(0.0, f"rmse_extrapolation_{s}") < m(0.5, f"rmse_extrapolation_{s}") for s in (0.25, 0.5)))
    return dict(gate=None, result="SUPPORT" if in_ok and ex_ok else ("REFUTE" if b0_wins else "MIXED"),
                decision="beta=0.5" if not b0_wins else "REVIEW: beta=0 wins both (log in DECISIONS)",
                table=table, rule="beta=0.5 not worse than beta=0 in support and better out of support")
