"""J2.6 — EGC for binary classification (H18, spec §15.8). Non-blocking.

Data: 6 binary OpenML sets frozen in bench/datasets_manifest.json (bench.datasets.J26, selection rule D-010).
5 stratified random 80/20 splits per set; default configuration (configs/egc_default.json), no tuning.
Methods (same split, paired):
  EGC      EGCClassifier: kernel memory on the bounded Newton working residual, blocks on y - p,
           certification with clipped log-loss (B = M + gamma); refit on the whole train set = predictor
  Memory   memory-only on the same logit scale, fitted on the whole train set: f0 + W w(y, f0)
  HGB      HistGradientBoostingClassifier defaults
  LogReg   median impute + StandardScaler + LogisticRegression(max_iter=2000) (C = 1 default)
  ECL-v1   ECL v1 (classification, additive families), refit
Metrics: clipped log-loss (p in [1e-3, 1 - 1e-3], same clip for every method), ROC-AUC, n_certified_steps.
H18 rule (plan: "EGC >= memory-only on 6/6; failure: significantly worse than memory-only"):
  significantly worse on a set = bootstrap CI over splits of logloss(EGC) - logloss(Memory) entirely > 0
  (same definition as G1c). SUPPORT if not significantly worse on 6/6, else NOT_SUPPORTED.
"""
import numpy as np

from bench.datasets import J26, load
from bench.stats import boot_ci
from experiments.jobs.common import defaults_hash, egc_kwargs

SPLITS = 5
TEST_FRAC = 0.2
P_MIN = 1e-3
METHODS = ("EGC", "Memory", "HGB", "LogReg", "ECL-v1")
_N = dict(wdbc=569, blood_transfusion=748, diabetes=768, qsar_biodeg=1055, banknote=1372, spambase=4601)


def units(cfg):
    out = []
    for di, name in enumerate(J26):
        n = 0.8 * _N[name]
        for s in range(SPLITS):
            out.append(dict(uid=f"{name}-split{s}", dataset=name, di=di, split=s,
                            est_s=round(4 + 3 * 6.0 * (n / 2000) ** 1.3, 1)))
    return out


def _logloss(y, p):
    p = np.clip(np.asarray(p, float), P_MIN, 1 - P_MIN)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def _auc(y, p):
    from sklearn.metrics import roc_auc_score
    return float(roc_auc_score(y, p))


def run(u):
    import time

    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedShuffleSplit
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    from ecl import ECL
    from ecl.egc_clf import EGCClassifier, memory_only_classifier

    X, y, _, man = load(u["dataset"])
    seed = 26_000 + 1000 * u["di"] + u["split"]
    tr, te = next(StratifiedShuffleSplit(1, test_size=TEST_FRAC, random_state=seed).split(X, y))
    Xtr, ytr, Xte, yte = X[tr], y[tr], X[te], y[te]
    kw = egc_kwargs()
    res = {}

    t0 = time.time()
    m = EGCClassifier(random_state=seed, **kw).fit(Xtr, ytr)
    m.refit(Xtr, ytr)
    res["EGC"] = (m.predict_proba(Xte, refit=True)[:, 1], time.time() - t0, len(m.steps_))
    t0 = time.time()
    res["Memory"] = (memory_only_classifier(Xtr, ytr, Xte, seed=seed, familiarity=kw["familiarity"]),
                     time.time() - t0, None)
    t0 = time.time()
    h = HistGradientBoostingClassifier(random_state=seed).fit(Xtr, ytr)
    res["HGB"] = (h.predict_proba(Xte)[:, 1], time.time() - t0, None)
    t0 = time.time()
    lr = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                       LogisticRegression(max_iter=2000)).fit(Xtr, ytr)
    res["LogReg"] = (lr.predict_proba(Xte)[:, 1], time.time() - t0, None)
    t0 = time.time()
    e = ECL(task="classification", random_state=seed,
            families={"additive": ("CONST", "LIN", "SHAPE", "PAIR")}).fit(Xtr, ytr)
    e.refit(Xtr, ytr)
    res["ECL-v1"] = (e.predict_proba(Xte, refit=True)[:, 1], time.time() - t0, len(e.steps_))

    dh = defaults_hash()
    return [dict(dataset=u["dataset"], openml_id=man["openml_id"], split=u["split"], method=k,
                 logloss=_logloss(yte, p), auc=_auc(yte, p), fit_time=round(t, 3), n_certified_steps=k_steps,
                 n_train=len(tr), n_test=len(te), defaults_hash=dh) for k, (p, t, k_steps) in res.items()]


def reduce(rows, cfg):
    by = {}
    for r in rows:
        by.setdefault(r["dataset"], {}).setdefault(r["method"], {})[r["split"]] = r
    complete = all(len(by.get(d, {}).get(mth, {})) == SPLITS for d in J26 for mth in METHODS)
    table, ok_n = {}, 0
    for d, mm in sorted(by.items()):
        sp = sorted(set.intersection(*[set(v) for v in mm.values()]))
        ll = {k: float(np.mean([v[s]["logloss"] for s in sp])) for k, v in mm.items()}
        auc = {k: float(np.mean([v[s]["auc"] for s in sp])) for k, v in mm.items()}
        order = sorted(ll, key=ll.get)
        diff = [mm["EGC"][s]["logloss"] - mm["Memory"][s]["logloss"] for s in sp]
        ci = boot_ci(diff, seed=26)
        worse = ci[1] > 0
        ok_n += not worse
        table[d] = dict(logloss=ll, auc=auc, rank={k: order.index(k) + 1 for k in order},
                        egc_minus_memory_ci=ci, egc_sig_worse_than_memory=worse, splits=len(sp),
                        mean_certified_steps=float(np.mean([mm["EGC"][s]["n_certified_steps"] for s in sp])))
    n = len(J26)
    return dict(hypothesis="H18", result=("SUPPORT" if ok_n == n else "NOT_SUPPORTED") if complete else "INCOMPLETE",
                complete=complete, not_worse_than_memory=f"{ok_n}/{n}",
                defaults_hashes=sorted({r.get("defaults_hash") for r in rows}), table=table,
                rule="EGC log-loss not significantly worse than memory-only (bootstrap CI over 5 splits) on 6/6")
