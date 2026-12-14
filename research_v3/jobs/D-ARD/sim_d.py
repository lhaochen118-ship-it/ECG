"""Track D W1: D1-ARD-REPRO (exact X1b units/arms) and D2-ARD-STABILITY (3 M2 budgets + GP-seed dispersion).
Usage: python sim_d.py {d1,d2,smoke} [--workers 4] [--out DIR] [--shard i/k]"""
import argparse, importlib.util, os, sys, time, tracemalloc, warnings
from pathlib import Path
import numpy as np

warnings.filterwarnings("ignore")
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT))
_s = importlib.util.spec_from_file_location("x1b", ROOT / "research_v2/jobs/X1b-D03R-CHEAP/sim_x1b.py")
x1b = importlib.util.module_from_spec(_s); _s.loader.exec_module(x1b)
d03 = x1b.d03

DEV, NS = x1b.DEV, x1b.NS
BUDGETS = {"M2_400_25": (400, 25), "M2_800_50": (800, 50), "M2_1200_75": (1200, 75)}
SEED_TASKS = ["bike_sharing_dc", "wind_ireland"]  # largest / smallest X1b M2-vs-B0 gain (fixed before D2)
SUB_BASE = 73_000_000                             # new train/test subsample seeds (X1b used 72,000,000+)


def data(slug, rep, ntr):
    from research_v1.lib import tasks
    X, y, meta = tasks.load(slug)
    _, tr, te = [s for s in tasks.splits(meta, y) if s[0] == rep][0]
    rng = np.random.default_rng(SUB_BASE + 1000 * DEV.index(slug) + 10 * rep + (ntr > 1000))
    tr = np.sort(rng.choice(tr, min(ntr, len(tr)), replace=False)); te = np.sort(rng.choice(te, min(2000, len(te)), replace=False))
    return X, np.asarray(y, float), tr, te


def m2(Zt, yt, Zq, rng, m, steps):
    mu, sd = Zt.mean(0), Zt.std(0) + 1e-12; Zt, Zq = (Zt - mu) / sd, (Zq - mu) / sd
    ls = x1b.ard_grad(Zt, yt, rng, m=m, steps=steps); A, B = Zt / ls, Zq / ls
    alpha, m0, lam = d03.krr(np.exp(-0.5 * d03.sqd(A, A)), yt)
    return m0 + np.exp(-0.5 * d03.sqd(B, A)) @ alpha, ls, lam


def warmup():
    """Untimed: import torch/ecl/lightgbm/sklearn-GP and run each code path once so arm timings exclude imports."""
    rng = np.random.default_rng(0); Z = rng.normal(size=(60, 3)); y = Z[:, 0] + .1 * rng.normal(size=60)
    import pandas as pd
    x1b.ard_grad(Z, y, rng, m=50, steps=2); d03.b0(Z, y, Z[:5]); d03.m1(Z, y, Z[:5], rng)
    d03.lgb_fit("regression", pd.DataFrame(Z), y, pd.DataFrame(Z[:5]), 0)


def run_d1(u):
    warmup(); r = x1b.run(tuple(u)); r["status"] = "ROW"; return r


def run_d2(u):
    """u = (task, rep, n, kind, gp_seed); kind 'main' = all arms, 'seed' = M2_800_50 with GP subsample seed s."""
    from research_v1.lib import models
    name, rep, ntr, kind, s = u
    warmup()
    X, y, tr, te = data(name, rep, ntr)
    Xt, Xq, yt, yq = X.iloc[tr].reset_index(drop=True), X.iloc[te].reset_index(drop=True), y[tr], y[te]
    prep = models.NumericPrep().fit(Xt); Zt, Zq = prep.transform(Xt), prep.transform(Xq)
    out = {"task_id": name, "rep": rep, "n_train": len(tr), "n_test": len(te), "d_prep": int(Zt.shape[1]), "kind": kind}
    arms = ["B0", "M1", *BUDGETS, "LGB"] if kind == "main" else ["M2_800_50"]
    for arm in arms:
        rng = np.random.default_rng(99_000_000 + rep + 1000 * s); tracemalloc.start(); t0 = time.time(); ex = {}
        if arm == "B0": p = d03.b0(Zt, yt, Zq)
        elif arm == "LGB": p = d03.lgb_fit("regression", Xt, yt, Xq, rep)
        elif arm == "M1": p, ls = d03.m1(Zt, yt, Zq, rng); ex["ls"] = [float(v) for v in ls]
        else:
            p, ls, lam = m2(Zt, yt, Zq, rng, *BUDGETS[arm]); ex["ls"] = [float(v) for v in ls]; ex["lam"] = lam
        dt = time.time() - t0; pk = tracemalloc.get_traced_memory()[1] / 2 ** 20; tracemalloc.stop()
        ok = bool(np.all(np.isfinite(p)))
        out[arm] = dict(loss=d03.loss("regression", yq, p) if ok else None, time_s=dt, peak_mb=pk, finite=ok, **ex)
    return out


def units(phase):
    if phase == "smoke": return [("moneyball", 0, 500, "main", 0), ("wind_ireland", 0, 500, "seed", 1)]
    if phase == "d1": return x1b.units("dev")
    U = [(t, r, n, "main", 0) for t in DEV for n in NS for r in range(3)]
    U += [(t, r, n, "seed", s) for t in SEED_TASKS for n in NS for r in range(3) for s in (1, 2, 3)]
    return sorted(U, key=lambda u: -u[2])


def main():
    from research_v3.lib.common import run_pool, provenance
    import json
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "d1", "d2"])
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default=str(HERE / "raw"))
    ap.add_argument("--shard", default="0/1"); a = ap.parse_args()
    i, k = map(int, a.shard.split("/")); U = units(a.phase)[i::k]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / f"prov_{a.phase}_{i}.json").write_text(json.dumps(provenance()))
    fn = run_d1 if a.phase == "d1" else run_d2
    rc = run_pool(fn, U, out / f"{a.phase}_{i}.jsonl", a.workers)
    sys.exit(2 if rc else 0)


if __name__ == "__main__":
    main()
