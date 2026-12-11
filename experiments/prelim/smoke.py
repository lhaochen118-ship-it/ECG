"""Preliminary mechanism checks (NOT a benchmark). Jobs J1.2, J1.3, J1.5 (reduced size).

Selective by design: 3 checks, 2 sample sizes, 3 seeds (30 seeds only for the
cheap null check). Results -> experiments/results/smoke_results.json
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from joblib import Parallel, delayed
from sklearn.datasets import load_breast_cancer, make_friedman1
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegressionCV, RidgeCV
from sklearn.metrics import log_loss, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from ecl import ECL  # noqa: E402

OUT = ROOT / "experiments" / "results"
OUT.mkdir(parents=True, exist_ok=True)
N_POP = 20000  # large independent sample used as a proxy for population risk


def segment_gains(m, Xp, yp):
    """Population-proxy risk decrease of every certified segment (monotone chain)."""
    gains, u = [], np.full(len(yp), m.f0_)
    for a, b, M in m.segments_:
        seg = sum(m._step(s["block"], s["H"], s["eta"], Xp) for s in m.steps_[a:b])
        u_new = u + np.clip(seg, -M, M)
        gains.append(float(np.mean(m.loss_.loss(yp, u)) - np.mean(m.loss_.loss(yp, u_new))))
        u = u_new
    return gains


def noise_blocks(m, relevant):
    return sum(1 for s in m.steps_ if s["spec"].kind in ("SHAPE", "PAIR")
               and any(f not in relevant for f in s["spec"].features))


def run_null(seed, n=500, d=10):
    rng = np.random.default_rng(seed)
    X, y = rng.random((n, d)), rng.normal(size=n)
    Xp, yp = rng.random((N_POP, d)), rng.normal(size=N_POP)
    m = ECL(mode="monotone", random_state=seed).fit(X, y)
    out = {}
    for mode, mm in (("monotone", m), ("baseline", m.recertify("baseline"))):
        g = segment_gains(mm, Xp, yp)
        out[mode] = dict(n_segments=len(g), false_cert=int(any(x <= 0 for x in g)), gains=g)
    out["S_path_len"] = len(m.path_)
    return out


def run_friedman(seed, n):
    X, y = make_friedman1(n + N_POP, 10, noise=1.0, random_state=seed)
    X, y, Xp, yp = X[:n], y[:n], X[n:], y[n:]
    rmse = lambda p: float(np.sqrt(np.mean((p - yp) ** 2)))
    res = {}
    t = time.time()
    m = ECL(mode="monotone", random_state=seed).fit(X, y)
    t_ecl = time.time() - t
    for mode, mm in (("ECL-monotone", m), ("ECL-baseline", m.recertify("baseline"))):
        mm.refit(X, y)
        g = segment_gains(mm, Xp, yp)
        res[mode] = dict(rmse=rmse(mm.predict(Xp)), rmse_refit=rmse(mm.predict(Xp, refit=True)),
                         steps=len(mm.steps_), family=mm.family_, structure=mm.structure(),
                         false_cert=int(any(x <= 0 for x in g)),
                         noise_blocks=noise_blocks(mm, relevant={0, 1, 2, 3, 4}), time=t_ecl)
    path_u = np.full(len(yp), m.f0_)
    for s in m.path_:
        path_u = path_u + m._step(s["block"], s["H"], s["eta"], Xp)
    res["S-path-uncertified"] = dict(rmse=rmse(path_u), steps=len(m.path_))
    base = {
        "HGB-default": HistGradientBoostingRegressor(random_state=seed),
        "HGB-earlystop": HistGradientBoostingRegressor(early_stopping=True, random_state=seed),
        "RF-300": RandomForestRegressor(300, random_state=seed, n_jobs=1),
        "RidgeCV": make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-3, 3, 13))),
    }
    for k, est in base.items():
        t = time.time()
        res[k] = dict(rmse=rmse(est.fit(X, y).predict(Xp)), time=time.time() - t)
    return res


def run_bc(seed):
    X, y = load_breast_cancer(return_X_y=True)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, stratify=y, random_state=seed)
    res = {}
    m = ECL(task="classification", mode="monotone", random_state=seed).fit(Xtr, ytr)
    for mode, mm in (("ECL-monotone", m), ("ECL-baseline", m.recertify("baseline"))):
        mm.refit(Xtr, ytr)
        for tag, rf in (("", False), ("_refit", True)):
            p = mm.predict_proba(Xte, refit=rf)[:, 1]
            res[mode + tag] = dict(logloss=float(log_loss(yte, p)), auc=float(roc_auc_score(yte, p)),
                                   steps=len(mm.steps_), structure=mm.structure())
    base = {
        "HGB-default": HistGradientBoostingClassifier(random_state=seed),
        "RF-300": RandomForestClassifier(300, random_state=seed, n_jobs=1),
        "LogRegCV": make_pipeline(StandardScaler(), LogisticRegressionCV(max_iter=5000)),
    }
    for k, est in base.items():
        p = est.fit(Xtr, ytr).predict_proba(Xte)[:, 1]
        res[k] = dict(logloss=float(log_loss(yte, p)), auc=float(roc_auc_score(yte, p)))
    return res


if __name__ == "__main__":
    t0 = time.time()
    results = {}
    results["null"] = Parallel(n_jobs=2)(delayed(run_null)(s) for s in range(30))
    print("null done", time.time() - t0, flush=True)
    results["friedman"] = {n: Parallel(n_jobs=2)(delayed(run_friedman)(s, n) for s in range(3))
                           for n in (500, 2000)}
    print("friedman done", time.time() - t0, flush=True)
    results["breast_cancer"] = Parallel(n_jobs=2)(delayed(run_bc)(s) for s in range(3))
    results["wall_time_s"] = time.time() - t0
    (OUT / "smoke_results.json").write_text(json.dumps(results, indent=1, default=str))
    print("done", results["wall_time_s"])
