"""D11-S: reversible continual learning screen (protocol.md). Usage: python sim_d11.py {smoke,full} [--workers 4]"""
import argparse, json, sys, time, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy import stats
from scipy.special import expit

warnings.filterwarnings("ignore")
HERE = Path(__file__).parent
NP, NROW, D, K = 10, 2000, 10, 4
STREAMS = ["T01", "T02", "T03", "T04", "T05"]
ARMS = ["B0", "B1", "B2", "B3", "M1", "M1-noRollback", "M1-noDetector", "M1-noReplay", "M1-fixedThr"]
A = 0.05 / 9


def f0(x): return 1.5 * (x[:, 0] + .8 * x[:, 1] - .5 * x[:, 2] * x[:, 3] + np.sin(2 * x[:, 4]))
def f1(x): return 1.5 * (-x[:, 0] + .8 * x[:, 1] + .5 * x[:, 2] * x[:, 3] + x[:, 5])
def f2(x): return 1.5 * (x[:, 0] - x[:, 1] + .5 * x[:, 2] * x[:, 3] - x[:, 5])


def sample(st, ph, n, rng):
    """phase ph is 1-based."""
    if st == "T01":
        cls = [0, 1] if ph <= 3 else ([0, 1, 2] if ph <= 6 else [0, 1, 2, 3])
        y = rng.choice(cls, n)
        x = rng.standard_normal((n, D))
        x[np.arange(n), y] += 3.0
        x[:, 4] += 0.5 * np.sin(2 * x[:, 0])
        return x, y
    mu = np.zeros(D)
    if st == "T02":
        if 4 <= ph < 7: mu[:2] = (1.5, 1.5)
        if ph >= 7: mu[:2] = (-1.5, 1.5)
    x = rng.standard_normal((n, D)) + mu
    if st == "T03": z = f1(x) if 4 <= ph < 7 else f0(x)
    elif st == "T04":
        if ph < 4: z = f0(x)
        elif ph < 7: z = f1(x)
        else:
            a = min(1.0, (ph - 6) / 3); z = (1 - a) * f1(x) + a * f2(x)
    else: z = f0(x)
    return x, (rng.random(n) < expit(z)).astype(int)


def fit(x, y, seed):
    import lightgbm as lgb
    m = lgb.LGBMClassifier(n_estimators=200, learning_rate=.05, num_leaves=15, num_threads=1,
                           random_state=seed, verbose=-1, deterministic=True)
    m.fit(x, y)
    return m


def proba(m, x):
    p = np.full((len(x), K), 1e-3)
    p[:, m.classes_] = np.maximum(m.predict_proba(x), 1e-6)
    return p / p.sum(1, keepdims=True)


def ll(m, x, y): return -np.log(proba(m, x)[np.arange(len(y)), y])


def p_greater(d):
    """one-sided p for mean(d) > 0."""
    s = d.std(ddof=1)
    return 1.0 if s == 0 else stats.norm.sf(d.mean() / (s / np.sqrt(len(d))))


def run(st, seed, arm):
    rng = np.random.default_rng(seed)
    X, Y = zip(*[sample(st, ph, NROW, rng) for ph in range(1, NP + 1)])
    trng = np.random.default_rng(seed + 999)
    TX, TY = zip(*[sample(st, ph, NROW, trng) for ph in range(1, NP + 1)])  # fresh, evaluation only
    brng = np.random.default_rng(seed + 7)
    rs = seed % 100000
    hold = [np.random.default_rng(seed + 50 + t).random(NROW) < .2 for t in range(NP)]
    buf_x, buf_y, seen = np.empty((0, D)), np.empty(0, int), 0
    log = {"rollbacks": [], "alarms": [], "adopt": 0, "ledger": 1}

    def reservoir(x, y):
        nonlocal buf_x, buf_y, seen
        for i in range(len(y)):
            seen += 1
            if len(buf_y) < 2000:
                buf_x = np.vstack([buf_x, x[i:i + 1]]); buf_y = np.append(buf_y, y[i])
            else:
                j = brng.integers(0, seen)
                if j < 2000: buf_x[j] = x[i]; buf_y[j] = y[i]

    if arm.startswith("M1"):
        active = fit(X[0][~hold[0]], Y[0][~hold[0]], rs); prev = None
        hx, hy = X[0][hold[0]], Y[0][hold[0]]
    else:
        active = fit(X[0], Y[0], rs)
    reservoir(X[0], Y[0])
    after = [ll(active, TX[0], TY[0]).mean()]
    loss = []
    for t in range(1, NP):
        loss.append(ll(active, X[t], Y[t]).mean())
        if arm == "B0": pass
        elif arm == "B1": active = fit(np.vstack(X[:t + 1]), np.concatenate(Y[:t + 1]), rs + t)
        elif arm == "B2": active = fit(np.vstack(X[t - 1:t + 1]), np.concatenate(Y[t - 1:t + 1]), rs + t)
        elif arm == "B3": active = fit(np.vstack([X[t], buf_x]), np.concatenate([Y[t], buf_y]), rs + t)
        else:
            # (1) rollback check on the fresh phase-t rows
            if arm != "M1-noRollback" and prev is not None:
                if p_greater(ll(active, X[t], Y[t]) - ll(prev, X[t], Y[t])) < A:
                    active, prev = prev, None; log["rollbacks"].append(t + 1)
            # (2) drift detector: active loss on phase t vs its holdout
            if arm != "M1-noDetector":
                a_t, a_h = ll(active, X[t], Y[t]), ll(active, hx, hy)
                se = np.sqrt(a_t.var(ddof=1) / len(a_t) + a_h.var(ddof=1) / len(a_h))
                if stats.norm.sf((a_t.mean() - a_h.mean()) / se) < A:
                    log["alarms"].append(t + 1); buf_x, buf_y, seen = np.empty((0, D)), np.empty(0, int), 0
            # (3) candidate
            tr, ho = ~hold[t], hold[t]
            if arm == "M1-noReplay": cx, cy = X[t][tr], Y[t][tr]
            else: cx, cy = np.vstack([X[t][tr], buf_x]), np.concatenate([Y[t][tr], buf_y])
            cand = fit(cx, cy, rs + t)
            d = ll(active, X[t][ho], Y[t][ho]) - ll(cand, X[t][ho], Y[t][ho])  # improvement of candidate
            adopt = (d.mean() > 0.01) if arm == "M1-fixedThr" else (p_greater(d) < 0.10)
            if adopt:
                prev, active = active, cand; log["adopt"] += 1; log["ledger"] += 1
                hx, hy = X[t][ho], Y[t][ho]
        reservoir(X[t], Y[t])
        after.append(ll(active, TX[t], TY[t]).mean())
    final = [ll(active, TX[k], TY[k]).mean() for k in range(NP)]
    forget = float(np.mean([final[k] - after[k] for k in range(NP - 1)]))
    return {"stream": st, "seed": seed, "arm": arm, "cum_logloss": float(np.mean(loss)),
            "phase_loss": [float(v) for v in loss], "forgetting": forget, "rollbacks": log["rollbacks"],
            "n_rollbacks": len(log["rollbacks"]), "alarms": log["alarms"], "adoptions": log["adopt"],
            "ledger": log["ledger"]}


def unit(u):
    t0 = time.time()
    try:
        r = run(*u); r["status"] = "ROW"
    except Exception as e:
        import traceback
        r = {"stream": u[0], "seed": u[1], "arm": u[2], "status": "IMPLEMENTATION_FAILURE", "error": repr(e),
             "traceback": traceback.format_exc()[-1500:]}
    r["wall_s"] = time.time() - t0
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "full"])
    ap.add_argument("--workers", type=int, default=4); a = ap.parse_args()
    U = ([(s, 9_100_000, arm) for s in ("T01", "T03") for arm in ARMS] if a.phase == "smoke"
         else [(s, 60_000_000 + k, arm) for k in range(3) for s in STREAMS for arm in ARMS])
    out = HERE / "raw" / f"{a.phase}.jsonl"; out.parent.mkdir(exist_ok=True)
    with Pool(a.workers) as pool, open(out, "w") as f:
        for r in pool.imap_unordered(unit, U):
            f.write(json.dumps(r) + "\n"); f.flush()
            print(r["stream"], r["arm"], r["status"], round(r.get("cum_logloss", -1), 4), round(r.get("forgetting", 0), 4),
                  r.get("rollbacks"), r.get("alarms"), r.get("adoptions"), f"{r['wall_s']:.0f}s", flush=True)


if __name__ == "__main__":
    main()
