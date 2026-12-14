"""D04-S: latent low-dimensional mechanism discovery (protocol.md).
Usage: python sim_d04.py {smoke,synth,stress,real} [--workers N] [--out DIR]  -> <out>/<phase>.jsonl"""
import argparse, json, os, sys, time, traceback, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np

warnings.filterwarnings("ignore")
HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
SIG = 0.3
GEN_D = {"G01": 100, "G02": 20, "G03": 20, "G04": 20, "G05": 200}
GEN_R = {"G01": 2, "G02": 2, "G03": 4, "G04": 3, "G05": 3}
NS = [256, 1024, 4096]
ARMS = ["B0", "B1", "B2", "B3", "M1", "M1-r1", "M1-r2", "M1-r4", "M1-rand", "M1-dense", "M1-linhead"]


# ------------------------------------------------------------------ generators
def true_B(gen, d, seed):
    rng = np.random.default_rng(seed)
    r = GEN_R[gen]
    if gen == "G01":
        return np.linalg.qr(rng.standard_normal((d, r)))[0]
    B = np.zeros((d, r))
    if gen == "G05":
        B[:3] = np.linalg.qr(rng.standard_normal((3, 3)))[0]
    else:
        B[np.arange(r), np.arange(r)] = 1.0
    return B


def gen_xy(gen, d, n, rng, B):
    if gen == "G05":
        x = rng.standard_normal((n, d))
        nb = (d - 3) // 10 + 1
        for b in range(nb):  # block-correlated nuisance, rho = 0.5
            sl = slice(3 + 10 * b, min(d, 3 + 10 * (b + 1)))
            if sl.start >= d: break
            x[:, sl] = np.sqrt(.5) * x[:, sl] + np.sqrt(.5) * rng.standard_normal((n, 1))
    else:
        x = rng.standard_normal((n, d))
    if gen == "G02":
        x[:, :2] = rng.choice([-1.0, 1.0], (n, 2))
        y = (x[:, 0] * x[:, 1] > 0).astype(float)
        flip = rng.random(n) < .1
        return x, np.where(flip, 1 - y, y)
    u = x @ B
    if gen == "G01": f = np.sin(2 * u[:, 0]) + .5 * u[:, 1] ** 2
    elif gen == "G03": f = u[:, 0] * u[:, 1] + .5 * u[:, 2] * u[:, 3]
    elif gen == "G04": f = u[:, 0] * u[:, 1] * u[:, 2]
    else: f = np.tanh(2 * u[:, 0]) + u[:, 1] * u[:, 2]
    return x, f + SIG * rng.standard_normal(n)


# ------------------------------------------------------------------ learners
def _split(n, seed, frac=.15):
    v = np.random.default_rng(seed + 11).random(n) < frac
    return ~v, v


def torch_fit(x, y, clf, seed, kind, r=None, lam=1e-3, B_fixed=None, steps=2000):
    import torch
    torch.manual_seed(seed); torch.set_num_threads(1)
    tr, va = _split(len(y), seed)
    X = torch.tensor(x, dtype=torch.float64); Y = torch.tensor(y, dtype=torch.float64)
    d = x.shape[1]
    act = torch.nn.SiLU
    if kind == "mlp":
        net = torch.nn.Sequential(torch.nn.Linear(d, 256), act(), torch.nn.Linear(256, 256), act(), torch.nn.Linear(256, 1)).double()
        params, Bp = list(net.parameters()), None
        fwd = lambda Z: net(Z).squeeze(-1)
        opt = torch.optim.Adam(params, lr=1e-3, weight_decay=1e-4)
    else:
        if B_fixed is not None:
            Bp = torch.tensor(B_fixed, dtype=torch.float64, requires_grad=False)
        else:
            B0 = np.linalg.qr(np.random.default_rng(seed + 33 + r).standard_normal((d, r)))[0]  # orthonormal init
            Bp = torch.tensor(B0, dtype=torch.float64).requires_grad_(True)
        head = (torch.nn.Linear(r, 1) if kind == "linhead" else
                torch.nn.Sequential(torch.nn.Linear(r, 64), act(), torch.nn.Linear(64, 64), act(), torch.nn.Linear(64, 1))).double()
        params = list(head.parameters()) + ([Bp] if B_fixed is None else [])
        fwd = lambda Z: head(Z @ Bp).squeeze(-1)
        opt = torch.optim.Adam(params, lr=3e-3)
    lossf = (lambda o, t: torch.nn.functional.binary_cross_entropy_with_logits(o, t)) if clf else (lambda o, t: ((o - t) ** 2).mean())
    trm, vam = torch.tensor(tr), torch.tensor(va)
    best, best_state, bad = np.inf, None, 0
    for it in range(steps):
        opt.zero_grad()
        L = lossf(fwd(X[trm]), Y[trm])
        if Bp is not None and B_fixed is None and lam > 0:
            L = L + lam * Bp.norm(dim=1).sum()
        L.backward(); opt.step()
        if it % 10 == 0:
            with torch.no_grad():
                v = float(lossf(fwd(X[vam]), Y[vam]))
            if v < best - 1e-7:
                best, bad = v, 0
                best_state = [p.detach().clone() for p in params]
            else:
                bad += 10
                if bad >= 200 and it >= 500: break  # no early stop before step 500 (saddle at init, smoke)
    with torch.no_grad():
        for p, s in zip(params, best_state): p.copy_(s)

    def predict(xq):
        with torch.no_grad():
            o = fwd(torch.tensor(xq, dtype=torch.float64)).numpy()
        return 1 / (1 + np.exp(-o)) if clf else o
    Bout = None if Bp is None else Bp.detach().numpy().copy()
    return predict, best, Bout


def fit_m1(x, y, clf, seed, kind="smi", ranks=(1, 2, 4), lam=1e-3, rand=False):
    best = None
    for r in ranks:
        Bf = np.linalg.qr(np.random.default_rng(seed + 77 + r).standard_normal((x.shape[1], r)))[0] if rand else None
        pr, v, B = torch_fit(x, y, clf, seed, kind, r=r, lam=lam, B_fixed=Bf)
        if best is None or v < best[1]: best = (pr, v, B, r)
    return best


def fit_rfm(x, y, clf, seed, L=10.0, reg=1e-3, iters=5):
    tr, va = _split(len(y), seed)
    d = x.shape[1]; diag = d > 2000
    M = np.ones(d) if diag else np.eye(d)

    def dist(A, Bm, M):
        if diag:
            As, Bs = A * np.sqrt(M), Bm * np.sqrt(M)
        else:
            w, V = np.linalg.eigh(M); S = V * np.sqrt(np.clip(w, 0, None)); As, Bs = A @ S, Bm @ S
        d2 = (As ** 2).sum(1)[:, None] + (Bs ** 2).sum(1)[None] - 2 * As @ Bs.T
        return np.sqrt(np.clip(d2, 0, None))

    def solve(Xt, yt, M):
        K = np.exp(-dist(Xt, Xt, M) / L)
        return np.linalg.solve(K + reg * np.eye(len(yt)), yt)

    Xt, yt = x[tr], y[tr]
    best = None
    for t in range(iters + 1):
        a = solve(Xt, yt, M)
        pv = np.exp(-dist(x[va], Xt, M) / L) @ a
        v = float((((np.clip(pv, 0, 1) if clf else pv) - y[va]) ** 2).mean())
        if best is None or v < best[0]: best = (v, M.copy(), a, t)
        if t == iters: break
        Dm = dist(Xt, Xt, M); K = np.exp(-Dm / L)
        W = np.where(Dm > 1e-10, -K / (L * np.maximum(Dm, 1e-10)), 0.0) * a[None, :]  # n x n
        G = (W.sum(1)[:, None] * Xt - W @ Xt)
        G = G * M if diag else G @ M
        M = (G ** 2).mean(0) if diag else G.T @ G / len(G)
        M = M * (d / (M.sum() if diag else np.trace(M)))
    _, Mb, ab, tb = best

    def predict(xq):
        p = np.exp(-dist(xq, Xt, Mb) / L) @ ab
        return np.clip(p, 1e-3, 1 - 1e-3) if clf else p
    return predict, Mb, tb


def fit_lgb(x, y, clf, seed):
    import lightgbm as lgb
    tr, va = _split(len(y), seed)
    kw = dict(n_estimators=2000, learning_rate=.05, num_leaves=31, num_threads=1, random_state=seed, verbose=-1, deterministic=True)
    m = (lgb.LGBMClassifier if clf else lgb.LGBMRegressor)(**kw)
    m.fit(x[tr], y[tr], eval_set=[(x[va], y[va])], callbacks=[lgb.early_stopping(100, verbose=False)])
    return (lambda q: m.predict_proba(q)[:, 1]) if clf else m.predict


def fit_egc(x, y, clf, seed):
    from ecl.egc import EGC
    from ecl.egc_clf import EGCClassifier
    if len(y) > 2000:
        idx = np.sort(np.random.default_rng(seed + 5000).choice(len(y), 2000, replace=False)); x, y = x[idx], y[idx]
    m = (EGCClassifier if clf else EGC)(random_state=seed)
    m.fit(x, y.astype(int) if clf else y)
    return (lambda q: m.predict_proba(q)[:, 1]) if clf else m.predict


def capture(Bhat, Btrue):
    if Bhat is None: return None, None
    Q = np.linalg.qr(Bhat)[0]
    return float(np.linalg.norm(Q.T @ Btrue) ** 2 / Btrue.shape[1]), Q.shape[1] / Btrue.shape[0]


# ------------------------------------------------------------------ units
def run_synth(gen, n, s, arm, d=None):
    d = d or GEN_D[gen]
    gi = int(gen[1:]); ni = NS.index(n) if n in NS else 9
    seed = 70_000_000 + 1000 * gi + 10 * ni + s + (500 if d != GEN_D[gen] else 0)
    B = true_B(gen, d, seed)
    rng = np.random.default_rng(seed + 1)
    x, y = gen_xy(gen, d, n, rng, B)
    xt, yt = gen_xy(gen, d, 10_000, np.random.default_rng(seed + 2), B)
    clf = gen == "G02"
    out = {"gen": gen, "n": n, "d": d, "seed": s, "arm": arm, "r_true": GEN_R[gen]}
    t0 = time.time()
    Bh = None
    if arm == "B0": pred = fit_egc(x, y, clf, s)
    elif arm == "B1": pred = fit_lgb(x, y, clf, s)
    elif arm == "B2": pred = torch_fit(x, y, clf, s, "mlp")[0]
    elif arm == "B3":
        pred, M, tb = fit_rfm(x, y, clf, s); out["rfm_iter"] = tb
        _, V = np.linalg.eigh(M if M.ndim == 2 else np.diag(M))
        Bh = V[:, ::-1][:, :GEN_R[gen]]
    else:
        ranks = {"M1-r1": (1,), "M1-r2": (2,), "M1-r4": (4,)}.get(arm, (1, 2, 4))
        kind = "linhead" if arm == "M1-linhead" else "smi"
        pred, v, Bh, r = fit_m1(x, y, clf, s, kind=kind, ranks=ranks, lam=0.0 if arm == "M1-dense" else 1e-3,
                                rand=arm == "M1-rand")
        out["rank"] = r
    out["fit_s"] = time.time() - t0
    p = pred(xt)
    out["risk"] = float(((p - yt) ** 2).mean())
    out["metric"] = "brier" if clf else "mse"
    out["capture"], out["chance"] = capture(Bh, B)
    return out


def run_real(slug, rep, arm):
    from research_v1.lib import metrics, models, tasks
    X, y, meta = tasks.load(slug)
    task = meta["task_type"]
    out = {"slug": slug, "rep": rep, "arm": arm, "task": task}
    if arm == "B0":
        out.update(status="NOT_RUN", notes="EGC envelope d <= 300 (G0-C); all D04 real tasks exceed it"); return out
    if task == "multiclass" and arm != "B1":
        out.update(status="NOT_RUN", notes="binary/regression implementation only"); return out
    _, tr, te = [s for s in tasks.splits(meta, y) if s[0] == rep][0]
    prep = models.NumericPrep().fit(X.iloc[tr])
    xtr, xte = prep.transform(X.iloc[tr]), prep.transform(X.iloc[te])
    ytr = y[tr].astype(float)
    clf = task != "regression"
    if clf:
        cls = np.unique(y[tr]); ytr = (y[tr] == cls[-1]).astype(float) if task == "binary" else y[tr]
    mu, sd = (0.0, 1.0) if clf else (ytr.mean(), ytr.std() or 1.0)
    t0 = time.time()
    if arm == "B1" and task == "multiclass":
        import lightgbm as lgb
        m = lgb.LGBMClassifier(n_estimators=2000, learning_rate=.05, num_leaves=31, num_threads=1, random_state=rep, verbose=-1)
        trn, va = _split(len(tr), rep)
        m.fit(xtr[trn], y[tr][trn], eval_set=[(xtr[va], y[tr][va])], callbacks=[lgb.early_stopping(100, verbose=False)])
        P = m.predict_proba(xte); out["fit_s"] = time.time() - t0
        out.update(metrics=metrics.classification(y[te], P), status="ROW"); return out
    yy = (ytr - mu) / sd
    if arm == "B1": pred = fit_lgb(xtr, yy, clf, rep)
    elif arm == "B2": pred = torch_fit(xtr, yy, clf, rep, "mlp")[0]
    elif arm == "B3": pred = fit_rfm(xtr, yy, clf, rep)[0]
    else:
        ranks = {"M1-r1": (1,), "M1-r2": (2,), "M1-r4": (4,)}.get(arm, (1, 2, 4))
        pred, v, Bh, r = fit_m1(xtr, yy, clf, rep, kind="linhead" if arm == "M1-linhead" else "smi", ranks=ranks,
                                lam=0.0 if arm == "M1-dense" else 1e-3, rand=arm == "M1-rand")
        out["rank"] = r
    out["fit_s"] = time.time() - t0
    p = pred(xte)
    if clf:
        p = np.clip(p, 1e-6, 1 - 1e-6)
        out["metrics"] = metrics.classification((y[te] == cls[-1]).astype(int), np.column_stack([1 - p, p]))
    else:
        out["metrics"] = metrics.regression(y[te], p * sd + mu)
    out["status"] = "ROW"
    return out


def unit(u):
    t0 = time.time()
    try:
        r = run_real(*u[1:]) if u[0] == "real" else run_synth(*u[1:])
        r.setdefault("status", "ROW")
    except Exception as e:
        r = {"unit": list(u), "status": "IMPLEMENTATION_FAILURE", "error": repr(e), "traceback": traceback.format_exc()[-2000:]}
    r["wall_s"] = time.time() - t0
    r["unit"] = list(u)
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "synth", "stress", "real"])
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default=str(HERE / "raw")); a = ap.parse_args()
    if a.phase == "smoke":
        U = [("synth", g, 256, 0, arm) for g in ("G01", "G02") for arm in ARMS]
    elif a.phase == "synth":
        U = [("synth", g, n, s, arm) for s in range(3) for g in GEN_D for n in NS for arm in ARMS]
        U.sort(key=lambda u: (u[4] != "B0", -u[2]))  # longest (EGC, big n) first
    elif a.phase == "stress":
        U = [("synth", "G05", 1024, s, arm, 500) for s in range(3) for arm in ARMS]
    else:
        U = [("real", slug, rep, arm) for rep in range(3) for slug in ("bioresponse", "ova_breast", "santander_value", "hiva_agnostic") for arm in ARMS]
    out = Path(a.out) / f"{a.phase}.jsonl"; out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        done = {json.dumps(r["unit"]) for r in map(json.loads, out.read_text().splitlines()) if r.get("status") in ("ROW", "NOT_RUN")}
    U = [u for u in U if json.dumps(list(u)) not in done]
    print(f"D04 {a.phase}: {len(U)} units to run", flush=True)
    with Pool(a.workers, maxtasksperchild=4) as pool, open(out, "a") as f:
        for r in pool.imap_unordered(unit, U):
            f.write(json.dumps(r) + "\n"); f.flush()
            print({k: r.get(k) for k in ("gen", "slug", "n", "seed", "rep", "arm", "status", "risk", "capture", "rank", "wall_s")}, flush=True)


if __name__ == "__main__":
    main()
