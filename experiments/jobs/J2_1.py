"""J2.1 — EGC-TFM vs TFM on the frozen TabArena dev subset (H12, H13; gate G2). J3.2 reuses this module with
cfg {"list": "holdout"} (frozen code + config, run once; results/J3.2).

Data: bench/frozen_lists.json (D-011), arrays bench/tabarena_manifest.json. Plan config: n_regime=[500,2000,10000],
splits=3. Per (dataset, split s): test = 20% of the rows (stratified for binary), capped at 5000; pool = the rest;
for each regime n <= |pool| the training set is a seeded random subsample of n rows of the pool (if |pool| < 500
the only regime is |pool|). Same split / training rows for every method (paired).
Methods (defaults, no tuning):
  EGC-TFM       regression: ecl.egc_tfm.EGCTFM; binary: ecl.egc_tfm_clf.EGCTFMClassifier (TFM regressor on the
                working residual, D-012); memory = TabICL v2; predictor = refit (replay G on S∪V, TFM on all rows)
  EGC-TFM-cert  the certified S-context predictor (no refit)
  TFM           stock TabICL v2 (regressor / classifier) fitted on the whole training set
  HGB           HistGradientBoosting defaults;  CatBoost defaults if importable (else a skip row)
  ECL-v1        ECL v1 additive families, refit
  Memory        memory-only kernel (regression: f0 + W (y - f0); binary: f0 + W w(y, f0))
Metric: RMSE (regression) / clipped log-loss p in [1e-3, 1-1e-3] (binary; + ROC-AUC).
G2 / H12-H13 rule (per dataset, pooled over regimes x splits, paired relative difference d = (EGC-TFM - TFM)/TFM):
  significantly worse = bootstrap 95% CI of mean d entirely > 0; significantly better = entirely < 0.
  PASS iff 0 significantly worse AND significantly better on >= 20% of datasets; FAIL iff any significantly worse
  OR < 5% better; otherwise INFO. Per-regime tables are reported, not gated.
"""
import json
import os
import time

import numpy as np

from bench.stats import boot_ci
from bench.tabarena import fname, lists, load
from experiments.jobs.common import defaults_hash, egc_kwargs

REGIMES = (500, 2000, 10000)
SPLITS = 3
TEST_FRAC, TEST_CAP = 0.2, 5000
P_MIN = 1e-3
CLF_CKPT = "tabicl-classifier-v2-20260212.ckpt"


def _list(cfg):
    dev, hold = lists()
    return hold if cfg.get("list") == "holdout" else dev


def units(cfg):
    out = []
    which = cfg.get("list", "dev")
    arm = cfg.get("arm", "tfm")
    for di, e in enumerate(_list(cfg)):
        n_te = min(int(round(TEST_FRAC * e["n"])), TEST_CAP)
        pool = e["n"] - n_te
        regs = [r for r in REGIMES if r <= pool] or [pool]
        for r in regs:
            for s in range(SPLITS):
                est = 20 + 0.03 * r * (1 + e["d"] / 50)
                if arm == "kernel":                                   # O(n^3) kernel memory, 4 BLAS threads
                    est = 5 + 400 * (r / 10000) ** 2.7 * (1 + e["d"] / 100)
                out.append(dict(uid=f"{which}-{e['name']}-n{r}-s{s}" + ("-k" if arm == "kernel" else ""), arm=arm, dataset=e["name"], task=e["task"], di=di,
                                regime=r, split=s, list=which, device=cfg.get("device", "cuda"),
                                memory=cfg.get("memory", "tabicl-v2"), est_s=round(est, 1)))
    return out


def _split(u, X, y):
    base = 21_000_000 if u["list"] == "dev" else 32_000_000
    rng = np.random.default_rng(base + 1000 * u["di"] + u["split"])
    n = len(y)
    n_te = min(int(round(TEST_FRAC * n)), TEST_CAP)
    if u["task"] == "binary":
        from sklearn.model_selection import StratifiedShuffleSplit
        pool, te = next(StratifiedShuffleSplit(1, test_size=n_te, random_state=int(rng.integers(2**31)))
                        .split(X, y))
    else:
        perm = rng.permutation(n)
        te, pool = perm[:n_te], perm[n_te:]
    r = min(u["regime"], len(pool))
    tr = np.sort(rng.choice(pool, r, replace=False))
    if u["task"] == "binary" and len(np.unique(y[tr])) < 2:       # degenerate subsample: redraw deterministically
        tr = np.sort(rng.choice(pool, r, replace=False))
    return tr, np.sort(te)


def _logloss(y, p):
    p = np.clip(np.asarray(p, float), P_MIN, 1 - P_MIN)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def _score(task, y, p):
    if task == "binary":
        from sklearn.metrics import roc_auc_score
        return dict(score=_logloss(y, p), auc=float(roc_auc_score(y, p)) if len(np.unique(y)) > 1 else None)
    return dict(score=float(np.sqrt(np.mean((np.asarray(p) - y) ** 2))), auc=None)


def _gpu_name():
    try:
        import torch
        return torch.cuda.get_device_name(0) if torch.cuda.is_available() else "none"
    except Exception:
        return "none"


def run(u):
    from ecl import ECL
    from ecl.memory_tfm import _weights
    from experiments.jobs.common import hgb, memory_baseline
    X, y, _, cat, man = load(u["dataset"])
    tr, te = _split(u, X, y)
    Xtr, ytr, Xte, yte = X[tr], y[tr], X[te], y[te]
    seed = 2100 + 1000 * u["di"] + u["split"]
    device = u["device"]
    if device == "cpu":
        import torch
        torch.set_num_threads(os.cpu_count() or 1)
    mkw = dict(device=device, n_estimators=8, batch_size=64, use_amp=False)
    kw = egc_kwargs()
    binary = u["task"] == "binary"
    res = {}

    def timed(name, fn):
        t0 = time.time()
        try:
            p, extra = fn()
            res[name] = dict(p=p, t=time.time() - t0, **extra)
        except Exception as ex:                                       # recorded, never silently dropped
            res[name] = dict(p=None, t=time.time() - t0, error=f"{type(ex).__name__}: {str(ex)[:300]}")

    def egc():
        if binary:
            from ecl.egc_tfm_clf import EGCTFMClassifier as M
        else:
            from ecl.egc_tfm import EGCTFM as M
        m = M(memory="tabicl", memory_kwargs=mkw, random_state=seed, **kw).fit(Xtr, ytr)
        pc = m.predict_proba(Xte)[:, 1] if binary else m.predict(Xte)
        res["_cert"] = dict(p=pc, t=0.0, n_certified_steps=len(m.steps_))
        m.refit(Xtr, ytr)
        p = m.predict_proba(Xte, refit=True)[:, 1] if binary else m.predict(Xte, refit=True)
        return p, dict(n_certified_steps=len(m.steps_), n_path=len(m.path_),
                       tfm_label_columns=m.memory_.calls, tfm_forwards=m.memory_.forwards)

    def tfm():
        if binary:
            from tabicl import TabICLClassifier
            path = _weights(CLF_CKPT)
            est = TabICLClassifier(n_estimators=8, random_state=seed, device=device, model_path=path,
                                   allow_auto_download=path is None, batch_size=64, use_amp=False)
            return est.fit(Xtr, ytr.astype(int)).predict_proba(Xte)[:, 1], {}
        from ecl.memory_tfm import TFMMemory
        return TFMMemory(Xtr, backend="tabicl", seed=seed, **mkw).stock_predict(Xte, ytr), {}

    def hgbm():
        if binary:
            from sklearn.ensemble import HistGradientBoostingClassifier
            return HistGradientBoostingClassifier(random_state=seed).fit(Xtr, ytr).predict_proba(Xte)[:, 1], {}
        return hgb(Xtr, ytr, seed).predict(Xte), {}

    def catb():
        import catboost
        if binary:
            mdl = catboost.CatBoostClassifier(random_seed=seed, verbose=0, thread_count=-1)
            return mdl.fit(Xtr, ytr).predict_proba(Xte)[:, 1], {}
        mdl = catboost.CatBoostRegressor(random_seed=seed, verbose=0, thread_count=-1)
        return mdl.fit(Xtr, ytr).predict(Xte), {}

    def eclv1():
        e = ECL(task="classification" if binary else "regression", random_state=seed,
                families={"additive": ("CONST", "LIN", "SHAPE", "PAIR")}).fit(Xtr, ytr)
        e.refit(Xtr, ytr)
        p = e.predict_proba(Xte, refit=True)[:, 1] if binary else e.predict(Xte, refit=True)
        return p, dict(n_certified_steps=len(e.steps_))

    def memo():
        fam = kw["familiarity"]
        if binary:
            from ecl.egc_clf import memory_only_classifier
            return memory_only_classifier(Xtr, ytr, Xte, seed=seed, familiarity=fam), {}
        return memory_baseline(Xtr, ytr, seed, familiarity=fam)(Xte), {}

    def egck():                                                       # kernel arm (G1d fail_action, D-013)
        if binary:
            from ecl.egc_clf import EGCClassifier
            m = EGCClassifier(random_state=seed, **kw).fit(Xtr, ytr)
            res["_cert"] = dict(p=m.predict_proba(Xte)[:, 1], t=0.0, n_certified_steps=len(m.steps_))
            m.refit(Xtr, ytr)
            return m.predict_proba(Xte, refit=True)[:, 1], dict(n_certified_steps=len(m.steps_))
        from experiments.jobs.common import fit_egc
        m = fit_egc(Xtr, ytr, seed)
        res["_cert"] = dict(p=m.predict(Xte), t=0.0, n_certified_steps=len(m.steps_))
        m.refit(Xtr, ytr)
        return m.predict(Xte, refit=True), dict(n_certified_steps=len(m.steps_))

    if u.get("arm", "tfm") == "kernel":
        timed("EGC", egck)
        if "_cert" in res:
            res["EGC-cert"] = res.pop("_cert")
        return _rows(u, res, tr, te, yte)
    timed("EGC-TFM", egc)
    if "_cert" in res:
        res["EGC-TFM-cert"] = res.pop("_cert")
    timed("TFM", tfm)
    timed("HGB", hgbm)
    timed("CatBoost", catb)
    timed("ECL-v1", eclv1)
    timed("Memory", memo)
    return _rows(u, res, tr, te, yte)


def _rows(u, res, tr, te, yte):
    dh, gpu = defaults_hash(), _gpu_name()
    rows = []
    for k, r in res.items():
        row = dict(list=u["list"], dataset=u["dataset"], task=u["task"], regime=u["regime"], split=u["split"],
                   method=k, n_train=len(tr), n_test=len(te), fit_time=round(r["t"], 3),
                   n_certified_steps=r.get("n_certified_steps"), defaults_hash=dh, gpu=gpu,
                   data_file=fname(u["dataset"]))
        if r.get("p") is None:
            row.update(error=r.get("error", "no prediction"))
        else:
            row.update(_score(u["task"], yte, r["p"]))
        for k2 in ("n_path", "tfm_label_columns", "tfm_forwards"):
            if k2 in r:
                row[k2] = r[k2]
        rows.append(row)
    return rows


def _primary():
    """D-013, fixed before any J2.1 row is read: the G2/G3 comparison uses EGC-TFM iff G1d PASSed (or the owner
    recorded a proceed decision for J2.0 in state/gate_decisions.json); otherwise the pre-registered fail_action
    of G1d applies ("use the kernel memory in J2.1") and the kernel arm "EGC" is primary. Both are reported."""
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    try:
        g = json.load(open(os.path.join(root, "results", "J2.0", "status.json"))).get("result")
    except Exception:
        g = None
    try:
        dec = json.load(open(os.path.join(root, "state", "gate_decisions.json"))).get("J2.0", {})
    except Exception:
        dec = {}
    return ("EGC-TFM" if g == "PASS" or dec.get("proceed") else "EGC"), g, dec.get("decision")


def reduce(rows, cfg):
    prim, g1d, dec = _primary()
    arms = {m: _reduce_arm(rows, cfg, m) for m in ("EGC-TFM", "EGC")}
    out = dict(arms[prim])
    out.update(primary_method=prim, g1d_result=g1d, g1d_owner_decision=dec,
               secondary={m: dict(result=a["result"], n_sig_worse=a["n_sig_worse"], n_sig_better=a["n_sig_better"],
                                  complete=a["complete"]) for m, a in arms.items() if m != prim},
               primary_rule="D-013: EGC-TFM iff G1d PASS or owner proceed decision on J2.0, else kernel EGC")
    return out


def _reduce_arm(rows, cfg, M):
    ok = [r for r in rows if "score" in r]
    errors = sorted({(r["dataset"], r["method"], r.get("error", "")[:80]) for r in rows if "error" in r})
    by = {}
    for r in ok:
        by.setdefault(r["dataset"], {}).setdefault((r["regime"], r["split"]), {})[r["method"]] = r["score"]
    table, n_worse, n_better = {}, 0, 0
    for d, cells in sorted(by.items()):
        keys = sorted(k for k, mm in cells.items() if M in mm and "TFM" in mm)
        rel = [(cells[k][M] - cells[k]["TFM"]) / max(abs(cells[k]["TFM"]), 1e-12) for k in keys]
        ci = boot_ci(rel, seed=21) if rel else (np.nan, np.nan, np.nan)
        worse, better = bool(ci[1] > 0), bool(ci[2] < 0)
        n_worse += worse
        n_better += better
        meth = sorted({m for mm in cells.values() for m in mm})
        mean = {m: float(np.mean([mm[m] for mm in cells.values() if m in mm])) for m in meth}
        per_reg = {}
        for reg in sorted({k[0] for k in keys}):
            rr = [x for k, x in zip(keys, rel) if k[0] == reg]
            per_reg[str(reg)] = dict(mean_rel_diff=float(np.mean(rr)), n=len(rr))
        steps = [r["n_certified_steps"] for r in ok if r["dataset"] == d and r["method"] == M]
        table[d] = dict(mean_score=mean, rel_diff_vs_tfm_ci=ci, sig_worse=worse, sig_better=better,
                        win_rate_vs_tfm=float(np.mean([x < 0 for x in rel])) if rel else None,
                        per_regime=per_reg, cells=len(keys),
                        mean_certified_steps=float(np.mean(steps)) if steps else None)
    expected = {(u["dataset"], u["regime"], u["split"]) for u in units(dict(cfg, arm="tfm"))}
    have = {(r["dataset"], r["regime"], r["split"]) for r in ok if r["method"] == M}
    complete = expected <= have
    n = len(_list(cfg))
    if not complete:
        result = "INCOMPLETE"
    elif n_worse == 0 and n_better >= 0.2 * n:
        result = "PASS"
    elif n_worse > 0 or n_better < 0.05 * n:
        result = "FAIL"
    else:
        result = "INFO"
    return dict(gate="G2" if cfg.get("list", "dev") == "dev" else "G3", result=result, complete=complete,
                missing_cells=len(expected - have), n_datasets=n, n_sig_worse=n_worse, n_sig_better=n_better,
                defaults_hashes=sorted({r.get("defaults_hash") for r in rows}), errors=errors[:50], table=table,
                method=M, rule=f"per dataset: bootstrap CI of mean relative diff ({M} - TFM)/TFM over regimes x splits; "
                     "PASS iff 0 sig. worse and sig. better on >= 20%; FAIL iff any sig. worse or < 5% better")
