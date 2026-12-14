"""D02-S: query-conditioned context retrieval for TabPFN-3.5 (protocol.md).
Usage: python sim_d02.py {smoke,full} [--workers 3] [--out DIR]"""
import argparse, json, os, sys, time, traceback, warnings
from multiprocessing import get_context
from pathlib import Path
import numpy as np

warnings.filterwarnings("ignore")
HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
NCLU = 8
BUDGETS = [128, 512, 2048]
ARMS = ["B1", "B2", "M1", "M2", "M2-noDiv", "M1-randRel", "M2-qIndep"]
CASES = {"bank": ("bank_customer_churn", None), "diamonds": ("diamonds", None),
         "bank_p01": ("bank_customer_churn", ("prev", .01)), "bank_p05": ("bank_customer_churn", ("prev", .05)),
         "bank_p20": ("bank_customer_churn", ("prev", .20)), "sick": ("sick_thyroid", None),
         "creditcard": ("creditcard_fraud", None), "kick": ("kick", None), "moneyball": ("moneyball", None),
         "pbcseq": ("pbcseq", None), "bank_dup": ("bank_customer_churn", ("dup", None)), "electricity": ("electricity_nsw", None)}


def prepare(case, rep):
    from research_v1.lib import models, tasks
    slug, var = CASES[case]
    X, y, meta = tasks.load(slug)
    _, tr, te = [s for s in tasks.splits(meta, y) if s[0] == rep][0]
    rng = np.random.default_rng(90_000_000 + 1000 * list(CASES).index(case) + rep)
    task = meta["task_type"]
    groups = np.asarray(meta["groups"]) if meta.get("groups") is not None else None
    Xp, yp = X.iloc[tr].reset_index(drop=True), y[tr]
    gp = groups[tr] if groups is not None else None
    if var and var[0] == "prev":
        pos = yp == np.unique(yp)[-1]
        keep_pos = np.where(pos)[0]
        n_pos = int(round(var[1] * (~pos).sum() / (1 - var[1])))
        keep = np.sort(np.concatenate([np.where(~pos)[0], rng.choice(keep_pos, min(n_pos, len(keep_pos)), replace=False)]))
        Xp, yp = Xp.iloc[keep].reset_index(drop=True), yp[keep]
    prep = models.NumericPrep().fit(Xp)
    Zp = prep.transform(Xp)
    if var and var[0] == "dup":
        anchor = Zp[rng.integers(len(Zp))]
        near = np.argsort(((Zp - anchor) ** 2).sum(1))[:int(.1 * len(Zp))]
        add = [Xp.iloc[near]] * 4
        jit = Xp.iloc[np.repeat(near, 4)].copy()
        for c in jit.columns:
            if str(jit[c].dtype) != "category":
                v = jit[c].astype(float); jit[c] = v + rng.normal(0, .01 * (np.nanstd(Xp[c].astype(float)) or 1), len(v))
        import pandas as pd
        Xp = pd.concat([Xp] + add + [jit], ignore_index=True)
        yp = np.concatenate([yp] + [yp[near]] * 4 + [np.repeat(yp[near], 4)])
        Zp = prep.transform(Xp)
    if var and var[0] == "prev":  # queries get the same positive rate as the pool (no prior shift by construction)
        tpos = y[te] == np.unique(yp)[-1]
        n_tp = int(round(var[1] * (~tpos).sum() / (1 - var[1])))
        te = np.sort(np.concatenate([te[~tpos], rng.choice(te[tpos], min(n_tp, tpos.sum()), replace=False)]))
    te = np.sort(rng.choice(te, min(2000, len(te)), replace=False))
    Xq, yq = X.iloc[te].reset_index(drop=True), y[te]
    Zq = prep.transform(Xq)
    return dict(task=task, Xp=Xp, yp=yp, Zp=Zp, gp=gp, Xq=Xq, yq=yq, Zq=Zq, metric=meta["primary_metric"])


def _sim(D, med): return np.exp(-(D ** 2) / (med ** 2 + 1e-12))


def select(arm, k, D, Zp, yp, gp, task, rng, rel_dist):
    """D: dict with relevance distances (n_pool,) -> indices of the context."""
    n = len(yp)
    if k >= n: return np.arange(n)
    if arm == "B1": return np.sort(rng.choice(n, k, replace=False))
    rel = rel_dist if arm != "M1-randRel" else rng.random(n)
    order = np.argsort(rel, kind="stable")
    if arm == "B2": return np.sort(order[:k])
    C = order[:min(n, max(5 * k, 2000))]
    med = np.median(rel_dist[C]) if arm != "M1-randRel" else np.median(rel_dist)
    relN = rel[C] / (np.median(rel[C]) + 1e-12)
    use_div = arm in ("M1", "M2", "M1-randRel", "M2-qIndep")
    use_cov = arm in ("M2", "M2-noDiv", "M2-qIndep")
    ZC = Zp[C]
    maxsim = np.zeros(len(C)); chosen = []; avail = np.ones(len(C), bool)
    quota, cnt_c, gcap, cnt_g = {}, {}, None, {}
    if use_cov and task != "regression":
        cls, ct = np.unique(yp, return_counts=True)
        quota = {c: min(int(ct[i]), max(5, int(round(k * ct[i] / n)))) for i, c in enumerate(cls)}
        big = cls[np.argmax(ct)]  # quotas must sum to <= k: the largest class absorbs the excess
        quota[big] = max(0, min(quota[big], k - sum(v for c, v in quota.items() if c != big)))
        cnt_c = {c: 0 for c in cls}
    if use_cov and gp is not None:
        gcap = max(1, int(.25 * k))
    yC = yp[C]; gC = gp[C] if gp is not None else None
    # make sure every class with a quota has candidates: append its most relevant rows outside C
    if quota:
        extra = []
        for c, q in quota.items():
            have = (yC == c).sum()
            if have < q:
                extra.extend([i for i in order[len(C):] if yp[i] == c][:q - have])
        if extra:
            C = np.concatenate([C, np.array(extra, int)]); ZC = Zp[C]; yC = yp[C]; gC = gp[C] if gp is not None else None
            relN = np.concatenate([relN, rel[np.array(extra)] / (np.median(rel[C]) + 1e-12)])
            maxsim = np.zeros(len(C)); avail = np.ones(len(C), bool)
    for step in range(k):
        score = -relN - (0.5 * maxsim if use_div else 0)
        ok = avail.copy()
        if quota:
            unmet = {c: quota[c] - cnt_c[c] for c in quota if cnt_c[c] < quota[c]}
            if k - step <= sum(unmet.values()):
                ok &= np.isin(yC, list(unmet))
        if gcap is not None:
            full = [g for g, v in cnt_g.items() if v >= gcap]
            if full: ok &= ~np.isin(gC, full)
        if not ok.any(): ok = avail.copy()
        if not ok.any(): break
        j = int(np.flatnonzero(ok)[np.argmax(score[ok])])
        chosen.append(j); avail[j] = False
        if quota: cnt_c[yC[j]] += 1
        if gC is not None: cnt_g[gC[j]] = cnt_g.get(gC[j], 0) + 1
        if use_div:
            maxsim = np.maximum(maxsim, _sim(np.sqrt(((ZC - ZC[j]) ** 2).sum(1)), med))
    return np.sort(C[np.array(chosen, int)])


def tfm_predict(task, Xc, yc, Xq, seed):
    from research_v1.lib import models
    ncls = len(np.unique(yc)) if task != "regression" else 0
    m = models.make("tabpfn35", task, seed=seed, n_classes=max(2, ncls)).fit(Xc, yc)
    if task == "regression": return np.asarray(m.predict(Xq), float), None
    return np.asarray(m.predict_proba(Xq), float), m.m.classes_


def loss(task, metric, yq, P, classes, all_classes):
    if task == "regression":
        return float(np.sqrt(((P - yq) ** 2).mean())) if metric == "rmse" else float(np.abs(P - yq).mean())
    full = np.full((len(yq), len(all_classes)), 1e-6)
    for i, c in enumerate(classes): full[:, np.searchsorted(all_classes, c)] = P[:, i]
    full = np.clip(full, 1e-6, 1); full /= full.sum(1, keepdims=True)
    return float(-np.log(full[np.arange(len(yq)), np.searchsorted(all_classes, yq)]).mean())


def run(case, rep, budget, arm, D=None):
    from sklearn.cluster import KMeans
    from sklearn.neighbors import NearestNeighbors
    D = D or prepare(case, rep)
    task, yp, yq = D["task"], D["yp"], D["yq"]
    all_classes = np.unique(np.concatenate([yp, yq])) if task != "regression" else None
    out = {"case": case, "rep": rep, "budget": budget, "arm": arm, "n_pool": int(len(yp)), "n_query": int(len(yq))}
    t_sel, diag = 0.0, []
    if arm == "B0":
        P, cl = tfm_predict(task, D["Xp"], yp, D["Xq"], rep)
        out.update(loss=loss(task, D["metric"], yq, P, cl, all_classes), status="ROW"); return out
    lab = KMeans(NCLU, n_init=3, random_state=rep).fit_predict(D["Zq"])
    draws = 3 if arm == "B1" else 1
    losses = []
    for dr in range(draws):
        P_all = None; preds = {}
        rng = np.random.default_rng(91_000_000 + 7 * rep + 1000 * dr + budget)
        if arm == "M2-qIndep":
            t0 = time.time()
            rd = np.sqrt(((D["Zp"] - D["Zp"].mean(0)) ** 2).sum(1))
            ctx_common = select(arm, budget, None, D["Zp"], yp, D["gp"], task, rng, rd); t_sel += time.time() - t0
        for c in range(NCLU):
            qi = np.where(lab == c)[0]
            if len(qi) == 0: continue
            t0 = time.time()
            if arm == "M2-qIndep": ctx = ctx_common
            else:
                rd = NearestNeighbors(n_neighbors=1).fit(D["Zq"][qi]).kneighbors(D["Zp"])[0][:, 0]
                ctx = select(arm, budget, None, D["Zp"], yp, D["gp"], task, rng, rd)
            t_sel += time.time() - t0
            yc = yp[ctx]
            if task != "regression":
                pf = [(yc == v).mean() / max(1e-12, (yp == v).mean()) for v in np.unique(yp)]
                diag.append({"min_class_ratio": float(min(pf)), "n_classes_ctx": int(len(np.unique(yc)))})
            if D["gp"] is not None:
                _, gc = np.unique(D["gp"][ctx], return_counts=True); diag.append({"max_group_share": float(gc.max() / len(ctx))})
            dupe = len(ctx) - len({tuple(r) for r in np.round(D["Zp"][ctx], 8)})
            diag.append({"dup_rate": dupe / len(ctx)})
            if task != "regression" and len(np.unique(yc)) < 2:
                p = np.zeros((len(qi), 1)) + 1.0; preds[c] = (p, np.unique(yc)); continue
            preds[c] = tfm_predict(task, D["Xp"].iloc[ctx], yc, D["Xq"].iloc[qi], rep)
        # assemble
        if task == "regression":
            P = np.zeros(len(yq))
            for c, (p, _) in preds.items(): P[lab == c] = p
            losses.append(loss(task, D["metric"], yq, P, None, None))
        else:
            P = np.full((len(yq), len(all_classes)), 1e-6)
            for c, (p, cl) in preds.items():
                for i, v in enumerate(cl): P[lab == c, np.searchsorted(all_classes, v)] = p[:, i]
            losses.append(loss(task, D["metric"], yq, P, all_classes, all_classes))
    agg = {}
    for d_ in diag:
        for k_, v in d_.items(): agg.setdefault(k_, []).append(v)
    out.update(loss=float(np.mean(losses)), loss_draws=losses, select_s=t_sel,
               diag={k_: (float(np.min(v)) if k_ == "min_class_ratio" else float(np.mean(v))) for k_, v in agg.items()},
               status="ROW")
    return out


def worker(args):
    units, outp, gpu_slot = args
    os.environ.setdefault("RV1_DEVICE", "cuda")
    done = set()
    if os.path.exists(outp):
        done = {(r["case"], r["rep"], r["budget"], r["arm"]) for r in map(json.loads, open(outp)) if r.get("status") == "ROW"}
    cache = {}
    with open(outp, "a") as f:
        for u in units:
            if tuple(u) in done: continue
            t0 = time.time()
            try:
                key = (u[0], u[1])
                if key not in cache: cache.clear(); cache[key] = prepare(*key)
                r = run(*u, D=cache[key])
            except Exception as e:
                r = {"case": u[0], "rep": u[1], "budget": u[2], "arm": u[3], "status": "IMPLEMENTATION_FAILURE",
                     "error": repr(e), "traceback": traceback.format_exc()[-1500:]}
            r["wall_s"] = time.time() - t0
            f.write(json.dumps(r) + "\n"); f.flush()
            print(r["case"], r["rep"], r["budget"], r["arm"], r["status"], r.get("loss"), r.get("error", ""), f"{r['wall_s']:.0f}s", flush=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "full"])
    ap.add_argument("--workers", type=int, default=3); ap.add_argument("--out", default=str(HERE / "raw")); a = ap.parse_args()
    if a.phase == "smoke":
        U = [("bank_p05", 0, 0, "B0")] + [("bank_p05", 0, 128, arm) for arm in ARMS] + [("pbcseq", 0, 128, "M2")]
    else:
        U = [(c, r, 0, "B0") for c in CASES for r in range(3)] + [(c, r, b, arm) for c in CASES for r in range(3) for b in BUDGETS for arm in ARMS]
    Path(a.out).mkdir(parents=True, exist_ok=True)
    # shard by (case, rep) so each worker loads a dataset once
    keys = sorted({(u[0], u[1]) for u in U}); shards = [[] for _ in range(a.workers)]
    for i, k in enumerate(keys): shards[i % a.workers].extend([u for u in U if (u[0], u[1]) == k])
    ctx = get_context("spawn")
    with ctx.Pool(a.workers) as pool:
        pool.map(worker, [(s, str(Path(a.out) / f"{a.phase}_w{i}.jsonl"), i) for i, s in enumerate(shards)])


if __name__ == "__main__":
    main()
