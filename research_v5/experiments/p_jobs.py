"""Track P W2 job P1-SIM (P1-01..P1-10). Paired design: all policies see the same iid streams in each replicate."""
from __future__ import annotations

import time

import numpy as np

from ecl.evalue import log_threshold
from research_v5.common.core import MASTER_SEED, make_rng
from research_v5.track_p.pareto import allocate, first_cross, prefix_states, z_global, z_group
from research_v5.track_p.streams import GroupDesign

P = dict(alpha=0.05, B_P=1.0, gamma0=0.05, eps=0.02, m0=20, cap=1500, global_cap=4000, g_floor=1e-3)
POLICIES = ("adaptive_bottleneck", "uniform", "active_round_robin")
LEVEL_REPS = {"smoke": 100, "screening": 500, "full": 2000}
CHUNK = 100


def _prev(K, kind):
    if kind == "balanced":
        return np.full(K, 1.0 / K)
    r = {"one10": 0.10, "rare2": 0.02, "rare05": 0.005}[kind]
    return np.r_[r, np.full(K - 1, (1 - r) / (K - 1))]          # group 0 is the special group


def designs():
    D = []

    def add(test, name, K, prev, mu, scale=None, null=None):
        D.append(dict(test_id=test, design_id=name, K=K, prev=_prev(K, prev).tolist(), mu=list(map(float, mu)),
                      scale=None if scale is None else list(map(float, scale)), null=null))
    for K in (2, 5, 10):
        for pv in ("balanced", "rare2"):
            add("P1-01", f"K{K}|{pv}", K, pv, [0.15] * K, null=False)
        for pv in ("balanced", "one10"):
            add("P1-02", f"K{K}|{pv}", K, pv, [-0.10] + [0.25] * (K - 1), null=True)
        for pv in ("rare2", "rare05"):
            add("P1-03", f"K{K}|{pv}", K, pv, [-0.30] + [0.15] * (K - 1), null=True)
        add("P1-04", f"K{K}|balanced", K, "balanced", [0.05] * K, null=True)
        add("P1-05", f"K{K}|balanced", K, "balanced", [0.0] * K, null=True)
        for pv in ("balanced", "rare2"):
            add("P1-06", f"K{K}|{pv}", K, pv, [-0.02] + [0.15] * (K - 1), null=True)
        add("P1-07", f"K{K}|null_lowvar_boundary", K, "balanced", [-0.02] + [0.15] * (K - 1),
            scale=[0.05] + [0.85] * (K - 1), null=True)
        add("P1-07", f"K{K}|alt_hetvar", K, "balanced", [0.15] * K, scale=np.linspace(0.05, 0.85, K), null=False)
        add("P1-08", f"K{K}|alt_hetmean", K, "balanced", np.linspace(0.08, 0.40, K), null=False)
    for K in (5, 10):
        add("P1-08", f"K{K}|one_harmed", K, "balanced", [-0.10] + [0.25] * (K - 1), null=True)
        add("P1-09", f"K{K}|rare05_allsafe", K, "rare05", [0.15] * K, null=False)
    D.append(dict(test_id="P1-10", design_id="overlap|null_boundary", K=4, overlap=True,
                  cells={"00": 0.2, "01": 0.2, "10": -0.1, "11": 0.1}, null=True))
    D.append(dict(test_id="P1-10", design_id="overlap|alt", K=4, overlap=True,
                  cells={"00": 0.15, "01": 0.15, "10": 0.15, "11": 0.15}, null=False))
    return D


# ---------------------------------------------------------------- overlapping groups (P1-10 stress)
PA, PB = 0.3, 0.4
OVERLAP_GROUPS = [("A", 1), ("B", 1), ("A", 0), ("B", 0)]


def _cell_probs():
    return {f"{a}{b}": (PA if a else 1 - PA) * (PB if b else 1 - PB) for a in (0, 1) for b in (0, 1)}


def _overlap_group_mean(cells, g):
    attr, val = OVERLAP_GROUPS[g]
    cp = _cell_probs()
    ks = [k for k in cp if int(k[0 if attr == "A" else 1]) == val]
    w = np.array([cp[k] for k in ks])
    return float(np.dot(w / w.sum(), [cells[k] for k in ks]))


def _overlap_draw(rng, cells, n, g=None):
    a = (rng.uniform(size=n) < PA).astype(int)
    b = (rng.uniform(size=n) < PB).astype(int)
    if g is not None:                                     # conditional on membership of group g
        attr, val = OVERLAP_GROUPS[g]
        if attr == "A":
            a[:] = val
        else:
            b[:] = val
    mu = np.array([cells[f"{x}{y}"] for x, y in zip(a, b)])
    return np.where(rng.uniform(size=n) < (1 + mu) / 2, 1.0, -1.0)


# ---------------------------------------------------------------- one replicate
def _truth(d):
    if d.get("overlap"):
        gm = [_overlap_group_mean(d["cells"], g) for g in range(d["K"])]
        cp = _cell_probs()
        glob = float(sum(cp[k] * d["cells"][k] for k in cp))
        prev = None
    else:
        gm, glob, prev = d["mu"], float(np.dot(d["prev"], d["mu"])), d["prev"]
    tol = 1e-12                               # boundary designs are nulls (floating-point sums of prevalences)
    null = (glob <= P["gamma0"] + tol) or any(m <= -P["eps"] + tol for m in gm)
    return gm, glob, prev, bool(null)


def replicate(d, rng):
    K = d["K"]
    gm, glob, prev, null = _truth(d)
    thr = log_threshold(P["alpha"])
    if d.get("overlap"):
        g_streams = [_overlap_draw(rng, d["cells"], P["cap"], g) for g in range(K)]
        glob_D = _overlap_draw(rng, d["cells"], P["global_cap"])
    else:
        des = GroupDesign(prev=np.array(d["prev"]), mu=np.array(d["mu"]),
                          scale=None if d["scale"] is None else np.array(d["scale"]))
        g_streams = [des.group_stream(rng, g, P["cap"]) for g in range(K)]
        glob_D, _ = des.global_stream(rng, P["global_cap"])
    states = [prefix_states(z_group(x, P["eps"], P["B_P"])) for x in g_streams]
    gl, _ = prefix_states(z_global(glob_D, P["gamma0"], P["B_P"]))
    tau0 = first_cross(gl, thr)
    n0 = tau0 if tau0 is not None else P["global_cap"]
    row = dict(K=K, null_true=null, global_mean=glob, group_means=gm, worst_group_mean=float(min(gm)),
               global_crossed=tau0 is not None, n_global=int(n0))
    for pol in POLICIES:
        log = []
        a = allocate(states, pol, P["alpha"], P["m0"], P["cap"], K * P["cap"], P["g_floor"], log=log)
        acc = (tau0 is not None) and all(a["crossed"])
        pil = [e for e in log if e[0] == "pilot"]
        row[pol] = dict(accept=bool(acc), n=a["n"], group_labels=int(sum(a["n"])),
                        total_labels=int(sum(a["n"]) + n0), stop=a["stop_reason"],
                        min_group_labels=int(min(a["n"])), pilot_first=len(pil) == K and log[:K] == pil,
                        screen_cost=(None if prev is None else float(sum(ng / pg for ng, pg in zip(a["n"], prev)) + n0)))
    return row


def p_task(t):
    d = t["design"]
    rows = []
    for rep in t["reps"]:
        t0 = time.time()
        rng = make_rng(MASTER_SEED, "P", d["test_id"], rep, f"{t['level']}|{d['design_id']}")
        r = replicate(d, rng)
        r.update(job_id="P1-SIM", test_id=d["test_id"], design_id=d["design_id"], replicate_id=rep, level=t["level"],
                 alpha=P["alpha"], status="ok", runtime_s=time.time() - t0)
        rows.append(r)
    return rows


def p_tasks(level):
    R = LEVEL_REPS[level]
    out = []
    for d in designs():
        for a in range(0, R, CHUNK):
            reps = list(range(a, min(R, a + CHUNK)))
            keys = [dict(test_id=d["test_id"], design_id=d["design_id"], replicate_id=r) for r in reps]
            out.append(dict(design=d, level=level, reps=reps, expected_keys=keys,
                            expected_keys_rows=[dict(k, job_id="P1-SIM", level=level) for k in keys]))
    return out
