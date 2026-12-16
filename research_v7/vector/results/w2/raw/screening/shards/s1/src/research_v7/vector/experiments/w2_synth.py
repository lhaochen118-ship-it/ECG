"""W2 — known-law synthetic benchmark (V2-01..V2-23). Every replicate regenerates V, U (and H for end-to-end)
independently. Units = (family, variant, n_V, m, block of reps); one raw row per unit with per-rep arrays.

Families
  core   V2-01..17, V2-19, V2-22, V2-23: DGP cells (+ registered sweep variants) x n_V in {100,250,500,1000,2000}
  o1     V2-20: scheduled optional looks (T11) on N1 (gate) and M1 (label-cost report)
  j1     V2-18: T15 restricted bin-separation generator, local per-bin vs pooled
  e2e    V2-21: learned candidate dictionary on an independent source split H (M1-M4, H1)

Methods per core replicate (identical V, U; alpha = .05 batch unless stated):
  vec        PRIMARY: ridge W (lambda0 = 1e-3) + coordinate one-sided geometry (chosen by the pre-lock development
             probe, w2/protocol.md §2; seeds 'DEVPROBE' disjoint from every W2 seed)
  vec_sel    feature-only A.1 selector (ball_opt / coord / ray / ray2)      vec_union  max over two geometries, alpha/2 each
  vec_t3     spec-exact T3 rank ball (two-sided, used for the T6 regret check)
  vec_colopt T8/AML-type column-optimal W (V2-22)          vec_pop    population mode .04 + .01 (P1 only)
  scalar_V5  source-only scalar betting over (k, t)          wltt       known-ratio weighted LTT (betting)
  saber_sharp / saber_gruss  binwise known-kappa patches on the support overlap (J = 4)
  direct_target  SEPARATE INFORMATION: n_V labelled target points (reported, never in a gate)
Outcome per method: deploy flag d, exact batch oracle gain g = Delta_U of the deployed predictor, LCB / score l.
"""
from __future__ import annotations

import math
import time

import numpy as np

from research_v7.vector.baselines import comparators as CP
from research_v7.vector.core import certificate as VC
from research_v7.vector.core.contrast import oracle_gain, project_capped_simplex
from research_v7.vector.experiments import dgp as G
from research_v7.vector.experiments.common import make_rng

NV = (100, 250, 500, 1000, 2000)
REPS = {"smoke": {"null": 100, "alt": 100}, "screening": {"null": 500, "alt": 500},
        "full": {"null": 5000, "alt": 2000}}
BLOCK = 250
J_BINS = 4
ALPHA = 0.05
SIGMA = 0.5
LAMBDA0 = 1e-3
PRIMARY_GEOMETRY = "coord"
O1_LOOKS = (64, 128, 256, 512, 1024, 2048)
J1_J, J1_H, J1_N = (2, 4, 8, 16, 32), (0.05, 0.1, 0.2), (100, 500, 2000, 8000)
E2E_NV, E2E_NH = (250, 500, 1000), 500
E2E_COLS = ((), (0,), (1,), (0, 1, 5))
VEC_METHODS = ("vec", "vec_sel", "vec_union", "vec_t3", "vec_colopt", "vec_pop")
METHODS = VEC_METHODS + ("scalar_V5", "wltt", "saber_sharp", "saber_gruss", "direct_target")


def variants():
    """(test_id, variant_id, cell, overrides). Overrides change only registered sweep factors."""
    V = []
    for t, c in (("V2-01", "N1"), ("V2-02", "N2"), ("V2-03", "N3"), ("V2-04", "N4"), ("V2-05", "M1"),
                 ("V2-06", "M2"), ("V2-07", "M3"), ("V2-08", "M4"), ("V2-09", "W1"), ("V2-10", "H1"),
                 ("V2-11", "S1"), ("V2-12", "S2"), ("V2-13", "S3"), ("V2-14", "S4")):
        V.append((t, c, c, {}))
    V.append(("V2-15", "L1", "L1", {}))
    V.append(("V2-15", "L1_sig.05", "L1", {"sigma": 0.05}))
    for m in (500, 2000, 10000):
        V.append(("V2-16", f"P1_m{m}", "P1", {"m": m, "population": True}))
    for r in (8, 16, 32):
        V.append(("V2-17", f"R1_r{r}", "R1", {"r": r, "K": 4}))
    for K in (2, 8, 12):
        V.append(("V2-17", f"R1_K{K}", "R1", {"r": 4, "K": K}))
    V.append(("V2-23", "M4_samesign", "M4", {"cols": [0, 2, 3]}))
    return V


def cell_params(cell, ov):
    c = G.resolve(cell)
    r = ov.get("r", c["r"] if not isinstance(c.get("r"), list) else 4)
    K = ov.get("K", c["K"] if not isinstance(c.get("K"), list) else 4)
    return c, int(r), int(K)


def kind_of(c):
    return "null" if c["type"] == "null" else "alt"


_KAP = {}


def _kappa_cache(src, tgt):
    key = (src, tgt)
    if key not in _KAP:
        _KAP[key] = CP.kappa_bins(src, tgt, G.density_x1, J_BINS)
    return _KAP[key]


def ratio_info(c):
    """Known density ratio w = p_T/p_S on x1 for weighted LTT: (w function, sup w) when supp(P_T) is inside
    supp(P_S) and w is bounded; None otherwise (method not applicable -> counted as no deployment)."""
    src, tgt = c["source"], c["target"]
    sS, sT = CP.support(src), CP.support(tgt)
    if sS is None or sT is None or sT[0] < sS[0] or sT[1] > sS[1]:
        return None
    xs = np.linspace(sT[0], sT[1], 20001)
    ps = G.density_x1(src, xs)
    if np.any(ps <= 0):
        return None
    wmax = float(np.max(G.density_x1(tgt, xs) / ps)) * (1 + 1e-9)

    def w(x):
        p = G.density_x1(src, x)
        return np.where(p > 0, G.density_x1(tgt, x) / np.where(p > 0, p, 1.0), 0.0)
    return w, wmax


def oracle_best(b, Q):
    """Oracle max_a 2 a^T b - a^T Q a over the capped simplex: Clarabel conic solve, then projected-gradient
    polishing; the value is the best over {0, vertices, conic, polished} evaluated exactly in numpy."""
    import cvxpy as cp
    K = len(b)
    cands = [np.zeros(K)] + [np.eye(K)[i] for i in range(K)]
    ev = np.linalg.eigh(Q)
    F = (ev.eigenvectors * np.sqrt(np.clip(ev.eigenvalues, 0, None))).T     # F^T F = Q (PSD part)
    try:
        a = cp.Variable(K, nonneg=True)
        prob = cp.Problem(cp.Maximize(2 * b @ a - cp.sum_squares(F @ a)), [cp.sum(a) <= 1])
        prob.solve(solver=cp.CLARABEL)
        if a.value is not None and np.all(np.isfinite(a.value)):
            cands.append(np.asarray(a.value, float))
    except Exception:
        pass
    step = 1.0 / max(2 * float(ev.eigenvalues.max()), 1e-12)
    x = project_capped_simplex(cands[-1])
    for _ in range(200):
        x = project_capped_simplex(x + step * (2 * b - 2 * Q @ x))
    cands.append(x)
    best, arg = -np.inf, None
    for c in cands:
        c = project_capped_simplex(c)
        v = float(2 * b @ c - c @ Q @ c)
        if v > best:
            best, arg = v, c
    return best, arg


def pop_gain_M1(a):
    """Exact population Delta_T(a) for M1-type cells (x ~ U[0,1]^6, m - f = h = .2, s = 0), K = 4 dictionary:
    E d = (.2, -.1, 0, .12); E(2x-1) = 0, E(2x-1)^2 = 1/3; d_2 (x1) and d_3 (x2) independent."""
    h = 0.2
    Ed = np.array([0.2, -0.1, 0.0, 0.12])
    EDD = np.outer(Ed, Ed)
    EDD[2, 2] = 0.25 ** 2 / 3
    EDD[3, 3] = 0.12 ** 2 + 0.06 ** 2 / 3
    return float(2 * h * (Ed @ a) - a @ EDD @ a)


def _vec(name, out, kw, yV, DT, fT, mT, alpha=ALPHA, **extra):
    p = VC.prepare(alpha=alpha, **kw, **extra)
    res = VC.certify(p, yV)
    pen = res.get("penalties", np.zeros(4))
    out[name] = dict(d=int(res["decision"] == "UPDATE"), g=oracle_gain(DT, fT, mT, res["a"]), l=float(res["lcb"]),
                     geo=p.noise.kind, pb=float(pen[0]), pn=float(pen[3]), a=res["a"])
    return p, res


def one_rep(c, r, K, nV, m, rng, ov):
    cols = ov.get("cols")
    sigma = ov.get("sigma", SIGMA)
    XV = G.sample_X(c["source"], rng, nV)
    XT = G.sample_X(c["target"], rng, m)
    mV, mT = G.mean_source(c, XV, r), G.mean_target(c, XT, r)
    G.check_feasible(mV)
    G.check_feasible(mT)
    yV = G.labels(c, mV, rng)
    Kd = max(K, 4) if cols else K
    DV, DT = G.dictionary(XV, Kd), G.dictionary(XT, Kd)
    if cols:
        DV, DT = DV[:, cols], DT[:, cols]
    K = DV.shape[1]
    fV, fT = np.full(nV, G.BASE), np.full(m, G.BASE)
    R = float(np.linalg.norm(G.theta(c, r))) + 1e-12
    eS = float(c.get("declared_epsilon_S", 0.0))
    eT = float(c.get("declared_epsilon_T", 0.0))
    status = "KNOWN_VALID" if c.get("scope", "in_scope") == "in_scope" else "DECLARED_SENSITIVITY"
    kw = dict(PhiV=G.phi(XV, r), PhiT=G.phi(XT, r), fT=fT, candT=fT[:, None] + DT, m0V=fV, m0T=fT, R=R,
              eps_s=eS, eps_t=eT, sigma=sigma, lambda0=LAMBDA0, status=status)
    out = {}
    _vec("vec", out, kw, yV, DT, fT, mT, geometry=PRIMARY_GEOMETRY)
    _vec("vec_sel", out, kw, yV, DT, fT, mT, geometry="select")
    p3, r3 = _vec("vec_t3", out, kw, yV, DT, fT, mT, geometry="ball_t3")
    _vec("vec_colopt", out, kw, yV, DT, fT, mT, geometry=PRIMARY_GEOMETRY, weights="colopt")
    res = VC.certify_union(VC.prepare_union(alpha=ALPHA, **kw), yV)
    out["vec_union"] = dict(d=int(res["decision"] == "UPDATE"), g=oracle_gain(DT, fT, mT, res["a"]),
                            l=float(res["lcb"]), geo=res["geometry"], a=res["a"])
    if ov.get("population"):
        _, r_ = _vec("vec_pop", out, kw, yV, DT, fT, mT, alpha=0.04, delta=0.01, mode="population",
                  geometry=PRIMARY_GEOMETRY)
        out["vec_pop"]["popg"] = pop_gain_M1(r_["a"])
    key, l = CP.scalar_select(yV, fV, DV, ALPHA)
    out["scalar_V5"] = dict(d=int(key is not None), g=oracle_gain(DT, fT, mT, CP.a_from_key(key, K)), l=l)
    ri = ratio_info(c)
    if ri is not None:
        wfun, wmax = ri
        key, l = CP.scalar_select(yV, fV, DV, ALPHA, weights=wfun(XV[:, 0]), wmax=wmax)
        out["wltt"] = dict(d=int(key is not None), g=oracle_gain(DT, fT, mT, CP.a_from_key(key, K)), l=l)
    else:
        out["wltt"] = dict(d=0, g=0.0, l=0.0)
    edges, kap = _kappa_cache(c["source"], c["target"])
    bw = CP.binwise(yV, fV, DV, XV[:, 0], fT, DT, XT[:, 0], ALPHA, edges, kap, ("sharp", "gruss"))
    for pen, (patch, nb) in bw.items():
        out[f"saber_{pen}"] = dict(d=int(nb > 0), g=CP.gain_of_patch(patch, fT, mT), l=float(nb))
    XT2 = G.sample_X(c["target"], rng, nV)                      # separate information (labelled target)
    yT2 = G.labels(c, G.mean_target(c, XT2, r), rng)
    DT2 = G.dictionary(XT2, Kd)
    if cols:
        DT2 = DT2[:, cols]
    key, l = CP.scalar_select(yT2, np.full(nV, G.BASE), DT2, ALPHA)
    out["direct_target"] = dict(d=int(key is not None), g=oracle_gain(DT, fT, mT, CP.a_from_key(key, K)), l=l)
    b = DT.T @ (mT - fT) / m
    Q = DT.T @ DT / m
    out["_oracle"], astar = oracle_best(b, (Q + Q.T) / 2)
    # T6 check for the two-sided ball certificate: on the joint event Delta_U(a_hat) >= Delta_U(a*) - 4 beta(a*) - eta,
    # eta = max(0, L(a*) - L(a_hat)) the realised optimisation gap (L(0) = 0 for the fallback).
    bh = VC.b_hat(p3, yV)
    eta = max(0.0, VC.lcb(p3, bh, astar) - (float(r3["lcb"]) if r3["decision"] == "UPDATE" else 0.0))
    out["_t6"] = (out["_oracle"] - 4.0 * float(VC.penalties(p3, astar).sum()) - eta, eta)
    return out


# ----------------------------------------------------------------------------------------------------- O1 (T11)
def o1_rep(c, r, K, m, rng, sigma=SIGMA):
    """Scheduled looks n_l = 64 * 2^l (l = 0..5) of ONE V stream, alpha_l = alpha 6 / (pi^2 (l+1)^2); fixed U.
    Stops at the first certified look. Returns (deployed, gain, labels used = n at stop, else the max budget)."""
    nmax = O1_LOOKS[-1]
    XV, XT = G.sample_X(c["source"], rng, nmax), G.sample_X(c["target"], rng, m)
    mV, mT = G.mean_source(c, XV, r), G.mean_target(c, XT, r)
    yV = G.labels(c, mV, rng)
    DT = G.dictionary(XT, K)
    fT = np.full(m, G.BASE)
    R = float(np.linalg.norm(G.theta(c, r))) + 1e-12
    PhiV, PhiT = G.phi(XV, r), G.phi(XT, r)
    for l, n in enumerate(O1_LOOKS):
        al = ALPHA * 6.0 / (math.pi ** 2 * (l + 1) ** 2)
        p = VC.prepare(PhiV[:n], PhiT, fT, fT[:, None] + DT, np.full(n, G.BASE), fT, R=R, sigma=sigma,
                       lambda0=LAMBDA0, alpha=al, status="KNOWN_VALID", geometry=PRIMARY_GEOMETRY)
        res = VC.certify(p, yV[:n])
        if res["decision"] == "UPDATE":
            return 1, oracle_gain(DT, fT, mT, res["a"]), n
    return 0, 0.0, nmax


# ----------------------------------------------------------------------------------------------------- J1 (T15)
def j1_rep(J, h, n, null, rng):
    """T15 generator: J equal-mass bins, n/J source labels per bin, Y ~ Ber(.5 + h_true), h_true = 0 (null) or h;
    base .5, fixed candidate .5 + h. Local: per-bin betting LCB at alpha/J on its own labels. Pooled scalar:
    one betting LCB at alpha on all labels (shared intercept). VECTOR: r = 1, phi = 1, K = 1, d = h, R = |h_true|."""
    nb = n // J
    ht = 0.0 if null else h
    N = nb * J
    y = rng.binomial(1, 0.5 + ht, N).astype(float)
    z = 2 * h * (y - 0.5) - h * h
    B = h + h * h                                   # |y - .5| = .5 => |z| <= h + h^2
    Lb = CP.screened_lower([z[j * nb:(j + 1) * nb] for j in range(J)], np.full(J, B), ALPHA / J)
    local_mass = float(np.mean(Lb > 0))
    pooled = int(CP.screened_lower([z], np.array([B]), ALPHA)[0] > 0)
    m = 2000
    f = np.full(m, 0.5)
    p = VC.prepare(np.ones((N, 1)), np.ones((m, 1)), f, (f + h)[:, None], np.full(N, 0.5), f,
                   R=abs(ht) + 1e-12, sigma=SIGMA, lambda0=LAMBDA0, alpha=ALPHA, status="KNOWN_VALID",
                   geometry=PRIMARY_GEOMETRY)
    vec = int(VC.certify(p, y)["decision"] == "UPDATE")
    return local_mass, pooled, vec


def j1_bound(J, h, n):
    """T15 upper bound on the expected active target mass of local per-bin certification."""
    return min(1.0, ALPHA / J + math.sqrt(2 * (n / J) * h * h))


# ----------------------------------------------------------------------------------------------------- E2E
def _design(X, cols):
    u = 2 * X - 1
    return np.column_stack([np.ones(len(X))] + [u[:, j] for j in cols])


def e2e_rep(c, r, nV, m, rng):
    """Learned dictionary from an independent source split H (n_H = 500 labels): least-squares residual fits on
    (1), (1,u1), (1,u2), (1,u1,u2,u6), clipped to valid predictions. Then primary VECTOR on V. Reports realised
    gain, oracle best mixture over the learned and over the fixed dictionaries (oracle-vs-learned regret)."""
    XH = G.sample_X(c["source"], rng, E2E_NH)
    yH = G.labels(c, G.mean_source(c, XH, r), rng)
    coefs = [np.linalg.lstsq(_design(XH, cl), yH - G.BASE, rcond=None)[0] for cl in E2E_COLS]
    XV, XT = G.sample_X(c["source"], rng, nV), G.sample_X(c["target"], rng, m)
    mV, mT = G.mean_source(c, XV, r), G.mean_target(c, XT, r)
    yV = G.labels(c, mV, rng)
    DT = np.column_stack([np.clip(_design(XT, cl) @ cf, -G.BASE, 1 - G.BASE) for cf, cl in zip(coefs, E2E_COLS)])
    fT = np.full(m, G.BASE)
    R = float(np.linalg.norm(G.theta(c, r))) + 1e-12
    p = VC.prepare(G.phi(XV, r), G.phi(XT, r), fT, fT[:, None] + DT, np.full(nV, G.BASE), fT, R=R, sigma=SIGMA,
                   lambda0=LAMBDA0, alpha=ALPHA, status="KNOWN_VALID", geometry=PRIMARY_GEOMETRY)
    res = VC.certify(p, yV)
    b, Q = DT.T @ (mT - fT) / m, DT.T @ DT / m
    DF = G.dictionary(XT, 4)
    bF, QF = DF.T @ (mT - fT) / m, DF.T @ DF / m
    return (int(res["decision"] == "UPDATE"), oracle_gain(DT, fT, mT, res["a"]), oracle_best(b, (Q + Q.T) / 2)[0],
            oracle_best(bF, (QF + QF.T) / 2)[0])


# ----------------------------------------------------------------------------------------------------- units
def _blocks(reps):
    nb = max(1, math.ceil(reps / BLOCK))
    return [(b, min(BLOCK, reps - b * BLOCK)) for b in range(nb)]


def units(level):
    out = []
    R = REPS[level]
    for tid, vid, cell, ov in variants():
        c, r, K = cell_params(cell, ov)
        kind = kind_of(c)
        m = ov.get("m", G.MATRIX["common"]["m"])
        for nV in NV:
            for b, nr in _blocks(R[kind]):
                out.append(dict(fam="core", test_id=tid, variant=vid, cell=cell, ov=ov, kind=kind, nV=nV, m=m,
                                block=b, reps=nr, level=level, unit_id=f"core|{vid}|n{nV}|b{b}",
                                cost=nr * (0.15 + 0.02 * K + (nV + m) / 2e4)))
    for cell, kind in (("N1", "null"), ("M1", "alt")):
        for b, nr in _blocks(R[kind]):
            out.append(dict(fam="o1", test_id="V2-20", variant=f"O1_{cell}", cell=cell, kind=kind, block=b,
                            reps=nr, level=level, unit_id=f"o1|{cell}|b{b}", cost=nr * 0.3))
    for J in J1_J:
        for h in J1_H:
            for n in J1_N:
                for kind in ("null", "alt"):
                    for b, nr in _blocks(R[kind]):
                        out.append(dict(fam="j1", test_id="V2-18", variant=f"J1_J{J}_h{h}_n{n}_{kind}", J=J, h=h,
                                        n=n, kind=kind, block=b, reps=nr, level=level,
                                        unit_id=f"j1|J{J}|h{h}|n{n}|{kind}|b{b}", cost=nr * (0.02 + n / 1e5)))
    for cell in ("M1", "M2", "M3", "M4", "H1"):
        for nV in E2E_NV:
            for b, nr in _blocks(R["alt"]):
                out.append(dict(fam="e2e", test_id="V2-21", variant=f"E2E_{cell}", cell=cell, kind="alt", nV=nV,
                                m=2000, block=b, reps=nr, level=level, unit_id=f"e2e|{cell}|n{nV}|b{b}",
                                cost=nr * 0.06))
    return out


def _r7(x):
    return [round(float(v), 7) for v in x]


def unit(u):
    t0 = time.time()
    fam = u["fam"]
    seeds = [u["block"] * BLOCK + i for i in range(u["reps"])]
    if fam == "core":
        c, r, K = cell_params(u["cell"], u["ov"])
        cols = {k: {"d": [], "g": [], "l": []} for k in METHODS}
        ex = {"oracle": [], "geo_sel": [], "geo_union": [], "pb": [], "pn": [], "popg": [], "a": [], "t6": [],
              "eta": []}
        for i in seeds:
            o = one_rep(c, r, K, u["nV"], u["m"], make_rng("W2", u["variant"], u["nV"], u["m"], i, u["level"]),
                        u["ov"])
            for k in METHODS:
                if k in o:
                    for f in ("d", "g", "l"):
                        cols[k][f].append(o[k][f])
            ex["oracle"].append(o["_oracle"])
            ex["t6"].append(o["_t6"][0])
            ex["eta"].append(o["_t6"][1])
            ex["geo_sel"].append(o["vec_sel"]["geo"])
            ex["geo_union"].append(o["vec_union"]["geo"])
            ex["pb"].append(o["vec"]["pb"])
            ex["pn"].append(o["vec"]["pn"])
            ex["a"].append(_r7(o["vec"]["a"]))
            if "vec_pop" in o:
                ex["popg"].append(o["vec_pop"]["popg"])
        res = {k: {f: (v if f == "d" else _r7(v)) for f, v in d.items()} for k, d in cols.items() if d["d"]}
        out = dict(methods=res, oracle=_r7(ex["oracle"]), t6_bound=_r7(ex["t6"]), t6_eta=_r7(ex["eta"]), geo_sel=ex["geo_sel"], geo_union=ex["geo_union"],
                   pen_bias=_r7(ex["pb"]), pen_noise=_r7(ex["pn"]), a=ex["a"], r=r, K=len(ex["a"][0]),
                   wltt_applicable=int(ratio_info(c) is not None), scope=c.get("scope", "in_scope"),
                   cell_type=c["type"])
        if ex["popg"]:
            out["popg"] = _r7(ex["popg"])
    elif fam == "o1":
        c, r, K = cell_params(u["cell"], {})
        d, g, n = zip(*[o1_rep(c, r, K, 2000, make_rng("W2", "O1", u["cell"], i, u["level"])) for i in seeds])
        out = dict(d=list(d), g=_r7(g), n_used=list(n))
    elif fam == "j1":
        lm, pl, vc = zip(*[j1_rep(u["J"], u["h"], u["n"], u["kind"] == "null",
                                  make_rng("W2", "J1", u["J"], u["h"], u["n"], u["kind"], i, u["level"]))
                           for i in seeds])
        out = dict(local_mass=_r7(lm), pooled=list(pl), vec=list(vc), bound=j1_bound(u["J"], u["h"], u["n"]))
    elif fam == "e2e":
        c, r, K = cell_params(u["cell"], {})
        d, g, ol, of = zip(*[e2e_rep(c, r, u["nV"], u["m"], make_rng("W2", "E2E", u["cell"], u["nV"], i, u["level"]))
                             for i in seeds])
        out = dict(d=list(d), g=_r7(g), oracle_learned=_r7(ol), oracle_fixed=_r7(of))
    else:
        raise ValueError(fam)
    out["elapsed_s"] = round(time.time() - t0, 3)
    return out
