"""Track E W2 jobs: E1-DIRECT (E1-01..05, 08, 09, 10), E1-E2E (E1-06, E1-07), E2-CONTROLS (E2-01..09).

Every replicate regenerates an independent dataset from make_rng(MASTER, 'E', test_id, rep, level|design).
"""
from __future__ import annotations

import time

import numpy as np

from research_v5.common.core import MASTER_SEED, make_rng, peak_mb, hash_array, hash_model
from research_v5.common.eproc import first_crossing

ALPHA = 0.05
LEVEL_REPS = {
    "direct": {"smoke": 100, "screening": 1000, "full": 5000},
    "e2e": {"smoke": 20, "screening": 100, "full": 1000},
    "e2": {"smoke": 50, "screening": 100, "full": 100},
}

# ------------------------------------------------------------------ E1 direct e-process nulls
DIRECT = {
    "E1-01": dict(dist="rademacher", n=1000),
    "E1-02": dict(dist="skew_two_point", n=1000),        # Z in {-1, +4}, P(+4) = .2, mean 0
    "E1-03": dict(dist="gauss_lowvar", n=1000),          # N(0, .1^2), floored at -1 (never active in practice)
    "E1-04": dict(dist="heavy_upper", n=1000),           # -1 + Lomax(1.5)/2: mean 0, infinite variance
    "E1-05": dict(dist="hetero_sym", n=1000),            # U(0,1) scale x Rademacher
    "E1-08": dict(dist="uniform", n=10_000),             # any-prefix optional stopping over a long horizon
    "E1-09": dict(dist="checkpoints", n=1000),           # S-chosen T in 1..32, geometric checkpoints, Bonferroni
    "E1-10": dict(dist="drift", n=1000),                 # positive drift power control (two registered drifts)
}
DRIFTS = (0.05, 0.10)


def _draw(dist, rng, R, n):
    if dist == "rademacher":
        return np.where(rng.uniform(size=(R, n)) < 0.5, 1.0, -1.0)
    if dist == "skew_two_point":
        return np.where(rng.uniform(size=(R, n)) < 0.2, 4.0, -1.0)
    if dist == "gauss_lowvar":
        return np.maximum(rng.normal(0, 0.1, (R, n)), -1.0)
    if dist == "heavy_upper":
        return -1.0 + rng.pareto(1.5, (R, n)) / 2.0
    if dist == "hetero_sym":
        return rng.uniform(size=(R, n)) * np.where(rng.uniform(size=(R, n)) < 0.5, 1.0, -1.0)
    if dist == "uniform":
        return rng.uniform(-1, 1, (R, n))
    raise ValueError(dist)


def direct_task(t):
    """One chunk of replicates for one direct test; returns one row per replicate."""
    from ecl.core import geometric_checkpoints
    test, level, design, reps = t["test_id"], t["level"], t["design_id"], t["reps"]
    spec = DIRECT[test]
    rows = []
    for rep in reps:
        t0 = time.time()
        rng = make_rng(MASTER_SEED, "E", test, rep, f"{level}|{design}")
        n = spec["n"]
        row = dict(job_id="E1-DIRECT", test_id=test, design_id=design, replicate_id=rep, level=level, alpha=ALPHA)
        if spec["dist"] == "checkpoints":
            T = int(rng.integers(1, 33))                         # stands in for the S-only path length
            cps = geometric_checkpoints(T)
            lvl = ALPHA / len(cps)
            shared = rng.uniform(-1, 1, n)
            any_c, per = False, []
            for j, c in enumerate(cps):
                w = min(0.9, 0.2 + 0.1 * j)
                z = w * shared + (1 - w) * rng.uniform(-1, 1, n)
                cr, nu, _ = first_crossing(z[None, :], lvl)
                per.append(bool(cr[0]))
                any_c |= bool(cr[0])
            row.update(T=T, n_checkpoints=len(cps), level_per_checkpoint=lvl, crossed=any_c,
                       per_checkpoint_crossed=per, n=n)
        elif spec["dist"] == "drift":
            mu = float(design.split("=")[1])
            z = np.where(rng.uniform(size=n) < (1 + mu) / 2, 1.0, -1.0)
            cr, nu, lw = first_crossing(z[None, :], ALPHA)
            row.update(drift=mu, crossed=bool(cr[0]), n_used=int(nu[0]), log_wealth=float(lw[0]), n=n)
        else:
            z = _draw(spec["dist"], rng, 1, n)
            cr, nu, lw = first_crossing(z, ALPHA)
            row.update(crossed=bool(cr[0]), n_used=int(nu[0]), log_wealth=float(lw[0]), n=n,
                       z_mean=float(z.mean()), z_min=float(z.min()))
        row.update(status="ok", runtime_s=time.time() - t0)
        rows.append(row)
    return rows


def direct_tasks(level, chunk=250):
    R = LEVEL_REPS["direct"][level]
    out = []
    for test in DIRECT:
        designs = [f"drift={d}" for d in DRIFTS] if test == "E1-10" else ["main"]
        for d in designs:
            for a in range(0, R, chunk):
                reps = list(range(a, min(R, a + chunk)))
                keys = [dict(test_id=test, design_id=d, replicate_id=r) for r in reps]
                out.append(dict(test_id=test, design_id=d, level=level, reps=reps, expected_keys=keys,
                                expected_keys_rows=[dict(k, job_id="E1-DIRECT", level=level) for k in keys]))
    return out


# ------------------------------------------------------------------ end-to-end CRB units (E1-06/07, E2)
E2_STRUCT = {   # test_id: (structure, expected block kind, expected features)
    "E2-01": ("const", "CONST", ()),
    "E2-02": ("linear", "LIN", ()),
    "E2-03": ("smooth", "SHAPE", (5,)),
    "E2-04": ("pair", "PAIR", (4, 5)),
    "E2-05": ("group", "SHAPE", (6,)),
    "E2-06": ("threeway", None, ()),
    "E2-07": ("none", None, ()),
    "E2-08": ("extrap", None, ()),
    "E2-09": ("linear", "LIN", ()),
}
SIGNAL = {"moderate": 0.5, "weak": 0.2, "lowsnr": 0.1}
N_H, N_T_E2, N_T_NULL = 5000, 20_000, 50_000


def e2_designs(level):
    out = []
    ns = (2000,) if level == "smoke" else (500, 2000, 5000)
    for test, (struct, _, _) in E2_STRUCT.items():
        if test == "E2-07":
            sigs = ["none"]
        elif test == "E2-08":
            sigs = ["none"]
        elif test == "E2-09":
            sigs = ["lowsnr"]
        else:
            sigs = ["moderate", "weak"]
        nn = ((500,) if level == "smoke" else (200, 500, 1000)) if test == "E2-09" else ns
        for sg in sigs:
            for n in nn:
                out.append(dict(test_id=test, design_id=f"{sg}|n={n}", struct=struct, signal=sg, n_update=n))
    return out


def crb_unit(u):
    """One end-to-end replicate: fresh H, S, V, T; F on H only; FrozenBaseCRB on S/V; score on sealed T."""
    from research_v5.track_e.frozen_base_crb import FrozenBaseCRB
    from research_v5.track_e.sim import (OracleF, fit_lgb_on_H, make_hist_data, make_perm_null,
                                         make_update_data)
    t0 = time.time()
    test, level, design, rep = u["test_id"], u["level"], u["design_id"], u["replicate_id"]
    rng = make_rng(MASTER_SEED, "E", test, rep, f"{level}|{design}")
    n = u["n_update"]
    nS = int(round(0.6 * n))
    nV = n - nS
    oracle = u["base"] == "oracle"
    if test == "E1-06":
        XH, yH = make_perm_null(rng, N_H)
        X, y = make_perm_null(rng, n)
        XT, yT = make_perm_null(rng, N_T_NULL)
    else:
        noise_kind = u.get("noise", "gauss")
        struct = u.get("struct", "none")
        rms = SIGNAL.get(u.get("signal", "none"), 0.0)
        XH, yH = make_hist_data(rng, N_H, kind="extrap" if struct == "extrap" else "standard")
        X, y = make_update_data(rng, struct, rms, n, noise_kind)
        XT, yT = make_update_data(rng, struct, rms, N_T_NULL if test == "E1-07" else N_T_E2, noise_kind)
    tF = time.time()
    F = OracleF() if oracle else fit_lgb_on_H(XH, yH, rng)
    tF = time.time() - tF
    hF = hash_model(F)
    tc = time.time()
    m = FrozenBaseCRB(alpha=ALPHA, gamma=0.0, random_state=int(rng.integers(2 ** 31 - 1))).fit_frozen(
        F, X[:nS], y[:nS], X[nS:], y[nS:])
    tc = time.time() - tc
    assert hash_model(F) == hF
    # sealed T opened only now (predictor and certificate fixed)
    L = m.loss_ if hasattr(m, "loss_") else None
    pF, pP = F.predict(XT), m.predict(XT)
    pU = m.decision_function_uncert(XT)
    out = dict(job_id=u["job_id"], test_id=test, design_id=design, replicate_id=rep, level=level,
               seed_token=f"{MASTER_SEED}|E|{test}|{rep}|{level}|{design}", data_hash=hash_array(np.r_[y, yT[:100]]),
               n_H=N_H, n_S=nS, n_V=nV, n_T=len(yT), alpha=ALPHA, gamma=0.0, base=u["base"],
               crb_status=m.status_, certified=bool(m.certified_), selected_checkpoint=int(m.selected_checkpoint_),
               path_len=int(m.T_), full_path_len=int(getattr(m, "full_path_len_", 0)),
               checkpoints=list(m.checkpoints_), cert_rows=[dict(c=c["checkpoint"], ok=c["certified"],
                                                                 n_used=c["n_used"], M=c["M"]) for c in m.certificate_],
               path_specs=[st["spec"].name() for st in m.path_][:8],
               selected_specs=[st["spec"].name() for st in m.steps_][:8],
               huber_delta=float(L.delta) if L is not None else None,
               base_fit_s=tF, crb_fit_s=tc)
    if L is not None:
        lF, lP, lU = L.loss(yT, pF), L.loss(yT, pP), L.loss(yT, pU)
        out.update(T_huber_F=float(lF.mean()), T_huber_gain=float((lF - lP).mean()),
                   T_huber_gain_rel=float((lF - lP).mean() / lF.mean()),
                   T_huber_gain_uncert=float((lF - lU).mean()),
                   T_huber_gain_uncert_rel=float((lF - lU).mean() / lF.mean()),
                   T_rmse_F=float(np.sqrt(np.mean((yT - pF) ** 2))), T_rmse_patch=float(np.sqrt(np.mean((yT - pP) ** 2))),
                   T_mae_F=float(np.mean(np.abs(yT - pF))), T_mae_patch=float(np.mean(np.abs(yT - pP))))
    out.update(status="ok", runtime_s=time.time() - t0, peak_memory_mb=peak_mb())
    return out


def e2e_units(level):
    R = LEVEL_REPS["e2e"][level]
    units = []
    for r in range(R):
        units.append(dict(job_id="E1-E2E", test_id="E1-06", design_id="perm|n=2000", replicate_id=r, level=level,
                          n_update=2000, base="lgb"))
    for noise in ("gauss", "t3"):
        for r in range(R // 2):
            units.append(dict(job_id="E1-E2E", test_id="E1-07", design_id=f"oracle|{noise}|n=2000", replicate_id=r,
                              level=level, n_update=2000, base="oracle", noise=noise, struct="none", signal="none"))
    return units


def e2_units(level):
    R = LEVEL_REPS["e2"][level]
    base = "oracle" if level == "smoke" else "lgb"
    units = []
    for d in e2_designs(level):
        for r in range(R):
            units.append(dict(job_id="E2-CONTROLS", level=level, replicate_id=r, base=base, **d))
    return units
