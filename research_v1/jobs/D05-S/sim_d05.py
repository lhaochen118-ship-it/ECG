"""D05-S: invariant mechanism learning screen (protocol.md). Usage: python sim_d05.py {smoke,full} [--workers 4]"""
import argparse, json, sys, time, traceback, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy import stats

warnings.filterwarnings("ignore")
HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
ARMS = ["B0", "B1", "B2", "B3", "M1", "M1-noEnv", "M1-oneEnv"]
CASES = ["T01", "T02", "T03", "T04a", "T04b", "T05"]


def synth(case, s):
    rng = np.random.default_rng(80_000_000 + 100 * CASES.index(case) + s)
    def env(n, se=None, beta=None):
        xc = rng.standard_normal((n, 5)); noise = rng.standard_normal((n, 4))
        if case == "T03":
            y = (xc[:, 0] + beta * xc[:, 1] + .5 * rng.standard_normal(n) > 0).astype(float)
            return np.column_stack([xc, noise]), y
        y = (xc[:, 0] + xc[:, 1] - xc[:, 2] + .5 * xc[:, 3] * xc[:, 4] + .5 * rng.standard_normal(n) > 0).astype(float)
        xs = (2 * y - 1) * se + rng.standard_normal(n)
        return np.column_stack([xc, xs, noise]), y
    if case == "T03":
        tr = [env(2000, beta=b) for b in (1, .5, 0)]; te = [env(5000, beta=-1)]
    else:
        tr = [env(2000, se=v) for v in (1.5, 1.2, .9)]; te = [env(5000, se=.6 if case == "T01" else -1.5)]
    X = np.vstack([a for a, _ in tr]); y = np.concatenate([b for _, b in tr]); e = np.repeat(np.arange(3), 2000)
    Xt = np.vstack([a for a, _ in te]); yt = np.concatenate([b for _, b in te]); et = np.zeros(len(yt), int)
    return X, y, e, Xt, yt, et, "binary"


def real(case, rep):
    from research_v1.lib import models, tasks
    slug = {"T04a": "eucalyptus", "T04b": "moneyball", "T05": "wind_ireland"}[case]
    Xd, y, meta = tasks.load(slug)
    # T05: the loader drops the year column; environments = consecutive 365-day blocks of the time order (daily data)
    env = (np.asarray(meta["groups"]) if case != "T05" else (np.argsort(np.argsort(meta["time"], kind="stable")) // 365))
    _, tr, te = [s for s in tasks.splits(meta, y) if s[0] == rep][0]
    prep = models.NumericPrep().fit(Xd.iloc[tr])
    X, Xt = prep.transform(Xd.iloc[tr]), prep.transform(Xd.iloc[te])
    task = meta["task_type"]
    yy = y.astype(float)
    if task == "binary":
        yy = (y == np.unique(y[tr])[-1]).astype(float)
    _, e = np.unique(env[tr], return_inverse=True)
    _, et = np.unique(env[te], return_inverse=True)
    return X, yy[tr], e, Xt, yy[te], et, task


def mlp(X, y, e, clf, seed, mode="erm"):
    import torch
    torch.manual_seed(seed); torch.set_num_threads(1)
    v = np.random.default_rng(seed + 11).random(len(y)) < .15
    Xt_, Yt_ = torch.tensor(X), torch.tensor(y)
    net = torch.nn.Sequential(torch.nn.Linear(X.shape[1], 64), torch.nn.SiLU(), torch.nn.Linear(64, 64), torch.nn.SiLU(),
                              torch.nn.Linear(64, 1)).double()
    opt = torch.optim.Adam(net.parameters(), lr=1e-3, weight_decay=1e-4)
    lf = (lambda o, t: torch.nn.functional.binary_cross_entropy_with_logits(o, t, reduction="none")) if clf else (lambda o, t: (o - t) ** 2)
    tr = np.where(~v)[0]; va = torch.tensor(np.where(v)[0])
    envs = [torch.tensor(tr[e[tr] == k]) for k in np.unique(e[tr])]
    envs = [g for g in envs if len(g) > 0]
    q = torch.ones(len(envs), dtype=torch.float64) / len(envs)
    best, state, bad = np.inf, None, 0
    for it in range(1500):
        opt.zero_grad()
        if mode == "erm":
            L = lf(net(Xt_[torch.tensor(tr)]).squeeze(-1), Yt_[torch.tensor(tr)]).mean()
        else:
            losses, pens = [], []
            for g in envs:
                w = torch.tensor(1.0, dtype=torch.float64, requires_grad=True)
                lg = lf(net(Xt_[g]).squeeze(-1) * w, Yt_[g]).mean()
                losses.append(lg)
                if mode == "irm":
                    gr = torch.autograd.grad(lg, [w], create_graph=True)[0]; pens.append(gr ** 2)
            Ls = torch.stack(losses)
            if mode == "dro":
                with torch.no_grad(): q = q * torch.exp(0.01 * Ls); q = q / q.sum()
                L = (q * Ls).sum()
            else:
                lam = 100.0 if it >= 300 else 1.0
                L = Ls.mean() + lam * torch.stack(pens).mean()
                if lam > 1: L = L / lam
        L.backward(); opt.step()
        if it % 10 == 0:
            with torch.no_grad(): vl = float(lf(net(Xt_[va]).squeeze(-1), Yt_[va]).mean())
            if vl < best - 1e-7: best, bad, state = vl, 0, [p.detach().clone() for p in net.parameters()]
            else:
                bad += 10
                if bad >= 200 and it >= 500: break
    with torch.no_grad():
        for p, s in zip(net.parameters(), state): p.copy_(s)
    def pred(Q):
        with torch.no_grad(): o = net(torch.tensor(Q)).squeeze(-1).numpy()
        return 1 / (1 + np.exp(-o)) if clf else o
    return pred


def lgbm(X, y, clf, seed):
    import lightgbm as lgb
    v = np.random.default_rng(seed + 11).random(len(y)) < .15
    m = (lgb.LGBMClassifier if clf else lgb.LGBMRegressor)(n_estimators=2000, learning_rate=.05, num_leaves=31, num_threads=1,
                                                         random_state=seed, verbose=-1, deterministic=True)
    m.fit(X[~v], y[~v], eval_set=[(X[v], y[v])], callbacks=[lgb.early_stopping(100, verbose=False)])
    return (lambda Q: m.predict_proba(Q)[:, 1]) if clf else m.predict


def screen(X, y, e):
    """F-test of slope heterogeneity across environments for each feature; returns kept mask."""
    ks = np.unique(e); d = X.shape[1]; keep = np.ones(d, bool); pvals = []
    E = (e[:, None] == ks[None, 1:]).astype(float)
    for j in range(d):
        x = X[:, j:j + 1]
        A0 = np.column_stack([np.ones(len(y)), x, E])
        A1 = np.column_stack([A0, E * x])
        r0 = y - A0 @ np.linalg.lstsq(A0, y, rcond=None)[0]; r1 = y - A1 @ np.linalg.lstsq(A1, y, rcond=None)[0]
        df1, df2 = A1.shape[1] - A0.shape[1], len(y) - A1.shape[1]
        rss0, rss1 = r0 @ r0, r1 @ r1
        p = 1.0 if df1 <= 0 or rss1 <= 0 else stats.f.sf(((rss0 - rss1) / df1) / (rss1 / df2), df1, df2)
        pvals.append(float(p)); keep[j] = p >= 0.05 / d
    if not keep.any(): keep[:] = True
    return keep, pvals


def evaluate(p, yt, et, clf, task_min):
    res = {}
    for k in np.unique(et):
        m = et == k
        if m.sum() < task_min: continue
        if clf:
            q = np.clip(p[m], 1e-6, 1 - 1e-6); res[int(k)] = float(-(yt[m] * np.log(q) + (1 - yt[m]) * np.log(1 - q)).mean())
        else:
            res[int(k)] = float(np.sqrt(((p[m] - yt[m]) ** 2).mean()))
    if clf:
        q = np.clip(p, 1e-6, 1 - 1e-6); avg = float(-(yt * np.log(q) + (1 - yt) * np.log(1 - q)).mean())
    else:
        avg = float(np.sqrt(((p - yt) ** 2).mean()))
    return res, avg


def run(case, s, arm):
    X, y, e, Xt, yt, et, task = synth(case, s) if case in ("T01", "T02", "T03") else real(case, s)
    clf = task == "binary"
    mu, sd = (0.0, 1.0) if clf else (y.mean(), y.std() or 1.0)
    yy = (y - mu) / sd
    out = {"case": case, "seed": s, "arm": arm, "task": task, "n_train_envs": int(len(np.unique(e))), "n_test_envs": int(len(np.unique(et)))}
    if arm == "B0": pred = mlp(X, yy, e, clf, s, "erm")
    elif arm == "B1": pred = lgbm(X, yy, clf, s)
    elif arm == "B2": pred = mlp(X, yy, e, clf, s, "dro")
    elif arm == "B3": pred = mlp(X, yy, e, clf, s, "irm")
    elif arm == "M1-oneEnv":
        k = np.bincount(e).argmax(); pred = lgbm(X[e == k], yy[e == k], clf, s)
    else:
        ee = np.random.default_rng(s + 99).permutation(e) if arm == "M1-noEnv" else e
        keep, pv = screen(X, yy, ee)
        out["removed"] = [int(j) for j in np.where(~keep)[0]]
        Xk = X[:, keep]; pr = lgbm(Xk, yy, clf, s); pred = lambda Q, pr=pr, keep=keep: pr(Q[:, keep])
    p = pred(Xt)
    if not clf: p = p * sd + mu
    per, avg = evaluate(p, yt, et, clf, 20 if case.startswith("T04") else (60 if case == "T05" else 1))
    out.update(per_env=per, worst=max(per.values()) if per else None, avg=avg,
               env_var=float(np.var(list(per.values()))) if per else None, status="ROW")
    return out


def unit(u):
    t0 = time.time()
    try: r = run(*u)
    except Exception as ex:
        r = {"case": u[0], "seed": u[1], "arm": u[2], "status": "IMPLEMENTATION_FAILURE", "error": repr(ex), "traceback": traceback.format_exc()[-1500:]}
    r["wall_s"] = time.time() - t0
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "full"]); ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", default=str(HERE / "raw")); a = ap.parse_args()
    U = [(c, 0, arm) for c in ("T02", "T04a", "T05") for arm in ARMS] if a.phase == "smoke" else [(c, s, arm) for s in range(3) for c in CASES for arm in ARMS]
    out = Path(a.out) / f"{a.phase}.jsonl"; out.parent.mkdir(parents=True, exist_ok=True)
    with Pool(a.workers) as pool, open(out, "w") as f:
        for r in pool.imap_unordered(unit, U):
            f.write(json.dumps(r) + "\n"); f.flush()
            print(r["case"], r["arm"], r["status"], r.get("worst") and round(r["worst"], 4), r.get("avg") and round(r["avg"], 4), r.get("removed"), r.get("error", ""), f"{r['wall_s']:.0f}s", flush=True)


if __name__ == "__main__":
    main()
