"""J3.4 — failure analysis: when does EGC not help, and why (registry: decompose into no low-dimensional structure,
V too small, block library lacking, memory already optimal; datasets = the lost/tied sets of J2.1 and J3.2).

Protocol fixed in this file before any diagnostic row exists (D-015). Inputs: J2.1/J3.2 rows (all regimes) and
diagnostic units here. Units: every J2.1/J3.2 dataset (20 dev + 10 holdout), regime = min(2000, pool) with the
J2.1 split function (same train/test), splits 0..2. Each unit runs both arms of D-013:
  kernel arm  base = kernel memory-only (regression f0 + W(y - f0); binary f0 + W w(y, f0)) — the "Memory" method
  tfm arm     base = stock TabICL (regressor / classifier) — the "TFM" comparator
For each arm: base out-of-fold predictions on train (3 folds, stratified for binary) and base test predictions
(fit on all train). Residual learnability on test (relative score gain over base, + = better):
  gain_add   HGB on the base residual, no interactions        (CONST/LIN/SHAPE-like structure)
  gain_low   HGB with max_leaf_nodes=3 (each tree <= 2 features)   (adds PAIR-like structure = "low-dimensional")
  gain_full  unrestricted HGB                                  (any learnable residual structure)
  binary: the residual is the working response w = clip((y - p)/max(p(1 - p), 0.05), +-4) with weight p(1 - p),
  added to the base logit (one Newton step) — the same w EGC uses (spec 15.8).
  Step eta in ETAS chosen on a train-internal 20% holdout (booster fit on the other 80%), then the booster is refit
  on all train and eta * booster is added (no test information in eta).
EGC capture: EGC (that arm's EGC, refit) with defaults and with val_frac = 0.5, capture = relative gain over base.
tfm arm, binary only: logit-memory-only (EGCTFMClassifier, max_steps = 0) vs stock classifier = clf_mem_gap.

Attribution (per list x dataset x arm; numbers averaged over the 3 splits; tol = 0.01 relative):
  primary (why worse than TFM in J2.1/J3.2), using all J2.1/J3.2 cells:
    total = rel(EGC_arm vs TFM), memory_part = rel(Memory_arm vs TFM), consolidation_part = rel(EGC_arm vs Memory_arm)
    kernel: MEM-KERNEL if consolidation_part <= tol (EGC not worse than its memory; the gap is the memory's),
            else CONSOLIDATION-HURT
    tfm:    regression: TIE if |total| < tol else OTHER;
            binary: MEM-LOGIT if clf_mem_gap > tol and clf_mem_gap >= 0.5 * total, else OTHER
  secondary (why consolidation did not close the gap), from the diagnostics:
    gain_full < tol                     -> MEMORY-OPTIMAL   (no learnable residual: memory already optimal)
    elif gain_low < tol                 -> NO-LOW-DIM       (structure only high-order: outside the block library)
    elif cap_def >= 0.5 * gain_low      -> CAPTURED         (EGC took most of the low-dimensional gain)
    elif cap_v50 >= 0.5 * gain_low      -> V-SIZE           (larger V recovers it: certification power)
    else                                -> LIBRARY          (low-dim structure exists, EGC blocks miss it)
  "verified" = all 3 diagnostic splits present without error for that dataset and arm.
Success (registry): every failure has a verified cause.

Exploratory (post hoc, NOT confirmatory; the supported branches): H04 "EGC >= memory" and H18 (binary subset) read
from the existing J2.1/J3.2 kernel-arm cells: per dataset bootstrap CI of rel(EGC - Memory)/Memory.
"""
import json
import os

import numpy as np

from bench.stats import boot_ci
from experiments.jobs import J2_1 as J
from experiments.jobs.common import defaults_hash, egc_kwargs

TOL = 0.01
ETAS = (0.0, 0.25, 0.5, 1.0)
SPLITS = 3
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def units(cfg):
    out = []
    for lst in ("dev", "holdout"):
        for di, e in enumerate(J._list(dict(list=lst))):
            n_te = min(int(round(J.TEST_FRAC * e["n"])), J.TEST_CAP)
            r = min(2000, e["n"] - n_te)
            for s in range(SPLITS):
                out.append(dict(uid=f"{lst}-{e['name']}-n{r}-s{s}", dataset=e["name"], task=e["task"], di=di,
                                regime=r, split=s, list=lst, device=cfg.get("device", "cuda"),
                                est_s=round(60 + 0.06 * r * (1 + e["d"] / 50), 1)))
    return out


def _logit(p):
    p = np.clip(p, J.P_MIN, 1 - J.P_MIN)
    return np.log(p / (1 - p))


def _sig(z):
    return 1 / (1 + np.exp(-z))


def _w(y, p):
    v = p * (1 - p)
    return np.clip((y - p) / np.maximum(v, 0.05), -4, 4), np.maximum(v, 1e-6)


def _boost(kind, seed):
    from sklearn.ensemble import HistGradientBoostingRegressor as H
    kw = dict(max_iter=300, learning_rate=0.05, early_stopping=True, validation_fraction=0.2, random_state=seed)
    if kind == "add":
        kw["interaction_cst"] = "no_interactions"
    elif kind == "low":
        kw["max_leaf_nodes"] = 3
    return H(**kw)


def run(u):
    from sklearn.model_selection import KFold, StratifiedKFold
    X, y, _, _, _ = J.load(u["dataset"])
    tr, te = J._split(u, X, y)
    Xtr, ytr, Xte, yte = X[tr], y[tr], X[te], y[te]
    seed = 34000 + 1000 * u["di"] + u["split"] + (0 if u["list"] == "dev" else 500)
    binary = u["task"] == "binary"
    kw = egc_kwargs()
    fam = kw["familiarity"]
    device = u["device"]
    mkw = dict(device=device, n_estimators=8, batch_size=64, use_amp=False)
    sc = lambda p: J._score(u["task"], yte, p)["score"]          # noqa: E731

    def base_kernel(Xa, ya, Xb):
        if binary:
            from ecl.egc_clf import memory_only_classifier
            return memory_only_classifier(Xa, ya, Xb, seed=seed, familiarity=fam)
        from experiments.jobs.common import memory_baseline
        return memory_baseline(Xa, ya, seed, familiarity=fam)(Xb)

    def base_tfm(Xa, ya, Xb):
        if binary:
            from tabicl import TabICLClassifier
            from ecl.memory_tfm import _weights
            path = _weights(J.CLF_CKPT)
            est = TabICLClassifier(n_estimators=8, random_state=seed, device=device, model_path=path,
                                   allow_auto_download=path is None, batch_size=64, use_amp=False)
            return est.fit(Xa, ya.astype(int)).predict_proba(Xb)[:, 1]
        from ecl.memory_tfm import TFMMemory
        return TFMMemory(Xa, backend="tabicl", seed=seed, **mkw).stock_predict(Xb, ya)

    def egc_fit(arm, **over):
        k = dict(kw, **over)
        if arm == "kernel":
            if binary:
                from ecl.egc_clf import EGCClassifier
                m = EGCClassifier(random_state=seed, **k).fit(Xtr, ytr)
            else:
                from experiments.jobs.common import fit_egc
                m = fit_egc(Xtr, ytr, seed, **over)
        else:
            if binary:
                from ecl.egc_tfm_clf import EGCTFMClassifier as M
            else:
                from ecl.egc_tfm import EGCTFM as M
            m = M(memory="tabicl", memory_kwargs=mkw, random_state=seed, **k).fit(Xtr, ytr)
        steps = len(m.steps_)
        m.refit(Xtr, ytr)
        p = m.predict_proba(Xte, refit=True)[:, 1] if binary else m.predict(Xte, refit=True)
        return p, steps

    rows = []
    for arm, base in (("kernel", base_kernel), ("tfm", base_tfm)):
        if arm == "tfm" and device == "cpu" and not u.get("allow_cpu_tfm"):
            rows.append(dict(arm=arm, skipped="no CUDA"))
            continue
        r = dict(arm=arm)
        try:
            folds = (StratifiedKFold(3, shuffle=True, random_state=seed).split(Xtr, ytr) if binary
                     else KFold(3, shuffle=True, random_state=seed).split(Xtr))
            oof = np.zeros(len(ytr))
            for a, b in folds:
                oof[b] = base(Xtr[a], ytr[a], Xtr[b])
            pte = base(Xtr, ytr, Xte)
            s0 = sc(pte)
            r["base_score"] = s0
            ho = np.random.default_rng(seed).random(len(ytr)) < 0.2      # train-internal holdout for the step eta
            if binary:
                w, v = _w(ytr, np.clip(oof, J.P_MIN, 1 - J.P_MIN))
                tgt, sw, off = w, v, _logit(oof)
            else:
                tgt, sw, off = ytr - oof, None, oof

            def loss_ho(z):
                if binary:
                    return J._logloss(ytr[ho], _sig(z))
                return float(np.sqrt(np.mean((z - ytr[ho]) ** 2)))
            for kind in ("add", "low", "full"):
                gh = _boost(kind, seed).fit(Xtr[~ho], tgt[~ho], sample_weight=None if sw is None else sw[~ho])
                gho = gh.predict(Xtr[ho])
                eta = min(ETAS, key=lambda e: loss_ho(off[ho] + e * gho))
                g = _boost(kind, seed).fit(Xtr, tgt, sample_weight=sw).predict(Xte)
                p = _sig(_logit(pte) + eta * g) if binary else pte + eta * g
                r[f"gain_{kind}"] = (s0 - sc(p)) / max(abs(s0), 1e-12)
                r[f"eta_{kind}"] = eta
            for tag, over in (("def", {}), ("v50", dict(val_frac=0.5))):
                p, st = egc_fit(arm, **over)
                r[f"cap_{tag}"] = (s0 - sc(p)) / max(abs(s0), 1e-12)
                r[f"steps_{tag}"] = st
            if arm == "tfm" and binary:
                p, _ = egc_fit(arm, max_steps=0)
                r["clf_mem_gap"] = (sc(p) - s0) / max(abs(s0), 1e-12)
        except Exception as ex:                                       # recorded, never silently dropped
            r["error"] = f"{type(ex).__name__}: {str(ex)[:300]}"
        rows.append(r)
    for r in rows:
        r.update(list=u["list"], dataset=u["dataset"], task=u["task"], regime=u["regime"], split=u["split"],
                 n_train=len(tr), defaults_hash=defaults_hash(), gpu=J._gpu_name())
    return rows


def _j21_rows():
    rows = []
    for job in ("J2.1", "J3.2"):
        base = os.path.join(ROOT, "results", "raw", job)
        for d in sorted(os.listdir(base)) if os.path.isdir(base) else []:
            f = os.path.join(base, d, "rows.jsonl")
            if os.path.exists(f):
                rows += [json.loads(x) for x in open(f) if x.strip()]
    return [r for r in rows if "score" in r]


def _rel(a, b):
    return (a - b) / max(abs(b), 1e-12)


def reduce(rows, cfg):
    cells = {}
    for r in _j21_rows():
        cells.setdefault((r["list"], r["dataset"], r["task"]), {}).setdefault(
            (r["regime"], r["split"]), {})[r["method"]] = r["score"]
    diag = {}
    for r in rows:
        diag.setdefault((r["list"], r["dataset"], r["arm"]), []).append(r)
    status = {}
    for lst, job in (("dev", "J2.1"), ("holdout", "J3.2")):
        f = os.path.join(ROOT, "results", job, "status.json")
        status[lst] = json.load(open(f)) if os.path.exists(f) else {}
    out, unexplained, n_fail = [], [], 0
    for (lst, ds, task), cc in sorted(cells.items()):
        for arm, M in (("kernel", "EGC"), ("tfm", "EGC-TFM")):
            mem = "Memory" if arm == "kernel" else "TFM"
            ks = [k for k, m in cc.items() if M in m and "TFM" in m and mem in m]
            total = float(np.mean([_rel(cc[k][M], cc[k]["TFM"]) for k in ks])) if ks else None
            mpart = float(np.mean([_rel(cc[k][mem], cc[k]["TFM"]) for k in ks])) if ks else None
            cpart = float(np.mean([_rel(cc[k][M], cc[k][mem]) for k in ks])) if ks else None
            st = status[lst]
            tab = (st.get("table", {}) if (st.get("primary_method") == M) else {}).get(ds)
            sig_worse = tab.get("sig_worse") if tab else None
            if sig_worse is None:                                     # secondary arm: recompute its CI
                rel = [_rel(cc[k][M], cc[k]["TFM"]) for k in ks]
                ci = boot_ci(rel, seed=21) if rel else (np.nan, np.nan, np.nan)
                sig_worse = bool(ci[1] > 0)
            dr = [r for r in diag.get((lst, ds, arm), []) if "error" not in r and "skipped" not in r]
            verified = len(dr) >= SPLITS
            mean = {k: float(np.mean([r[k] for r in dr if k in r])) for k in
                    ("gain_add", "gain_low", "gain_full", "cap_def", "cap_v50", "steps_def", "steps_v50",
                     "clf_mem_gap") if any(k in r for r in dr)}
            if arm == "kernel":
                prim = "MEM-KERNEL" if cpart is not None and cpart <= TOL else "CONSOLIDATION-HURT"
            elif task != "binary":
                prim = "TIE" if total is not None and abs(total) < TOL else "OTHER"
            else:
                g = mean.get("clf_mem_gap")
                prim = "MEM-LOGIT" if g is not None and g > TOL and total is not None and g >= 0.5 * total \
                    else "OTHER"
            if not verified:
                sec = "UNVERIFIED"
            elif mean["gain_full"] < TOL:
                sec = "MEMORY-OPTIMAL"
            elif mean["gain_low"] < TOL:
                sec = "NO-LOW-DIM"
            elif mean["cap_def"] >= 0.5 * mean["gain_low"]:
                sec = "CAPTURED"
            elif mean["cap_v50"] >= 0.5 * mean["gain_low"]:
                sec = "V-SIZE"
            else:
                sec = "LIBRARY"
            if sig_worse:
                n_fail += 1
                if not verified or prim == "OTHER":
                    unexplained.append(f"{lst}/{ds}/{arm}")
            out.append(dict(list=lst, dataset=ds, task=task, arm=arm, sig_worse_vs_tfm=bool(sig_worse),
                            total=total, memory_part=mpart, consolidation_part=cpart, primary=prim,
                            secondary=sec, verified=verified, n_diag=len(dr), **mean))
    # exploratory: the supported branches (H04, H18) on the kernel-arm cells
    expl = {}
    for (lst, ds, task), cc in sorted(cells.items()):
        rel = [_rel(m["EGC"], m["Memory"]) for m in cc.values() if "EGC" in m and "Memory" in m]
        if rel:
            ci = boot_ci(rel, seed=34)
            expl[f"{lst}/{ds}"] = dict(task=task, mean=ci[0], lo=ci[1], hi=ci[2], worse=bool(ci[1] > 0),
                                       better=bool(ci[2] < 0))
    bin_ = {k: v for k, v in expl.items() if v["task"] == "binary"}
    count = lambda d, key: sum(v[key] for v in d.values())            # noqa: E731
    tally = {}
    for o in out:
        if o["sig_worse_vs_tfm"]:
            tally.setdefault(o["arm"], {}).setdefault(f"{o['primary']} / {o['secondary']}", 0)
            tally[o["arm"]][f"{o['primary']} / {o['secondary']}"] += 1
    return dict(result="SUCCESS" if not unexplained and n_fail else ("INCOMPLETE" if unexplained else "NO-FAILURES"),
                n_failures=n_fail, unexplained=unexplained, tally=tally, table=out,
                exploratory=dict(note="post hoc, not confirmatory (supported branches H04/H18)",
                                 H04_all=dict(n=len(expl), egc_worse=count(expl, "worse"),
                                              egc_better=count(expl, "better")),
                                 H18_binary=dict(n=len(bin_), egc_worse=count(bin_, "worse"),
                                                 egc_better=count(bin_, "better")),
                                 per_dataset=expl),
                defaults_hashes=sorted({r.get("defaults_hash") for r in rows}),
                errors=sorted({(r.get("dataset"), r.get("arm"), r["error"][:80]) for r in rows if "error" in r})[:50],
                rule="see module docstring (D-015)")
