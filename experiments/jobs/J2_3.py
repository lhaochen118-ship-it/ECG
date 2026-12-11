"""J2.3 — sample-size scaling: is the gain of consolidation over pure memory largest at moderate n? Not blocking.

Registry: SYN-MIX and SYN-ADD (low-dimensional additive + high-dimensional noise); n in {300, 1000, 5000}; 5 seeds.
Baselines: memory-only (kernel memory on all training data), ECL-v1. Metrics: rmse, gain_vs_memory, log_log_slope.
Success: "gain_vs_memory có cực đại trong miền; độ dốc log-log của EGC dốc hơn memory-only trên SYN-ADD."
Failure: "gain đơn điệu, hoặc độ dốc không khác."

Choices (the registry gives no sigma / d for this job):
  * SYN-MIX: d=15, sigma=1 (the SYN-MIX default of J1.4/J1.6), out-of-support set x0 ~ U[1, 1.5] (4 000 pts).
  * SYN-ADD: d=20 ("nhiễu chiều cao": 15 pure-noise features), sigma=0.5 (Var f_add ~ 0.86, SNR ~ 3.4, close to
    SYN-MIX at sigma=1); in-support test set only (SYN-ADD defines no shift). Same sigma/d grid point as J3.5 d=20.
  * EGC prediction = refit on S u V (defaults_egc.refit); the certified S-model is reported too.
  * gain_vs_memory = RMSE(memory-only) - RMSE(EGC), in support (Proposition 12: Gain(n) = R(u0_n) - R(u_out,n)).
One unit = one (dataset, n, seed) draw; all methods see the same draw (paired).
"""
import numpy as np

from bench import synth
from bench.stats import boot_ci, loglog_slope
from experiments.jobs.common import chunked, ecl_v1, fit_egc, memory_baseline, rmse

DATASETS = ("mix", "add")
NS = (300, 1000, 5000)
SEEDS = 5
SIGMA_MIX, SIGMA_ADD, D_ADD = 1.0, 0.5, 20
_EST = {300: 3.0, 1000: 8.0, 5000: 120.0}


def units(cfg):
    return [dict(uid=f"{ds}-n{n}-s{s}", dataset=ds, n=n, seed=s, est_s=_EST[n])
            for ds in DATASETS for n in NS for s in range(SEEDS)]


def _draw(ds, n, rng):
    if ds == "mix":
        return synth.syn_mix(n, SIGMA_MIX, rng, shift=0.5)
    return synth.syn_add(n, D_ADD, SIGMA_ADD, rng)


def run(u):
    rng = np.random.default_rng(23_000_000 + 100_000 * DATASETS.index(u["dataset"]) + 1000 * NS.index(u["n"])
                                + u["seed"])
    D = _draw(u["dataset"], u["n"], rng)
    X, y, Xt, ft = D["X"], D["y"], D["Xt"], D["ft"]
    m = fit_egc(X, y, u["seed"])
    m.refit(X, y)
    mem = memory_baseline(X, y, u["seed"])
    e = ecl_v1(X, y, u["seed"])
    preds = {"egc": lambda Z: chunked(lambda A: m.predict(A, refit=True), Z),
             "egc_S": lambda Z: chunked(m.predict, Z),
             "memory": mem,
             "ecl": lambda Z: chunked(lambda A: e.predict(A, refit=True), Z)}
    row = dict(dataset=u["dataset"], n=u["n"], seed=u["seed"],
               sigma=SIGMA_MIX if u["dataset"] == "mix" else SIGMA_ADD, d=X.shape[1],
               n_certified_steps=len(m.steps_), n_path=len(m.path_), blocks=[s["spec"].name() for s in m.steps_],
               n_steps_ecl=len(e.steps_), fit_s=round(m.wall_fit_, 3))
    for k, p in preds.items():
        row[f"rmse_{k}"] = rmse(p(Xt), ft)
        if "Xe" in D:
            row[f"rmse_ex_{k}"] = rmse(p(D["Xe"]), D["fe"])
    row["gain_vs_memory"] = row["rmse_memory"] - row["rmse_egc"]
    row["gain_vs_memory_rel"] = row["gain_vs_memory"] / row["rmse_memory"]
    return [row]


def _seed_slopes(rs, key):
    """Per-seed log-log slope of RMSE over the n grid (seed index s defines one replicate curve)."""
    out = []
    for s in range(SEEDS):
        v = {r["n"]: r[key] for r in rs if r["seed"] == s}
        if all(n in v for n in NS):
            out.append(loglog_slope(NS, [v[n] for n in NS]))
    return out


def reduce(rows, cfg):
    rows = [r for r in rows if r.get("job", "J2.3") == "J2.3"]
    complete = all(sum(1 for r in rows if r["dataset"] == ds and r["n"] == n) == SEEDS for ds in DATASETS for n in NS)
    out, interior = {}, {}
    for ds in DATASETS:
        rs = [r for r in rows if r["dataset"] == ds]
        mean = lambda n, k: float(np.mean([r[k] for r in rs if r["n"] == n])) if any(r["n"] == n for r in rs) \
            else None
        keys = ["rmse_egc", "rmse_egc_S", "rmse_memory", "rmse_ecl", "gain_vs_memory", "gain_vs_memory_rel",
                "n_certified_steps"] + (["rmse_ex_egc", "rmse_ex_memory", "rmse_ex_ecl"] if ds == "mix" else [])
        table = {str(n): {k: mean(n, k) for k in keys} for n in NS}
        g = [table[str(n)]["gain_vs_memory"] for n in NS]
        have = [i for i, v in enumerate(g) if v is not None]
        interior[ds] = bool(len(have) == len(NS) and g[1] > g[0] and g[1] > g[2])
        slopes = {k: (loglog_slope(NS, [table[str(n)][f"rmse_{k}"] for n in NS])
                      if all(table[str(n)][f"rmse_{k}"] is not None for n in NS) else None)
                  for k in ("egc", "egc_S", "memory", "ecl")}
        d_slope = [a - b for a, b in zip(_seed_slopes(rs, "rmse_egc"), _seed_slopes(rs, "rmse_memory"))]
        m, lo, hi = boot_ci(d_slope) if d_slope else (None, None, None)
        out[ds] = dict(table=table, gain_interior_max=interior[ds],
                       argmax_gain_n=NS[max(have, key=lambda i: g[i])] if have else None, log_log_slope=slopes,
                       slope_diff_egc_minus_memory=dict(mean=m, lo=lo, hi=hi, n_seeds=len(d_slope)),
                       egc_steeper=bool(len(d_slope) >= 2 and hi < 0))
    ok = complete and interior["mix"] and interior["add"] and out["add"]["egc_steeper"]
    return dict(gate=None, result="PASS" if ok else "FAIL", complete=complete, datasets=out,
                rule="gain_vs_memory (mean RMSE_memory - RMSE_EGC over seeds) has an interior maximum (n=1000) on "
                     "SYN-MIX and on SYN-ADD, AND on SYN-ADD the EGC log-log slope of RMSE vs n is steeper than "
                     "memory-only (95% bootstrap CI of per-seed slope difference EGC - memory entirely < 0)")
