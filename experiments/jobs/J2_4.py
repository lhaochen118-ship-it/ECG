"""J2.4 — distribution shift on real data (H09, H15). Non-blocking (results -> plan §27/§29).

Dataset selection rule (fixed BEFORE any run; no set was tried and dropped): the OpenML-CTR23 regression suite
(study 353, the J1.5 source, D-002) restricted to sets whose OpenML schema has a NOMINAL attribute whose levels are
geographic areas (region / city / zip code). Scanning all 35 CTR23 schemas gives exactly four, none in
J1.5 / J2.6 / TabArena (bench/frozen_lists.json):
  cps88wages        44984  target wage     domain region  (northeast, midwest, south, west)
  kings_county      44989  target price    domain zipcode (70 levels -> 4 contiguous zip-code blocks, see below)
  brazilian_houses  44990  target total    domain city    (5 cities; OpenML ignore-attributes dropped)
  health_insurance  44993  target whrswk   domain region  (other, northcentral, south, west)
(Not geographic, so not eligible: Moneyball League/Year, student_performance school, fifa nationality, dates.)
Frozen in bench/datasets_manifest.json (OpenML id + ARFF md5 + npz sha256); n > 10000 -> fixed subsample of 10000
rows (seed 2026, as J1.5's california_housing). TableShift is not used (not installable offline on Kaggle RTX).

Domain variable: kept in the npz as its one-hot columns ("<attr>=<level>"); the job reads the level of every row
from them and DROPS them from the features (a domain indicator would be constant on the training domain and carry
no information; other location proxies, e.g. lat/long in kings_county, stay as ordinary features).
kings_county groups: zip codes sorted numerically, cut into 4 contiguous blocks of ~equal row count (cut at the
first zip whose cumulative count reaches k n / 4); the block is the domain level.

Splits (config splits=3): domain levels ordered by row count (descending, ties by name); split s in {0,1,2} holds out
level s as the OOD test set (the three largest domains each held out once). The remaining rows are the training
domain: a seeded random 20% of it is the ID test set, the other 80% is the training set for every method (paired).
Methods: EGC (default config, fit + refit on the whole training set, predict(refit=True)); EGC-lesion (same fitted
model, consolidated G only: predict(refit=True, memory=False)); Memory (memory-only kernel, same gamma / lambda rule
and novelty-gate default as EGC); HGB (defaults); ECL-v1 (additive families, refit).
Metrics: rmse_id, rmse_ood, ood_gap = rmse_ood - rmse_id, ood_ratio = rmse_ood / rmse_id, n_certified_steps.
H09 rule (plan): EGC has a smaller ood_gap than memory-only (mean over the 3 splits) on >= 3/4 sets -> SUPPORT, else
NOT_SUPPORTED (plan's refutation level: <= 1/4). Bootstrap CI over splits of gap(EGC) - gap(Memory) is reported.
H15 proxy (reported, not a gate): ood_gap of EGC-lesion (G alone) vs Memory.
"""
import numpy as np

from bench.datasets import J24, load
from bench.stats import boot_ci
from experiments.jobs.common import defaults, defaults_hash, ecl_v1, fit_egc, hgb, memory_baseline, rmse

SPLITS = 3
ID_FRAC = 0.2
N_ZIP_BLOCKS = 4
METHODS = ("EGC", "EGC-lesion", "Memory", "HGB", "ECL-v1")
DOMAIN = dict(cps88wages="region", kings_county="zipcode", brazilian_houses="city", health_insurance="region")
# n_train (80% of the training domain) per (dataset, split), from the frozen level counts; drives est_s only
_NTR = dict(cps88wages=(5499, 6026, 6181), kings_county=(5846, 5982, 6000),
            brazilian_houses=(3609, 6865, 7062), health_insurance=(5610, 6024, 6100))


def domains(names, X, dataset):
    """-> (level label per row, levels in hold-out order, feature column indices without the domain columns)."""
    pre = DOMAIN[dataset] + "="
    dcols = [i for i, n in enumerate(names) if n.startswith(pre)]
    keep = [i for i in range(len(names)) if i not in set(dcols)]
    lev_names = [names[i][len(pre):] for i in dcols]
    assert np.all(X[:, dcols].sum(1) == 1), "domain one-hot must have exactly one level per row"
    lab = np.array(lev_names, dtype=object)[np.argmax(X[:, dcols], 1)]
    if dataset == "kings_county":
        zips = sorted(set(lab), key=int)
        cnt = np.array([np.sum(lab == z) for z in zips])
        cum = np.cumsum(cnt) - cnt                       # rows before this zip
        blk = np.minimum((N_ZIP_BLOCKS * cum) // len(lab), N_ZIP_BLOCKS - 1)
        members = {b: [z for z, bz in zip(zips, blk) if bz == b] for b in set(blk.tolist())}
        zmap = {z: f"zip{members[b][0]}-{members[b][-1]}" for z, b in zip(zips, blk.tolist())}
        lab = np.array([zmap[z] for z in lab], dtype=object)
    levels = sorted(set(lab), key=lambda v: (-int(np.sum(lab == v)), v))
    return lab, levels, keep


def units(cfg):
    out = []
    for di, name in enumerate(J24):
        for s in range(SPLITS):
            n = _NTR[name][s]
            out.append(dict(uid=f"{name}-split{s}", dataset=name, di=di, split=s,
                            est_s=round(10 + 45 * (n / 4000) ** 2.2, 1)))
    return out


def run(u):
    import time
    X, y, names, man = load(u["dataset"])
    lab, levels, keep = domains(names, X, u["dataset"])
    X = X[:, keep]
    ood_level = levels[u["split"]]
    ood = np.flatnonzero(lab == ood_level)
    dom = np.flatnonzero(lab != ood_level)
    rng = np.random.default_rng(24_000_000 + 1000 * u["di"] + u["split"])
    perm = dom[rng.permutation(len(dom))]
    n_id = int(round(ID_FRAC * len(dom)))
    te_id, tr = perm[:n_id], perm[n_id:]
    Xtr, ytr = X[tr], y[tr]
    tests = dict(id=(X[te_id], y[te_id]), ood=(X[ood], y[ood]))
    seed = 24_000 + 1000 * u["di"] + u["split"]
    res = {}

    t0 = time.time()
    m = fit_egc(Xtr, ytr, seed)
    m.refit(Xtr, ytr)
    t_egc = time.time() - t0
    res["EGC"] = ({k: m.predict(Xt, refit=True) for k, (Xt, _) in tests.items()}, t_egc, len(m.steps_))
    res["EGC-lesion"] = ({k: m.predict(Xt, refit=True, memory=False) for k, (Xt, _) in tests.items()},
                         t_egc, len(m.steps_))
    t0 = time.time()
    mem = memory_baseline(Xtr, ytr, seed, familiarity=defaults()["memory"]["novelty_gate"])
    res["Memory"] = ({k: mem(Xt) for k, (Xt, _) in tests.items()}, time.time() - t0, None)
    t0 = time.time()
    h = hgb(Xtr, ytr, seed)
    res["HGB"] = ({k: h.predict(Xt) for k, (Xt, _) in tests.items()}, time.time() - t0, None)
    t0 = time.time()
    e = ecl_v1(Xtr, ytr, seed)
    res["ECL-v1"] = ({k: e.predict(Xt, refit=True) for k, (Xt, _) in tests.items()}, time.time() - t0,
                     len(e.steps_))

    dh = defaults_hash()
    rows = []
    for k, (p, t, k_steps) in res.items():
        r_id, r_ood = rmse(p["id"], tests["id"][1]), rmse(p["ood"], tests["ood"][1])
        rows.append(dict(dataset=u["dataset"], openml_id=man["openml_id"], split=u["split"], method=k,
                         domain_attr=DOMAIN[u["dataset"]], ood_domain=str(ood_level), rmse_id=r_id, rmse_ood=r_ood,
                         ood_gap=r_ood - r_id, ood_ratio=r_ood / r_id, fit_time=round(t, 3),
                         n_certified_steps=k_steps, n_train=len(tr), n_id=len(te_id), n_ood=len(ood),
                         d=int(X.shape[1]), y_sd_train=float(np.std(ytr)), defaults_hash=dh))
    return rows


def reduce(rows, cfg):
    by = {}
    for r in rows:
        by.setdefault(r["dataset"], {}).setdefault(r["method"], {})[r["split"]] = r
    complete = all(len(by.get(d, {}).get(mth, {})) == SPLITS for d in J24 for mth in METHODS)
    table, win, lesion_win = {}, 0, 0
    for d, mm in sorted(by.items()):
        if not all(mth in mm for mth in METHODS):
            continue
        sp = sorted(set.intersection(*[set(v) for v in mm.values()]))
        mean = {k: {f: float(np.mean([v[s][f] for s in sp])) for f in ("rmse_id", "rmse_ood", "ood_gap", "ood_ratio")}
                for k, v in mm.items()}
        diff = [mm["EGC"][s]["ood_gap"] - mm["Memory"][s]["ood_gap"] for s in sp]
        diff_l = [mm["EGC-lesion"][s]["ood_gap"] - mm["Memory"][s]["ood_gap"] for s in sp]
        egc_smaller = mean["EGC"]["ood_gap"] < mean["Memory"]["ood_gap"]
        les_smaller = mean["EGC-lesion"]["ood_gap"] < mean["Memory"]["ood_gap"]
        win += egc_smaller
        lesion_win += les_smaller
        table[d] = dict(metrics=mean, ood_domains=[mm["EGC"][s]["ood_domain"] for s in sp], splits=len(sp),
                        egc_minus_memory_gap_ci=boot_ci(diff, seed=24), egc_gap_smaller=egc_smaller,
                        lesion_minus_memory_gap_ci=boot_ci(diff_l, seed=24), lesion_gap_smaller=les_smaller,
                        per_split_gap={k: [round(v[s]["ood_gap"], 6) for s in sp] for k, v in mm.items()},
                        mean_certified_steps=float(np.mean([mm["EGC"][s]["n_certified_steps"] for s in sp])))
    n = len(J24)
    result = ("SUPPORT" if win >= 3 else "NOT_SUPPORTED") if complete else "INCOMPLETE"
    return dict(hypothesis="H09,H15", result=result, complete=complete, egc_gap_smaller=f"{win}/{n}",
                h09_refuted=bool(complete and win <= 1), h15_lesion_gap_smaller=f"{lesion_win}/{n}",
                defaults_hashes=sorted({r.get("defaults_hash") for r in rows}), table=table,
                rule="H09: mean ood_gap (rmse_ood - rmse_id, 3 held-out domains) of EGC < memory-only on >= 3/4 sets; "
                     "refuted if <= 1/4. H15 proxy (not gated): same comparison for EGC-lesion (G only)")
