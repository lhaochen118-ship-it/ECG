"""P2-01 — grouped real development for Pareto-safe certification (V5.1 §5.4). Development tasks only.

Per unit (task, seed): H/S/V/T split; F = LightGBM on H; ONE patch chosen from S only = the S-selected FrozenBaseCRB
path (all T steps) with the S-only clip M; V is split once at random into a global part (population stream, random
order) and a group part (group-conditional streams, random order within each group). Groups are pre-declared from
covariate metadata before any V label is read. D = Huber(F) - Huber(F+patch), delta from y_S, normalised by
B = delta*M so that D' in [-1, 1] (B_P = 1).
"""
from __future__ import annotations

import time

import numpy as np

from ecl.evalue import log_threshold
from research_v5.common.core import MASTER_SEED, hash_array, hash_model, make_rng, peak_mb
from research_v5.common.splits import split_hsvt
from research_v5.experiments.e3_real import MAX_SHAPE, crb_class, fit_es, load_task, to_numeric
from research_v5.track_p.pareto import allocate, first_cross, prefix_states, z_global, z_group

ALPHA, GAMMA0, EPS, M0 = 0.05, 0.0, 0.01, 20
GROUPS = {  # task: (column, threshold list for numeric covariates or None for categorical)
    "diamonds": ("cut", None),
    "employee_salaries": ("assignment_category", None),
    "bike_sharing_dc": ("season", None),
    "house_prices_ames": ("MSZoning", None),
    "california_housing": ("latitude", [34.0, 37.3]),
}
SEEDS = {"smoke": 1, "screening": 5, "full": 10}


def group_ids(X, task):
    col, thr = GROUPS[task]
    v = X[col]
    if thr is not None:
        g = np.digitize(v.to_numpy(float), thr)
        names = [f"{col}<{thr[0]}"] + [f"{thr[i]}<={col}<{thr[i + 1]}" for i in range(len(thr) - 1)] + [f"{col}>={thr[-1]}"]
        return g, names
    cats = sorted(v.astype(str).unique())
    m = {c: i for i, c in enumerate(cats)}
    return np.array([m[c] for c in v.astype(str)]), cats


def patch_from_S(F, XS, yS, XV, rng, top):
    Cls = crb_class()
    m = Cls(alpha=ALPHA, gamma=0.0, random_state=int(rng.integers(2 ** 31 - 1)))
    m.shape_features = top
    m.fit_frozen(F, XS, yS, XV, np.zeros(len(XV)))       # V labels NOT passed: zeros; the CRB certificate is ignored
    if not m.path_:
        return m, None
    cum = np.zeros(len(yS))
    for a in m.incS_:
        cum = cum + a
    M = float(np.quantile(np.abs(cum), m.m_quantile)) + 1e-12

    def patch(X):
        s = np.zeros(len(X))
        for st in m.path_:
            s = s + m._step(st["block"], st["H"], st["eta"], X)
        return np.clip(s, -M, M)
    return m, (patch, M)


def unit(u):
    t0 = time.time()
    task, seed, level = u["task"], u["seed"], u["level"]
    rng = make_rng(MASTER_SEED, "P", "P2-01", seed, f"{level}|{task}")
    X, y, meta = load_task(task)
    g, gnames = group_ids(X, task)
    Xn = to_numeric(X)
    sp = split_hsvt(len(y), rng, groups=meta.get("groups"), time_order=meta.get("time"))
    H, S, V, T = sp["H"], sp["S"], sp["V"], sp["T"]
    out = dict(job_id="P2-REAL", test_id="P2-01", design_id=task, replicate_id=seed, level=level, task=task,
               groups=gnames, n_H=len(H), n_S=len(S), n_V=len(V), n_T=len(T), data_hash=hash_array(y),
               alpha=ALPHA, gamma0=GAMMA0, eps=EPS, m0=M0)
    F, _ = fit_es(Xn[H], y[H], rng)
    hF = hash_model(F)
    imp = F.booster_.feature_importance("gain")
    top = [int(j) for j in np.argsort(-imp)[:MAX_SHAPE]] if Xn.shape[1] > MAX_SHAPE else None
    m, pm = patch_from_S(F, Xn[S], y[S], Xn[V], rng, top)
    assert hash_model(F) == hF
    if pm is None:
        return dict(out, status="ok", decision="NO_PATCH_FROM_S", accept=False, runtime_s=time.time() - t0)
    patch, M = pm
    L = m.loss_
    B = L.delta * M
    # ---- V: one random split into global part and group part (disjoint rows)
    pv = rng.permutation(V)
    Vg, Vk = pv[: len(pv) // 2], pv[len(pv) // 2:]
    def Dn(idx):
        f = F.predict(Xn[idx])
        return (L.loss(y[idx], f) - L.loss(y[idx], f + patch(Xn[idx]))) / B
    Dg = Dn(Vg)
    gl, _ = prefix_states(z_global(Dg, GAMMA0, 1.0))
    tau0 = first_cross(gl, log_threshold(ALPHA))
    K = len(gnames)
    states, n_avail, abstain = [], [], []
    for k in range(K):
        rows = Vk[g[Vk] == k]
        n_avail.append(len(rows))
        if len(rows) < M0:
            abstain.append(gnames[k])
        z = z_group(Dn(rows), EPS, 1.0) if len(rows) else np.zeros(0)
        states.append(prefix_states(z))
    if abstain:
        accept, alloc = False, None
        decision = "ABSTAIN_INSUFFICIENT_EVIDENCE"
    else:
        # each group is capped at its own available rows: emulate by padding states beyond availability with logE = -1e6 (can never cross)
        padded = []
        for (lE, gh), na in zip(states, n_avail):
            mx = max(n_avail)
            lE2 = np.r_[lE, np.full(mx - na, -1e6)]
            gh2 = np.r_[gh, np.full(mx - na, 0.0)]
            padded.append((lE2, gh2))
        alloc = allocate(padded, "adaptive_bottleneck", ALPHA, M0, max(n_avail), 10 ** 9, 1e-3)
        crossed = [c and alloc["n"][k] <= n_avail[k] for k, c in enumerate(alloc["crossed"])]
        accept = (tau0 is not None) and all(crossed)
        decision = "ACCEPT" if accept else ("ABSTAIN_INSUFFICIENT_EVIDENCE" if any(
            alloc["n"][k] >= n_avail[k] and not crossed[k] for k in range(K)) else "REJECT")
    # ---- sealed T opened only now
    fT = F.predict(Xn[T])
    dT = (L.loss(y[T], fT) - L.loss(y[T], fT + patch(Xn[T]))) / B
    lFT = L.loss(y[T], fT)
    tg = {gnames[k]: dict(n=int((g[T] == k).sum()), gain_norm=float(dT[g[T] == k].mean()) if (g[T] == k).any() else None,
                          gain_rel=float((dT[g[T] == k] * B).mean() / lFT[g[T] == k].mean()) if (g[T] == k).any() else None)
          for k in range(K)}
    worst = min(v["gain_norm"] for v in tg.values() if v["gain_norm"] is not None)
    out.update(status="ok", decision=decision, accept=bool(accept), global_crossed=tau0 is not None,
               n_global_used=int(tau0 if tau0 is not None else len(Dg)), n_global_avail=len(Dg),
               group_avail=n_avail, group_used=None if alloc is None else [min(a, b) for a, b in zip(alloc["n"], n_avail)],
               abstain_groups=abstain, M=M, B=B, path_len=int(m.T_),
               T_global_gain_norm=float(dT.mean()), T_global_gain_rel=float((dT * B).mean() / lFT.mean()),
               T_group=tg, T_worst_group_gain_norm=worst,
               false_safe_T=bool(accept and (dT.mean() <= GAMMA0 or worst <= -EPS)),
               runtime_s=time.time() - t0, peak_memory_mb=peak_mb())
    return out


def units(level):
    tasks = ["diamonds"] if level == "smoke" else list(GROUPS)
    return [dict(task=t, seed=r, level=level, test_id="P2-01", design_id=t, replicate_id=r)
            for t in tasks for r in range(SEEDS[level])]
