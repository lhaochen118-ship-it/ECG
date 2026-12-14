"""J2.1c — EGC-TFMc (memory = stock TFM classifier logit, held fixed; ecl/egc_tfm_clf_offset.py) vs the stock TFM
classifier on the BINARY sets of the frozen TabArena lists (12 dev + 10 holdout). Owner request 2026-12-12 after
J3.4 (MEM-LOGIT). Protocol fixed before any row (D-016):
  units      = the J2.1 / J3.2 binary units (same regimes 500/2000/10000 ∩ pool, same 3 splits, same split function,
               same seeds), device cuda (RTX e03)
  methods    EGC-TFMc (refit on all train), EGC-TFMc-cert (certified S-context predictor), TFM (stock TabICL
               classifier, recomputed in the unit so both share the environment)
  metric     clipped log-loss (J2.1 _score), AUC reported
  rule       per dataset: bootstrap CI of mean relative diff (EGC-TFMc - TFM)/TFM over regimes x splits (seed 21);
             SUPPORT iff 0 datasets significantly worse on dev AND on holdout; FAIL if any significantly worse;
             counts of significantly better reported. Status: exploratory — G2/G3 already FAILED (D-014) and the
             holdout was used before; this is a new method tested on the frozen lists, not a gate.
"""
import time

import numpy as np

from bench.stats import boot_ci
from experiments.jobs import J2_1 as J
from experiments.jobs.common import defaults_hash, egc_kwargs


def units(cfg):
    out = []
    for lst in ("dev", "holdout"):
        for u in J.units(dict(list=lst, device=cfg.get("device", "cuda"))):
            if u["task"] == "binary":
                out.append(dict(u, uid=u["uid"] + "-c", est_s=round(u["est_s"] * 4, 1)))
    return out


def run(u):
    from ecl.egc_tfm_clf_offset import EGCTFMOffsetClassifier, tabicl_base
    X, y, _, _, _ = J.load(u["dataset"])
    tr, te = J._split(u, X, y)
    Xtr, ytr, Xte, yte = X[tr], y[tr], X[te], y[te]
    seed = 2100 + 1000 * u["di"] + u["split"]                           # = J2.1 seed
    device = u["device"]
    base = tabicl_base(seed=seed, device=device)
    res = {}
    t0 = time.time()
    try:
        m = EGCTFMOffsetClassifier(base_factory=base, random_state=seed, **egc_kwargs()).fit(Xtr, ytr)
        res["EGC-TFMc-cert"] = dict(p=m.predict_proba(Xte)[:, 1], t=0.0, steps=len(m.steps_))
        m.refit(Xtr, ytr)
        res["EGC-TFMc"] = dict(p=m.predict_proba(Xte, refit=True)[:, 1], t=time.time() - t0, steps=len(m.steps_),
                               calls=m.calls_)
    except Exception as ex:
        res["EGC-TFMc"] = dict(p=None, t=time.time() - t0, error=f"{type(ex).__name__}: {str(ex)[:300]}")
    t0 = time.time()
    try:
        p = 1 / (1 + np.exp(-base(Xtr, ytr)(Xte)))
        res["TFM"] = dict(p=p, t=time.time() - t0)
    except Exception as ex:
        res["TFM"] = dict(p=None, t=time.time() - t0, error=f"{type(ex).__name__}: {str(ex)[:300]}")
    rows = []
    for k, r in res.items():
        row = dict(list=u["list"], dataset=u["dataset"], task=u["task"], regime=u["regime"], split=u["split"],
                   method=k, n_train=len(tr), n_test=len(te), fit_time=round(r["t"], 3),
                   n_certified_steps=r.get("steps"), tfm_calls=r.get("calls"), defaults_hash=defaults_hash(),
                   gpu=J._gpu_name())
        if r.get("p") is None:
            row["error"] = r.get("error", "no prediction")
        else:
            row.update(J._score(u["task"], yte, r["p"]))
        rows.append(row)
    return rows


def reduce(rows, cfg):
    ok = [r for r in rows if "score" in r]
    out, verdict = {}, {}
    for lst in ("dev", "holdout"):
        by = {}
        for r in ok:
            if r["list"] == lst:
                by.setdefault(r["dataset"], {}).setdefault((r["regime"], r["split"]), {})[r["method"]] = r
        tab, worse, better = {}, 0, 0
        for d, cells in sorted(by.items()):
            ks = [k for k, m in cells.items() if "EGC-TFMc" in m and "TFM" in m]
            rel = [(cells[k]["EGC-TFMc"]["score"] - cells[k]["TFM"]["score"]) / max(cells[k]["TFM"]["score"], 1e-12)
                   for k in ks]
            ci = boot_ci(rel, seed=21) if rel else (np.nan, np.nan, np.nan)
            w, b = bool(ci[1] > 0), bool(ci[2] < 0)
            worse += w
            better += b
            st = [cells[k]["EGC-TFMc"].get("n_certified_steps") or 0 for k in ks]
            tab[d] = dict(rel_diff_ci=ci, sig_worse=w, sig_better=b, cells=len(ks),
                          mean_steps=float(np.mean(st)) if st else None,
                          auc_egc=float(np.mean([cells[k]["EGC-TFMc"]["auc"] for k in ks])) if ks else None,
                          auc_tfm=float(np.mean([cells[k]["TFM"]["auc"] for k in ks])) if ks else None)
        out[lst] = dict(table=tab, n=len(tab), n_sig_worse=worse, n_sig_better=better)
        verdict[lst] = worse
    exp = {(u["list"], u["dataset"], u["regime"], u["split"]) for u in units(cfg)}
    have = {(r["list"], r["dataset"], r["regime"], r["split"]) for r in ok if r["method"] == "EGC-TFMc"}
    complete = exp <= have
    result = "INCOMPLETE" if not complete else ("SUPPORT" if sum(verdict.values()) == 0 else "FAIL")
    return dict(result=result, complete=complete, missing=len(exp - have), dev=out.get("dev"),
                holdout=out.get("holdout"), defaults_hashes=sorted({r.get("defaults_hash") for r in rows}),
                errors=sorted({(r["dataset"], r["method"], r["error"][:80]) for r in rows if "error" in r})[:30],
                rule="exploratory (D-016): SUPPORT iff 0 sig. worse vs stock TFM classifier on dev and holdout binary")
