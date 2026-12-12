"""D10-S — cluster-aware anytime-valid certification (runbook §13). Reuses the G0-B EGC hooks (G0-B/sim.py).

Per replication two real EGC fits (defaults, baseline mode, alpha 0.05):
  row-split fit   -> B0 row e-process (current), C1 row bootstrap (negative control), B2 cluster bootstrap
  unit-split fit  -> M1 unit-level e-process (theorem.md), B1 row-level e-process on the unit-disjoint split
B3 (temporal block method) is NOT run: no dependence theorem is proved (runbook: "only if proved").
Outcome: false consolidation = consolidated AND true gain over the memory reference on >= 4,000 fresh rows from new
independent units <= 0 (as G0-B). Power: consolidated AND true gain > 0.

Null cases (2,000 reps each): N01 IID; N02 exact duplicates within sources; N03 random intercept ICC 0.1/0.3/0.6;
N04 repeated entity; N05 group-size imbalance 1:10, 1:50; N06 AR(1) rho 0.3/0.6/0.9 (unit = block of 20);
N07 adaptive search K = 1/10/50/100 (IID, unit = row: row-split fit only).
Power + counterexample (STATISTIC level, 2,000 reps each; decided after the pipeline smoke showed true gains over the
memory reference of only 0.001-0.004 even at delta 0.5, d 20 — pipeline-level power would measure the proposal, not
the evidence process): z_ig = mu + b_g + e_ig, sd(z) = 0.25, ICC 0.3, 10 rows per unit, G = 20/50/100/200 units,
standardized effect delta = mu / 0.25 in {0 (null: counterexample for row-level validity), 0.1, 0.2, 0.5};
one candidate, alpha 0.05. Methods on the same z: M1 unit-mean e-process, B0 row e-process (rows in a fixed random
order), B2 cluster bootstrap, C1 row bootstrap. Reports P(reject) and the stopping index.

  python research_v1/jobs/D10-S/sim_d10.py {smoke|null|power} [--workers N] [--shard k/N]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import time
import warnings
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
_spec = importlib.util.spec_from_file_location("g0b_sim", ROOT / "research_v1/jobs/G0-B/sim.py")
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)
from ecl.evalue import MixtureBettingEProcess, log_threshold  # noqa: E402

D = 5


def g_iid(rng, n=600, d=D, delta=0.0):
    X = rng.normal(size=(n, d))
    return X, delta * X[:, 0] + np.sqrt(1 - delta ** 2) * rng.normal(size=n), np.arange(n), None


def g_dup(rng):
    X, y, g, _, _ = S.g_b02(rng)
    return X, y, g, None


def g_ri(rng, icc=0.3, sizes=None, d=D, delta=0.0, G=30, m=20):
    sizes = np.full(G, m) if sizes is None else np.asarray(sizes)
    g = np.repeat(np.arange(len(sizes)), sizes)
    c = rng.normal(size=(len(sizes), d))
    X = c[g] + 0.5 * rng.normal(size=(len(g), d))
    xs = (X[:, 0] - X[:, 0].mean()) / X[:, 0].std()
    noise = np.sqrt(icc) * rng.normal(size=len(sizes))[g] + np.sqrt(1 - icc) * rng.normal(size=len(g))
    return X, delta * xs + np.sqrt(1 - delta ** 2) * noise, g, None


def g_rep(rng):
    X, y, g, t, _ = S.g_b05(rng)
    return X, y, g, t


def g_ar(rng, rho=0.6, n=600):
    X = S._ar1(rng, n, 0.9, (D,))
    y = S._ar1(rng, n, rho)
    return X, y, np.arange(n) // 20, np.arange(n, dtype=float)


def imb_sizes(ratio, n=600, G=20):
    # one large group, the rest equal, size ratio large:small = ratio
    small = n / (ratio + G - 1)
    return np.r_[int(round(ratio * small)), np.full(G - 1, int(round(small)))]


CASES = {
    "N01": lambda r: g_iid(r), "N02": g_dup,
    "N03_icc0.1": lambda r: g_ri(r, 0.1), "N03_icc0.3": lambda r: g_ri(r, 0.3), "N03_icc0.6": lambda r: g_ri(r, 0.6),
    "N04": g_rep,
    "N05_1to10": lambda r: g_ri(r, 0.3, imb_sizes(10)), "N05_1to50": lambda r: g_ri(r, 0.3, imb_sizes(50)),
    "N06_rho0.3": lambda r: g_ar(r, 0.3), "N06_rho0.6": lambda r: g_ar(r, 0.6), "N06_rho0.9": lambda r: g_ar(r, 0.9),
}
CLAIMS_M1 = {"N01", "N02", "N03_icc0.1", "N03_icc0.3", "N03_icc0.6", "N04", "N05_1to10", "N05_1to50"}


def _fresh(gen, rng, cont=None):
    if cont is not None:
        return cont
    Xs, ys = [], []
    while sum(len(v) for v in ys) < S.N_FRESH:
        X, y, *_ = gen(rng)
        Xs.append(X)
        ys.append(y)
    return np.vstack(Xs), np.concatenate(ys)


def _post_row_eproc(m):
    """B1: row-level e-process recomputed from the recorded row z of each checkpoint (same thresholds as EGC)."""
    k = max(len(m._zrec), 1)
    thr = log_threshold(S.ALPHA / k)
    return [bool(MixtureBettingEProcess().run(z, thr)[0]) for z in m._zrec]


def run_stat(u):
    rng = np.random.default_rng(u["seed"])
    G, m, sd, icc = u["G"], 10, 0.25, 0.3
    mu = u["delta"] * sd
    g = np.repeat(np.arange(G), m)
    z = mu + np.sqrt(icc) * sd * rng.normal(size=G)[g] + np.sqrt(1 - icc) * sd * rng.normal(size=G * m)
    z = np.maximum(z, -1.0)                       # bounded below as the EGC statistic (clipping ~never binds)
    thr = log_threshold(S.ALPHA)
    gm = z.reshape(G, m).mean(1)
    okM, nM, _ = MixtureBettingEProcess().run(gm[rng.permutation(G)], thr)
    okB, nB, _ = MixtureBettingEProcess().run(z[rng.permutation(len(z))], thr)
    br = np.random.default_rng(u["seed"] + 7)
    lb_row = float(np.quantile(z[br.integers(0, len(z), (S.N_BOOT, len(z)))].mean(1), S.ALPHA))
    lb_cl = float(np.quantile(gm[br.integers(0, G, (S.N_BOOT, G))].mean(1), S.ALPHA))
    return dict(phase="power", case=u["case"], rep=u["rep"], seed=u["seed"], delta=u["delta"], G=G, true_mean=mu,
                M1_unit_eproc=bool(okM), M1_n_used=int(nM), B0_row_eproc=bool(okB), B0_n_used=int(nB),
                B2_cluster_boot=bool(lb_cl > 0), C1_row_boot=bool(lb_row > 0))


def run_unit(u):
    """Exceptions are recorded per unit (status IMPLEMENTATION_FAILURE) instead of stopping the pool; they are
    reported separately and never silently dropped (amendment after the e10 v1 crash: HuberLoss delta = 0 when
    MAD(y_S) = 0)."""
    try:
        return _run_unit(u)
    except Exception as e:
        import traceback
        return dict(phase=u["phase"], case=u["case"], rep=u["rep"], seed=u["seed"], status="IMPLEMENTATION_FAILURE",
                    error=repr(e), traceback=traceback.format_exc()[-1500:])


def _run_unit(u):
    if u["phase"] == "power":
        return run_stat(u)
    case, rep, seed, delta, G, extra = u["case"], u["rep"], u["seed"], u.get("delta", 0.0), u.get("G"), \
        u.get("extra", {})
    rng = np.random.default_rng(seed)
    cont = None
    if case.startswith("N07"):
        gen = CASES["N01"]
    else:
        gen = CASES[case]
    if case.startswith("N06"):
        rho = float(case.split("rho")[1])
        X, y, g, t = g_ar(rng, rho, n=1000)
        cont = (X[600:], y[600:])
        X, y, g = X[:600], y[:600], g[:600]
    else:
        X, y, g, t = gen(rng)
    Xf, yf = _fresh(gen, np.random.default_rng(seed + 123_456_789), cont)
    res = dict(phase=u["phase"], case=case, rep=rep, seed=seed, delta=delta, G=G, extra=extra, n=len(y),
               n_units=int(len(np.unique(g))))
    t0 = time.time()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m, iV, _ = S._fit(S.EGCr, X, y, g, "row", seed, **extra)
        res["B0_row_eproc"] = S._eval(m, [c["certified"] for c in m.certificate_], Xf, yf, "reg")
        rb, gb = S._boot_decisions(m, g[iV], seed)
        res["C1_row_boot"] = S._eval(m, rb, Xf, yf, "reg")
        res["B2_cluster_boot"] = S._eval(m, gb, Xf, yf, "reg")
        if not case.startswith("N07"):
            mg, _, _ = S._fit(S.EGCr, X, y, g, "group", seed, group_level=True, **extra)
            res["M1_unit_eproc"] = S._eval(mg, [c["certified"] for c in mg.certificate_], Xf, yf, "reg")
            res["B1_unitsplit_row_eproc"] = S._eval(mg, _post_row_eproc(mg), Xf, yf, "reg")
            res["M1_n_used"] = [c["n_used"] for c in mg.certificate_ if c["certified"]][:1] or None
    res["seconds"] = round(time.time() - t0, 2)
    return res


def units(phase):
    U = []
    if phase == "smoke":
        for i, c in enumerate(list(CASES) + ["N07_K10"]):
            U.append(dict(phase="smoke", case=c, rep=0, seed=8_000_000 + i,
                          extra=dict(max_steps=10) if c == "N07_K10" else {}))
        U.append(dict(phase="power", case="P", rep=0, seed=8_100_000, delta=0.5, G=50))
    elif phase == "null":
        for ci, c in enumerate(CASES):
            for r in range(2000):
                U.append(dict(phase="null", case=c, rep=r, seed=200_000_000 + 1_000_000 * ci + r))
        for K in (1, 10, 50, 100):
            for r in range(2000):
                U.append(dict(phase="null", case=f"N07_K{K}", rep=r, seed=300_000_000 + 10_000 * K + r,
                              extra=dict(max_steps=K)))
    elif phase == "power":
        for delta in (0.0, 0.1, 0.2, 0.5):
            for G in (20, 50, 100, 200):
                for r in range(2000):
                    U.append(dict(phase="power", case=f"P_d{delta}_G{G}", rep=r, delta=delta, G=G,
                                  seed=400_000_000 + int(delta * 10) * 1_000_000 + G * 1000 + r))
    return U


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["smoke", "null", "power"])
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--out", default=os.environ.get("RV1_OUT", str(HERE / "raw")))
    a = ap.parse_args()
    k, N = map(int, a.shard.split("/"))
    out = Path(a.out) / f"{a.phase}_s{k}of{N}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        done = {(r["case"], r["rep"]) for r in map(json.loads, out.read_text().splitlines())}
    U = [u for i, u in enumerate(units(a.phase)) if i % N == k and (u["case"], u["rep"]) not in done]
    U.sort(key=lambda u: (u["rep"], u["case"]))
    print(f"D10 {a.phase} shard {k}/{N}: {len(U)} units", flush=True)
    t0 = time.time()
    with Pool(a.workers) as pool, open(out, "a") as f:
        for i, r in enumerate(pool.imap_unordered(run_unit, U, chunksize=4)):
            f.write(json.dumps(r) + "\n")
            if (i + 1) % 1000 == 0:
                f.flush()
                print(f"  {i + 1}/{len(U)} {time.time() - t0:.0f}s", flush=True)
    print(f"done {len(U)} in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
