"""J3.5 — numerical check of the rate-relief proposition (Proposition 9). Into G3.

Registry: SYN-ADD, d in {5, 20}, n in {500, 1000, 2000, 4000}, 5 seeds; baseline memory-only; metric log_log_slope.
Success: "Độ dốc EGC ít phụ thuộc d; memory-only xấu đi rõ theo d." Failure: "Không khác biệt."
H21 support rule: "Độ dốc khác có ý nghĩa giữa d=5 và d=20 cho bộ nhớ, không cho EGC."
Choices: sigma = 0.5 (registry gives none; same as J2.3's SYN-ADD), in-support test set of 10 000 points,
EGC prediction = refit on S u V (defaults_egc.refit; certified S-model reported too). Slope = OLS slope of
log RMSE vs log n (bench.stats.loglog_slope); per-seed slopes (seed index s = one replicate curve over the n grid).
One unit = one (d, n, seed) draw; EGC and memory-only see the same draw.
"""
import numpy as np

from bench import synth
from bench.stats import loglog_slope
from experiments.jobs.common import chunked, fit_egc, memory_baseline, rmse

DS = (5, 20)
NS = (500, 1000, 2000, 4000)
SEEDS = 5
SIGMA = 0.5
METHODS = ("egc", "egc_S", "memory")
_EST = {500: 3.0, 1000: 7.0, 2000: 20.0, 4000: 75.0}


def units(cfg):
    return [dict(uid=f"d{d}-n{n}-s{s}", d=d, n=n, seed=s, est_s=_EST[n]) for d in DS for n in NS for s in range(SEEDS)]


def run(u):
    rng = np.random.default_rng(35_000_000 + 100_000 * DS.index(u["d"]) + 1000 * NS.index(u["n"]) + u["seed"])
    D = synth.syn_add(u["n"], u["d"], SIGMA, rng)
    X, y, Xt, ft = D["X"], D["y"], D["Xt"], D["ft"]
    m = fit_egc(X, y, u["seed"])
    m.refit(X, y)
    mem = memory_baseline(X, y, u["seed"])
    return [dict(d=u["d"], n=u["n"], seed=u["seed"], sigma=SIGMA,
                 rmse_egc=rmse(chunked(lambda A: m.predict(A, refit=True), Xt), ft),
                 rmse_egc_S=rmse(chunked(m.predict, Xt), ft), rmse_memory=rmse(mem(Xt), ft),
                 n_certified_steps=len(m.steps_), n_path=len(m.path_), blocks=[s["spec"].name() for s in m.steps_],
                 fit_s=round(m.wall_fit_, 3))]


def _boot_diff(a, b, B=10_000, seed=0):
    """Percentile bootstrap CI of mean(a) - mean(b) for two independent samples."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 2 or len(b) < 2:
        return dict(mean=float(np.mean(a) - np.mean(b)) if len(a) and len(b) else None, lo=None, hi=None)
    rng = np.random.default_rng(seed)
    d = a[rng.integers(0, len(a), (B, len(a)))].mean(1) - b[rng.integers(0, len(b), (B, len(b)))].mean(1)
    lo, hi = np.quantile(d, [0.025, 0.975])
    return dict(mean=float(a.mean() - b.mean()), lo=float(lo), hi=float(hi))


def reduce(rows, cfg):
    rows = [r for r in rows if r.get("job", "J3.5") == "J3.5"]
    complete = all(sum(1 for r in rows if r["d"] == d and r["n"] == n) == SEEDS for d in DS for n in NS)
    table, seed_slopes, pooled = {}, {}, {}
    for d in DS:
        rs = [r for r in rows if r["d"] == d]
        for k in METHODS:
            means = [np.mean([r[f"rmse_{k}"] for r in rs if r["n"] == n]) if any(r["n"] == n for r in rs)
                     else np.nan for n in NS]
            table[f"{k}-d{d}"] = {str(n): (float(v) if np.isfinite(v) else None) for n, v in zip(NS, means)}
            pooled[f"{k}-d{d}"] = loglog_slope(NS, means) if np.all(np.isfinite(means)) else None
            sl = []
            for s in range(SEEDS):
                v = {r["n"]: r[f"rmse_{k}"] for r in rs if r["seed"] == s}
                if all(n in v for n in NS):
                    sl.append(loglog_slope(NS, [v[n] for n in NS]))
            seed_slopes[f"{k}-d{d}"] = sl
    # slope(d=20) - slope(d=5): > 0 means the learning curve is flatter (slower rate) with 15 extra noise features
    dslope = {k: _boot_diff(seed_slopes[f"{k}-d20"], seed_slopes[f"{k}-d5"]) for k in METHODS}
    sig = lambda c: c["lo"] is not None and (c["lo"] > 0 or c["hi"] < 0)
    mem_worse = dslope["memory"]["lo"] is not None and dslope["memory"]["lo"] > 0
    egc_flat = dslope["egc"]["lo"] is not None and not sig(dslope["egc"])
    smaller = (dslope["egc"]["mean"] is not None and dslope["memory"]["mean"] is not None
               and abs(dslope["egc"]["mean"]) < abs(dslope["memory"]["mean"]))
    ok = complete and mem_worse and egc_flat and smaller
    return dict(gate="G3", result="PASS" if ok else "FAIL", complete=complete, log_log_slope=pooled,
                slope_change_d20_minus_d5=dslope, memory_slope_worse_with_d=bool(mem_worse),
                egc_slope_not_different=bool(egc_flat), egc_change_smaller=bool(smaller), rmse_table=table,
                rule="memory-only: per-seed log-log slope of RMSE vs n differs significantly between d=20 and d=5 "
                     "(95% bootstrap CI of slope(d20)-slope(d5) entirely > 0, i.e. slower rate); EGC (refit): CI "
                     "contains 0 and |mean change| < memory-only's (H21)")
