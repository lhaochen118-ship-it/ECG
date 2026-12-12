"""D09-S: context compression for TabPFN-3.5 (protocol.md). Reuses TFM wrapper / loss from locked D02-S code.
Usage: python sim_d09.py {smoke,full} [--workers 3] [--out DIR]"""
import argparse, json, os, sys, time, traceback, warnings
from multiprocessing import get_context
from pathlib import Path
import numpy as np

warnings.filterwarnings("ignore")
HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE.parent / "D02-S"))
import sim_d02 as D2  # noqa: E402

TASKS = ["bank_customer_churn", "diamonds", "kick", "click_prediction", "pbcseq", "moneyball", "electricity_nsw", "online_news"]
FRACS = [0.10, 0.25, 0.50]
ARMS = ["B1", "B2", "B3", "M1", "M1-noDiv"]


def prepare(slug, rep):
    from research_v1.lib import models, tasks
    X, y, meta = tasks.load(slug)
    _, tr, te = [s for s in tasks.splits(meta, y) if s[0] == rep][0]
    rng = np.random.default_rng(95_000_000 + 1000 * TASKS.index(slug) + rep)
    te = np.sort(rng.choice(te, min(2000, len(te)), replace=False))
    tr = np.sort(rng.choice(tr, min(10000, len(tr)), replace=False))
    g = np.asarray(meta["groups"]) if meta.get("groups") is not None else None
    prep = models.NumericPrep().fit(X.iloc[tr])
    return dict(task=meta["task_type"], metric=meta["primary_metric"], Xp=X.iloc[tr].reset_index(drop=True), yp=y[tr],
                Zp=prep.transform(X.iloc[tr]), gp=None if g is None else g[tr], Xq=X.iloc[te].reset_index(drop=True),
                yq=y[te], gq=None if g is None else g[te])


def farthest_first(Z, k, rng, start=None, allowed=None, chosen=None):
    n = len(Z); chosen = list(chosen or [])
    dmin = np.full(n, np.inf)
    for j in chosen: dmin = np.minimum(dmin, ((Z - Z[j]) ** 2).sum(1))
    if not chosen:
        j = int(rng.integers(n)) if start is None else start; chosen.append(j); dmin = ((Z - Z[j]) ** 2).sum(1)
    dmin[chosen] = -1
    while len(chosen) < k:
        cand = dmin.copy()
        if allowed is not None:
            m = allowed(chosen); cand[~m] = -1
        j = int(np.argmax(cand))
        if cand[j] < 0: break
        chosen.append(j); dmin = np.minimum(dmin, ((Z - Z[j]) ** 2).sum(1)); dmin[chosen] = -1
    return chosen


def select(arm, k, Dd, rng):
    Z, yp, gp, task = Dd["Zp"], Dd["yp"], Dd["gp"], Dd["task"]
    n = len(yp)
    if k >= n: return np.arange(n)
    if arm == "B1": return np.sort(rng.choice(n, k, replace=False))
    if arm == "B2": return np.sort(farthest_first(Z, k, rng))
    if arm == "B3":
        lam = 1e-3 * np.trace(Z.T @ Z) / Z.shape[1]
        A = np.linalg.solve(Z.T @ Z + lam * np.eye(Z.shape[1]), Z.T)
        lev = np.einsum("ij,ji->i", Z, A); p = np.clip(lev, 1e-12, None); p /= p.sum()
        return np.sort(rng.choice(n, k, replace=False, p=p))
    # M1 / M1-noDiv: group floor + class quotas
    chosen = []
    if gp is not None:
        ug = np.unique(gp)
        if len(ug) <= k // 2:
            chosen = [int(rng.choice(np.where(gp == g)[0])) for g in ug]
    quota = None
    if task != "regression":
        cls, ct = np.unique(yp, return_counts=True)
        quota = {c: min(int(ct[i]), max(5, int(round(k * ct[i] / n)))) for i, c in enumerate(cls)}
        big = cls[np.argmax(ct)]
        quota[big] = max(0, min(quota[big], k - sum(v for c, v in quota.items() if c != big)))

    def allowed(ch):
        if quota is None: return np.ones(n, bool)
        cnt = {c: int((yp[ch] == c).sum()) for c in quota}
        full = [c for c in quota if cnt[c] >= quota[c]]
        unmet = sum(max(0, quota[c] - cnt[c]) for c in quota)
        m = ~np.isin(yp, full) if full else np.ones(n, bool)
        if k - len(ch) <= unmet: m &= np.isin(yp, [c for c in quota if cnt[c] < quota[c]])
        return m
    if arm == "M1":
        return np.sort(farthest_first(Z, k, rng, chosen=chosen, allowed=allowed))
    # M1-noDiv: random fill under the same coverage constraints (allowed = classes below quota; counts only grow,
    # so one pass over a random permutation is exact)
    ch = list(chosen); taken = np.zeros(n, bool); taken[ch] = True
    cnt = {c: int((yp[ch] == c).sum()) for c in quota} if quota is not None else None
    for i in rng.permutation(n):
        if len(ch) >= k: break
        if taken[i]: continue
        if cnt is not None:
            if cnt[yp[i]] >= quota[yp[i]]: continue
            cnt[yp[i]] += 1
        ch.append(int(i)); taken[i] = True
    if len(ch) < k:
        rest = np.where(~taken)[0]; ch += list(rng.choice(rest, k - len(ch), replace=False))
    return np.sort(np.array(ch))


def metrics(Dd, P, classes):
    task, yq = Dd["task"], Dd["yq"]
    allc = np.unique(np.concatenate([Dd["yp"], yq])) if task != "regression" else None
    out = {"loss": D2.loss(task, Dd["metric"], yq, P, classes, allc)}
    if task == "binary":
        full = np.zeros(len(yq)); pos = allc[-1]
        if pos in list(classes): full = P[:, list(classes).index(pos)]
        prev = (Dd["yp"] == pos).mean()
        out["minority_recall"] = float((full[yq == pos] >= prev).mean()) if (yq == pos).any() else None
        b = np.minimum((full * 15).astype(int), 14); t = (yq == pos).astype(float)
        out["ece"] = float(sum(abs(full[b == j].mean() - t[b == j].mean()) * (b == j).mean() for j in range(15) if (b == j).any()))
    if Dd["gq"] is not None:
        wl = []
        for g in np.unique(Dd["gq"]):
            m = Dd["gq"] == g
            if m.sum() >= 10:
                wl.append(D2.loss(task, Dd["metric"], yq[m], P[m], classes, allc))
        out["worst_group_loss"] = float(max(wl)) if wl else None
    return out


def run(slug, rep, frac, arm, Dd):
    n = len(Dd["yp"]); k = n if arm == "B0" else max(10, int(round(frac * n)))
    res = {"task_id": slug, "rep": rep, "frac": frac, "arm": arm, "n_pool": n, "k": k}
    draws = 3 if arm == "B1" else 1; rows = []
    for dr in range(draws):
        rng = np.random.default_rng(96_000_000 + 1000 * dr + 10 * rep + int(frac * 100))
        t0 = time.time(); ctx = np.arange(n) if arm == "B0" else select(arm, k, Dd, rng); ts = time.time() - t0
        t0 = time.time(); P, cl = D2.tfm_predict(Dd["task"], Dd["Xp"].iloc[ctx], Dd["yp"][ctx], Dd["Xq"], rep); ti = time.time() - t0
        m = metrics(Dd, P, cl); m.update(select_s=ts, infer_s=ti)
        if Dd["task"] != "regression":
            m["ctx_min_class_ratio"] = float(min((Dd["yp"][ctx] == c).mean() / (Dd["yp"] == c).mean() for c in np.unique(Dd["yp"])))
        if Dd["gp"] is not None:
            m["ctx_group_coverage"] = float(len(np.unique(Dd["gp"][ctx])) / len(np.unique(Dd["gp"])))
        rows.append(m)
    for key in rows[0]:
        v = [r[key] for r in rows if r.get(key) is not None]
        res[key] = float(np.mean(v)) if v else None
    res["status"] = "ROW"
    return res


def worker(args):
    units, outp = args
    os.environ.setdefault("RV1_DEVICE", "cuda")
    done = set()
    if os.path.exists(outp):
        done = {(r["task_id"], r["rep"], r["frac"], r["arm"]) for r in map(json.loads, open(outp)) if r.get("status") == "ROW"}
    cache = {}
    with open(outp, "a") as f:
        for u in units:
            if tuple(u) in done: continue
            t0 = time.time()
            try:
                if (u[0], u[1]) not in cache: cache.clear(); cache[(u[0], u[1])] = prepare(u[0], u[1])
                r = run(*u, Dd=cache[(u[0], u[1])])
            except Exception as e:
                r = {"task_id": u[0], "rep": u[1], "frac": u[2], "arm": u[3], "status": "IMPLEMENTATION_FAILURE",
                     "error": repr(e), "traceback": traceback.format_exc()[-1500:]}
            r["wall_s"] = time.time() - t0
            f.write(json.dumps(r) + "\n"); f.flush()
            print(u, r["status"], r.get("loss"), r.get("error", "")[:200], f"{r['wall_s']:.0f}s", flush=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "full"])
    ap.add_argument("--workers", type=int, default=3); ap.add_argument("--out", default=str(HERE / "raw")); a = ap.parse_args()
    if a.phase == "smoke":
        U = [("pbcseq", 0, 0.0, "B0")] + [("pbcseq", 0, .25, arm) for arm in ARMS]
    else:
        U = [(t, r, 0.0, "B0") for t in TASKS for r in range(3)] + [(t, r, f, arm) for t in TASKS for r in range(3) for f in FRACS for arm in ARMS]
    Path(a.out).mkdir(parents=True, exist_ok=True)
    keys = sorted({(u[0], u[1]) for u in U}); shards = [[] for _ in range(a.workers)]
    for i, k in enumerate(keys): shards[i % a.workers].extend([u for u in U if (u[0], u[1]) == k])
    with get_context("spawn").Pool(a.workers) as pool:
        pool.map(worker, [(s, str(Path(a.out) / f"{a.phase}_w{i}.jsonl")) for i, s in enumerate(shards)])


if __name__ == "__main__":
    main()
