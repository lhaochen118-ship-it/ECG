"""J2.2 — component ablation, OFAT from the CURRENT defaults (H14, H24). Not blocking.

Datasets: the 6 frozen J1.5 sets (80/20 splits) + SYN-MIX (n=2000, sigma=1, test 10 000 in-support, 4 000 with
x0 in [1, 1.5] for extrapolation). splits=3. Every variant sees the same split (paired).
Variants (plan list; defaults after D-004/D-005: novelty_gate=false, beta=0.5):
  default      EGC as configured (certified steps, refit on S∪V)
  no_gate      no certification: the whole S-path is consolidated (then the same refit)
  naive_oof    proposals scored in-sample instead of cross-fitted (EGC(naive_oof=True))
  beta0        ranking by the joint gain only (beta=0)
  no_novelty   the default has no novelty gate since D-004, so the OFAT flip is novelty ON (familiarity=True);
               the row keeps the plan's name and records familiarity=True
  no_refit     the certified predictor on S (memory conditioned on S only, no refit)
Success: no variant beats the default significantly. Test: per variant, relative RMSE difference
(variant/default - 1) averaged per dataset; cluster bootstrap over datasets (95% CI) and Wilcoxon over datasets
with Holm across the 5 variants; "beats significantly" = CI entirely < 0 AND Holm p < 0.05.
"""
import numpy as np

from bench import synth
from bench.datasets import J15, load
from experiments.jobs.common import defaults, egc_kwargs, fit_egc, rmse

SPLITS = 3
SETS = tuple(J15) + ("syn_mix",)
VARIANTS = ("no_gate", "naive_oof", "beta0", "no_novelty", "no_refit")
_N = dict(concrete=1030, airfoil=1503, energy_efficiency=768, abalone=4177, wine_quality=4898,
          california_housing=5000, syn_mix=2000)


def units(cfg):
    return [dict(uid=f"{ds}-split{s}", dataset=ds, di=i, split=s,
                 est_s=round(4 * (3 + 6.0 * (0.8 * _N[ds] / 2000) ** 1.3), 1))
            for i, ds in enumerate(SETS) for s in range(SPLITS)]


def _data(u, rng):
    if u["dataset"] == "syn_mix":
        X = synth.draw_mix(2000, rng)
        y = synth.f_mix(X) + rng.normal(size=2000)
        Xt = synth.draw_mix(10_000, rng)
        Xe = synth.draw_mix(4000, rng, shift=0.5)
        return X, y, Xt, synth.f_mix(Xt), Xe, synth.f_mix(Xe)
    X, y, _, _ = load(u["dataset"])
    perm = rng.permutation(len(y))
    n_te = int(round(0.2 * len(y)))
    return X[perm[n_te:]], y[perm[n_te:]], X[perm[:n_te]], y[perm[:n_te]], None, None


def run(u):
    rng = np.random.default_rng(22_000_000 + 1000 * u["di"] + u["split"])
    X, y, Xt, ft, Xe, fe = _data(u, rng)
    seed = 1000 * u["di"] + u["split"]
    fam_default = defaults()["memory"]["novelty_gate"]
    rows = []

    def add(variant, pred, m, **extra):
        r = dict(dataset=u["dataset"], split=u["split"], variant=variant, rmse=rmse(pred(Xt), ft),
                 rmse_extrapolation=rmse(pred(Xe), fe) if Xe is not None else None,
                 n_certified_steps=len(m.steps_), n_path=len(m.path_), oof_risk_min=float(min(m.oof_curves_[m.family_])),
                 fit_s=round(m.wall_fit_, 3), **extra)
        rows.append(r)

    m = fit_egc(X, y, seed)
    add("no_refit", lambda Z: m.predict(Z), m)
    m.refit(X, y)
    add("default", lambda Z: m.predict(Z, refit=True), m)
    ng = fit_egc(X, y, seed)                         # same fit, then consolidate the whole path
    ng.steps_ = list(ng.path_)
    ng.refit(X, y)
    add("no_gate", lambda Z: ng.predict(Z, refit=True), ng)
    for variant, over in (("naive_oof", dict(naive_oof=True)), ("beta0", dict(beta=0.0)),
                          ("no_novelty", dict(familiarity=not fam_default))):
        v = fit_egc(X, y, seed, **over)
        v.refit(X, y)
        add(variant, lambda Z, v=v: v.predict(Z, refit=True), v, **{k: val for k, val in over.items()})
    return rows


def reduce(rows, cfg):
    from bench.stats import holm
    from scipy.stats import wilcoxon
    by = {}
    for r in rows:
        by.setdefault((r["dataset"], r["split"]), {})[r["variant"]] = r
    complete = len(by) == len(SETS) * SPLITS and all(len(v) == len(VARIANTS) + 1 for v in by.values())
    out, pvals = {}, []
    rng = np.random.default_rng(22)
    for var in VARIANTS:
        per_ds = {}
        for (ds, _), vv in by.items():
            if var in vv and "default" in vv:
                per_ds.setdefault(ds, []).append(vv[var]["rmse"] / vv["default"]["rmse"] - 1)
        means = np.array([np.mean(v) for v in per_ds.values()])
        boots = means[rng.integers(0, len(means), size=(10_000, len(means)))].mean(1) if len(means) else np.array([np.nan])
        lo, hi = np.quantile(boots, [0.025, 0.975])
        p = 1.0 if len(means) < 2 or np.allclose(means, 0) else float(wilcoxon(means).pvalue)
        pvals.append(p)
        ex = [vv[var]["rmse_extrapolation"] / vv["default"]["rmse_extrapolation"] - 1 for vv in by.values()
              if var in vv and vv[var]["rmse_extrapolation"] is not None]
        out[var] = dict(mean_rel_diff=float(means.mean()) if len(means) else None, ci=[float(lo), float(hi)],
                        per_dataset={k: float(np.mean(v)) for k, v in per_ds.items()},
                        syn_mix_extrapolation_rel_diff=float(np.mean(ex)) if ex else None)
    adj = holm(pvals)
    beats = []
    for var, p in zip(VARIANTS, adj):
        out[var]["holm_p"] = float(p)
        out[var]["beats_default"] = bool(out[var]["ci"][1] < 0 and p < 0.05)
        if out[var]["beats_default"]:
            beats.append(var)
    return dict(gate=None, result="SUPPORT" if complete and not beats else ("REVIEW" if beats else "INCOMPLETE"),
                complete=complete, variants_beating_default=beats, table=out,
                rule="no variant beats the default significantly (cluster-bootstrap CI over datasets < 0 and Holm p<0.05)",
                on_fail="a simpler variant wins consistently -> change the default (log in DECISIONS, I6)")
