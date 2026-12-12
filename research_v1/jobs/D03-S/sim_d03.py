"""D03-S: typed / ARD memory geometry vs the current isotropic RBF KernelMemory (protocol.md).
Usage: python sim_d03.py {smoke,full} [--workers 4] [--out DIR]"""
import argparse, json, os, sys, time, traceback, tracemalloc, warnings
from multiprocessing import get_context
from pathlib import Path
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")

LAMS = (1e-3, 1e-2, 1e-1, 1.0, 10.0)
SYN = ["T01", "T02", "T03_mnar", "T03_mcar", "T04", "T05_d50", "T05_d200"]
REAL = ["moneyball", "bike_sharing_dc", "diamonds", "kick"]
NREAL = [500, 5000]
ARMS = ["B0", "B1", "M1", "M1-num", "M1-numcat", "M1-iso", "LGB"]


# ---------------------------------------------------------------- data
def synth(case, rep, n=2000, nq=2000):
    rng = np.random.default_rng(97_000_000 + 1000 * SYN.index(case) + rep)
    N = n + nq; df = {}
    if case == "T01":
        Z = rng.normal(size=(N, 10)); y = np.sin(3 * Z[:, 0]) + 0.5 * Z[:, 1]
        for j in range(10): df[f"x{j}"] = Z[:, j] * 10 ** rng.uniform(-2, 2)
    elif case == "T02":
        Z = rng.normal(size=(N, 3)); nom = rng.integers(0, 8, N); ordl = rng.integers(0, 5, N)
        b = rng.normal(0, 1, 8); y = np.sin(2 * Z[:, 0]) + b[nom] + 0.4 * ordl
        for j in range(3): df[f"x{j}"] = Z[:, j]
        df["nom"] = pd.Categorical(np.char.add("L", nom.astype(str))); df["ord"] = ordl.astype(float)
    elif case.startswith("T03"):
        Z = rng.normal(size=(N, 5)); y = np.sin(2 * Z[:, 0]) + Z[:, 1] + 1.0 * (Z[:, 2] > 0)
        # mnar: x2 missing only when x2 > 0 (missingness carries target signal); mcar: independent of everything
        miss = (rng.random(N) < 0.3) if case == "T03_mcar" else (rng.random(N) < np.where(Z[:, 2] > 0, 0.6, 0.0))
        X = Z.copy(); X[miss, 2] = np.nan
        for j in range(5): df[f"x{j}"] = X[:, j]
    elif case == "T04":
        Z = rng.normal(size=(N, 3)); p = 1.0 / np.arange(1, 501) ** 1.1; p /= p.sum()
        lv = rng.choice(500, N, p=p); b = rng.normal(0, 1, 500); y = np.sin(2 * Z[:, 0]) + b[lv]
        for j in range(3): df[f"x{j}"] = Z[:, j]
        df["hc"] = pd.Categorical(np.char.add("L", lv.astype(str)))
    else:
        d = int(case.split("_d")[1]); Z = rng.normal(size=(N, d)); y = np.sin(3 * Z[:, 0]) + 0.5 * Z[:, 1]
        for j in range(d): df[f"x{j}"] = Z[:, j]
    y = y + rng.normal(0, 0.3, N)
    X = pd.DataFrame(df); tr, te = np.arange(n), np.arange(n, N)
    return dict(task="regression", metric="rmse", X=X, y=y, tr=tr, te=te)


def real(slug, rep, ntr):
    from research_v1.lib import tasks
    X, y, meta = tasks.load(slug)
    _, tr, te = [s for s in tasks.splits(meta, y) if s[0] == rep][0]
    rng = np.random.default_rng(98_000_000 + 1000 * REAL.index(slug) + 10 * rep + (ntr > 1000))
    tr = np.sort(rng.choice(tr, min(ntr, len(tr)), replace=False)); te = np.sort(rng.choice(te, min(2000, len(te)), replace=False))
    task = meta["task_type"]
    if task != "regression":
        pos = meta.get("positive_class"); yy = np.asarray(y)
        y = (yy == (pos if pos in set(yy) else np.unique(yy)[-1])).astype(float)
    return dict(task=task, metric=meta["primary_metric"], X=X, y=np.asarray(y, float), tr=tr, te=te)


# ---------------------------------------------------------------- kernels
def krr(K, y):
    """LOO-selected kernel ridge (same grid and closed form as KernelMemory)."""
    r = y - y.mean(); ev, U = np.linalg.eigh(K); best = None
    for lam in LAMS:
        Hd = np.einsum("ij,j,ij->i", U, ev / (ev + lam), U); fit = U @ ((ev / (ev + lam)) * (U.T @ r))
        loo = np.mean(((r - fit) / np.maximum(1 - Hd, 1e-6)) ** 2)
        if best is None or loo < best[0]: best = (loo, lam)
    alpha = U @ ((U.T @ r) / (ev + best[1]))
    return alpha, y.mean(), best[1]


def sqd(A, B):
    return np.maximum((A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2 * A @ B.T, 0.0)


def b0(Zt, yt, Zq):
    from ecl.egc import KernelMemory
    km = KernelMemory(Zt, yt, familiarity=False)
    return yt.mean() + km.weights(Zq) @ (yt - yt.mean())


def gower(Xt, Xq):
    num = [c for c in Xt.columns if str(Xt[c].dtype) != "category"]; cat = [c for c in Xt.columns if c not in num]
    S = np.zeros((len(Xq), len(Xt))); W = np.zeros_like(S)
    for c in num:
        a, b = Xq[c].to_numpy(float), Xt[c].to_numpy(float); rg = np.nanmax(b) - np.nanmin(b)
        ok = ~np.isnan(a)[:, None] & ~np.isnan(b)[None, :]
        d = np.abs(a[:, None] - b[None, :]) / (rg if rg > 0 else 1.0)
        S += np.where(ok, d, 0.0); W += ok
    for c in cat:
        a, b = Xq[c].astype(str).to_numpy(), Xt[c].astype(str).to_numpy()
        ok = (Xq[c].notna().to_numpy()[:, None] & Xt[c].notna().to_numpy()[None, :])
        S += np.where(ok, a[:, None] != b[None, :], 0.0); W += ok
    return S / np.maximum(W, 1)


def b1(Xt, yt, Xq):
    D = gower(Xt, Xt); g = 1.0 / max(np.median(D[D > 0]), 1e-12)
    alpha, mu, _ = krr(np.exp(-g * D), yt)
    return mu + np.exp(-g * gower(Xt, Xq)) @ alpha


def ard_scales(Z, y, rng, iso=False, m=400):
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel
    i = rng.choice(len(Z), min(m, len(Z)), replace=False); d = Z.shape[1]
    ls = 1.0 * np.sqrt(d) if iso else np.full(d, np.sqrt(d))
    k = ConstantKernel(1.0, (1e-2, 1e2)) * RBF(ls, (1e-2, 1e3)) + WhiteKernel(0.1, (1e-4, 1e1))
    gp = GaussianProcessRegressor(k, normalize_y=True, random_state=0).fit(Z[i], y[i])
    return np.atleast_1d(gp.kernel_.k1.k2.length_scale) * np.ones(d)


def m1(Zt, yt, Zq, rng, iso=False):
    mu, sd = Zt.mean(0), Zt.std(0) + 1e-12; Zt, Zq = (Zt - mu) / sd, (Zq - mu) / sd
    ls = ard_scales(Zt, yt, rng, iso); A, B = Zt / ls, Zq / ls
    alpha, m0, _ = krr(np.exp(-0.5 * sqd(A, A)), yt)
    return m0 + np.exp(-0.5 * sqd(B, A)) @ alpha, ls


def lgb_fit(task, Xt, yt, Xq, rep):
    import lightgbm as lgb
    M = (lgb.LGBMClassifier if task != "regression" else lgb.LGBMRegressor)(random_state=rep, verbose=-1, n_jobs=1)
    M.fit(Xt, yt.astype(int) if task != "regression" else yt)
    return M.predict_proba(Xq)[:, 1] if task != "regression" else M.predict(Xq)


def loss(task, yq, p):
    if task != "regression": return float(np.mean((np.clip(p, 0, 1) - yq) ** 2))  # Brier (protocol)
    return float(np.sqrt(np.mean((p - yq) ** 2)))


# ---------------------------------------------------------------- unit
def run(unit):
    kind, name, rep, ntr = unit
    Dd = synth(name, rep) if kind == "syn" else real(name, rep, ntr)
    from research_v1.lib import models
    X, y, tr, te, task = Dd["X"], Dd["y"], Dd["tr"], Dd["te"], Dd["task"]
    Xt, Xq, yt, yq = X.iloc[tr].reset_index(drop=True), X.iloc[te].reset_index(drop=True), y[tr], y[te]
    prep = models.NumericPrep().fit(Xt); Zt, Zq = prep.transform(Xt), prep.transform(Xq)
    nnum = len(prep.num); nind = len(prep.nan_cols)
    cols = {"M1": slice(None), "M1-num": slice(0, nnum), "M1-numcat": np.r_[0:nnum, nnum + nind:Zt.shape[1]]}
    out = {"kind": kind, "task_id": name, "rep": rep, "n_train": len(tr), "n_test": len(te), "d_prep": int(Zt.shape[1])}
    for arm in ARMS:
        rng = np.random.default_rng(99_000_000 + rep); tracemalloc.start(); t0 = time.time(); extra = {}
        if arm == "B0": p = b0(Zt, yt, Zq)
        elif arm == "B1": p = b1(Xt, yt, Xq)
        elif arm == "LGB": p = lgb_fit(task, Xt, yt, Xq, rep)
        elif arm == "M1-iso": p, ls = m1(Zt, yt, Zq, rng, iso=True); extra["ls"] = float(ls[0])
        else:
            c = cols[arm]; A, B = Zt[:, c], Zq[:, c]
            if A.shape[1] == 0: out[arm] = None; tracemalloc.stop(); continue
            p, ls = m1(A, yt, B, rng); extra["ls_min"], extra["ls_med"] = float(ls.min()), float(np.median(ls))
        dt = time.time() - t0; peak = tracemalloc.get_traced_memory()[1] / 2 ** 20; tracemalloc.stop()
        out[arm] = dict(loss=loss(task, yq, p), time_s=dt, peak_mb=peak, **extra)
    if kind == "real" and name == "diamonds" and ntr == 5000:  # Nystrom ablation (1,000 landmarks) of M1
        rng = np.random.default_rng(99_000_000 + rep); t0 = time.time()
        mu, sd = Zt.mean(0), Zt.std(0) + 1e-12; A, B = (Zt - mu) / sd, (Zq - mu) / sd
        ls = ard_scales(A, yt, rng); A, B = A / ls, B / ls; L = A[rng.choice(len(A), 1000, replace=False)]
        Knm = np.exp(-0.5 * sqd(A, L)); Kmm = np.exp(-0.5 * sqd(L, L)); r = yt - yt.mean()
        best = None
        for lam in LAMS:
            w = np.linalg.solve(Knm.T @ Knm + lam * Kmm + 1e-8 * np.eye(1000), Knm.T @ r)
            l = np.mean((r - Knm @ w) ** 2)  # in-sample (no closed-form LOO); reported as ablation only
            if best is None or l < best[0]: best = (l, w)
        p = yt.mean() + np.exp(-0.5 * sqd(B, L)) @ best[1]
        out["M1-nys"] = dict(loss=loss(task, yq, p), time_s=time.time() - t0)
    out["status"] = "ROW"
    return out


def units(phase):
    if phase == "smoke":
        return [("syn", "T01", 0, 2000), ("syn", "T02", 0, 2000), ("real", "moneyball", 0, 500)]
    return [("syn", c, r, 2000) for c in SYN for r in range(3)] + \
           [("real", t, r, n) for t in REAL for n in NREAL for r in range(3)]


def safe(u):
    t0 = time.time()
    try: r = run(u)
    except Exception as e:
        r = {"kind": u[0], "task_id": u[1], "rep": u[2], "n_train": u[3], "status": "IMPLEMENTATION_FAILURE",
             "error": repr(e), "traceback": traceback.format_exc()[-1500:]}
    r["wall_s"] = time.time() - t0; r["unit"] = list(u); return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "full"])
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default=str(HERE / "raw")); a = ap.parse_args()
    Path(a.out).mkdir(parents=True, exist_ok=True); outp = Path(a.out) / f"{a.phase}.jsonl"
    done = {tuple(json.loads(l)["unit"]) for l in open(outp)} if outp.exists() else set()
    U = [u for u in units(a.phase) if u not in done]
    U.sort(key=lambda u: -u[3])  # large first (LPT)
    with get_context("spawn").Pool(a.workers) as P, open(outp, "a") as f:
        for r in P.imap_unordered(safe, U):
            f.write(json.dumps(r) + "\n"); f.flush()
            print(r["unit"], r["status"], {k: round(v["loss"], 4) for k, v in r.items() if isinstance(v, dict)},
                  r.get("error", "")[:200], f"{r['wall_s']:.0f}s", flush=True)


if __name__ == "__main__":
    main()
