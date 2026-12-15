"""W1 — A0-01..A0-20 correctness and theorem-implementation checks (registry sizes per level).

Each unit = (test_id, chunk). Rows carry exact counts: n_checks, n_fail (+ coverage numerators where relevant).
Analysis (results/W1-CORRECTNESS/analysis.py) turns counts into verdicts with exact one-sided 95% CP bounds.
"""
from __future__ import annotations

import inspect

import numpy as np

from research_v6.common.betting_cs import LAMBDAS, log_e_path_at, lower_cs_batch
from research_v6.common.core import hash_array, hash_model, make_rng
from research_v6.common.saber_reference import (betting_lower_cs, build_target_mass_set, cp_interval,
                                                log_betting_evalue, robust_mass_min)
from research_v6.common.target_mass import lp_bruteforce, lp_scipy
from research_v6.saber.certificate import BudgetError, certify, check_budget, kappa
from research_v6.saber.local_patch import apply_local_patch, huber
from research_v6.saber.synth import Design

ALPHA, DELTA = 0.025, 0.025
TOL = 1e-10

# registry sizes: (smoke, screening, full) ; CH = number of chunks at full
SIZES = {
    "A0-01": (1, 20, 100), "A0-02": (1, 20, 100), "A0-03": (1, 50, 200), "A0-04": (1, 20, 100),
    "A0-05": (100, 10_000, 1_000_000), "A0-06": (100, 10_000, 1_000_000), "A0-07": (1, 100, 10_000),
    "A0-08": (100, 10_000, 1_000_000), "A0-09": (100, 1_000, 5_000), "A0-10": (100, 10_000, 100_000),
    "A0-11": (1, 100, 1_000), "A0-12": (100, 500, 5_000), "A0-13": (3, 10_000, 100_000),
    "A0-14": (100, 500, 5_000), "A0-15": (100, 10_000, 100_000), "A0-16": (20, 1_000, 10_000),
    "A0-17": (100, 100, 1_000), "A0-18": (1, 100, 10_000), "A0-19": (100, 1_000, 100_000), "A0-20": (1, 1, 1),
}
CHUNK = {"A0-01": 10, "A0-02": 10, "A0-03": 20, "A0-04": 10, "A0-09": 500, "A0-12": 500, "A0-14": 1000,
         "A0-16": 2000, "A0-17": 250, "A0-18": 2000, "A0-06": 250_000, "A0-05": 250_000, "A0-08": 250_000,
         "A0-10": 10_000, "A0-11": 250, "A0-13": 25_000, "A0-15": 25_000, "A0-19": 100_000, "A0-07": 5_000,
         "A0-20": 1}
LEVEL_I = {"smoke": 0, "screening": 1, "full": 2}


def units(level):
    out = []
    for tid, sz in SIZES.items():
        n = sz[LEVEL_I[level]]
        ch = CHUNK[tid]
        k = 0
        if tid == "A0-09":                       # registry: reps PER design (3 bounded laws)
            for des in range(3):
                for a in range(0, n, ch):
                    out.append(dict(test_id=tid, unit_id=k, design=des, start=a, count=min(ch, n - a),
                                    level=level, cost=1))
                    k += 1
            continue
        for a in range(0, n, ch):
            out.append(dict(test_id=tid, unit_id=k, start=a, count=min(ch, n - a), level=level,
                            cost=10 if tid in ("A0-01", "A0-02", "A0-03", "A0-04") else 1))
            k += 1
    return out


# ---------------------------------------------------------------- synthetic regression for pipeline tests
def _pipeline_data(rng, n=4000, shift=True):
    X = rng.normal(size=(n, 5))
    y = np.sin(X[:, 0]) + 0.5 * X[:, 1] ** 2 + rng.normal(0, 0.5, n)
    h = n // 2
    if shift:                                   # update period differs from H -> learnable residual
        y[h:] += 0.6 * X[h:, 2] + 0.3
    idx = dict(H=np.arange(0, h), S=np.arange(h, h + n // 5), V=np.arange(h + n // 5, h + 2 * n // 5),
               M=np.arange(h + 2 * n // 5, h + 2 * n // 5 + n // 20), T=np.arange(h + 2 * n // 5 + n // 20, n))
    return X, y, idx


def _fit_F(X, y, rng):
    from research_v5.experiments.e3_real import fit_es
    F, _ = fit_es(X, y, rng)
    return F


def _pipe_once(seed, yV=None, yT=None, data_seed=None):
    from research_v6.saber import pipeline as P
    rng = make_rng("W1-pipe", seed, "data")
    X, y, idx = _pipeline_data(rng)
    y = y.copy()
    if yV is not None:
        y[idx["V"]] = yV
    if yT is not None:
        y[idx["T"]] = yT
    F = _fit_F(X[idx["H"]], y[idx["H"]], make_rng("W1-pipe", seed, "F"))
    return P, X, y, idx, F


def _a01(u):
    fails = 0
    for r in range(u["start"], u["start"] + u["count"]):
        P, X, y, idx, F = _pipe_once(r)
        hF, pF = hash_model(F), hash_array(F.predict(X))
        plan = P.build(F, X[idx["S"]], X[idx["S"]], y[idx["S"]], seed=r)
        cert = P.certify_plan(plan, X[idx["V"]], y[idx["V"]], X[idx["M"]], 0.25)
        P.predict(plan, cert, X[idx["T"]])
        P.target_eval(plan, cert, X[idx["T"]], y[idx["T"]])
        fails += int(hash_model(F) != hF or hash_array(F.predict(X)) != pF)
    return dict(n_checks=u["count"], n_fail=fails)


def _a02(u):
    from research_v6.saber.path_only_builder import SABERPathOnlyBuilder
    params = inspect.signature(SABERPathOnlyBuilder.fit_path).parameters
    api_fail = int(any(k in params for k in ("X_V", "y_V", "X_T", "y_T")))
    fails, sens = 0, 0
    for r in range(u["start"], u["start"] + u["count"]):
        P, X, y, idx, F = _pipe_once(r)
        S = idx["S"]
        p1 = P.build(F, X[S], X[S], y[S], seed=r)
        # same H/S, completely different V/T/mass labels and rows in memory -> identical plan
        y2 = y.copy()
        y2[idx["V"]] = make_rng("W1-A02", r).normal(size=len(idx["V"])) * 10
        y2[idx["T"]] = -y2[idx["T"]]
        p2 = P.build(F, X[S], X[S], y2[S], seed=r)
        fails += int(p1["plan_hash"] != p2["plan_hash"] or p1["builder"].signature() != p2["builder"].signature())
        y3 = y.copy()
        y3[S] = y3[S] + 0.5 * X[S, 3]                                  # sensitivity: S change -> plan changes
        p3 = P.build(F, X[S], X[S], y3[S], seed=r)
        sens += int(p3["plan_hash"] != p1["plan_hash"])
    return dict(n_checks=u["count"], n_fail=fails + api_fail, api_has_V=bool(api_fail), s_sensitive=sens)


def _a03(u):
    fails, changed = 0, 0
    for r in range(u["start"], u["start"] + u["count"]):
        P, X, y, idx, F = _pipe_once(r)
        S, V = idx["S"], idx["V"]
        plan = P.build(F, X[S], X[S], y[S], seed=r)
        h0 = (plan["plan_hash"], hash_array(plan["builder"].G(X)), hash_array(plan["caps"]),
              hash_array(plan["assign"](X)))
        c1 = P.certify_plan(plan, X[V], y[V], X[idx["M"]], 0.25)
        yv = make_rng("W1-A03", r).permutation(y[V]) + make_rng("W1-A03b", r).normal(0, 1, len(V))
        c2 = P.certify_plan(plan, X[V], yv, X[idx["M"]], 0.25)
        h1 = (plan["plan_hash"], hash_array(plan["builder"].G(X)), hash_array(plan["caps"]),
              hash_array(plan["assign"](X)))
        fails += int(h0 != h1)
        changed += int(not np.array_equal(c1["L"], c2["L"]))
    return dict(n_checks=u["count"], n_fail=fails, cs_changed=changed)


def _a04(u):
    fails = 0
    for r in range(u["start"], u["start"] + u["count"]):
        outs = []
        for mut in (False, True):
            P, X, y, idx, F0 = _pipe_once(r)
            if mut:
                y = y.copy()
                y[idx["T"]] = make_rng("W1-A04", r).normal(0, 100, len(idx["T"]))
            S, V = idx["S"], idx["V"]
            plan = P.build(F0, X[S], X[S], y[S], seed=r)
            cert = P.certify_plan(plan, X[V], y[V], X[idx["M"]], 0.25)
            outs.append((plan["plan_hash"], cert["state"], tuple(cert["a"]), cert["LCB"],
                         hash_array(P.predict(plan, cert, X[idx["T"]]))))
        fails += int(outs[0] != outs[1])
    return dict(n_checks=u["count"], n_fail=fails)


def _a05(u):
    rng = make_rng("A0-05", u["unit_id"])
    n = u["count"]
    d = rng.uniform(0.05, 5, n)
    y = rng.normal(0, rng.uniform(0.1, 20, n))
    F = rng.normal(0, 5, n)
    M = rng.uniform(0.01, 10, n)
    G = rng.normal(0, 3 * M)
    a = rng.choice([0.25, 0.5, 0.75, 1.0], n)
    D = huber(y, F, d) - huber(y, F + a * np.clip(G, -M, M), d)
    B = d * a * M
    viol = np.abs(D) > B * (1 + 1e-12) + 1e-12
    return dict(n_checks=n, n_fail=int(viol.sum()), max_ratio=float(np.max(np.abs(D) / B)))


def _a06(u):
    """Grüss transfer: random discrete within-bin source law, ratio w with b/a <= e^{Lw h}, m in [-B,B]."""
    rng = make_rng("A0-06", u["unit_id"])
    n = u["count"]
    K = 8
    ps = rng.dirichlet(np.ones(K), n)
    Lh = rng.choice([0.1, 0.25, 0.5, 1.0, 2.0], n)
    lw = rng.uniform(0, 1, (n, K)) * Lh[:, None]
    adv = rng.uniform(size=n) < 0.5                                    # adversarial: extreme two-level ratios
    lw[adv] = np.where(rng.uniform(size=(adv.sum(), K)) < 0.5, 0.0, 1.0) * Lh[adv, None]
    w = np.exp(lw)
    B = rng.uniform(0.1, 5, n)
    m = rng.uniform(-1, 1, (n, K)) * B[:, None]
    m[adv] = np.sign(lw[adv] - Lh[adv, None] / 2 + 1e-12) * B[adv, None]  # m aligned with w (worst covariance)
    muS = np.sum(ps * m, 1)
    pt = ps * w / np.sum(ps * w, 1, keepdims=True)
    muT = np.sum(pt * m, 1)
    kap = 0.5 * B * np.expm1(Lh)
    viol = np.abs(muT - muS) > kap * (1 + 1e-12) + 1e-12
    return dict(n_checks=n, n_fail=int(viol.sum()), max_ratio=float(np.max(np.abs(muT - muS) / kap)))


def _a07(u):
    rng = make_rng("A0-07", u["unit_id"])
    fails = 0
    for i in range(u["count"]):
        J = int(rng.integers(2, 9))
        d = Design(p=rng.dirichlet(np.ones(J)), q=rng.dirichlet(np.ones(J)), g=rng.uniform(.1, 1, J),
                   beta=rng.uniform(-1, 1, J), sigma=rng.uniform(.1, 2, J), s=rng.uniform(-2, 2, J), c=np.zeros(J))
        a = rng.choice([0.25, 0.5, 0.75, 1.0], J)
        k = kappa(d.huber_delta * a * d.caps, 0.0, 1.0)
        fails += int(np.any(k != 0) or np.max(np.abs(d.mu_T(a) - d.mu_S(a))) > 1e-12)
    return dict(n_checks=u["count"], n_fail=fails)


def _a08(u):
    rng = make_rng("A0-08", u["unit_id"])
    n = u["count"]
    B = rng.uniform(1e-6, 100, n)
    D = rng.uniform(-1, 1, n) * B
    D[: n // 10] = -B[: n // 10]                                          # boundary values
    th = rng.uniform(-1, 1, n) * B
    th[n // 10: n // 5] = -B[n // 10: n // 5] + np.maximum(1e-12, 1e-10 * B[n // 10: n // 5])
    th[n // 5: n // 4] = B[n // 5: n // 4]
    z = (D - th) / (B + th)
    return dict(n_checks=n, n_fail=int(np.sum(z < -1 - 1e-10)), min_z=float(z.min()))


def _a09(u):
    """Anytime false crossing at the true mean, alpha=.025, n=2000, three bounded laws (design = unit_id % 3)."""
    rng = make_rng("A0-09", u["unit_id"])
    n, R = 2000, u["count"]
    des = u["design"]
    B = 1.0
    if des == 0:
        D = np.where(rng.uniform(size=(R, n)) < .5, 1.0, -1.0); mu = 0.0
    elif des == 1:
        D = np.where(rng.uniform(size=(R, n)) < .9, 0.1, -0.9); mu = 0.0
    else:
        D = rng.uniform(-1, 0.6, (R, n)); mu = -0.2
    thr = np.log(1 / ALPHA)
    hits = 0
    for r in range(R):
        hits += int(np.max(log_e_path_at(D[r], B, mu)) >= thr)
    return dict(n_checks=R, n_fail=hits, design=int(des))


def _a10(u):
    rng = make_rng("A0-10", u["unit_id"])
    fails = 0
    for i in range(u["count"]):
        n = int(rng.integers(1, 200))
        B = rng.uniform(.1, 5)
        D = np.clip(rng.normal(rng.uniform(-.5, .5) * B, rng.uniform(.01, 1) * B, n), -B, B)
        th = np.sort(rng.uniform(-B + 1e-6 * B, B, 12))
        le = [log_betting_evalue(D, B, t, LAMBDAS) for t in th]
        fails += int(np.any(np.diff(le) > 1e-9))
    return dict(n_checks=u["count"], n_fail=fails)


def _a11(u):
    rng = make_rng("A0-11", u["unit_id"])
    fails = 0
    maxdiff = 0.0
    for i in range(u["count"]):
        B = rng.uniform(.5, 3)
        D = np.clip(0.5 * B + rng.normal(0, .2 * B, 200), -B, B)
        L = lower_cs_batch([D], [B], ALPHA)[0]
        Lr = betting_lower_cs(D, B, ALPHA)
        thr = np.log(1 / ALPHA)
        ok = (np.isfinite(L) and -B < L <= B and log_betting_evalue(D, B, L, LAMBDAS) >= thr - 1e-9
              and L <= Lr + 1e-12 and Lr - L <= 4 * B * 2.0 ** -40 and L > 0)
        maxdiff = max(maxdiff, Lr - L)
        fails += int(not ok)
    return dict(n_checks=u["count"], n_fail=fails, max_ref_minus_fast=float(maxdiff))


def _cs_design(J, K):
    p = np.full(J, 1.0 / J)
    g = np.linspace(0.3, 1.0, J)
    return Design(p=p, q=p, g=g, beta=np.linspace(-0.2, 0.6, J), sigma=np.linspace(0.5, 1.5, J))


def _a12(u):
    """Simultaneous coverage over all (bin, positive scale): J=2,K=2 at smoke, J=4,K=4 otherwise."""
    rng = make_rng("A0-12", u["unit_id"])
    J, scales = (2, (0.0, 0.5, 1.0)) if u["level"] == "smoke" else (4, (0.0, .25, .5, .75, 1.0))
    d = _cs_design(J, len(scales) - 1)
    miss = 0
    for r in range(u["count"]):
        b, y = d.source_rows(rng, 1000)
        c = certify(y, np.zeros(len(y)), d.g[b], b, np.ones(J, bool), d.caps, d.huber_delta,
                    rng.multinomial(1000, d.q), 0.0, 1.0, scales=scales)
        sc = np.asarray(scales)
        mu = np.array([d.mu_S(np.full(J, a)) for a in sc]).T          # (J, K+1)
        miss += int(np.any(c["L"][:, sc > 0] > mu[:, sc > 0] + 1e-12))
    return dict(n_checks=u["count"], n_fail=miss)


def _a13(u):
    rng = make_rng("A0-13", u["unit_id"])
    fails = 0
    if u["level"] == "smoke":
        cases = [(0, 100), (100, 100), (50, 100)]
    else:
        n = rng.integers(1, 5000, u["count"])
        cases = list(zip((rng.uniform(size=u["count"]) * (n + 1)).astype(int).clip(0, n), n))
    for k, n in cases:
        lo, hi = cp_interval(int(k), int(n), 0.025 / 8)
        bad = not (lo <= k / n <= hi) or ((k == 0) != (lo == 0.0)) or ((k == n) != (hi == 1.0))
        fails += int(bad)
    return dict(n_checks=len(cases), n_fail=fails)


def _a14(u):
    rng = make_rng("A0-14", u["unit_id"])
    J, m = 4, 500
    q = np.array([0.05, 0.15, 0.3, 0.5])
    miss = 0
    for r in range(u["count"]):
        Q = build_target_mass_set(rng.multinomial(m, q), DELTA)
        miss += int(np.any(q < Q.q_low) or np.any(q > Q.q_high))
    return dict(n_checks=u["count"], n_fail=miss)


def _a15(u):
    rng = make_rng("A0-15", u["unit_id"])
    fails = 0
    for r in range(u["count"]):
        J = int(rng.integers(2, 17))
        c = rng.multinomial(int(rng.integers(1, 5000)), rng.dirichlet(np.ones(J) * rng.uniform(.1, 3)))
        try:
            Q = build_target_mass_set(c, DELTA)
            qh = c / c.sum()
            fails += int(Q.q_low.sum() > 1 + 1e-10 or Q.q_high.sum() < 1 - 1e-10 or np.any(qh < Q.q_low - 1e-12)
                         or np.any(qh > Q.q_high + 1e-12))
        except Exception:
            fails += 1
    return dict(n_checks=u["count"], n_fail=fails)


def _a16(u):
    rng = make_rng("A0-16", u["unit_id"])
    fails = 0
    for r in range(u["count"]):
        J = 3 if u["level"] == "smoke" else int(rng.integers(2, 6))
        c = rng.multinomial(int(rng.integers(20, 3000)), rng.dirichlet(np.ones(J)))
        Q = build_target_mass_set(c, DELTA)
        l = rng.normal(0, 1, J) * (rng.uniform(size=J) < .8)
        v, q = robust_mass_min(l, Q.q_low, Q.q_high)
        vb, vs = lp_bruteforce(l, Q.q_low, Q.q_high), lp_scipy(l, Q.q_low, Q.q_high)
        fails += int(abs(v - vb) > 1e-9 or abs(v - vs) > 1e-7)
    return dict(n_checks=u["count"], n_fail=fails)


def _a17(u):
    rng = make_rng("A0-17", u["unit_id"])
    d = _cs_design(2, 4)
    miss = 0
    for r in range(u["count"]):
        b, y = d.source_rows(rng, 1000)
        c = certify(y, np.zeros(len(y)), d.g[b], b, np.ones(2, bool), d.caps, d.huber_delta,
                    rng.multinomial(1000, d.q), 0.0, 1.0)
        a = c["a"]
        sc = np.asarray(c["scales"])
        Lsel = np.array([c["L"][j, int(np.flatnonzero(sc == a[j])[0])] for j in range(2)])
        miss += int(np.any((a > 0) & (Lsel > d.mu_S(a) + 1e-12)))
    return dict(n_checks=u["count"], n_fail=miss)


def _a18(u):
    rng = make_rng("A0-18", u["unit_id"])
    fails = 0
    for r in range(u["count"]):
        J = int(rng.integers(2, 7))
        d = Design(p=np.full(J, 1 / J), q=np.full(J, 1 / J), g=0.5, beta=0.6, sigma=0.3)
        act = rng.uniform(size=J) < 0.6
        act[int(rng.integers(J))] = False                                  # at least one unsupported bin
        b, y = d.source_rows(rng, 400)
        F = rng.normal(size=len(y))
        c = certify(y + F, F, d.g[b], b, act, d.caps, d.huber_delta, rng.multinomial(500, d.q), 0.0, 1.0)
        Xb = rng.integers(0, J, 300)
        Fx, Gx = rng.normal(size=300), rng.normal(size=300)
        pred = apply_local_patch(Fx, Gx, Xb, c["a"] if c.get("deploy") else np.zeros(J), d.caps)
        off = ~act[Xb]
        fails += int(np.any(c["a"][~act] != 0) or not np.array_equal(pred[off], Fx[off]))
    return dict(n_checks=u["count"], n_fail=fails)


def _a19(u):
    rng = make_rng("A0-19", u["unit_id"])
    n, J = u["count"], 6
    F, G = rng.normal(0, 10, n), rng.normal(0, 3, n)
    b = rng.integers(0, J, n)
    a = rng.choice([0, .25, .5, .75, 1.0], J)
    M = rng.uniform(.1, 4, J)
    dep = apply_local_patch(F, G, b, a, M)
    cert_path = np.empty(n)                                            # certificate-side expression (certify())
    for j in range(J):
        m = b == j
        cert_path[m] = F[m] + a[j] * np.clip(G[m], -M[j], M[j]) if a[j] != 0 else F[m]
    return dict(n_checks=n, n_fail=int(np.sum(dep != cert_path)))


def _a20(u):
    fails, checks = 0, 0
    for al, de, dw, ok in [(.025, .025, 0, True), (.02, .02, .01, True), (.03, .025, 0, False),
                           (.025, .025, .001, False), (.05, 0.001, 0, False), (0.0, .025, 0, False),
                           (.01, .01, .03, True), (.01, .01, .031, False)]:
        checks += 1
        try:
            check_budget(al, de, dw)
            fails += int(not ok)
        except BudgetError:
            fails += int(ok)
    rng = make_rng("A0-20", 0)
    for r in range(50):                                                # allocation sums to <= alpha
        J = int(rng.integers(2, 9))
        act = rng.uniform(size=J) < .7
        d = Design(p=np.full(J, 1 / J), q=np.full(J, 1 / J), g=.5, beta=.3, sigma=1)
        b, y = d.source_rows(rng, 200)
        c = certify(y, np.zeros(200), d.g[b], b, act, d.caps, d.huber_delta, rng.multinomial(200, d.q), 0, 1)
        checks += 1
        fails += int(c["alpha_each"] * max(act.sum(), 1) * 4 > ALPHA + 1e-15)
    return dict(n_checks=checks, n_fail=fails)


FN = {f"A0-{i:02d}": globals()[f"_a{i:02d}"] for i in range(1, 21)}


def unit(u):
    return dict(u, **FN[u["test_id"]](u))
