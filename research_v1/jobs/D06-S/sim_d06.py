"""D06-S: shift-aware online adaptation screen (protocol.md). Synthetic binary streams, prequential evaluation.
Usage: python sim_d06.py {smoke,full} [--workers 4]  -> raw/<phase>.jsonl (one row per stream x arm)."""
import argparse, json, os, sys, time
from multiprocessing import Pool
from pathlib import Path
import warnings
import numpy as np
warnings.filterwarnings("ignore", category=FutureWarning)
from scipy import stats
from scipy.special import expit, logit

HERE = Path(__file__).parent
NB, NROW, D = 10, 2000, 10
S = np.array([0, 0, 0, .25, .5, .75, 1, 1, 1, 1.0])  # blocks 1..10 -> index t-1
GENS = ["G01", "G02", "G03", "G04", "G05", "G06"]
ARMS = ["B0", "B1", "B2", "B3", "M1", "C1", "M1-noDet", "M1-noDR", "M1-noRecal", "M1-abrupt"]
A_TEST = 0.05 / (9 * 3)
CLIP = 10.0


def f0(x): return 1.5 * (x[:, 0] + .8 * x[:, 1] - .5 * x[:, 2] * x[:, 3] + np.sin(2 * x[:, 4]))
def f1(x): return 1.5 * (-x[:, 0] + .8 * x[:, 1] + .5 * x[:, 2] * x[:, 3] + x[:, 5])


def stream(gen, seed):
    rng = np.random.default_rng(seed)
    blocks = []
    for t in range(1, NB + 1):
        mu = np.zeros(D)
        if gen == "G02" and t >= 6: mu[:2] = 1.5
        if gen == "G03": mu[:2] = 1.5 * S[t - 1]
        if gen == "G04":
            pi = 0.5 if t <= 5 else 0.15
            y = (rng.random(NROW) < pi).astype(int)
            v = np.zeros(D); v[:3] = .6
            x = rng.standard_normal((NROW, D)) + np.where(y[:, None] == 1, v, -v)
            blocks.append((x, y)); continue
        x = rng.standard_normal((NROW, D)) + mu
        a = (1.0 if t >= 6 else 0.0) if gen == "G05" else (S[t - 1] if gen == "G06" else 0.0)
        z = (1 - a) * f0(x) + a * f1(x)
        y = (rng.random(NROW) < expit(z)).astype(int)
        blocks.append((x, y))
    return blocks


def fit(x, y, w=None, seed=0):
    import lightgbm as lgb
    m = lgb.LGBMClassifier(n_estimators=200, learning_rate=.05, num_leaves=15, num_threads=1,
                           random_state=seed, verbose=-1, deterministic=True)
    return m.fit(x, y, sample_weight=w)


def proba(m, x): return np.clip(m.predict_proba(x)[:, 1], 1e-6, 1 - 1e-6)
def ll_rows(p, y): return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def ece(p, y, bins=15):
    b = np.minimum((p * bins).astype(int), bins - 1)
    return sum(abs(p[b == k].mean() - y[b == k].mean()) * (b == k).mean() for k in range(bins) if (b == k).any())


def prior_adj(p, pi_old, pi_new):
    a = p * pi_new / pi_old; c = (1 - p) * (1 - pi_new) / (1 - pi_old)
    return np.clip(a / (a + c), 1e-6, 1 - 1e-6)


def platt(p, y):
    from sklearn.linear_model import LogisticRegression
    lr = LogisticRegression(C=1e4).fit(logit(p)[:, None], y)
    return lambda q: np.clip(lr.predict_proba(logit(q)[:, None])[:, 1], 1e-6, 1 - 1e-6)


def domain_test(xr, xt, seed):
    """Cross-fitted domain classifier: returns (p-value of AUC > 0.5, fitted prob model for density ratio)."""
    import lightgbm as lgb
    rng = np.random.default_rng(seed)
    n = min(len(xr), 4 * len(xt)); xr = xr[rng.choice(len(xr), n, replace=False)] if len(xr) > n else xr
    X = np.vstack([xr, xt]); L = np.r_[np.zeros(len(xr)), np.ones(len(xt))]
    fold = rng.integers(0, 2, len(X)); sc = np.zeros(len(X))
    for k in (0, 1):
        c = lgb.LGBMClassifier(n_estimators=100, learning_rate=.05, num_leaves=7, num_threads=1,
                               random_state=seed, verbose=-1, deterministic=True).fit(X[fold != k], L[fold != k])
        sc[fold == k] = c.predict_proba(X[fold == k])[:, 1]
    u = stats.mannwhitneyu(sc[L == 1], sc[L == 0], alternative="greater")
    full = lgb.LGBMClassifier(n_estimators=100, learning_rate=.05, num_leaves=7, num_threads=1,
                              random_state=seed, verbose=-1, deterministic=True).fit(X, L)
    ratio = len(xr) / len(xt)
    def w(xq):
        q = np.clip(full.predict_proba(xq)[:, 1], 1e-4, 1 - 1e-4)
        return np.minimum(q / (1 - q) * ratio, CLIP)
    return u.pvalue, w


def z_greater(a, b, wb=None):
    """one-sided p for mean(a) > weighted mean(b) (ESS for weighted b)."""
    if wb is None: wb = np.ones(len(b))
    mb = np.average(b, weights=wb); ess = wb.sum() ** 2 / (wb ** 2).sum()
    vb = np.average((b - mb) ** 2, weights=wb)
    se = np.sqrt(a.var(ddof=1) / len(a) + vb / ess)
    return stats.norm.sf((a.mean() - mb) / se), ess


def run(gen, seed, arm):
    blocks = stream(gen, seed)
    rs = 1000 * seed
    X = [b[0] for b in blocks]; Y = [b[1] for b in blocks]
    log = {"alarms": [], "types": [], "ess": [], "updates": 0}
    loss, eces = [], []
    rng = np.random.default_rng(rs + 7)

    def split_h(idx):  # regime blocks -> train / holdout(20 %)
        x = np.vstack([X[i] for i in idx]); y = np.concatenate([Y[i] for i in idx])
        h = np.random.default_rng(rs + len(idx) + 31 * idx[0]).random(len(y)) < .2
        return x, y, h

    R = [0]; x, y, h = split_h(R)
    model = fit(x[~h], y[~h], seed=rs); pi_ref = y.mean(); pi_adj = None; cal = None
    if arm in ("B0", "B1", "B2", "C1"):
        model = fit(X[0], Y[0], seed=rs)
    for t in range(1, NB):  # predict block t (0-based index t = block t+1)
        p = proba(model, X[t])
        if pi_adj is not None: p = prior_adj(p, pi_ref, pi_adj)
        if cal is not None: p = cal(p)
        loss.append(ll_rows(p, Y[t]).mean()); eces.append(ece(p, Y[t]))
        # ---- labels of block t revealed; update before block t+1
        if arm == "B0":
            continue
        if arm == "B1":
            model = fit(np.vstack(X[:t + 1]), np.concatenate(Y[:t + 1]), seed=rs + t); log["updates"] += 1; continue
        if arm == "B2":
            model = fit(np.vstack(X[t - 1:t + 1]), np.concatenate(Y[t - 1:t + 1]), seed=rs + t); log["updates"] += 1; continue
        if arm == "B3":
            pv, _ = z_greater(ll_rows(proba(model, X[t]), Y[t]), ll_rows(proba(model, x[h]), y[h]))
            if pv < 0.05 / 9:
                log["alarms"].append(t + 1); R = [t]; x, y, h = split_h(R)
                model = fit(x[~h], y[~h], seed=rs + t); log["updates"] += 1
            continue
        if arm == "C1":
            blk = t + 1  # 1-based block just labelled
            if gen in ("G05", "G06") and blk >= (6 if gen == "G05" else 4):
                # post-change data only: G05 from block 6; G06 latest block during drift (blocks 4-6), from block 7 after
                start = 5 if gen == "G05" else (t if blk < 7 else 6)
                model = fit(np.vstack(X[start:t + 1]), np.concatenate(Y[start:t + 1]), seed=rs + t)
            elif gen == "G04" and blk >= 6:
                model = fit(np.vstack(X[:5]), np.concatenate(Y[:5]), seed=rs); pi_ref = np.concatenate(Y[:5]).mean()
                pi_adj = Y[t].mean()
            else:
                model = fit(np.vstack(X[:t + 1]), np.concatenate(Y[:t + 1]), seed=rs + t)
            log["updates"] += 1; continue
        # ---------------- M1 family ----------------
        det = arm != "M1-noDet"
        ref_idx = [t - 1] if arm == "M1-abrupt" else R
        xr = np.vstack([X[i] for i in ref_idx]); yr = np.concatenate([Y[i] for i in ref_idx])
        p_cov, wfun = domain_test(xr, X[t], rs + 100 * t)
        n1, n0 = Y[t].sum(), yr.sum()
        pp = (n1 + n0) / (len(Y[t]) + len(yr))
        zl = (Y[t].mean() - yr.mean()) / np.sqrt(pp * (1 - pp) * (1 / len(Y[t]) + 1 / len(yr)))
        p_lab = 2 * stats.norm.sf(abs(zl))
        lab = det and p_lab < A_TEST
        pt = proba(model, X[t]); ph = proba(model, x[h])
        pi_new = Y[t].mean()
        if lab or not det:
            pt = prior_adj(pt, pi_ref, pi_new); ph_cmp = ph
        else:
            ph_cmp = ph
        wh = wfun(x[h]) if arm != "M1-noDR" else np.ones(h.sum())
        p_con, ess = z_greater(ll_rows(pt, Y[t]), ll_rows(ph_cmp, y[h]), wh)
        log["ess"].append(float(ess))
        con = det and p_con < A_TEST
        cov = det and p_cov < A_TEST
        if con or cov or lab:
            log["alarms"].append(t + 1); log["types"].append("".join(c for c, f in (("C", con), ("X", cov), ("Y", lab)) if f))
        if con:
            R = [t]; x, y, h = split_h(R); model = fit(x[~h], y[~h], seed=rs + t)
            pi_ref = y.mean(); pi_adj = None
        else:
            R = R + [t]; x, y, h = split_h(R)
            if (cov and arm != "M1-noDR") or not det:
                model = fit(x[~h], y[~h], w=wfun(x[~h]), seed=rs + t)
            else:
                model = fit(x[~h], y[~h], seed=rs + t)
            if lab or not det:
                pi_ref = y[~h].mean(); pi_adj = pi_new
        log["updates"] += 1
        if arm != "M1-noRecal":
            # Platt on the regime holdout H (out-of-sample for the current model; smoke showed in-sample fits miscalibrate)
            q = proba(model, x[h])
            if pi_adj is not None: q = prior_adj(q, pi_ref, pi_adj)
            cal = platt(q, y[h])
    return {"gen": gen, "seed": seed, "arm": arm, "cum_logloss": float(np.mean(loss)),
            "block_loss": [float(v) for v in loss], "mean_ece": float(np.mean(eces)),
            "alarms": log["alarms"], "alarm_types": log["types"], "n_alarms": len(log["alarms"]),
            "updates": log["updates"], "ess_min": min(log["ess"]) if log["ess"] else None}


def unit(u):
    t0 = time.time()
    try:
        r = run(*u); r["status"] = "ROW"
    except Exception as e:  # implementation failure is recorded, never dropped
        import traceback
        r = {"gen": u[0], "seed": u[1], "arm": u[2], "status": "IMPLEMENTATION_FAILURE", "error": repr(e),
             "traceback": traceback.format_exc()[-1500:]}
    r["wall_s"] = time.time() - t0
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "full"])
    ap.add_argument("--workers", type=int, default=4); a = ap.parse_args()
    if a.phase == "smoke":
        U = [(g, 9_000_000, arm) for g in ("G01", "G05") for arm in ARMS]
    else:
        U = [(g, 50_000_000 + s, arm) for s in range(3) for g in GENS for arm in ARMS]
    out = HERE / "raw" / f"{a.phase}.jsonl"; out.parent.mkdir(exist_ok=True)
    with Pool(a.workers) as pool, open(out, "w") as f:
        for r in pool.imap_unordered(unit, U):
            f.write(json.dumps(r) + "\n"); f.flush()
            print(r["gen"], r["arm"], r.get("status"), round(r.get("cum_logloss", -1), 4), r.get("alarms"), f"{r['wall_s']:.0f}s", flush=True)


if __name__ == "__main__":
    main()
