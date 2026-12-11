"""V2 selective smoke experiments for EGC (sparse by design: <=2 levels per factor, 3 seeds).

E1  SYN-MIX, n in {500, 2000}: does gated consolidation beat memory-only, HGB, ECL-v1?
    Does novelty gating fix extrapolation? (ablation EGC-nofam only at n=2000)
E2  Go-CLS predictability, n=1000, noise sigma in {0.5, 4}: does the gate consolidate less
    when the world is less predictable, and does the lesion damage shrink accordingly?
E3  Null (y independent of x), n=500, 30 seeds: false consolidation rate (must be <= alpha).
Metrics are RMSE to the noiseless f on fresh draws (in-support) and on an x0-shifted set.
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ecl import ECL, EGC, KernelMemory  # noqa: E402

D = 15


def f_mix(X):
    return (3 * X[:, 0] + 2 * np.sin(2 * np.pi * X[:, 1]) + 4 * (X[:, 2] - .5) ** 2
            + 2.5 * np.sin(2 * np.pi * X[:, 3] * X[:, 4])
            + 2 * np.exp(-4 * ((X[:, 5] - .5) ** 2 + (X[:, 6] - .5) ** 2 + (X[:, 7] - .5) ** 2)))


def draw(n, rng, extrap=False):
    X = rng.random((n, D))
    if extrap:
        X[:, 0] = 1 + 0.5 * rng.random(n)
    return X


def rmse(p, f):
    return float(np.sqrt(np.mean((p - f) ** 2)))


def run_one(n, sigma, seed, ablate=False):
    rng = np.random.default_rng(1000 + seed)
    X = draw(n, rng); y = f_mix(X) + sigma * rng.normal(size=n)
    Xt = draw(10000, rng); ft = f_mix(Xt)
    Xe = draw(4000, rng, extrap=True); fe = f_mix(Xe)
    out = {}

    def rec(name, pin, pex):
        out[name] = dict(in_=rmse(pin, ft), ex=rmse(pex, fe))

    f0 = float(np.median(y))
    mem = KernelMemory(X, y, seed=seed)
    rec("memory", f0 + mem.weights(Xt) @ (y - f0), f0 + mem.weights(Xe) @ (y - f0))
    hgb = HistGradientBoostingRegressor(random_state=seed).fit(X, y)
    rec("HGB", hgb.predict(Xt), hgb.predict(Xe))
    ecl = ECL(random_state=seed, families={"additive": ("CONST", "LIN", "SHAPE", "PAIR")}).fit(X, y)
    ecl.refit(X, y)
    rec("ECL-v1", ecl.predict(Xt, refit=True) if _has_refit_kw(ecl) else ecl.predict(Xt),
        ecl.predict(Xe, refit=True) if _has_refit_kw(ecl) else ecl.predict(Xe))
    t0 = time.time()
    egc = EGC(random_state=seed).fit(X, y)
    egc.refit(X, y)
    out["_egc_time"] = time.time() - t0
    rec("EGC-path(ungated,S)", egc.predict(Xt, path=True), egc.predict(Xe, path=True))
    rec("EGC(S)", egc.predict(Xt), egc.predict(Xe))
    rec("EGC-refit", egc.predict(Xt, refit=True), egc.predict(Xe, refit=True))
    rec("EGC-lesion(G only)", egc.predict(Xt, refit=True, memory=False),
        egc.predict(Xe, refit=True, memory=False))
    out["_steps_certified"] = len(egc.steps_)
    out["_steps_path"] = len(egc.path_)
    out["_blocks"] = [s["spec"].name() for s in egc.steps_]
    if ablate:
        eg2 = EGC(random_state=seed, familiarity=False).fit(X, y)
        eg2.refit(X, y)
        rec("EGC-refit(no novelty gate)", eg2.predict(Xt, refit=True), eg2.predict(Xe, refit=True))
    return out


def _has_refit_kw(m):
    import inspect
    return "refit" in inspect.signature(m.predict).parameters


def null_one(seed, n=500):
    rng = np.random.default_rng(5000 + seed)
    X = rng.random((n, D)); y = rng.normal(size=n)
    egc = EGC(random_state=seed).fit(X, y)
    return dict(certified=len(egc.steps_), path=len(egc.path_))


def main():
    res = dict(E1={}, E2={}, E3=None)
    seeds = [0, 1, 2]
    for n in (500, 2000):
        res["E1"][n] = [run_one(n, 1.0, s, ablate=(n == 2000)) for s in seeds]
        print("E1 done n=", n, flush=True)
    for sigma in (0.5, 4.0):
        res["E2"][sigma] = [run_one(1000, sigma, s) for s in seeds]
        print("E2 done sigma=", sigma, flush=True)
    res["E3"] = [null_one(s) for s in range(30)]
    print("E3 done", flush=True)
    os.makedirs(os.path.join(os.path.dirname(__file__), "results"), exist_ok=True)
    with open(os.path.join(os.path.dirname(__file__), "results", "egc_selective_results.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    summarize(res)


def summarize(res):
    def tab(runs):
        names = [k for k in runs[0] if not k.startswith("_")]
        for k in names:
            a = np.array([[r[k]["in_"], r[k]["ex"]] for r in runs])
            print(f"  {k:28s} in {a[:,0].mean():.3f}±{a[:,0].std():.3f}   ex {a[:,1].mean():.3f}±{a[:,1].std():.3f}")
        print("  certified steps", [r["_steps_certified"] for r in runs], "path", [r["_steps_path"] for r in runs],
              "egc time %.1fs" % np.mean([r["_egc_time"] for r in runs]))
    for n, runs in res["E1"].items():
        print(f"E1 n={n}"); tab(runs)
    for s, runs in res["E2"].items():
        print(f"E2 sigma={s}"); tab(runs)
    c = [r["certified"] for r in res["E3"]]
    print("E3 null: false consolidation", sum(x > 0 for x in c), "/", len(c),
          "median uncertified path", float(np.median([r["path"] for r in res["E3"]])))


if __name__ == "__main__":
    main()
