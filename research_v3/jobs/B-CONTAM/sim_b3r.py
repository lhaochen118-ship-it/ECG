"""B3-SEMISYNTH-REAL: real covariates/targets, training-target-only contamination, clean test.
python sim_b3r.py {smoke,s1} [--workers 4] [--out DIR] [--shard i/k]"""
import argparse, json, os, signal, sys, time, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE))
DATA = ["california_housing", "abalone", "wine_quality"]     # frozen npz (bench/datasets_manifest.json sha256)
CONTAM = [("clean", 0.0), ("yonly", .01), ("yonly", .05)]
ARMS = ["R0", "R2", "RMAVE", "SMAVE", "LGB", "LGB_HUBER"]
NTR, KAPPA, CAP, BASE = 1024, 10.0, 900, 98_000_000


class Timeout(Exception): pass


def _alarm(*_): raise Timeout()


def data(name, sc, eta, rep):
    from bench import datasets
    X, y = datasets.load(name, verify=True)[:2]
    X, y = np.asarray(X, float), np.asarray(y, float)
    rng = np.random.default_rng(BASE + 1000 * DATA.index(name) + rep)
    perm = rng.permutation(len(y)); tr, te = perm[:NTR], perm[NTR:][:2000]
    mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-12
    x, xt, yt_, ytest = (X[tr] - mu) / sd, (X[te] - mu) / sd, y[tr].copy(), y[te]
    idx = np.array([], int)
    if sc == "yonly":   # same rows and signs for both eta at a given rep (nested): draw once at 5%, take a prefix
        r2 = np.random.default_rng(BASE + 500 + 1000 * DATA.index(name) + rep)
        order, sg = r2.permutation(NTR), r2.choice([-1, 1], NTR)
        k = max(1, int(round(eta * NTR))); idx = np.sort(order[:k])
        yt_[idx] = yt_[idx] + KAPPA * y[tr].std() * sg[idx]
    return x, yt_, xt, ytest, idx


def fit_lgb_huber(x, y, seed):
    import lightgbm as lgb
    from research_v2.lib import mim
    tr, va = mim.D._split(len(y), seed)
    _, mad = mim._mad(y)
    m = lgb.LGBMRegressor(objective="huber", alpha=float(1.345 * max(mad, 1e-12)), n_estimators=2000, learning_rate=.05,
                          num_leaves=31, num_threads=1, random_state=seed, verbose=-1, deterministic=True)
    m.fit(x[tr], y[tr], eval_set=[(x[va], y[va])], callbacks=[lgb.early_stopping(100, verbose=False)])
    return m.predict


def run(u):
    name, sc, eta, rep, arm = u
    signal.signal(signal.SIGALRM, _alarm); signal.alarm(CAP)
    try: return _run(name, sc, eta, rep, arm)
    except Timeout: return dict(status="TIMEOUT")
    finally: signal.alarm(0)


def _run(name, sc, eta, rep, arm):
    from research_v2.lib import mim
    sys.path.insert(0, str(ROOT / "research_v1/jobs/D04-D")); import sim_d04d as DD
    x, y, xt, yt, idx = data(name, sc, eta, rep)
    out = dict(data=name, scen=sc, eta=eta, rep=rep, arm=arm, n_contam=int(len(idx)), d=int(x.shape[1])); t0 = time.time()
    if arm in ("R0", "R2"): o = mim.fit_variant(arm, x, y, rep); pred = o["predict"]; out["rank"] = o["rank"]
    elif arm == "LGB": pred = mim.D.fit_lgb(x, y, False, rep)
    elif arm == "LGB_HUBER": pred = fit_lgb_huber(x, y, rep)
    else:
        from research_v2.lib import sdr
        Bh = sdr.mave(x, y, 2, seed=rep, refined=True) if arm == "RMAVE" else sdr.smave(x, y, 2, seed=rep)
        pred = DD.head_on(x, y, Bh, rep)
    out["fit_s"] = time.time() - t0
    p = np.asarray(pred(xt), float); e = p - yt; fin = bool(np.all(np.isfinite(p)))
    out.update(mse=float(np.mean(e ** 2)) if fin else float("nan"), mae=float(np.mean(np.abs(e))) if fin else float("nan"),
               var_test=float(np.var(yt)), divergent=bool((not fin) or np.mean(e ** 2) > 10 * np.var(yt)))
    return out


def units(phase):
    if phase == "smoke": return [("abalone", "yonly", .05, 0, a) for a in ARMS]
    return sorted([(n, sc, eta, r, a) for n in DATA for sc, eta in CONTAM for r in range(5) for a in ARMS],
                  key=lambda u: (u[4] not in ("R0", "R2"), u))


def main():
    from research_v3.lib.common import run_pool, provenance
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "s1"])
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default=str(HERE / "raw_b3"))
    ap.add_argument("--shard", default="0/1"); a = ap.parse_args()
    i, k = map(int, a.shard.split("/")); U = units(a.phase)[i::k]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / f"prov_b3_{a.phase}_{i}.json").write_text(json.dumps(provenance()))
    sys.exit(2 if run_pool(run, U, out / f"b3_{a.phase}_{i}.jsonl", a.workers, fresh=False) else 0)


if __name__ == "__main__":
    main()
