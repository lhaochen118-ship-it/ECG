"""D3-ARD-EGC-INTEGRATION runner. Units: ('real', task, n, rep) | ('perm', task, n, rep) | ('nores'|'pos', d, n, rep).
python sim_d3.py {smoke,s1} [--workers 4] [--out DIR] [--shard i/k]"""
import argparse, importlib.util, json, os, sys, time, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE))
DEV = ["moneyball", "bike_sharing_dc", "diamonds", "wind_ireland"]
NS = [500, 2000]
SUB = int(os.environ.get("ECG_D3_BASE", 74_000_000))


def real_data(slug, rep, ntr, permute=False):
    from research_v1.lib import tasks, models
    X, y, meta = tasks.load(slug); y = np.asarray(y, float)
    if permute: y = np.random.default_rng(SUB + 7 + rep + 100 * DEV.index(slug) + ntr).permutation(y)
    _, tr, te = [s for s in tasks.splits(meta, y) if s[0] == rep % 3][0]
    rng = np.random.default_rng(SUB + 1000 * DEV.index(slug) + 10 * rep + (ntr > 1000) + 5000 * permute)
    tr = np.sort(rng.choice(tr, min(ntr, len(tr)), replace=False)); te = np.sort(rng.choice(te, min(2000, len(te)), replace=False))
    Xt, Xq = X.iloc[tr].reset_index(drop=True), X.iloc[te].reset_index(drop=True)
    prep = models.NumericPrep().fit(Xt)
    return prep.transform(Xt), y[tr], prep.transform(Xq), y[te], Xt, Xq


def synth(kind, n, rep, d=8):
    rng = np.random.default_rng(SUB + 900_000 + (kind == "pos") * 50_000 + n + rep * 7)
    W = rng.normal(size=(d, 20)) * np.array([1.0, .8, .6, .4] + [.05] * (d - 4))[:, None]
    b = rng.uniform(0, 2 * np.pi, 20); a = rng.normal(size=20) / np.sqrt(20)
    f = lambda X: np.sqrt(2) * np.cos(X @ W + b) @ a * 1.5            # smooth random-feature function (memory-friendly)
    g = lambda X: 1.5 * (X[:, 0] > 0) * (X[:, 1] > 0) + 1.0 * np.sign(X[:, 2])  # sharp residual (tree-friendly)
    X, Xq = rng.normal(size=(n, d)), rng.normal(size=(2000, d))
    y, yq = f(X), f(Xq)
    if kind == "pos": y, yq = y + g(X), yq + g(Xq)
    y = y + .3 * rng.normal(size=n)
    import pandas as pd
    return X, y, Xq, yq, pd.DataFrame(X), pd.DataFrame(Xq)


def rmse(a, b): return float(np.sqrt(np.mean((a - b) ** 2)))


def run(u):
    import egc_ard
    sys.path.insert(0, str(ROOT / "research_v1/jobs/D03-S")); d03 = egc_ard.x1b.d03
    kind, task, n, rep = u
    if kind in ("real", "perm"): Zt, yt, Zq, yq, Xt, Xq = real_data(task, rep, n, kind == "perm")
    else: Zt, yt, Zq, yq, Xt, Xq = synth(kind, n, rep)
    out = dict(kind=kind, task=task, n_train=len(yt), rep=rep, d=int(Zt.shape[1]))
    egc_ard.warm = egc_ard.ARDMemory(Zt[:50], yt[:50])                # untimed warm-up of torch
    for mem in ("B0", "M2"):
        t0 = time.time(); m = egc_ard.EGCM(mem=mem, random_state=rep).fit(Zt, yt); ft = time.time() - t0
        pF, pFG, pG = m.memory_only(Zq), m.predict(Zq), m.predict(Zq, memory=False)
        m.refit(Zt, yt); pR = m.predict(Zq, refit=True)
        out[f"EGC_{mem}"] = dict(rmse=rmse(pFG, yq), rmse_mem=rmse(pF, yq), rmse_G=rmse(pG, yq), rmse_refit=rmse(pR, yq),
                                 steps=len(m.steps_), proposed=m.n_proposed_, segments=len(m.segments_),
                                 noop_equal=bool(len(m.steps_) > 0 or np.array_equal(pF, pFG)),
                                 kinds=[s["spec"].kind for s in m.steps_], fit_s=ft)
    if kind in ("real", "pos"):
        t0 = time.time(); p = d03.lgb_fit("regression", Xt, yt, Xq, rep); out["LGB"] = dict(rmse=rmse(p, yq), fit_s=time.time() - t0)
    return out


def units(phase):
    if phase == "smoke": return [("real", "moneyball", 500, 0), ("perm", "wind_ireland", 500, 0), ("pos", "synth", 500, 0)]
    U = [("real", t, n, r) for t in DEV for n in NS for r in range(3)]
    U += [("perm", t, n, r) for t in DEV for n in NS for r in range(13)]
    U += [("nores", "synth", n, r) for n in NS for r in range(50)]
    U += [("pos", "synth", n, r) for n in NS for r in range(10)]
    return sorted(U, key=lambda u: -u[2])


def main():
    from research_v3.lib.common import run_pool, provenance
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "s1"])
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default=str(HERE / "raw_d3"))
    ap.add_argument("--shard", default="0/1"); ap.add_argument("--base", type=int, default=SUB); a = ap.parse_args()
    globals()["SUB"] = a.base   # D3b: fresh seed base 76,000,000 (workers re-import: pass via env below)
    os.environ["ECG_D3_BASE"] = str(a.base)
    i, k = map(int, a.shard.split("/")); U = units(a.phase)[i::k]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / f"prov_d3_{a.phase}_{a.base}_{i}.json").write_text(json.dumps(provenance()))
    sys.exit(2 if run_pool(run, U, out / f"d3_{a.phase}_{a.base}_{i}.jsonl", a.workers, fresh=False) else 0)


if __name__ == "__main__":
    main()
