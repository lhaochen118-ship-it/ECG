"""V4 track E runner (E1 null calibration, E2 positive controls) for CRB = research_v4/lib/crb.py.
Units:  ('perm', task, n, rep)  y permuted (whole task) before splitting           -> E1 null 1
        ('teach', task, n, rep) y = LGB teacher f_T(x) + N(0, (.5 SD f_T)^2)          -> E1 null 2
        ('pos', structure, n, rep) synthetic structure trees fit poorly                -> E2
python sim_e.py {smoke,e1,e2} [--workers 4] [--out DIR] [--shard i/k]"""
import argparse, json, os, sys, time, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT))
DEV = ["moneyball", "bike_sharing_dc", "diamonds", "wind_ireland", "house_prices_ames", "employee_salaries",
       "qsar_tid_11", "california_housing"]
NS = [500, 2000]
POS = ["lin", "pair", "extrap", "sin"]
POS_NS = [500, 2000, 5000]
FAMILY = {"lin": "LIN", "pair": "PAIR", "extrap": "LIN", "sin": "SHAPE"}   # structure -> expected step family
SUB = 80_000_000
N_PERM, N_TEACH, N_POS = 25, 13, 10


def load_task(slug):
    if slug == "california_housing":
        from bench import datasets
        X, y, names, _ = datasets.load(slug, verify=True)
        import pandas as pd
        return pd.DataFrame(X, columns=names), np.asarray(y, float)
    from research_v1.lib import tasks
    X, y, _ = tasks.load(slug)
    return X, np.asarray(y, float)


_TEACH = {}


def teacher(slug, X, y):
    """Deep LGB teacher fit on ALL rows with the real target (dev task); fixed per task (seed SUB+3)."""
    if slug not in _TEACH:
        import lightgbm as lgb
        from research_v1.lib import models
        Z = models.NumericPrep().fit(X).transform(X)
        m = lgb.LGBMRegressor(n_estimators=500, learning_rate=.05, num_leaves=63, num_threads=1,
                              random_state=SUB + 3, verbose=-1, deterministic=True).fit(Z, y)
        _TEACH[slug] = m.predict(Z)
    return _TEACH[slug]


def real_unit(kind, slug, n, rep):
    from research_v1.lib import models
    X, y = load_task(slug)
    k = DEV.index(slug)
    if kind == "perm":
        y = np.random.default_rng(SUB + 100 * k + rep + 7 * n).permutation(y)
    else:
        f = teacher(slug, X, y)
        y = f + np.random.default_rng(SUB + 500_000 + 100 * k + rep + 7 * n).normal(size=len(f)) * .5 * f.std()
    rng = np.random.default_rng(SUB + 1_000_000 * (kind == "teach") + 1000 * k + 10 * rep + n)
    perm = rng.permutation(len(y)); kt = int(round(.2 * len(y)))
    te, tr = np.sort(perm[:kt][:2000]), perm[kt:]
    tr = np.sort(tr[:min(n, len(tr))])
    Xt, Xq = X.iloc[tr].reset_index(drop=True), X.iloc[te].reset_index(drop=True)
    prep = models.NumericPrep().fit(Xt)
    return prep.transform(Xt), y[tr], prep.transform(Xq), y[te]


def pos_unit(s, n, rep, d=8):
    rng = np.random.default_rng(SUB + 2_000_000 + 1000 * POS.index(s) + 10 * rep + n)
    X, Xq = rng.normal(size=(n, d)), rng.normal(size=(2000, d))
    if s == "extrap":   # train x1 in [-1.5, 1.5]; 10% of test rows with |x1| in (1.5, 3)
        X[:, 0] = rng.uniform(-1.5, 1.5, n)
        Xq[:, 0] = rng.uniform(-1.5, 1.5, 2000); m = rng.random(2000) < .1
        Xq[m, 0] = np.sign(rng.normal(size=m.sum())) * rng.uniform(1.5, 3, m.sum())
    f = {"lin": lambda Z: 2 * Z[:, 0] + 1.5 * Z[:, 1] + .5 * np.sin(Z[:, 2]),
         "pair": lambda Z: 2 * Z[:, 0] * Z[:, 1],
         "extrap": lambda Z: 2 * Z[:, 0] + np.sin(Z[:, 1]),
         "sin": lambda Z: np.sin(3 * Z[:, 0]) + .5 * Z[:, 1]}[s]
    return X, f(X) + .5 * rng.normal(size=n), Xq, f(Xq) + .5 * rng.normal(size=2000)


def run(u):
    from research_v4.lib.crb import CRB, lgb_base, lgb_full
    kind, what, n, rep = u
    Zt, yt, Zq, yq = pos_unit(what, n, rep) if kind == "pos" else real_unit(kind, what, n, rep)
    seed = SUB % 1000 + rep
    rmse = lambda p: float(np.sqrt(np.mean((np.asarray(p) - yq) ** 2)))
    t0 = time.time(); m = CRB(random_state=seed, base_factory=lgb_base(seed)).fit(Zt, yt); fit_s = time.time() - t0
    t0 = time.time(); full = lgb_full(Zt, yt, seed); full_s = time.time() - t0
    p_crb, p_base = m.predict(Zq), m.base_only(Zq)
    return dict(unit=list(u), kind=kind, task=what, n_train=int(len(yt)), n_test=int(len(yq)), d=int(Zt.shape[1]),
                rmse_crb=rmse(p_crb), rmse_base=rmse(p_base), rmse_uncert=rmse(m.predict(Zq, path=True)),
                rmse_full=rmse(full(Zq)), steps=len(m.steps_), proposed=int(m.n_proposed_),
                kinds=[s["spec"].kind for s in m.steps_], kinds_proposed=[s["spec"].kind for s in m.path_],
                noop_equal=bool(len(m.steps_) > 0 or np.array_equal(p_crb, p_base)),
                certificate=[dict(seg=c["segment"], ok=bool(c["certified"]), log_e=float(c["log_e"])) for c in m.certificate_],
                fit_s=fit_s, full_s=full_s, base_calls=int(m.calls_), finite=bool(np.all(np.isfinite(p_crb))))


def units(phase):
    if phase == "smoke":
        return [("perm", "moneyball", 500, 0), ("teach", "california_housing", 500, 0), ("pos", "pair", 500, 0),
                ("perm", "qsar_tid_11", 2000, 0)]
    if phase == "e1":
        U = [("perm", t, n, r) for t in DEV for n in NS for r in range(N_PERM)]
        U += [("teach", t, n, r) for t in DEV for n in NS for r in range(N_TEACH)]
    else:
        U = [("pos", s, n, r) for s in POS for n in POS_NS for r in range(N_POS)]
    return sorted(U, key=lambda u: (-u[2], u))      # big units first (LPT)


def main():
    from research_v3.lib.common import run_pool, provenance
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "e1", "e2"])
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default=str(HERE / "raw"))
    ap.add_argument("--shard", default="0/1"); a = ap.parse_args()
    i, k = map(int, a.shard.split("/")); U = units(a.phase)[i::k]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / f"prov_e_{a.phase}_{i}.json").write_text(json.dumps(provenance()))
    sys.exit(2 if run_pool(run, U, out / f"e_{a.phase}_{i}.jsonl", a.workers, fresh=False) else 0)


if __name__ == "__main__":
    main()
