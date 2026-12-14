"""X2-TFM-RECENCY: recency-based context selection for TabPFN-3.5 under temporal shift (protocol.md).
Usage: python sim_x2.py {smoke,dev} [--out DIR]   (one GPU process; query batch size via batch-size fallback)"""
import argparse, json, os, sys, time, traceback, warnings
from pathlib import Path
import numpy as np

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research_v1/jobs/D02-S"))
import sim_d02 as D2  # noqa: E402  (locked loss)
from research_v2.lib.bsfallback import run_with_fallback  # noqa: E402

DEV = ["electricity_nsw", "online_news", "bike_sharing_dc", "wind_ireland"]
KS = [1000, 2500, 5000]
ARMS = ["B1", "R1", "R2"]


def prepare(slug, rep):
    from research_v1.lib import tasks
    X, y, meta = tasks.load(slug)
    _, tr, te = [s for s in tasks.splits(meta, y) if s[0] == rep][0]
    rng = np.random.default_rng(81_000_000 + 1000 * DEV.index(slug) + rep)
    te = np.sort(rng.choice(te, min(2000, len(te)), replace=False))
    t = np.asarray(meta["time"]); age = np.argsort(np.argsort(-t[tr], kind="stable"), kind="stable")  # 0 = newest
    return dict(task=meta["task_type"], metric=meta["primary_metric"], Xp=X.iloc[tr].reset_index(drop=True),
                yp=np.asarray(y)[tr], age=age, Xq=X.iloc[te].reset_index(drop=True), yq=np.asarray(y)[te])


def select(arm, k, D, rng):
    n = len(D["yp"]); age = D["age"]
    if arm == "B1": return np.sort(rng.choice(n, k, replace=False))
    if arm == "R1": return np.sort(np.argsort(age, kind="stable")[:k])  # k most recent
    w = np.exp(-age / k); w /= w.sum()  # R2: recency-weighted sampling, tau = k rows
    return np.sort(rng.choice(n, k, replace=False, p=w))


def predict(task, Xc, yc, Xq, seed):
    from research_v1.lib import models
    ncls = len(np.unique(yc)) if task != "regression" else 0
    m = models.make("tabpfn35", task, seed=seed, n_classes=max(2, ncls)).fit(Xc, yc)
    f = (lambda Z: np.asarray(m.predict(Z), float)) if task == "regression" else (lambda Z: np.asarray(m.predict_proba(Z), float))
    P, bs, att = run_with_fallback(lambda b: np.concatenate([f(Xq.iloc[i:i + b]) for i in range(0, len(Xq), b)]), len(Xq))
    return P, (None if task == "regression" else m.m.classes_), bs, att


def run(slug, rep, k, arm, D):
    n = len(D["yp"]); k = n if arm == "B0" else min(k, n)
    res = dict(task_id=slug, rep=rep, k=k, arm=arm, n_pool=n); rows = []
    allc = np.unique(np.concatenate([D["yp"], D["yq"]])) if D["task"] != "regression" else None
    for dr in range(3 if arm in ("B1", "R2") else 1):
        rng = np.random.default_rng(82_000_000 + 1000 * dr + 10 * rep + k)
        ctx = np.arange(n) if arm == "B0" else select(arm, k, D, rng)
        t0 = time.time(); P, cl, bs, att = predict(D["task"], D["Xp"].iloc[ctx], D["yp"][ctx], D["Xq"], rep)
        rows.append(dict(loss=D2.loss(D["task"], D["metric"], D["yq"], P, cl, allc), infer_s=time.time() - t0,
                         query_bs=bs, ctx_mean_age=float(D["age"][ctx].mean())))
    for key in rows[0]: res[key] = float(np.mean([r[key] for r in rows]))
    res["status"] = "ROW"; return res


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "dev"])
    ap.add_argument("--out", default=str(HERE / "raw")); a = ap.parse_args()
    os.environ.setdefault("RV1_DEVICE", "cuda")
    U = [("wind_ireland", 2, 0, "B0"), ("wind_ireland", 2, 1000, "R1")] if a.phase == "smoke" else \
        [(t, r, 0, "B0") for t in DEV for r in range(3)] + [(t, r, k, arm) for t in DEV for r in range(3) for k in KS for arm in ARMS]
    Path(a.out).mkdir(parents=True, exist_ok=True); outp = Path(a.out) / f"{a.phase}.jsonl"
    done = {tuple(json.loads(l)["unit"]) for l in open(outp)} if outp.exists() else set()
    cache = {}
    with open(outp, "a") as f:
        for u in U:
            if tuple(u) in done: continue
            t0 = time.time()
            try:
                if (u[0], u[1]) not in cache: cache.clear(); cache[(u[0], u[1])] = prepare(u[0], u[1])
                r = run(*u, D=cache[(u[0], u[1])])
            except Exception as e:
                r = dict(status="IMPLEMENTATION_FAILURE", error=repr(e), traceback=traceback.format_exc()[-1500:])
            r["unit"] = list(u); r["wall_s"] = time.time() - t0
            f.write(json.dumps(r) + "\n"); f.flush()
            print(u, r["status"], r.get("loss"), r.get("query_bs"), r.get("error", "")[:200], f"{r['wall_s']:.0f}s", flush=True)


if __name__ == "__main__":
    main()
