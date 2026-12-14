"""A5b-TIGHT-BOUND (W2 dev, follow-up of A5): same as A5 but the loss bound L is the predeclared S-only quantity in
protocol.md (both losses clipped at L). Usage: python sim_a5b.py {smoke,dev} [--workers 4]"""
import argparse, json, os, sys, time, traceback, warnings
from multiprocessing import get_context
from pathlib import Path
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT))
from research_v2.lib import eproc

RAW = Path("/home/user/rv2_data/raw")
DEV = ["parkinsons_telemonitoring", "nba_shot_logs", "corporate_credit_rating", "us_crime_state"]
SCEN = ["real", "xnull"]
SEEDS = range(20)
S_CAP = 20000  # max training rows (uniform row subsample of S groups)
ALPHA = .05


def spec(slug):
    for r in json.load(open(HERE.parent / "A5-REAL-GROUPED" / "datasets.json")):
        if r["slug"] == slug: return r
    raise KeyError(slug)


def load(slug):
    s = spec(slug); df = pd.read_parquet(RAW / f"{slug}.parquet")
    y = df[s["target"]]
    if slug == "corporate_credit_rating":
        y = y.astype(str).map(lambda v: "speculative" if v in {"BB", "B", "CCC", "CC", "C", "D"} else "investment").where(y.notna())
    g = df[s["group_col"]]
    keep = y.notna().to_numpy() & g.notna().to_numpy()
    X = df.drop(columns=[c for c in set(s["drop_cols"]) | {s["target"], s["group_col"]} if c in df.columns])[keep]
    for c in X.columns:
        if pd.api.types.is_bool_dtype(X[c]): X[c] = X[c].astype(float)
        elif not pd.api.types.is_numeric_dtype(X[c]) and str(X[c].dtype) != "category":
            X[c] = X[c].astype(str).where(X[c].notna()).astype("category")
    y = y[keep]
    if s["task_type"] == "binary":
        pos = s["positive_class"]; yy = y.to_numpy()
        if pos is None or pos not in set(yy): pos = sorted(set(yy), key=str)[-1]
        y = (yy == pos).astype(float)
    else:
        y = y.to_numpy(float)
    return X.reset_index(drop=True), y, g[keep].astype(str).to_numpy(), s["task_type"]


def fit_models(task, Xs, ys, rng):
    from research_v1.lib.models import NumericPrep
    from sklearn.neighbors import KNeighborsRegressor
    import lightgbm as lgb
    prep = NumericPrep().fit(Xs); Zs = prep.transform(Xs)
    inc = KNeighborsRegressor(1).fit(Zs, ys)  # overfit incumbent (memorises S)
    M = (lgb.LGBMClassifier if task == "binary" else lgb.LGBMRegressor)(
        n_estimators=300, learning_rate=.05, num_leaves=31, min_child_samples=20, random_state=0, verbose=-1, n_jobs=1)
    M.fit(Xs, ys.astype(int) if task == "binary" else ys)
    pc = (lambda X: M.predict_proba(X)[:, 1]) if task == "binary" else M.predict
    return (lambda X: inc.predict(prep.transform(X))), pc, float(ys.mean())


def run(unit):
    slug, scen, seed = unit
    X, y, g, task = load(slug)
    rng = np.random.default_rng(57_000_000 + 1000 * DEV.index(slug) + 10 * seed + SCEN.index(scen))
    if scen == "xnull":  # break X-y (and X-group) association; y and its group structure are untouched
        X = X.iloc[rng.permutation(len(X))].reset_index(drop=True)
    G = np.unique(g); rng.shuffle(G); half = len(G) // 2
    gS, gV = set(G[:half]), G[half:]
    S = np.flatnonzero(np.isin(g, list(gS)))
    if len(S) > S_CAP: S = np.sort(rng.choice(S, S_CAP, replace=False))
    V = np.flatnonzero(np.isin(g, gV))
    assert not set(g[S]) & set(g[V])
    t0 = time.time(); pinc, pcand, mu = fit_models(task, X.iloc[S], y[S], rng); tfit = time.time() - t0
    XV, yV = X.iloc[V], y[V]
    la_S = (mu - y[S]) ** 2  # anchor (no-feature) loss on S only; y_V is never read here
    L = float(la_S.max()) if task == "binary" else float(np.quantile(la_S, .99))
    loss = lambda p: np.minimum((p - yV) ** 2, L)
    li, lc, la = loss(pinc(XV)), loss(pcand(XV)), loss(np.full(len(V), mu))
    gv = g[V]; order = gV.copy(); rng.shuffle(order)
    idx = {k: np.flatnonzero(gv == k) for k in order}
    gm = lambda l: np.array([l[idx[k]].mean() for k in order]); gs = lambda l: np.array([l[idx[k]].sum() for k in order])
    n_g = np.array([len(idx[k]) for k in order]); Nmax = float(pd.Series(g).value_counts().max())
    out = dict(slug=slug, scen=scen, seed=seed, task=task, nS=len(S), nV=len(V), GS=half, GV=len(gV), L=L, fit_s=tfit)
    for ref, lr in (("inc", li), ("anc", la)):
        Zc = (gm(lr) - gm(lc)) / L  # cluster-average estimand
        Zp = (gs(lr) - gs(lc)) / (Nmax * L)  # participant-average estimand (A2, c = 0)
        for m in ("agrapa", "grid"):
            rej, stop = eproc.METHODS[m](Zc[None, :], ALPHA); out[f"C_{m}_{ref}"] = bool(rej[0]); out[f"C_{m}_{ref}_stop"] = int(stop[0])
        rej, _ = eproc.grid(Zp[None, :], ALPHA); out[f"P_grid_{ref}"] = bool(rej[0])
        out[f"gainC_{ref}"] = float((gm(lr) - gm(lc)).mean()); out[f"gainP_{ref}"] = float((lr - lc).mean())
        # size-tercile harm (cluster-average Z within tercile; one-sided t, Bonferroni over 3)
        q = np.quantile(n_g, [1 / 3, 2 / 3]); terc = np.digitize(n_g, q)
        harm = []
        for k in range(3):
            z = Zc[terc == k]
            if len(z) < 3: harm.append(None); continue
            se = z.std(ddof=1) / np.sqrt(len(z)) if z.std(ddof=1) > 0 else 1e-12
            from scipy.stats import t as tdist
            harm.append(bool(z.mean() / se < tdist.ppf(ALPHA / 3, len(z) - 1)))
        out[f"harm_{ref}"] = harm
    out.update(lossC_inc=float(gm(li).mean()), lossC_cand=float(gm(lc).mean()), lossC_anc=float(gm(la).mean()),
               lossP_inc=float(li.mean()), lossP_cand=float(lc.mean()), lossP_anc=float(la.mean()),
               worst_inc=float(gm(li).max()), worst_cand=float(gm(lc).max()), worst_anc=float(gm(la).max()))
    from scipy.stats import spearmanr
    out["size_loss_rho_cand"] = float(spearmanr(n_g, gm(lc))[0]) if len(n_g) > 2 else None
    out["status"] = "ROW"; return out


def safe(u):
    t0 = time.time()
    try: r = run(u)
    except Exception as e:
        r = dict(status="IMPLEMENTATION_FAILURE", error=repr(e), traceback=traceback.format_exc()[-1500:])
    r["unit"] = list(u); r["wall_s"] = round(time.time() - t0, 2); return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "dev"])
    ap.add_argument("--workers", type=int, default=4); a = ap.parse_args()
    U = [(s, c, 0) for s in DEV for c in SCEN] if a.phase == "smoke" else [(s, c, k) for s in DEV for c in SCEN for k in SEEDS]
    outp = HERE / "raw" / f"{a.phase}.jsonl"; outp.parent.mkdir(exist_ok=True)
    done = {tuple(json.loads(l)["unit"]) for l in open(outp)} if outp.exists() else set()
    U = [u for u in U if u not in done]
    with get_context("spawn").Pool(a.workers) as P, open(outp, "a") as f:
        for r in P.imap_unordered(safe, U):
            f.write(json.dumps(r) + "\n"); f.flush()
            print(r["unit"], r["status"], r.get("error", "")[:200], {k: r.get(k) for k in ("C_agrapa_inc", "C_agrapa_anc", "gainC_anc")}, r["wall_s"], flush=True)


if __name__ == "__main__":
    main()
