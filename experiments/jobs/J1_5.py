"""J1.5 — screening on small real regression sets (H04, H10). Gate G1c.

6 OpenML sets frozen in bench/datasets_manifest.json (ids + md5 + sha256 pinned before running, plan §20.2);
5 random 80/20 splits; default configuration, no tuning. Methods (all see the same split, paired):
  EGC        default EGC (cert on S/V, then refit on the whole train set = default predictor)
  Memory     memory-only, same kernel memory fitted on the whole train set (same gamma rule, same novelty-gate
             default as EGC: configs/egc_default.json)
  HGB        HistGradientBoostingRegressor defaults
  ECL-v1     ECL v1 additive families, refit
  Ridge      StandardScaler + median impute + Ridge(alpha=1.0) (defaults)
G1c: EGC not significantly worse than Memory on 6/6 (bootstrap CI over splits of the RMSE difference entirely
> 0 = significantly worse, plan §20.2) and RMSE(EGC) <= 1.10 x RMSE(HGB) on >= 4/6.
"""
import numpy as np

from bench.datasets import J15, load
from bench.stats import boot_ci
from experiments.jobs.common import defaults, defaults_hash, ecl_v1, fit_egc, hgb, memory_baseline, rmse

SPLITS = 5
TEST_FRAC = 0.2
_N = dict(concrete=1030, airfoil=1503, energy_efficiency=768, abalone=4177, wine_quality=4898,
          california_housing=5000)


def units(cfg):
    out = []
    for di, name in enumerate(J15):
        n = 0.8 * _N[name]
        for s in range(SPLITS):
            out.append(dict(uid=f"{name}-split{s}", dataset=name, di=di, split=s,
                            est_s=round(3 + 2 * 6.0 * (n / 2000) ** 1.3, 1)))
    return out


def _ridge(X, y):
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=1.0)).fit(X, y)


def run(u):
    import time
    X, y, _, man = load(u["dataset"])
    rng = np.random.default_rng(15_000_000 + 1000 * u["di"] + u["split"])
    perm = rng.permutation(len(y))
    n_te = int(round(TEST_FRAC * len(y)))
    te, tr = perm[:n_te], perm[n_te:]
    Xtr, ytr, Xte, yte = X[tr], y[tr], X[te], y[te]
    seed = 1000 * u["di"] + u["split"]
    res = {}

    t0 = time.time()
    m = fit_egc(Xtr, ytr, seed)
    m.refit(Xtr, ytr)
    res["EGC"] = (m.predict(Xte, refit=True), time.time() - t0, len(m.steps_))
    t0 = time.time()
    mem = memory_baseline(Xtr, ytr, seed, familiarity=defaults()["memory"]["novelty_gate"])
    res["Memory"] = (mem(Xte), time.time() - t0, None)
    t0 = time.time()
    h = hgb(Xtr, ytr, seed)
    res["HGB"] = (h.predict(Xte), time.time() - t0, None)
    t0 = time.time()
    e = ecl_v1(Xtr, ytr, seed)
    res["ECL-v1"] = (e.predict(Xte, refit=True), time.time() - t0, len(e.steps_))
    t0 = time.time()
    r = _ridge(Xtr, ytr)
    res["Ridge"] = (r.predict(Xte), time.time() - t0, None)

    dh = defaults_hash()
    return [dict(dataset=u["dataset"], openml_id=man["openml_id"], split=u["split"], method=k,
                 rmse=rmse(p, yte), fit_time=round(t, 3), n_certified_steps=k_steps, n_train=len(tr),
                 n_test=n_te, defaults_hash=dh) for k, (p, t, k_steps) in res.items()]


def reduce(rows, cfg):
    by = {}
    for r in rows:
        by.setdefault(r["dataset"], {}).setdefault(r["method"], {})[r["split"]] = r["rmse"]
    table, mem_ok, hgb_ok = {}, 0, 0
    complete = all(len(by.get(d, {}).get(mth, {})) == SPLITS for d in J15
                   for mth in ("EGC", "Memory", "HGB", "ECL-v1", "Ridge"))
    for d, mm in sorted(by.items()):
        sp = sorted(set.intersection(*[set(v) for v in mm.values()]))
        mean = {k: float(np.mean([v[s] for s in sp])) for k, v in mm.items()}
        order = sorted(mean, key=mean.get)
        diff = [mm["EGC"][s] - mm["Memory"][s] for s in sp]
        ci = boot_ci(diff, seed=15)
        worse_mem = ci[1] > 0
        ratio_hgb = mean["EGC"] / mean["HGB"]
        mem_ok += not worse_mem
        hgb_ok += ratio_hgb <= 1.10
        table[d] = dict(rmse=mean, rank={k: order.index(k) + 1 for k in order}, egc_minus_memory_ci=ci,
                        egc_sig_worse_than_memory=worse_mem, egc_over_hgb=ratio_hgb, splits=len(sp),
                        mean_certified_steps=float(np.mean([r["n_certified_steps"] for r in rows
                                                            if r["dataset"] == d and r["method"] == "EGC"])))
    n = len(J15)
    ok = complete and mem_ok == n and hgb_ok >= 4
    hashes = sorted({r.get("defaults_hash") for r in rows})
    return dict(gate="G1c", result="PASS" if ok else "FAIL", complete=complete, not_worse_than_memory=f"{mem_ok}/{n}",
                within_10pct_of_hgb=f"{hgb_ok}/{n}", defaults_hashes=hashes, table=table,
                rule="EGC not significantly worse than memory-only on 6/6 and RMSE <= 1.1 x HGB on >= 4/6",
                on_fail="H04 violated -> stop and fix; only HGB fails -> still run J2.0, prioritise D20/D21")
