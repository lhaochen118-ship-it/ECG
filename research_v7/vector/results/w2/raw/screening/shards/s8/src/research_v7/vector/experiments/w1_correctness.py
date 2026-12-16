"""W1 — correctness tests A0-01..A0-26 for the VECTOR implementation (+ REF: the package's 20 reference tests and an
equivalence check of our lcb against the reference implementation). One unit per test; each returns
dict(n_checks, n_fail, details). Deterministic tests run every specified case; stochastic tests use
REPS[level] independent replicates and gate on the exact Clopper-Pearson upper bound (scipy beta quantile)."""
from __future__ import annotations

import hashlib
import math
import subprocess
import sys

import numpy as np
from scipy.stats import beta as _beta

from research_v7.vector.baselines import comparators as CP
from research_v7.vector.core import certificate as VC
from research_v7.vector.core import contrast as CT
from research_v7.vector.core import noise_ball as NB
from research_v7.vector.core import weights as WT
from research_v7.vector.experiments import dgp as G
from research_v7.vector.experiments import w2_synth as W2
from research_v7.vector.experiments.common import make_rng
from research_v7.vector.protocols.lock import ROOT

REPS = {"smoke": 100, "screening": 500, "full": 2000}
TESTS = [f"A0-{i:02d}" for i in range(1, 27)] + ["A0-26b", "REF"]


def cp_upper(k, n, conf=0.95):
    return 1.0 if k >= n else float(_beta.ppf(1 - (1 - conf) / 2, k + 1, n - k))


def cp_lower(k, n, conf=0.95):
    return 0.0 if k <= 0 else float(_beta.ppf((1 - conf) / 2, k, n - k + 1))


def _fixture(rng, n=300, m=200, r=3, K=3, eps=(0.02, 0.03), R=0.3):
    X, T = rng.uniform(0, 1, (n, 6)), rng.uniform(0, 1, (m, 6))
    PhiV, PhiT = G.phi(X, r), G.phi(T, r)
    fT = np.full(m, 0.5)
    cand = np.clip(fT[:, None] + rng.uniform(-0.2, 0.2, (m, K)), 0, 1)
    p = VC.prepare(PhiV, PhiT, fT, cand, np.full(n, 0.5), fT, R=R, eps_s=eps[0], eps_t=eps[1], geometry="ball_t3",
                   status="KNOWN_VALID")
    return X, T, PhiV, PhiT, fT, cand, p


class Ck:
    def __init__(self):
        self.n, self.f, self.det = 0, 0, []

    def __call__(self, ok, msg=""):
        self.n += 1
        if not ok:
            self.f += 1
            if len(self.det) < 20:
                self.det.append(msg)

    def out(self, **kw):
        return dict(n_checks=self.n, n_fail=self.f, details=self.det, **kw)


def _raises(fn):
    try:
        fn()
    except (ValueError, AssertionError):
        return True
    return False


def t01(rng, reps):
    c = Ck()
    for _ in range(200):
        m, K = int(rng.integers(1, 60)), int(rng.integers(1, 6))
        y, f = rng.uniform(0, 1, m), rng.uniform(0, 1, m)
        cand = rng.uniform(0, 1, (m, K))
        a = CT.project_capped_simplex(rng.normal(size=K))
        fa = CT.predict(f, cand, a)
        D = cand - f[:, None]
        lhs = CT.contrast(y, f, fa)
        rhs = 2 * (D @ a) * (y - f) - (D @ a) ** 2
        c(np.max(np.abs(lhs - rhs)) <= 1e-12, "contrast")
        Q, b = (D.T @ D) / m, D.T @ (y - f) / m
        c(abs(lhs.mean() - (2 * a @ b - a @ Q @ a)) <= 1e-12, "mean form")
    return c.out()


def t02(rng, reps):
    c = Ck()
    for i in range(200):
        m, K = int(rng.integers(1, 50)), int(rng.integers(1, 8))
        D = rng.uniform(-0.5, 0.5, (m, K))
        if i % 2:
            D[:, -1] = D[:, 0] * 0.7                  # exact collinearity
        Q, _ = CT.target_moments(D, np.full(m, 0.5), np.full(m, 0.5))
        c(np.linalg.eigvalsh(Q).min() >= -1e-12 and np.array_equal(Q, Q.T), "Q psd/sym")
    return c.out()


def t03(rng, reps):
    c = Ck()
    cases = [np.array([3.0, -1, 2]), np.array([-5.0, -1]), np.zeros(4), np.array([1e300, 1e300, -1e300]),
             np.array([0.2, 0.3]), np.array([1.0, 0, 0])]
    cases += [rng.normal(0, s, int(rng.integers(1, 12))) for s in (0.1, 1, 100) for _ in range(100)]
    for a in cases:
        x = CT.project_capped_simplex(a)
        c(np.all(x >= 0) and x.sum() <= 1.0, "feasible")
        if np.all(a <= 0):
            c(np.array_equal(x, np.zeros_like(a)), "all-zero exact")
        if np.all(a >= 0) and a.sum() <= 1:
            c(np.array_equal(x, a), "identity on A")
    for bad in (np.array([np.nan, 1.0]), np.array([np.inf]), np.zeros(0)):
        c(_raises(lambda: CT.project_capped_simplex(bad)), "reject")
    return c.out()


def t04(rng, reps):
    c = Ck()
    for _ in range(100):
        m, K = int(rng.integers(1, 80)), int(rng.integers(1, 6))
        f, cand = rng.uniform(0, 1, m), rng.uniform(0, 1, (m, K))
        a = rng.dirichlet(np.ones(K + 1))[:-1]
        out = CT.predict(f, cand, a)
        c(out.min() >= -1e-12 and out.max() <= 1 + 1e-12, "range")
        c(np.array_equal(out, f + (cand - f[:, None]) @ a), "certified == deployed identity")
        c(np.array_equal(CT.predict(f, cand, np.zeros(K)), f), "fallback exact")
    return c.out()


def t05(rng, reps):
    c = Ck()
    X, T, PhiV, PhiT, fT, cand, p = _fixture(rng)
    for _ in range(300):
        a = rng.dirichlet(np.ones(4))[:-1]
        th = rng.normal(size=PhiV.shape[1])
        th *= p.R * rng.uniform(0, 1) / np.linalg.norm(th)
        es, et = rng.uniform(-p.eps_s, p.eps_s, len(PhiV)), rng.uniform(-p.eps_t, p.eps_t, len(PhiT))
        b = p.DT.T @ (0.5 + PhiT @ th + et - fT) / len(fT)
        eb = p.b0 + p.W.T @ (PhiV @ th + es)                       # E[b_hat | features]
        c(abs(a @ (eb - b)) <= VC.penalties(p, a)[:3].sum() + 1e-12, "bias <= support")
    for _ in range(50):                                            # attaining signs (relaxed class equality)
        a = rng.dirichlet(np.ones(4))[:-1]
        Ma, Wa, Da = p.M @ a, p.W @ a, p.DT @ a
        th = p.R * Ma / np.linalg.norm(Ma)
        es, et = -p.eps_s * np.sign(Wa), p.eps_t * np.sign(Da)
        att = Ma @ th - Wa @ es + Da @ et / len(Da)
        c(abs(att - VC.penalties(p, a)[:3].sum()) <= 1e-12, "attained")
    return c.out()


def t06(rng, reps):
    """Deterministic: for ANY realisation xi, |a^T W^T xi| <= ||U^T xi|| ||W a|| (Cauchy-Schwarz in range(W)), and
    coord/ray identities; checked on Rademacher noise for random a."""
    c = Ck()
    X, T, PhiV, PhiT, fT, cand, p = _fixture(rng)
    U, s, _ = np.linalg.svd(p.W, full_matrices=False)
    U = U[:, s > 1e-12 * s.max()]
    for _ in range(300):
        xi = 0.5 * rng.choice([-1.0, 1.0], len(PhiV))
        a = rng.dirichlet(np.ones(4))[:-1]
        c(abs(a @ p.W.T @ xi) <= np.linalg.norm(U.T @ xi) * np.linalg.norm(p.W @ a) * (1 + 1e-12) + 1e-15, "CS")
        g = p.W.T @ xi                                             # coord: per-coordinate event => sum bound
        cn = np.linalg.norm(p.W, axis=0)
        cst = float(np.max(np.where(cn > 0, g / np.where(cn > 0, cn, 1), 0)))
        c(a @ g <= cst * (cn @ a) + 1e-15, "coord implication")
    u, v = rng.uniform(-1, 1, 50), rng.uniform(0, 1, 4)                  # ray: exact outer product identity
    Wr = np.outer(u, v)
    for _ in range(100):
        xi, a = 0.5 * rng.choice([-1.0, 1.0], 50), rng.dirichlet(np.ones(5))[:-1]
        c(abs(a @ Wr.T @ xi - (v @ a) * (u @ xi)) <= 1e-12, "ray identity")
    return c.out()


def t07(rng, reps):
    """Joint projected-ball failure frequency on N1-N4 fixed designs (Bernoulli noise, sigma = 1/2) for every
    registered geometry: failure = exists a: a^T W^T xi > s(a) (checked exactly: ball via ||U^T xi|| > c,
    coord via max_k (W_k^T xi - c||W_k||) > 0, ray via sign)."""
    c = Ck()
    res = {}
    for cell in ("N1", "N2", "N3", "N4"):
        cc, r, K = W2.cell_params(cell, {})
        rr = make_rng("W1", "A0-07", cell, "design")
        XV, XT = G.sample_X(cc["source"], rr, 500), G.sample_X(cc["target"], rr, 2000)
        PhiV, PhiT = G.phi(XV, r), G.phi(XT, r)
        DT = G.dictionary(XT, K)
        fT = np.full(2000, G.BASE)
        for geo in ("ball_t3", "ball_opt", "coord"):
            p = VC.prepare(PhiV, PhiT, fT, fT[:, None] + DT, np.full(500, G.BASE), fT, R=1e-12, geometry=geo,
                           status="KNOWN_VALID")
            U, s, _ = np.linalg.svd(p.W, full_matrices=False)
            U = U[:, s > 1e-12 * max(s.max(), 1e-300)]
            fails = 0
            for i in range(reps):
                y = make_rng("W1", "A0-07", cell, geo, i).binomial(1, 0.45, 500).astype(float)
                xi = y - 0.45
                if geo == "coord":
                    fails += bool(np.max(p.W.T @ xi - p.noise.c * p.noise.colnorm) > 0)
                else:
                    fails += bool(np.linalg.norm(U.T @ xi) > p.noise.c)
            ub = cp_upper(fails, reps)
            res[f"{cell}/{geo}"] = (fails, reps, round(ub, 4))
            c(ub <= 0.06, f"{cell}/{geo} CP {ub}")
    return c.out(rates=res)


def t08(rng, reps):
    c = Ck()
    for n, r, K in ((50, 0, 3), (50, 3, 5), (5, 8, 4), (60, 4, 2), (80, 6, 6)):
        Phi = rng.uniform(-1, 1, (n, r)) / max(np.sqrt(r), 1)
        if r >= 2:
            Phi[:, 1] = Phi[:, 0]                       # duplicate column
        C = rng.normal(size=(K, r))
        W, _ = WT.ridge_W(Phi, C, 1e-3)
        k = WT.rank_bound(n, r, K)
        c(np.linalg.matrix_rank(W) <= k, "never undercount algebraic rank")
        if r == 0:
            c(np.array_equal(W, np.zeros((n, K))), "W = 0 exact")
    return c.out()


def t09(rng, reps):
    c = Ck()
    X, T, PhiV, PhiT, fT, cand, p = _fixture(rng)
    for _ in range(20):
        p2 = VC.prepare(PhiV, PhiT, fT, cand, np.full(len(PhiV), 0.5), fT, R=0.3, eps_s=0.02, eps_t=0.03,
                        geometry="ball_t3", status="KNOWN_VALID")
        c(p.digest() == p2.digest(), "prepare deterministic and label-free")
        y = rng.uniform(0, 1, len(PhiV))
        VC.certify(p, y)
        c(not p.W.flags.writeable and p.digest() == p2.digest(), "certify does not mutate prepared state")
    import inspect
    c(not any(k in inspect.signature(VC.prepare).parameters for k in ("yV", "yT", "y")), "no label argument")
    return c.out()


def t10(rng, reps):
    """Dictionary / features / geometry are built from X only: poisoning y_V leaves them bit-identical."""
    c = Ck()
    cc, r, K = W2.cell_params("M2", {})
    XV, XT = G.sample_X(cc["source"], rng, 400), G.sample_X(cc["target"], rng, 800)
    h0 = hashlib.sha256(np.concatenate([G.dictionary(XV, K).ravel(), G.phi(XV, r).ravel()]).tobytes()).hexdigest()
    for _ in range(20):
        _ = rng.binomial(1, 0.9, 400)                  # poison labels (unused by construction)
        h1 = hashlib.sha256(np.concatenate([G.dictionary(XV, K).ravel(), G.phi(XV, r).ravel()]).tobytes()).hexdigest()
        c(h0 == h1, "dictionary/phi unchanged")
    fT = np.full(800, G.BASE)
    p1 = VC.prepare(G.phi(XV, r), G.phi(XT, r), fT, fT[:, None] + G.dictionary(XT, K), np.full(400, G.BASE), fT,
                    R=0.2, geometry="select", status="KNOWN_VALID")
    p2 = VC.prepare(G.phi(XV, r), G.phi(XT, r), fT, fT[:, None] + G.dictionary(XT, K), np.full(400, G.BASE), fT,
                    R=0.2, geometry="select", status="KNOWN_VALID")
    c(p1.noise.kind == p2.noise.kind and p1.digest() == p2.digest(), "geometry selected before labels")
    return c.out()


def t11(rng, reps):
    c = Ck()
    X, T, PhiV, PhiT, fT, cand, p = _fixture(rng)
    y = rng.binomial(1, 0.6, len(PhiV)).astype(float)
    r1 = VC.certify(p, y)
    for _ in range(10):
        _yT = rng.uniform(0, 1, len(PhiT))               # target labels exist but are never passed anywhere
        r2 = VC.certify(p, y)
        c(np.array_equal(r1["a"], r2["a"]) and r1["lcb"] == r2["lcb"], "bit identity")
        c(np.array_equal(CT.predict(fT, cand, r1["a"]), CT.predict(fT, cand, r2["a"])), "predictor identity")
    return c.out()


def t12(rng, reps):
    """T5 population coverage on P1 (M1 law): event {Delta_T(a) >= L_T(a) for the certified a} must hold with
    CP lower >= .94 (alpha + delta = .05)."""
    c = Ck()
    cc, r, K = W2.cell_params("P1", {})
    cov = 0
    for i in range(reps):
        rr = make_rng("W1", "A0-12", i)
        XV, XT = G.sample_X(cc["source"], rr, 500), G.sample_X(cc["target"], rr, 2000)
        y = G.labels(cc, G.mean_source(cc, XV, r), rr)
        fT = np.full(2000, G.BASE)
        p = VC.prepare(G.phi(XV, r), G.phi(XT, r), fT, fT[:, None] + G.dictionary(XT, K), np.full(500, G.BASE), fT,
                       R=float(np.linalg.norm(G.theta(cc, r))) + 1e-12, alpha=0.04, delta=0.01, mode="population",
                       geometry="coord", status="KNOWN_VALID")
        res = VC.certify(p, y)
        cov += bool(W2.pop_gain_M1(res["a"]) >= res["lcb"] - 1e-12)
    lb = cp_lower(cov, reps)
    c(lb >= 0.94, f"coverage CP lower {lb}")
    return c.out(coverage=(cov, reps, round(lb, 4)))


def t13(rng, reps):
    """Continuous optimisation: K in {2,3}, exhaustive simplex grid (step 1/200) vs certify's solution."""
    c = Ck()
    for K in (2, 3):
        for t in range(10):
            X, T, PhiV, PhiT, fT, cand, p = _fixture(rng, K=K)
            y = rng.binomial(1, rng.uniform(0.5, 0.8), len(PhiV)).astype(float)
            bh = VC.b_hat(p, y)
            g = np.linspace(0, 1, 201)
            best = 0.0
            if K == 2:
                for u in g:
                    for v in g[: 201 - int(round(u * 200))]:
                        best = max(best, VC.lcb(p, bh, CT.project_capped_simplex(np.array([u, v]))))
            else:
                g = np.linspace(0, 1, 61)
                for u in g:
                    for v in g:
                        for w in g:
                            if u + v + w <= 1 + 1e-12:
                                best = max(best, VC.lcb(p, bh, CT.project_capped_simplex(np.array([u, v, w]))))
            res = VC.certify(p, y, tol=0.0)
            got = res["lcb"] if res["decision"] == "UPDATE" else 0.0
            c(got >= best - 1e-5, f"gap {best - got}")
            c(np.all(res["a"] >= 0) and res["a"].sum() <= 1 + 1e-12, "feasible")
    return c.out()


def t14(rng, reps):
    from scipy.optimize import minimize_scalar
    c = Ck()
    X, T, PhiV, PhiT, fT, cand, p = _fixture(rng)
    for i in range(200):
        y = rng.uniform(0, 1, len(PhiV))
        bh = VC.b_hat(p, y)
        v = rng.dirichlet(np.ones(3))
        t, val = VC.ray_optimum(p, bh, v)
        r = minimize_scalar(lambda s: -VC.lcb(p, bh, s * v), bounds=(0, 1), method="bounded",
                            options={"xatol": 1e-12})
        best = max(-r.fun, VC.lcb(p, bh, v), 0.0)
        c(val >= best - 1e-10 and abs(VC.lcb(p, bh, t * v) - val) <= 1e-12, "ray")
    # q = 0 case: zero directions
    pz = VC.prepare(PhiV, PhiT, fT, np.column_stack([fT, fT, fT]), np.full(len(PhiV), 0.5), fT, R=0.3,
                    geometry="ball_t3", status="KNOWN_VALID")
    t, val = VC.ray_optimum(pz, VC.b_hat(pz, rng.uniform(0, 1, len(PhiV))), np.array([1.0, 0, 0]))
    c(t == 0.0 and val == 0.0, "q = 0")
    return c.out()


def t15(rng, reps):
    """T6 on known conditional moments (M1/H1 laws), ball geometry: on the covered event
    Delta_U(a_hat) >= Delta_U(a*) - 4 beta(a*) - eta; violations must be rare (CP upper <= .06)."""
    c = Ck()
    viol, cnt = 0, 0
    for cell in ("M1", "H1"):
        cc, r, K = W2.cell_params(cell, {})
        for i in range(reps // 2):
            rr = make_rng("W1", "A0-15", cell, i)
            o = W2.one_rep(cc, r, K, 500, 2000, rr, {})
            viol += bool(o["vec_t3"]["g"] < o["_t6"][0] - 1e-10)
            cnt += 1
    ub = cp_upper(viol, cnt)
    c(ub <= 0.06, f"T6 violations CP {ub}")
    return c.out(violations=(viol, cnt, round(ub, 4)))


def t16(rng, reps):
    c = Ck()
    X, T, PhiV, PhiT, fT, cand, p = _fixture(rng, eps=(0, 0))
    for _ in range(50):
        res = VC.certify(p, np.full(len(PhiV), 0.5))        # m = f, zero noise
        c(res["decision"] == "NO_UPDATE" and np.array_equal(CT.predict(fT, cand, res["a"]), fT), "exact base")
    return c.out()


def t17(rng, reps):
    """S4-type: two models theta = +-v with v in ker(Phi_V) give identical source means, different target gains."""
    c = Ck()
    n, m = 300, 300
    PhiV = np.column_stack([np.full(n, 1.0), np.zeros(n)]) / np.sqrt(2)        # x1 = 0 on source
    PhiT = np.column_stack([np.full(m, 1.0), np.full(m, 1.0)]) / np.sqrt(2)     # x1 = 1 on target
    v = np.array([0.0, 0.1])
    mS1, mS2 = 0.5 + PhiV @ v, 0.5 - PhiV @ v
    mT1, mT2 = 0.5 + PhiT @ v, 0.5 - PhiT @ v
    c(np.array_equal(mS1, mS2), "same source law")
    D = np.full((m, 1), 0.05)
    g1 = CT.oracle_gain(D, np.full(m, 0.5), mT1, np.array([1.0]))
    g2 = CT.oracle_gain(D, np.full(m, 0.5), mT2, np.array([1.0]))
    c(g1 > 0 > g2, "opposite target gains")
    fT = np.full(m, 0.5)
    p = VC.prepare(PhiV, PhiT, fT, fT[:, None] + D, np.full(n, 0.5), fT, R=0.1 + 1e-12, geometry="coord",
                   status="KNOWN_VALID")
    for _ in range(50):
        y = rng.binomial(1, mS1).astype(float)
        c(VC.certify(p, y)["decision"] == "NO_UPDATE", "no certification of the nonidentified direction")
    return c.out()


def t18(rng, reps):
    """Sharp TV penalty: max TV between densities with ratio in [a, kappa a] equals (sqrt k - 1)/(sqrt k + 1),
    attained by a two-point construction; tighter than Gruss (k - 1)/4 * 2."""
    c = Ck()
    for k in (1.0, 1.5, 2, 4, 9, 100):
        s = math.sqrt(k)
        tv = (s - 1) / (s + 1)
        # two-point: P = (p, 1-p), Q ratios r1 = k*r0; maximise TV over p
        best = 0.0
        for p in np.linspace(1e-4, 1 - 1e-4, 20001):
            r0 = 1.0 / (p * k + (1 - p))
            best = max(best, abs(p * (k * r0 - 1)))
        c(abs(best - tv) <= 1e-6, f"attain k={k}")
        c(2 * tv <= (k - 1) / 2 + 1e-15, "tighter than Gruss")
    return c.out()


def t19(rng, reps):
    c = Ck()
    X, T, PhiV, PhiT, fT, cand, p = _fixture(rng)
    base = dict(PhiV=PhiV, PhiT=PhiT, fT=fT, candT=cand, m0V=np.full(len(PhiV), 0.5), m0T=fT, R=0.3)
    bads = [dict(alpha=np.nan), dict(alpha=0.0), dict(alpha=0.06), dict(alpha=0.04, delta=0.02, mode="population"),
            dict(delta=0.01), dict(R=-1.0), dict(R=np.inf), dict(eps_s=np.nan), dict(sigma=-0.1),
            dict(lambda0=0.0), dict(status="WHATEVER"), dict(mode="other"), dict(alpha=0.04, mode="population")]
    for b in bads:
        kw = dict(base)
        kw.update(b)
        c(_raises(lambda: VC.prepare(**kw)), f"accepts {b}")
    c(_raises(lambda: VC.certify(p, np.full(len(PhiV), np.nan))), "nan labels")
    c(_raises(lambda: VC.certify(p, np.full(len(PhiV), 1.5))), "labels outside [0,1]")
    c(_raises(lambda: VC.certify(p, np.full(len(PhiV), 0.5), tol=-1)), "negative tol")
    c(_raises(lambda: VC.certify(p, np.full(len(PhiV), 0.5), gamma=np.inf)), "inf gamma")
    c(_raises(lambda: VC.prepare(**dict(base, PhiV=PhiV * 3))), "feature norm > 1")
    return c.out()


def t20(rng, reps):
    c = Ck()
    X, T, PhiV, PhiT, fT, cand, _ = _fixture(rng)
    y = rng.binomial(1, 0.8, len(PhiV)).astype(float)
    for st, want in (("KNOWN_VALID", "CERTIFIED_KNOWN_MODEL"), ("DECLARED_SENSITIVITY", "ASSUMPTION_CONDITIONAL"),
                     ("INVALID_UNKNOWN", "ABSTAIN_ASSUMPTION")):
        p = VC.prepare(PhiV, PhiT, fT, cand, np.full(len(PhiV), 0.5), fT, R=0.0, status=st, geometry="coord")
        res = VC.certify(p, y)
        if res["decision"] == "UPDATE" or st == "INVALID_UNKNOWN":
            c(res["status"] == want, f"{st} -> {res['status']}")
        c(st != "INVALID_UNKNOWN" or res["decision"] == "NO_UPDATE", "unknown never certifies")
    return c.out()


def t21(rng, reps):
    c = Ck()
    tr = CT.make_transform(-2.0, 3.0)
    y = rng.uniform(-5, 6, 500)
    yt = tr(y)
    c(np.array_equal(yt, np.clip((y + 2) / 5, 0, 1)), "primary exactly transformed")
    c(yt.min() >= 0 and yt.max() <= 1, "range")
    tc = CT.make_transform(1.0, 1.0)
    c(np.all(np.isfinite(tc(np.array([0.0, 1.0, 2.0])))), "constant bounds padded")
    raw = np.mean((y - 0.5) ** 2)
    c(np.isfinite(raw) and raw != np.mean((yt - tr(np.array([0.5]))) ** 2), "raw metric separate")
    c(_raises(lambda: CT.make_transform(np.nan, 1)), "nonfinite bounds")
    return c.out()


def t22(rng, reps):
    c = Ck()
    n, m = 100, 50
    PhiV = np.column_stack([np.full(n, 0.5), np.full(n, 0.5)])        # singular Phi^T Phi
    PhiT = np.column_stack([np.full(m, 0.5), np.full(m, 0.5)])
    fT = np.full(m, 0.5)
    cand = fT[:, None] + np.column_stack([np.full(m, 0.1), np.full(m, -0.1)])
    p = VC.prepare(PhiV, PhiT, fT, cand, np.full(n, 0.5), fT, R=0.2, geometry="ball_t3", status="KNOWN_VALID")
    c(np.all(np.isfinite(p.W)) and np.all(np.isfinite(p.M)), "valid ridge on singular phi")
    c(_raises(lambda: VC.prepare(PhiV, PhiT, fT, cand, np.full(n, 0.5), fT, R=0.2, lambda0=0.0)), "lambda = 0 fails")
    for wts in ("ridge", "colopt"):
        q = VC.prepare(PhiV, PhiT, fT, cand, np.full(n, 0.5), fT, R=0.2, weights=wts, geometry="coord",
                       status="KNOWN_VALID")
        res = VC.certify(q, rng.binomial(1, 0.7, n).astype(float))
        c(np.isfinite(res["lcb"]) and np.all(np.isfinite(res["a"])), f"{wts} finite")
    return c.out()


def t23(rng, reps):
    """Source independence: the runner and generators draw V, U, H from disjoint per-replicate RNG streams; shared
    rows/groups between V and H/U would violate the conditional-independence premise. Check: index sets disjoint,
    and the W3 splitter (research_v7/vector/experiments/w3_replay.py when present) rejects overlaps."""
    c = Ck()
    r1, r2 = make_rng("W2", "M1", 500, 2000, 0, "full"), make_rng("W2", "M1", 500, 2000, 1, "full")
    c(not np.array_equal(r1.uniform(size=8), r2.uniform(size=8)), "independent replicate streams")
    from research_v7.vector.experiments.common import assert_disjoint
    c(_raises(lambda: assert_disjoint({"V": np.array([1, 2, 3]), "H": np.array([3, 4])})), "row overlap rejected")
    c(_raises(lambda: assert_disjoint({"V": np.array([1, 2])}, groups={"V": np.array(["a", "b"]),
                                                                       "H": np.array(["b"])})), "group overlap")
    assert_disjoint({"V": np.array([1, 2]), "H": np.array([3])})
    c(True)
    return c.out()


def t24(rng, reps):
    c = Ck()
    u = [x for x in W2.units("smoke") if x["fam"] == "core" and x["variant"] == "M2" and x["nV"] == 250][0]
    u = dict(u, reps=5)
    o1, o2 = W2.unit(u), W2.unit(u)
    o1.pop("elapsed_s")
    o2.pop("elapsed_s")
    c(o1 == o2, "replay identical")
    return c.out()


def t25(rng, reps):
    c = Ck()
    s = sum(0.05 * 6 / (math.pi ** 2 * (l + 1) ** 2) for l in range(len(W2.O1_LOOKS)))
    c(s <= 0.05, f"sum alpha_l {s}")
    cc, r, K = W2.cell_params("N1", {})
    fails = 0
    for i in range(reps):
        d, g, n = W2.o1_rep(cc, r, K, 2000, make_rng("W1", "A0-25", i))
        fails += bool(d and g <= 0)
    ub = cp_upper(fails, reps)
    c(ub <= 0.06, f"CP {ub}")
    return c.out(false_cert=(fails, reps, round(ub, 4)))


def t26(rng, reps):
    """Rank-one cone: exact same-sign ray (M4_samesign), mixed sign (M4 -> ray2) and approximately rank-one W
    (r = 2 with a nearly collinear second feature: must NOT be treated as rank one). Coverage of the realised
    certificate on M4 laws, CP upper <= alpha + .01."""
    c = Ck()
    n = 300
    x = rng.uniform(0, 1, n)
    PhiV = np.column_stack([np.full(n, 0.7), 0.7 + 1e-9 * x])               # approximately rank one, r = 2
    PhiT = PhiV[:200]
    fT = np.full(200, 0.45)
    cand = fT[:, None] + np.column_stack([np.full(200, 0.2), np.full(200, 0.1)])
    p = VC.prepare(PhiV, PhiT, fT, cand, np.full(n, 0.45), fT, R=0.2, geometry="select", status="KNOWN_VALID")
    c(p.noise.kind not in ("ray", "ray2") and not p.info["rank1"], "approximate collinearity never used")
    c(_raises(lambda: VC.prepare(PhiV, PhiT, fT, cand, np.full(n, 0.45), fT, R=0.2, geometry="ray")), "ray refused")
    res = {}
    for vid in ("M4", "M4_samesign"):
        t, v, cell, ov = [z for z in W2.variants() if z[1] == vid][0]
        cc, r, K = W2.cell_params(cell, ov)
        bad, geos = 0, set()
        for i in range(reps):
            o = W2.one_rep(cc, r, K, 250, 2000, make_rng("W1", "A0-26", vid, i), ov)
            bad += bool(o["vec_sel"]["d"] and o["vec_sel"]["g"] < o["vec_sel"]["l"] - 1e-12)
            geos.add(o["vec_sel"]["geo"])
        ub = cp_upper(bad, reps)
        res[vid] = (bad, reps, round(ub, 4), sorted(geos))
        c(ub <= 0.06, f"{vid} CP {ub}")
        c(geos == ({"ray"} if vid == "M4_samesign" else {"ray2"}) or "coord" in geos, f"{vid} geometry {geos}")
    return c.out(coverage=res)


def t26b(rng, reps):
    """Screened betting LCB == frozen V6 lower_cs_batch on every decision-relevant output."""
    from research_v6.common.betting_cs import lower_cs_batch
    c = Ck()
    for _ in range(300):
        S = int(rng.integers(1, 30))
        streams, Bs = [], []
        for _s in range(S):
            nn, B = int(rng.integers(0, 300)), float(rng.uniform(0.01, 1))
            streams.append(np.clip(rng.normal(rng.uniform(-0.2, 0.3) * B, B / 2, nn), -B, B))
            Bs.append(B if rng.random() > 0.05 else 0.0)
        L0 = lower_cs_batch(streams, np.array(Bs), 0.05 / S)
        L1 = CP.screened_lower(streams, np.array(Bs), 0.05 / S)
        pos = L0 > 0
        c(np.array_equal(pos, L1 > 0) and np.array_equal(L0[pos], L1[pos]), "screened == frozen")
    return c.out()


def tref(rng, reps):
    """Package reference tests (20) + our lcb equal to the reference lcb (ball_t3) on random instances."""
    c = Ck()
    pkg = ROOT / "research_v7" / "vector" / "reference_pkg"
    out = subprocess.run([sys.executable, "-s", "-E", str(pkg / "run_reference_tests.py")], cwd=str(pkg),
                         capture_output=True, text=True)
    c(out.returncode == 0 and "20/20 PASS" in out.stdout, "reference 20/20")
    sys.path.insert(0, str(pkg))
    try:
        from reference import vector_core as RF
    finally:
        sys.path.pop(0)
    for i in range(100):
        n, m, K = 200, 120, 3
        x, t = rng.uniform(-0.5, 0.5, (n, 2)), rng.uniform(-0.5, 0.5, (m, 2))
        phi, pt = np.column_stack([np.full(n, 0.5), x]), np.column_stack([np.full(m, 0.5), t])
        f = np.full(m, 0.5)
        cand = np.clip(f[:, None] + rng.uniform(-0.2, 0.2, (m, K)), 0, 1)
        pr = RF.prepare(phi, pt, f, cand, np.full(n, 0.5), f, 0.3, 0.02, 0.03)
        po = VC.prepare(phi, pt, f, cand, np.full(n, 0.5), f, R=0.3, eps_s=0.02, eps_t=0.03, geometry="ball_t3",
                        status="KNOWN_VALID")
        y = rng.uniform(0, 1, n)
        a = rng.dirichlet(np.ones(K + 1))[:-1]
        lr = RF.lcb(pr, RF.b_estimate(pr, y), a)
        lo = VC.lcb(po, VC.b_hat(po, y), a)
        c(abs(lr - lo) <= 1e-12, f"lcb diff {lr - lo}")
    return c.out(ref_stdout=out.stdout[-300:])


FN = {**{f"A0-{i:02d}": globals()[f"t{i:02d}"] for i in range(1, 27)}, "A0-26b": t26b, "REF": tref}
COST = {"A0-07": 30, "A0-12": 20, "A0-15": 40, "A0-25": 20, "A0-26": 30, "A0-13": 5, "REF": 3}


def units(level):
    return [dict(test_id=t, unit_id=t, level=level, cost=COST.get(t, 1)) for t in TESTS]


def unit(u):
    rng = make_rng("W1", u["test_id"], u["level"])
    return FN[u["test_id"]](rng, REPS[u["level"]])
