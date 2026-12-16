"""X2 — SABER-X vs SABER V6 on the V6 W2 synthetic designs (exact analytic truth, research_v6/saber/synth.py).

Every replicate draws exactly as V6 W2 rep() (U_S^design counts, S counts for the gate, U_T^mass counts, V rows) and
certifies the SAME data with (i) V6 SABER at the design's L_w (Gruss kappa, h_j = 1) and (ii) SABER-X with
Gamma_j = exp(L_w * h_j) (expectile CS). Paired comparison. Gamma* (registered grid) for S1-04/S1-05/S1-06.
False certificate: CERTIFIED_IMPROVEMENT with exact target gain of the SELECTED scales <= 0.
"""
from __future__ import annotations

import time

import numpy as np

from research_v6.experiments.w2_synthetic import GRID, designs as v6_designs
from research_v6.saber.certificate import certify
from research_v6.saber.partition import support_gate
from research_v6.saber.synth import Design
from research_v7.common.core import make_rng
from research_v7.saberx.certificate_x import certify_x, gamma_star

TESTS = ("S1-01", "S1-02", "S1-03", "S1-04", "S1-05", "S1-06", "S1-07", "S1-09", "S1-10", "S1-12", "S1-14", "S1-19",
         "S1-20")
GSTAR_TESTS = ("S1-04", "S1-05", "S1-06")
GSTAR_GRID = (1.0, 1.25, 1.5, 2.0, 3.0, 5.0, 10.0, 25.0)
REPS = {"smoke": 50, "screening": 300, "full": 2000}
CH = 100
NULL_DESIGNS = ("null", "hetnull", "nullB", "tiltnull", "G_tiny", "G_zero")   # in-theorem nulls (truth <= 0 everywhere)


def designs():
    return [d for d in v6_designs() if d["test_id"] in TESTS]


def units(level):
    out = []
    for d in designs():
        R = REPS[level] if level != "full" else (1000 if d["n"] >= 5000 else 2000)
        for a in range(0, R, CH):
            out.append(dict(test_id=d["test_id"], design_id=d["design_id"], unit_id=f"{d['design_id']}|{a}",
                            start=a, count=min(CH, R - a), level=level,
                            cost=d["n"] / 2000 * (3 if d["test_id"] in GSTAR_TESTS else 1)))
    return out


def rep(d, rng):
    des = Design(**d["kw"])
    J, n, m = des.J, d["n"], d["m"]
    src = rng.multinomial(m, des.p)
    nS = rng.multinomial(n, des.p)
    tgt = rng.multinomial(m, des.q)
    A, _, _, _ = support_gate(np.repeat(np.arange(J), src), np.repeat(np.arange(J), nS), J)
    b, y = des.source_rows(rng, n)
    F0, Gv = np.zeros(n), des.g[b]
    out = {}
    t0 = time.time()
    c6 = certify(y, F0, Gv, b, A, des.caps, des.huber_delta, tgt, d["Lw"], np.ones(J))
    t1 = time.time()
    cx = certify_x(y, F0, Gv, b, A, des.caps, des.huber_delta, tgt, float(np.exp(d["Lw"] * 1.0)))
    t2 = time.time()
    sc = np.asarray(GRID)
    muT = np.array([des.mu_T(np.full(J, s)) for s in sc]).T
    for tag, c in (("v6", c6), ("x", cx)):
        a = np.asarray(c["a"], float) if c.get("state") != "ABSTAIN" else np.zeros(J)
        truth_sel = des.target_gain(a)
        cert = bool(c.get("deploy", False))
        out[f"{tag}_state"] = c["state"]
        out[f"{tag}_cert"] = cert
        out[f"{tag}_false"] = bool(cert and truth_sel <= 0)
        out[f"{tag}_gain_dep"] = des.target_gain(a) if cert else 0.0
        out[f"{tag}_lcb_viol"] = bool(c.get("LCB") is not None and c["LCB"] > truth_sel + 1e-12)
        out[f"{tag}_harmful_sel"] = bool(np.any((a > 0) & (des.mu_T(a) < 0)))
        out[f"{tag}_inactive_nonzero"] = bool(np.any(a[~A] != 0))
        if c.get("state") != "ABSTAIN" and tag == "x":
            act = A[:, None] & (sc[None, :] > 0)
            out["x_tr_cover"] = bool(np.all(c["L"][act] <= muT[act] + 1e-12))
            out["x_q_cover"] = bool(np.all(des.q >= c["q_low"] - 1e-15) and np.all(des.q <= c["q_high"] + 1e-15))
    out["rt_v6"], out["rt_x"] = t1 - t0, t2 - t1
    if d["test_id"] in GSTAR_TESTS:
        out["gstar_x"] = gamma_star(y, F0, Gv, b, A, des.caps, des.huber_delta, tgt, GSTAR_GRID)
    return out


def unit(u):
    d = next(x for x in designs() if x["design_id"] == u["design_id"] and x["test_id"] == u["test_id"])
    reps = []
    for r in range(u["start"], u["start"] + u["count"]):
        o = rep(d, make_rng(u["test_id"], r, f"{u['level']}|{d['design_id']}"))
        o["rep_id"] = r
        reps.append(o)
    return dict(test_id=u["test_id"], design_id=u["design_id"], unit_id=u["unit_id"], n=d["n"], Lw=d["Lw"],
                reps=reps)
