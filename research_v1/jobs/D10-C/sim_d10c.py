"""D10-C — fresh confirmation of unit-level certification (protocol.md). Frozen method = D10-S M1 (unit split + unit
e-process, EGC defaults, baseline mode, alpha 0.05) with the 2026-12-13 harness split fix (G0-B/sim.py).
  python research_v1/jobs/D10-C/sim_d10c.py {smoke|full} [--workers N] [--out DIR]"""
from __future__ import annotations

import argparse, json, os, sys, time, traceback, warnings
from multiprocessing import get_context
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE.parent / "D10-S"))
import sim_d10 as T  # noqa: E402  (locked D10-S code; loads G0-B/sim.py as T.S)

S = T.S
CAP = 30          # rows per unit (real-structure designs)
REAL = {"R_medicare": "medicare_charges", "R_avocado": "avocado_sales", "R_mip": "mip2016_runtime"}
NULL = ["C01_t3", "C02_zipf", "C03_rslope", "C04_dup_imb", "R_medicare", "R_avocado", "R_mip"]
ALIGN = ["C05_N05_1to50"]
DESC = ["Y_medicare", "Y_avocado", "Y_mip"]
REPS = {**{d: 2000 for d in NULL + ALIGN}, **{d: 500 for d in DESC}}


# ------------------------------------------------------------------ fresh synthetic designs (independent units)
def c01(rng, G=30, m=20, icc=.3):
    g = np.repeat(np.arange(G), m); c = rng.normal(size=(G, T.D)); X = c[g] + .5 * rng.normal(size=(G * m, T.D))
    e = rng.standard_t(3, size=G * m) / np.sqrt(3.0)
    return X, np.sqrt(icc) * rng.normal(size=G)[g] + np.sqrt(1 - icc) * e, g


def c02(rng, G=40, n=600, icc=.3):
    w = 1.0 / np.arange(1, G + 1); sz = np.maximum(2, np.round(n * w / w.sum())).astype(int)
    return T.g_ri(rng, icc, sz)[:3]


def c03(rng, G=30, m=20, icc=.3):
    g = np.repeat(np.arange(G), m); c = rng.normal(size=(G, T.D)); X = c[g] + .5 * rng.normal(size=(G * m, T.D))
    a = .5 * rng.normal(size=G)  # unit-specific slope, mean 0
    xs = (X[:, 0] - X[:, 0].mean()) / X[:, 0].std()
    return X, np.sqrt(icc) * rng.normal(size=G)[g] + a[g] * xs + np.sqrt(1 - icc) * rng.normal(size=G * m), g


def c04(rng):
    """Exact duplicates within units (each row 1-3 copies) with unit sizes 1:10."""
    sz = T.imb_sizes(10, n=300)
    X, y, g = T.g_ri(rng, .3, sz)[:3]
    k = rng.integers(1, 4, size=len(y)); idx = np.repeat(np.arange(len(y)), k)
    return X[idx], y[idx], g[idx]


SYN = {"C01_t3": c01, "C02_zipf": c02, "C03_rslope": c03, "C04_dup_imb": c04,
       "C05_N05_1to50": lambda r: T.CASES["N05_1to50"](r)[:3]}

# ------------------------------------------------------------------ real-structure designs (confirmation partition)
_POOL = {}


def pool(slug):
    """Real X (top-5 principal components of the train-free NumericPrep matrix; no y used) + real unit ids."""
    if slug not in _POOL:
        from research_v1.lib import models, tasks
        X, y, meta = tasks.load(slug)
        Z = models.NumericPrep().fit(X).transform(X)
        Z = (Z - Z.mean(0)) / (Z.std(0) + 1e-12)
        _, _, Vt = np.linalg.svd(Z[np.random.default_rng(0).choice(len(Z), min(20000, len(Z)), replace=False)], full_matrices=False)
        P = Z @ Vt[:T.D].T
        yy = np.asarray(y, float); yy = (yy - np.median(yy)) / (1.4826 * np.median(np.abs(yy - np.median(yy))) + 1e-12)
        g = np.asarray(meta["groups"])
        ug, inv = np.unique(g, return_inverse=True)
        _POOL[slug] = (P, yy, inv, len(ug))
    return _POOL[slug]


def take_units(rng, inv, units, cap):
    rows = []
    for u in units:
        r = np.where(inv == u)[0]
        rows.append(rng.choice(r, min(cap, len(r)), replace=False))
    return rows


def real_draw(design, rng):
    slug = REAL["R_" + design.split("_", 1)[1]]
    P, yy, inv, G = pool(slug)
    order = rng.permutation(G); rows, n, i = [], 0, 0
    while n < 600 and i < G:
        r = take_units(rng, inv, [order[i]], CAP)[0]; rows.append(r); n += len(r); i += 1
    fresh_units = order[i:]
    fr, nf = [], 0
    for u in fresh_units:
        r = take_units(rng, inv, [u], CAP)[0]; fr.append(r); nf += len(r)
        if nf >= S.N_FRESH: break
    gl = np.concatenate([np.full(len(r), k) for k, r in enumerate(rows)]); idx = np.concatenate(rows)
    gf = np.concatenate([np.full(len(r), k) for k, r in enumerate(fr)]); idf = np.concatenate(fr)
    X, Xf = P[idx], P[idf]
    if design.startswith("R_"):   # null: y = random intercept + noise, independent of X
        y = np.sqrt(.3) * rng.normal(size=len(rows))[gl] + np.sqrt(.7) * rng.normal(size=len(idx))
        yf = np.sqrt(.3) * rng.normal(size=len(fr))[gf] + np.sqrt(.7) * rng.normal(size=len(idf))
    else:                         # descriptive: the real target (median/MAD standardised)
        y, yf = yy[idx], yy[idf]
    return X, y, gl, Xf, yf


# ------------------------------------------------------------------ unit
def run(design, rep):
    seed = 500_000_000 + 1_000_000 * (NULL + ALIGN + DESC).index(design) + rep
    rng = np.random.default_rng(seed)
    if design in SYN:
        X, y, g = SYN[design](rng)
        Xf, yf = T._fresh(lambda r: SYN[design](r), np.random.default_rng(seed + 123_456_789))
    else:
        X, y, g, Xf, yf = real_draw(design, rng)
    res = dict(design=design, rep=rep, seed=seed, n=len(y), n_units=int(len(np.unique(g))), n_fresh=len(yf))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m, iV, _ = S._fit(S.EGCr, X, y, g, "row", seed)
        res["B0_row_eproc"] = S._eval(m, [c["certified"] for c in m.certificate_], Xf, yf, "reg")
        rb, gb = S._boot_decisions(m, g[iV], seed)
        res["B2_cluster_boot"] = S._eval(m, gb, Xf, yf, "reg")
        mg, _, _ = S._fit(S.EGCr, X, y, g, "group", seed, group_level=True)
        res["M1_unit_eproc"] = S._eval(mg, [c["certified"] for c in mg.certificate_], Xf, yf, "reg")
        res["B1_unitsplit_row_eproc"] = S._eval(mg, T._post_row_eproc(mg), Xf, yf, "reg")
    return res


def unit(u):
    t0 = time.time()
    try:
        r = run(*u); r["status"] = "ROW"
    except Exception as e:
        r = dict(design=u[0], rep=u[1], status="IMPLEMENTATION_FAILURE", error=repr(e), traceback=traceback.format_exc()[-1500:])
    r["unit"] = list(u); r["wall_s"] = round(time.time() - t0, 2)
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "full"])
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default=str(HERE / "raw")); a = ap.parse_args()
    if a.phase == "smoke":
        U = [(d, 900_000 + i) for i, d in enumerate(NULL + ALIGN + DESC)]
    else:
        U = [(d, r) for d in NULL + ALIGN + DESC for r in range(REPS[d])]
    out = Path(a.out) / f"{a.phase}.jsonl"; out.parent.mkdir(parents=True, exist_ok=True)
    done = {tuple(json.loads(l)["unit"]) for l in open(out)} if out.exists() else set()
    U = [u for u in U if u not in done]
    print(f"D10-C {a.phase}: {len(U)} units", flush=True)
    with get_context("fork").Pool(a.workers) as P, open(out, "a") as f:
        for i, r in enumerate(P.imap_unordered(unit, U, chunksize=4)):
            f.write(json.dumps(r) + "\n"); f.flush()
            if r["status"] != "ROW" or i % 500 == 0:
                print(i, r["unit"], r["status"], r.get("error", "")[:200], r["wall_s"], flush=True)


if __name__ == "__main__":
    main()
