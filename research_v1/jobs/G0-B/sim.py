"""G0-B — statistical-validity simulations (runbook §2 G0-B; protocol in protocol.md, locked by commit before the
full run).

One unit = (phase, design, rep). Each unit draws one data set and runs the *real* EGC pipeline:

  row_eproc    current protocol: random row S/V split + row-level mixture-betting e-process (EGC as shipped)
  row_boot     same fit and same z-vectors, consolidation decided by a row bootstrap lower bound (alpha/|cps|)
  group_boot   same fit and same z-vectors, consolidation decided by a cluster (group) bootstrap lower bound
  group_eproc  group S/V split (no group in both) + group-level e-process on per-group mean z (bounded >= -1)
  time_block   (B05, B06 only) forward split S = first 60 % in time, V = last 40 %, row e-process; DESCRIPTIVE

Outcome per method: consolidated = at least one certified segment (bootstrap: at least one checkpoint whose lower
bound of mean z is > 0 at level alpha / |checkpoints|, the same Bonferroni as EGC's baseline mode).
Null designs have NO signal that transfers to a new independent unit (row in B01, source/group/entity otherwise), so
every consolidation is a false consolidation for the generalisation estimand.

Run:  python research_v1/jobs/G0-B/sim.py {smoke|null|power} [--workers 3]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import warnings
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import ecl.core as core_mod  # noqa: E402
import ecl.egc_clf as clf_mod  # noqa: E402
import ecl.egc as egc_mod  # noqa: E402
from ecl.egc import EGC  # noqa: E402
from ecl.egc_clf import EGCClassifier  # noqa: E402

OUT = Path(__file__).resolve().parent
ALPHA = 0.05
N_BOOT = 1000
D = 5

# ----------------------------------------------------------------------------------------------- generators
# Each returns X (n, D), y (n,), groups (n,) = the correct independent unit, time (n,) or None, task.


def g_b01(rng, delta=0.0):          # IID rows
    n = 600
    X = rng.normal(size=(n, D))
    y = delta * X[:, 0] + rng.normal(size=n) * np.sqrt(max(1 - delta ** 2, 1e-12))
    return X, y, np.arange(n), None, "reg"


def g_b02(rng):                     # exact duplicates: 300 sources x 2 identical rows, row-level split
    s = 300
    Xs, ys = rng.normal(size=(s, D)), rng.normal(size=s)
    idx = np.repeat(np.arange(s), 2)
    return Xs[idx], ys[idx], idx, None, "reg"


def g_b03(rng):                     # near duplicates: 150 latent sources x 4 noisy copies
    s, k = 150, 4
    Xs, ys = rng.normal(size=(s, D)), rng.normal(size=s)
    idx = np.repeat(np.arange(s), k)
    X = Xs[idx] + 0.05 * rng.normal(size=(s * k, D))
    y = ys[idx] + 0.1 * rng.normal(size=s * k)
    return X, y, idx, None, "reg"


def g_b04(rng, delta=0.0, icc=0.3):  # random intercept y = mu + b_g + e; features identify the group
    G, m = 30, 20
    g = np.repeat(np.arange(G), m)
    c = rng.normal(size=(G, D))
    X = c[g] + 0.5 * rng.normal(size=(G * m, D))
    b = rng.normal(size=G) * np.sqrt(icc)
    e = rng.normal(size=G * m) * np.sqrt(1 - icc)
    xs = (X[:, 0] - X[:, 0].mean()) / X[:, 0].std()
    y = delta * xs + np.sqrt(max(1 - delta ** 2, 1e-12)) * (b[g] + e)
    return X, y, g, None, "reg"


def g_b05(rng):                     # repeated entities across 10 periods (entity effect + period trend in x)
    E, T = 60, 10
    ent = np.repeat(np.arange(E), T)
    t = np.tile(np.arange(T), E)
    c = rng.normal(size=(E, D))
    X = c[ent] + 0.1 * t[:, None] + 0.3 * rng.normal(size=(E * T, D))
    y = 0.6 * rng.normal(size=E)[ent] + 0.8 * rng.normal(size=E * T)
    return X, y, ent, t.astype(float), "reg"


def _ar1(rng, n, rho, shape=()):
    z = np.empty((n,) + shape)
    z[0] = rng.normal(size=shape)
    for i in range(1, n):
        z[i] = rho * z[i - 1] + np.sqrt(1 - rho ** 2) * rng.normal(size=shape)
    return z


def g_b06(rng, n=600):              # AR(1) features (rho .9) and AR(1) target (rho .6), independent of each other
    X = _ar1(rng, n, 0.9, (D,))
    y = _ar1(rng, n, 0.6)
    return X, y, np.arange(n) // 20, np.arange(n, dtype=float), "reg"   # unit = block of 20 consecutive steps


def g_b08(rng):                     # rare class + group imbalance: 1 group holds half the rows; p_g varies by group
    n = 800
    sizes = np.r_[400, np.full(20, 20)]
    g = np.repeat(np.arange(len(sizes)), sizes)
    c = rng.normal(size=(len(sizes), D))
    X = c[g] + 0.5 * rng.normal(size=(n, D))
    logit = np.log(0.05 / 0.95) + 0.8 * rng.normal(size=len(sizes))
    y = (rng.random(n) < 1 / (1 + np.exp(-logit[g]))).astype(float)
    return X, y, g, None, "clf"


GEN = dict(B01=g_b01, B02=g_b02, B03=g_b03, B04=g_b04, B05=g_b05, B06=g_b06, B08=g_b08)
DESIGN_IDX = dict(B01=1, B02=2, B03=3, B04=4, B05=5, B06=6, B07=7, B08=8)

# ----------------------------------------------------------------------------------------------- EGC hooks


class _Recorder:
    """Mixin: records z per checkpoint; optional group-level aggregation of z."""

    group_level = False

    def _z(self, yV, u_old, u_new, max_move):
        z, B = super()._z(yV, u_old, u_new, max_move)
        self._zrec.append(np.asarray(z, float).copy())
        if self.group_level:
            gV = self._gV
            order = self._g_order                     # fixed random order of V groups (filtration over groups)
            sums = np.bincount(gV, weights=z, minlength=order.max() + 1)
            cnt = np.bincount(gV, minlength=order.max() + 1)
            z = sums[order] / cnt[order]              # per-group mean z, still >= -1
        return z, B


class EGCr(_Recorder, EGC):
    pass


class EGCCr(_Recorder, EGCClassifier):
    pass


def _fit(model_cls, X, y, groups, split, rng_seed, group_level=False, **kw):
    """split: 'row' (EGC's own random split), 'group' (no group on both sides), 'time' (forward)."""
    m = model_cls(random_state=rng_seed % (2 ** 31 - 1), **kw)
    m._zrec = []
    m.group_level = group_level
    n = len(y)
    state = {}

    def splitter(X_, y_, test_size=0.4, random_state=None, stratify=None):
        r = np.random.default_rng(rng_seed + 17)
        if split == "group":
            ug = np.unique(groups)
            r.shuffle(ug)
            # V = groups until >= test_size of rows (keeps the S/V row ratio close to EGC's default)
            cum = np.cumsum([np.sum(groups == q) for q in ug])
            k = int(np.searchsorted(cum, test_size * n)) + 1
            # 2026-12-13 harness fix (D10-C): never put every group in V. Before, a dominant group drawn last made S
            # empty -> HuberLoss(NaN) -> 'delta must be positive' (D10-S N05_1to50, 114/2000). Units that ran before
            # are unaffected (k < len(ug) for all of them).
            k = min(k, len(ug) - 1)
            vg = set(ug[:k].tolist())
            isV = np.array([q in vg for q in groups])
        elif split == "time":
            isV = np.zeros(n, bool)
            isV[int(round((1 - test_size) * n)):] = True
        else:
            raise ValueError(split)
        iS, iV = np.where(~isV)[0], np.where(isV)[0]
        state["iV"] = iV
        return X_[iS], X_[iV], y_[iS], y_[iV]

    MODS = (core_mod, clf_mod, egc_mod)
    origs = [md.train_test_split for md in MODS]
    orig_core = origs[0]
    if split == "row":
        ids = np.arange(n, dtype=float)
        # reuse EGC's own split, but learn which rows landed in V: append a row-id column, then drop it

        def tts(X_, y_, **k2):
            XS, XV, yS, yV = orig_core(np.c_[X_, ids], y_, **k2)
            state["iV"] = XV[:, -1].astype(int)
            return XS[:, :-1], XV[:, :-1], yS, yV
        for md in MODS:
            md.train_test_split = tts
    else:
        for md in MODS:
            md.train_test_split = splitter
    try:
        t0 = time.time()
        # group ids for V are needed inside _z: wrap _certify_path
        cp = m._certify_path

        def certify(*a):
            gV_raw = groups[state["iV"]]
            u, inv = np.unique(gV_raw, return_inverse=True)
            m._gV = inv
            m._g_order = np.random.default_rng(rng_seed + 29).permutation(len(u))
            return cp(*a)
        m._certify_path = certify
        m.fit(X, y)
        fit_s = time.time() - t0
    finally:
        for md, o in zip(MODS, origs):
            md.train_test_split = o
    return m, state["iV"], fit_s


def _boot_lower(z, groups_v, level, rng, cluster):
    """One-sided percentile lower bound of mean z (row or cluster bootstrap)."""
    if cluster:
        u, inv = np.unique(groups_v, return_inverse=True)
        sums = np.bincount(inv, weights=z)
        cnt = np.bincount(inv).astype(float)
        G = len(u)
        idx = rng.integers(0, G, size=(N_BOOT, G))
        means = sums[idx].sum(1) / cnt[idx].sum(1)
    else:
        idx = rng.integers(0, len(z), size=(N_BOOT, len(z)))
        means = z[idx].mean(1)
    return float(np.quantile(means, level))


def _boot_decisions(m, groups_v, seed):
    zs = m._zrec
    k = max(len(zs), 1)
    rng = np.random.default_rng(seed + 41)
    row = [_boot_lower(z, groups_v, ALPHA / k, rng, False) > 0 for z in zs]
    grp = [_boot_lower(z, groups_v, ALPHA / k, rng, True) > 0 for z in zs]
    return row, grp


N_FRESH = 4000


def _fresh(design, rng, cont=None):
    """Fresh independent units from the same population: new rows / sources / groups / entities; for B06 the
    continuation of the same series (passed in as cont)."""
    if cont is not None:
        return cont
    gen = GEN["B01" if design == "B07" else design]
    Xs, ys = [], []
    while sum(len(v) for v in ys) < N_FRESH:
        X, y, *_ = gen(rng)
        Xs.append(X); ys.append(y)
    return np.vstack(Xs), np.concatenate(ys)


def _scores(m, X, task):
    return m.decision_function(X) if task == "clf" else m.predict(X)


def true_gain(m, c, M, Xf, yf, task):
    """Population improvement over the memory-only reference on fresh units, in the certified loss (Huber /
    clipped log-loss), of the checkpoint-c model (c = 0: reference itself)."""
    steps, segs = m.steps_, m.segments_
    try:
        m.steps_, m.segments_ = m.path_[:0], []
        ref = float(np.mean(m.loss_.loss(yf, _scores(m, Xf, task))))
        m.steps_, m.segments_ = m.path_[:c], [(0, c, M)]
        new = float(np.mean(m.loss_.loss(yf, _scores(m, Xf, task))))
    finally:
        m.steps_, m.segments_ = steps, segs
    return ref - new


def _chosen(m, flags):
    """Checkpoint a decision rule consolidates: lowest V loss among checkpoints flagged (EGC baseline-mode rule)."""
    best = None
    for c, ok in zip(m.certificate_, flags):
        if ok and (best is None or c["V_loss"] < best["V_loss"]):
            best = c
    return best


def _eval(m, flags, Xf, yf, task):
    c = _chosen(m, flags)
    if c is None:
        return dict(consolidated=False, true_gain=None, false=False)
    g = true_gain(m, c["segment"][1], c["M"], Xf, yf, task)
    return dict(consolidated=True, true_gain=g, false=bool(g <= 0))


def run_unit(u):
    phase, design, rep, delta, extra = u["phase"], u["design"], u["rep"], u.get("delta", 0.0), u.get("extra", {})
    seed = u["seed"]
    rng = np.random.default_rng(seed)
    gen_design = "B01" if design == "B07" else design
    gen = GEN[gen_design]
    cont = None
    if design == "B06":
        X, y, groups, tt, task = g_b06(rng, n=1000)
        cont = (X[600:], y[600:])
        X, y, groups, tt = X[:600], y[:600], groups[:600], tt[:600]
    elif delta and design in ("B01", "B04"):
        X, y, groups, tt, task = gen(rng, delta=delta)
    else:
        X, y, groups, tt, task = gen(rng)
    frng = np.random.default_rng(seed + 123_456_789)
    if delta:
        Xs, ys = [], []
        while sum(len(v) for v in ys) < N_FRESH:
            Xa, ya, *_ = gen(frng, delta=delta); Xs.append(Xa); ys.append(ya)
        Xf, yf = np.vstack(Xs), np.concatenate(ys)
    else:
        Xf, yf = _fresh(design, frng, cont)
    cls = EGCCr if task == "clf" else EGCr
    kw = dict(extra)
    res = dict(phase=phase, design=design, rep=rep, seed=seed, delta=delta, n=len(y),
               n_groups=int(len(np.unique(groups))), extra=extra)
    t0 = time.time()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m, iV, fs = _fit(cls, X, y, groups, "row", seed, **kw)
        res["n_checkpoints"] = len(m._zrec)
        res["row_eproc"] = _eval(m, [c["certified"] for c in m.certificate_], Xf, yf, task)
        rb, gb = _boot_decisions(m, groups[iV], seed)
        res["row_boot"] = _eval(m, rb, Xf, yf, task)
        res["group_boot"] = _eval(m, gb, Xf, yf, task)
        if design != "B07":
            mg, _, _ = _fit(cls, X, y, groups, "group", seed, group_level=True, **kw)
            res["group_eproc"] = _eval(mg, [c["certified"] for c in mg.certificate_], Xf, yf, task)
        if design in ("B05", "B06"):
            order = np.argsort(tt, kind="stable")
            mt, _, _ = _fit(cls, X[order], y[order], groups[order], "time", seed, **kw)
            res["time_block"] = _eval(mt, [c["certified"] for c in mt.certificate_], Xf, yf, task)
    res["seconds"] = round(time.time() - t0, 2)
    return res


# ----------------------------------------------------------------------------------------------- unit lists

def units(phase):
    U = []
    if phase == "smoke":
        for d in ["B01", "B02", "B03", "B04", "B05", "B06", "B08"]:
            for r in range(2):
                U.append(dict(phase="smoke", design=d, rep=r, seed=5_000_000 + 1000 * DESIGN_IDX[d] + r))
        for K in (1, 10):
            U.append(dict(phase="smoke", design="B07", rep=0, seed=5_900_000 + K, extra=dict(max_steps=K)))
    elif phase == "null":
        reps = 2000
        for d in ["B01", "B02", "B03", "B04", "B05", "B06", "B08"]:
            for r in range(reps):
                U.append(dict(phase="null", design=d, rep=r, seed=10_000 * DESIGN_IDX[d] * 100 + r))
        for K in (1, 10, 50, 100):
            for r in range(reps):
                U.append(dict(phase="null", design="B07", rep=r, seed=70_000_000 + 10_000 * K + r,
                              extra=dict(max_steps=K)))
    elif phase == "power":
        for d in ("B01", "B04"):
            for delta in (0.1, 0.2, 0.5):
                for r in range(500):
                    U.append(dict(phase="power", design=d, rep=r, delta=delta,
                                  seed=900_000_000 + DESIGN_IDX[d] * 1_000_000 + int(delta * 1000) * 1000 + r))
    return U


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["smoke", "null", "power"])
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--shard", default="0/1", help="k/N: run units with index % N == k")
    a = ap.parse_args()
    k, N = map(int, a.shard.split("/"))
    out = OUT / "raw" / f"{a.phase}_s{k}of{N}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            done.add((r["design"], r["rep"], r["delta"], json.dumps(r["extra"], sort_keys=True)))
    U = [u for i, u in enumerate(units(a.phase)) if i % N == k
         and (u["design"], u["rep"], u.get("delta", 0.0), json.dumps(u.get("extra", {}), sort_keys=True)) not in done]
    # interleave designs so partial results cover every design
    U.sort(key=lambda u: (u["rep"], u["design"]))
    print(f"{a.phase} shard {k}/{N}: {len(U)} units to run ({len(done)} done)", flush=True)
    t0 = time.time()
    with Pool(a.workers) as pool, open(out, "a") as f:
        for i, r in enumerate(pool.imap_unordered(run_unit, U, chunksize=1)):
            f.write(json.dumps(r) + "\n")
            f.flush()
            if (i + 1) % 200 == 0:
                print(f"  {i + 1}/{len(U)}  {time.time() - t0:.0f}s", flush=True)
    print(f"done {len(U)} in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
