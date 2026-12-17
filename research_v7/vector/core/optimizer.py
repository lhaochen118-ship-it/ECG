"""Proposal generator for max_a L(a) over the capped simplex (concave program; spec 3.3).

Exact conic solve with cvxpy/Clarabel on a DPP-parametrised problem compiled once per shape signature and reused
(the K x K factorisations make the size independent of n and m when eps_S = eps_T = 0). Extra proposals: a = 0,
vertices, centroid and the T13 closed-form ray optimum along each of them and along the conic solution's direction.
Correctness never depends on the solver: certify() re-projects and recomputes the bound in numpy.
"""
from __future__ import annotations

import numpy as np

_CACHE = {}
DPP_MAX_ROWS = 256      # above this many eps rows a DPP Parameter costs O(rows^2) memory in cvxpy's parameter tensor
                        # (measured: 2 GB at m = 5000, OOM at 20000); constant data is O(rows K) and the same program


def _factor(X):
    """Upper-triangular F with F^T F = X^T X (QR; rank-deficient X handled exactly)."""
    if X.shape[0] == 0:
        return np.zeros((X.shape[1], X.shape[1]))
    return np.linalg.qr(X, mode="r")


def _problem(K, r, coord, pop, epsS_n, epsT_m):
    import cvxpy as cp
    epsS_n = epsS_n if epsS_n <= DPP_MAX_ROWS else -1   # large blocks are added per call (see conic_solve)
    epsT_m = epsT_m if epsT_m <= DPP_MAX_ROWS else -1
    key = (K, r, coord, pop, epsS_n, epsT_m)
    if key in _CACHE:
        return _CACHE[key]
    a = cp.Variable(K, nonneg=True)
    P = dict(b=cp.Parameter(K), RD=cp.Parameter((K, K)))
    obj = 2 * P["b"] @ a - cp.sum_squares(P["RD"] @ a)
    if r:
        P["Mr"] = cp.Parameter((r, K))
        obj -= 2 * cp.norm(P["Mr"] @ a, 2)
    if coord:
        P["lin"] = cp.Parameter(K, nonneg=True)
        obj -= 2 * P["lin"] @ a
    else:
        P["RW"] = cp.Parameter((K, K))
        obj -= 2 * cp.norm(P["RW"] @ a, 2)
    if 0 < epsS_n <= DPP_MAX_ROWS:
        P["ES"] = cp.Parameter((epsS_n, K))
        obj -= 2 * cp.norm(P["ES"] @ a, 1)
    if 0 < epsT_m <= DPP_MAX_ROWS:
        P["ET"] = cp.Parameter((epsT_m, K))
        obj -= 2 * cp.norm(P["ET"] @ a, 1)
    if pop:
        P["tb"], P["tq"] = cp.Parameter(nonneg=True), cp.Parameter(nonneg=True)
        obj -= 2 * P["tb"] * cp.sum(a) + P["tq"] * cp.square(cp.sum(a))
    prob = cp.Problem(cp.Maximize(obj), [cp.sum(a) <= 1])
    _CACHE[key] = (prob, a, P)
    return _CACHE[key]


def conic_solve(p, bh):
    import cvxpy as cp
    K = p.Q.shape[0]
    r = p.M.shape[0]
    coord = p.noise.kind == "coord"
    pop = p.mode == "population"
    epsS_n = p.W.shape[0] if p.eps_s > 0 else 0
    epsT_m = p.DT.shape[0] if p.eps_t > 0 else 0
    prob, a, P = _problem(K, r, coord, pop, epsS_n, epsT_m)
    P["b"].value = bh
    P["RD"].value = _factor(p.DT / np.sqrt(p.DT.shape[0]))
    if r:
        P["Mr"].value = p.R * p.M
    if coord:
        P["lin"].value = p.noise.c * p.noise.colnorm
    else:
        P["RW"].value = p.noise.c * _factor(p.W)
    big = []                                           # large eps blocks: same terms with constant data (not cached)
    if epsS_n:
        if "ES" in P:
            P["ES"].value = p.eps_s * p.W
        else:
            big.append(p.eps_s * p.W)
    if epsT_m:
        if "ET" in P:
            P["ET"].value = (p.eps_t / p.DT.shape[0]) * p.DT
        else:
            big.append((p.eps_t / p.DT.shape[0]) * p.DT)
    if pop:
        P["tb"].value, P["tq"].value = p.tb, p.tq
    if big:
        obj = prob.objective.args[0]
        for E in big:
            obj = obj - 2 * cp.norm(E @ a, 1)
        prob = cp.Problem(cp.Maximize(obj), prob.constraints)
    try:
        prob.solve(solver=cp.CLARABEL, warm_start=False)   # cvxpy default warm_start=True re-uses the Clarabel
                                                            # solver via update(): solutions then depend on solve history
    except Exception:                                  # solver failure => no conic proposal (fail closed upstream)
        return None
    if a.value is None or not np.all(np.isfinite(a.value)):
        return None
    return np.asarray(a.value, float)


def propose(p, bh, solver="cvx"):
    from .certificate import ray_optimum
    K = p.Q.shape[0]
    dirs = [np.eye(K)[i] for i in range(K)] + [np.full(K, 1.0 / K)]
    props = [np.zeros(K)]
    if solver == "cvx":
        x = conic_solve(p, bh)
        if x is not None:
            props.append(x)
            sx = np.maximum(x, 0).sum()
            if sx > 1e-12:
                dirs.append(np.maximum(x, 0) / sx)
    for v in dirs:
        t, _ = ray_optimum(p, bh, v)
        props.append(t * v)
    return props
