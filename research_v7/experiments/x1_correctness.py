"""X1 — correctness of the V7 machinery (X1-01..X1-11). Unit = (test, chunk). Rows: n_checks/n_fail (invariants) or
n/k (calibration rates; k = misses)."""
from __future__ import annotations

import numpy as np

from research_v6.common.betting_cs import lower_cs_batch
from research_v6.saber.certificate import BudgetError, certify
from research_v6.saber.local_patch import huber
from research_v6.saber.partition import support_gate
from research_v6.saber.synth import Design
from research_v7.common.core import make_rng
from research_v7.common.xcs import (_log_e, expectile, expectile_lower_cs_batch, expectile_weighted, prpl_eb_lower)
from research_v7.saberx.certificate_x import certify_x

ALPHA = 0.025
SIZES = {"smoke": dict(chunks=1, per=20), "full": dict(chunks=10, per=None)}
PER_FULL = {"X1-01": 200, "X1-02": 100, "X1-03": 1000, "X1-04": 200, "X1-05": 1000, "X1-06": 100, "X1-07": 100,
            "X1-08": 200, "X1-09": 200, "X1-10": 200, "X1-11": 10}
CHECKPOINTS = (50, 100, 200, 500, 1000, 2000)
GAMMAS = (1.0, 1.5, 3.0)


def units(level):
    s = SIZES[level]
    out = []
    for t in PER_FULL:
        for c in range(s["chunks"]):
            per = s["per"] or PER_FULL[t]
            out.append(dict(test_id=t, unit_id=f"{t}|{c}", chunk=c, per=per, level=level,
                            cost={"X1-04": 6, "X1-10": 3, "X1-09": 2}.get(t, 1)))
    return out


# ---------------------------------------------------------------- laws for calibration tests (all in [-1, 1])
def draw(fam, rng, n):
    if fam == "sym":
        return rng.choice([-1.0, 1.0], n)
    if fam == "skew":
        return np.where(rng.random(n) < 0.9, 0.1, -0.9)
    if fam == "unif":
        return rng.uniform(-1.0, 0.6, n)
    return 2 * rng.beta(2, 5, n) - 1           # "beta"


_EXP_CACHE = {}


def true_expectile(fam, G):
    key = (fam, G)
    if key not in _EXP_CACHE:
        if fam == "sym":
            _EXP_CACHE[key] = expectile_weighted([-1, 1], [.5, .5], G)
        elif fam == "skew":
            _EXP_CACHE[key] = expectile_weighted([0.1, -0.9], [.9, .1], G)
        else:
            u = (np.arange(400000) + 0.5) / 400000            # quantile grid -> exact up to quadrature
            if fam == "unif":
                v = -1.0 + 1.6 * u
            else:
                from scipy.stats import beta
                v = 2 * beta.ppf(u, 2, 5) - 1
            _EXP_CACHE[key] = expectile(v, G)
    return _EXP_CACHE[key]


def lp_min(v, p, G):
    from scipy.optimize import linprog
    n = len(v)
    c = np.r_[p * v, 0.0]
    A, b = [], []
    for i in range(n):
        r = np.zeros(n + 1); r[i] = -1; r[-1] = 1; A.append(r); b.append(0)
        r = np.zeros(n + 1); r[i] = 1; r[-1] = -G; A.append(r); b.append(0)
    res = linprog(c, A_ub=A, b_ub=b, A_eq=[np.r_[p, 0.0]], b_eq=[1.0], bounds=[(0, None)] * (n + 1),
                  method="highs")
    return res.fun


def _synth_design(rng):
    k = int(rng.integers(3))
    U4 = np.full(4, .25)
    if k == 0:
        return Design(p=U4, q=np.array([.1, .2, .3, .4]), g=.5, beta=.45, sigma=1.0), 2000
    if k == 1:
        g = np.array([.3, .5, .8, 1.2])
        return Design(p=np.array([.4, .3, .2, .1]), q=np.array([.1, .2, .3, .4]), g=g, beta=.125 * g,
                      sigma=np.array([.5, 1, 1.5, 2])), 2000
    return Design(p=U4, q=U4, g=.5, beta=np.array([.45, .45, -.3, -.3]), sigma=1.0), 1000


def _synth_inputs(rng):
    des, n = _synth_design(rng)
    J = des.J
    src, nS, tgt = rng.multinomial(2000, des.p), rng.multinomial(n, des.p), rng.multinomial(2000, des.q)
    A, _, _, _ = support_gate(np.repeat(np.arange(J), src), np.repeat(np.arange(J), nS), J)
    b, y = des.source_rows(rng, n)
    return des, A, b, y, tgt


def unit(u):
    t, rng, per = u["test_id"], make_rng(u["test_id"], u["chunk"], u["level"]), u["per"]
    nc = nf = 0
    k = n = 0
    extra = {}
    if t == "X1-01":                              # LP over W_Gamma == expectile (Theorem X1)
        worst = 0.0
        for _ in range(per):
            m = int(rng.integers(2, 31))
            v = rng.normal(size=m) * rng.uniform(.1, 10)
            p = rng.dirichlet(np.ones(m))
            G = float(np.exp(rng.uniform(0, 3)))
            e, lp = expectile_weighted(v, p, G), lp_min(v, p, G)
            err = abs(e - lp) / (1 + np.abs(v).max())
            worst = max(worst, err)
            nc += 1
            nf += err > 1e-7
        extra["max_rel_err"] = float(worst)
    elif t == "X1-02":                            # Gamma=1 == V6 mean CS bit-for-bit
        for _ in range(per):
            S = int(rng.integers(1, 9))
            Bs = rng.uniform(.1, 50, S)
            st = [np.clip(rng.normal(rng.uniform(-.3, .5) * B, .4 * B, int(rng.integers(0, 600))), -B, B)
                  for B in Bs]
            al = rng.uniform(1e-4, .1, S)
            nc += 1
            nf += not np.array_equal(lower_cs_batch(st, Bs, al), expectile_lower_cs_batch(st, Bs, 1.0, al))
    elif t == "X1-03":                            # log E non-increasing in theta
        lam = np.array([0.05, 0.1, 0.2, 0.4, 0.6, 0.8, 1.0])
        logpi = np.full(7, -np.log(7))
        for _ in range(per // 10):
            B = rng.uniform(.5, 20)
            d = np.clip(rng.normal(.2 * B, .5 * B, int(rng.integers(5, 400))), -B, B)
            G = float(np.exp(rng.uniform(0, 3)))
            th = np.sort(rng.uniform(-B + 1e-6, B, 12))
            le = np.array([_log_e(d[None, :], np.ones((1, len(d)), bool), np.array([B]), np.array([G]),
                                  np.array([x]), lam, logpi)[0] for x in th])
            nc += 11
            nf += int(np.sum(np.diff(le) > 1e-9))
    elif t == "X1-04":                            # anytime coverage of the Gamma-expectile at the boundary
        res = {}
        for fam in ("sym", "skew", "unif", "beta"):
            for G in GAMMAS:
                e = true_expectile(fam, G)
                miss = 0
                for _ in range(per):
                    d = draw(fam, rng, CHECKPOINTS[-1])
                    L = expectile_lower_cs_batch([d[:c] for c in CHECKPOINTS], [1.0] * len(CHECKPOINTS), G, ALPHA)
                    miss += bool(np.any(L > e + 1e-12))
                res[f"{fam}|{G}"] = (miss, per)
        extra["cells"] = res
        k = sum(v[0] for v in res.values())
        n = sum(v[1] for v in res.values())
    elif t == "X1-05":                            # mu - kappa_Gruss <= e_Gamma <= mu
        for _ in range(per):
            d = rng.standard_t(3, int(rng.integers(5, 300))) * rng.uniform(.1, 5)
            B = np.abs(d).max()
            G = float(np.exp(rng.uniform(0, 3)))
            e, mu = expectile(d, G), d.mean()
            nc += 1
            nf += not (mu - 0.5 * B * (G - 1) - 1e-9 * B <= e <= mu + 1e-9 * B)
    elif t == "X1-06":                            # certify_x(Gamma=1) == V6 certify(L_w=0)
        for _ in range(per):
            des, A, b, y, tgt = _synth_inputs(rng)
            n_ = len(y)
            c6 = certify(y, np.zeros(n_), des.g[b], b, A, des.caps, des.huber_delta, tgt, 0.0, np.ones(des.J))
            cx = certify_x(y, np.zeros(n_), des.g[b], b, A, des.caps, des.huber_delta, tgt, 1.0)
            same = c6["state"] == cx["state"] and np.array_equal(np.asarray(c6["a"]), np.asarray(cx["a"])) and \
                (c6.get("LCB") == cx.get("LCB"))
            nc += 1
            nf += not same
    elif t == "X1-07":                            # LCB non-increasing in Gamma (grid)
        grid = (1.0, 1.25, 1.5, 2.0, 3.0, 5.0)
        for _ in range(per):
            des, A, b, y, tgt = _synth_inputs(rng)
            n_ = len(y)
            l = [certify_x(y, np.zeros(n_), des.g[b], b, A, des.caps, des.huber_delta, tgt, g).get("LCB") or 0.0
                 for g in grid]
            nc += 1
            nf += bool(np.any(np.diff(l) > 1e-9))
    elif t == "X1-08":                            # CMM simultaneous coverage, K=4, Bonferroni
        K, B = 4, 1.0
        mus = np.array([-.05, 0.0, .03, .08])
        for _ in range(per):
            st = [np.clip(rng.normal(mu, .5, 1500), -B, B) for mu in mus]
            tm = np.array([np.mean(np.clip(rng.normal(mu, .5, 200000), -B, B)) for mu in mus]) if _ == 0 else tm
            L = lower_cs_batch(st, [B] * K, ALPHA / K)
            k += bool(np.any(L > tm + 1e-12))
            n += 1
            ok = L > 0
            if ok.any():
                sel = int(np.argmax(np.where(ok, L, -np.inf)))
                extra["harm_sel"] = extra.get("harm_sel", 0) + bool(tm[sel] <= 0)
    elif t == "X1-09":                            # control-variate LCB covers E_T D (regime A)
        d_ = 1.0
        xs = rng.normal(size=400000)
        f_true = lambda x: np.sin(x) + 0.5 * x        # noqa: E731
        F = lambda x: 0.5 * x                         # noqa: E731
        c = lambda x: 0.8 * np.sin(x) + 0.5 * x       # noqa: E731
        M = 0.8
        ys = f_true(xs) + rng.normal(0, .7, len(xs))
        cc = lambda x: F(x) + np.clip(c(x) - F(x), -M, M)   # noqa: E731
        truth = np.mean(huber(ys, F(xs), d_) - huber(ys, cc(xs), d_))
        B = d_ * M
        for _ in range(per):
            xv = rng.normal(size=800); yv = f_true(xv) + rng.normal(0, .7, 800)
            xm = rng.normal(size=2000)
            D = huber(yv, F(xv), d_) - huber(yv, cc(xv), d_)
            gV, gM = huber(cc(xv), F(xv), d_), huber(cc(xm), F(xm), d_)
            Lg = lower_cs_batch([gM - B / 2], [B / 2], [ALPHA / 2])[0] + B / 2
            Lr = lower_cs_batch([D - gV + B / 2], [1.5 * B], [ALPHA / 2])[0] - B / 2
            k += bool(Lg + Lr > truth + 1e-12)
            n += 1
        extra["truth"] = float(truth)
    elif t == "X1-10":                            # PrPl-EB anytime coverage of the mean
        for fam in ("sym", "skew", "unif", "beta"):
            mu = {"sym": 0.0, "skew": 0.0, "unif": -0.2, "beta": 2 * (2 / 7) - 1}[fam]
            for _ in range(per // 4):
                d = draw(fam, rng, CHECKPOINTS[-1])
                L = max(prpl_eb_lower(d[:cp], 1.0, ALPHA) for cp in CHECKPOINTS)
                k += bool(L > mu + 1e-12)
                n += 1
    elif t == "X1-11":                            # budget refusal + alpha allocation
        for _ in range(per):
            des, A, b, y, tgt = _synth_inputs(rng)
            n_ = len(y)
            try:
                certify_x(y, np.zeros(n_), des.g[b], b, A, des.caps, des.huber_delta, tgt, 1.0, alpha=.03, delta=.025)
                nf += 1
            except BudgetError:
                pass
            cx = certify_x(y, np.zeros(n_), des.g[b], b, A, des.caps, des.huber_delta, tgt, 1.0)
            nf += cx.get("alpha_each") is not None and abs(cx["alpha_each"] * max(int(A.sum()), 1) * 4 - ALPHA) > 1e-15
            nc += 2
    return dict(test_id=t, unit_id=u["unit_id"], n_checks=nc, n_fail=int(nf), n=n, k=int(k), **extra)
