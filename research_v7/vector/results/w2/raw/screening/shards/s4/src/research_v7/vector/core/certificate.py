"""VECTOR certificate (spec §3, T2-T6, T13). prepare() never sees labels; certify() uses y_V only through b_hat.

L_U(a) = 2 a^T b_hat - a^T Q a - 2 beta(a),
beta(a) = R ||M a||_2 + eps_S ||W a||_1 + eps_T ||D_T a||_1 / m + noise(a),   M = C^T - Phi_V^T W,
population mode: L_T(a) = L_U(a) - 2 t_b ||a||_1 - t_Q ||a||_1^2   (T5, error alpha + delta).
The solver only PROPOSES a; the authoritative value is recomputed here with numpy from the projected a (spec 3.3).
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

import numpy as np

from .contrast import bounded01, check_a, finite, project_capped_simplex, target_moments
from .noise_ball import NoiseGeometry, exact_ray, select_geometry
from .weights import colopt_W, rank_bound, ridge_W

STATUSES = ("KNOWN_VALID", "DECLARED_SENSITIVITY", "INVALID_UNKNOWN")
NUM_TOL = 1e-8                                       # deploy tolerance on the normalised loss scale (spec 1.2)


def population_terms(K, m, delta):
    if not (int(K) == K and K >= 1 and int(m) == m and m >= 1 and np.isfinite(delta) and 0 < delta < 1):
        raise ValueError("bad population parameters")
    return np.sqrt(2 * np.log(4 * K / delta) / m), np.sqrt(2 * np.log(4 * K * K / delta) / m)


def _nonneg(x, name):
    if not (np.isfinite(x) and x >= 0):
        raise ValueError(f"invalid {name}")


@dataclass
class Prepared:
    W: np.ndarray
    M: np.ndarray
    Q: np.ndarray
    b0: np.ndarray
    DT: np.ndarray
    m0V: np.ndarray
    R: float
    eps_s: float
    eps_t: float
    sigma: float
    alpha: float
    delta: float
    mode: str
    status: str
    k_rank: int
    noise: NoiseGeometry
    tb: float = 0.0
    tq: float = 0.0
    info: dict = field(default_factory=dict)

    def digest(self):
        h = hashlib.sha256()
        for x in (self.W, self.M, self.Q, self.b0, self.m0V):
            h.update(np.ascontiguousarray(x).tobytes())
        h.update(repr((self.R, self.eps_s, self.eps_t, self.sigma, self.alpha, self.delta, self.mode, self.status,
                       self.k_rank, self.noise.kind, self.noise.c)).encode())
        return h.hexdigest()


def prepare(PhiV, PhiT, fT, candT, m0V, m0T, *, R, eps_s=0.0, eps_t=0.0, sigma=0.5, lambda0=1e-3, alpha=0.05,
            delta=0.0, mode="batch", status="DECLARED_SENSITIVITY", weights="ridge", geometry="select",
            feature_norm_tol=1e-10):
    """Feature-only preparation (no y_V, no y_T in the signature)."""
    PhiV, PhiT = finite(PhiV, "PhiV"), finite(PhiT, "PhiT")
    fT = bounded01(fT, "fT")
    candT = bounded01(candT, "candT")
    m0V, m0T = bounded01(m0V, "m0V"), bounded01(m0T, "m0T")
    if PhiV.ndim != 2 or PhiT.ndim != 2 or candT.ndim != 2 or fT.ndim != 1:
        raise ValueError("bad dimensionality")
    n, r = PhiV.shape
    m, K = candT.shape
    if n < 1 or m < 1 or K < 1 or PhiT.shape != (m, r) or m0V.shape != (n,) or m0T.shape != (m,) or fT.shape != (m,):
        raise ValueError("bad shapes")
    for v, nm in ((R, "R"), (eps_s, "eps_s"), (eps_t, "eps_t"), (sigma, "sigma")):
        _nonneg(v, nm)
    if status not in STATUSES:
        raise ValueError("unknown assumption status")
    if mode not in ("batch", "population"):
        raise ValueError("mode")
    if not (np.isfinite(alpha) and 0 < alpha < 1 and np.isfinite(delta) and 0 <= delta < 1 and alpha + delta <= 0.05 + 1e-12):
        raise ValueError("error budget")
    if (mode == "population") != (delta > 0):
        raise ValueError("delta > 0 iff population mode")
    if r and (np.linalg.norm(PhiV, axis=1).max() > 1 + feature_norm_tol or np.linalg.norm(PhiT, axis=1).max() > 1 + feature_norm_tol):
        raise ValueError("feature norm > 1")
    DT = candT - fT[:, None]
    Q, b0 = target_moments(DT, m0T, fT)
    C = DT.T @ PhiT / m                               # K x r
    k_rank = rank_bound(n, r, K)
    if weights == "ridge":
        W, A = ridge_W(PhiV, C, lambda0)
        rank1 = r == 1                                # structural (one feature column), never inferred numerically
        ray_ok = rank1 and exact_ray(W, A[0])
        if rank1:                                     # rebuild as an exact outer product (u v^T)
            W = np.outer(PhiV[:, 0], A[0])
    elif weights == "colopt":
        from .noise_ball import c_t3opt
        W, _ = colopt_W(PhiV, C, R, c_t3opt(alpha, sigma, k_rank))
        ray_ok = rank1 = False
    else:
        raise ValueError("weights")
    M = C.T - PhiV.T @ W if r else np.zeros((0, K))
    if geometry == "select":
        noise = select_geometry(W, alpha, sigma, k_rank, ray_ok, rank1=rank1)
    else:
        if geometry == "ray" and not ray_ok:
            raise ValueError("ray geometry requires an exact same-sign rank-one W")
        if geometry == "ray2" and not rank1:
            raise ValueError("ray2 geometry requires an exact rank-one W (r = 1)")
        noise = NoiseGeometry(geometry, W, alpha, sigma, k_rank)
    tb = tq = 0.0
    if mode == "population":
        tb, tq = population_terms(K, m, delta)
    p = Prepared(W=W, M=M, Q=Q, b0=b0, DT=DT, m0V=m0V, R=float(R), eps_s=float(eps_s), eps_t=float(eps_t),
                 sigma=float(sigma), alpha=float(alpha), delta=float(delta), mode=mode, status=status, k_rank=k_rank,
                 noise=noise, tb=float(tb), tq=float(tq),
                 info=dict(n=n, m=m, K=K, r=r, weights=weights, geometry=noise.kind, noise_c=noise.c,
                           ray_ok=bool(ray_ok), rank1=bool(rank1)))
    for x in (p.W, p.M, p.Q, p.b0, p.DT, p.m0V):
        x.flags.writeable = False
    return p


def b_hat(p, yV):
    yV = bounded01(yV, "yV")
    if yV.shape != p.m0V.shape:
        raise ValueError("label shape")
    return finite(p.b0 + p.W.T @ (yV - p.m0V), "b_hat")


def penalties(p, a):
    a = check_a(a, p.Q.shape[0])
    Wa = p.W @ a
    return np.array([p.R * np.linalg.norm(p.M @ a) if p.M.size else 0.0,
                     p.eps_s * np.abs(Wa).sum() if p.eps_s else 0.0,
                     p.eps_t * np.abs(p.DT @ a).mean() if p.eps_t else 0.0,
                     p.noise.value(a, Wa)])


def lcb(p, bh, a):
    a = check_a(a, p.Q.shape[0])
    s1 = a.sum()
    val = 2.0 * a @ bh - a @ p.Q @ a - 2.0 * penalties(p, a).sum()
    if p.mode == "population":
        val -= 2.0 * p.tb * s1 + p.tq * s1 * s1
    if not np.isfinite(val):
        raise ValueError("nonfinite bound")
    return float(val)


def ray_optimum(p, bh, v):
    """T13: best t in [0,1] along a = t v (v in simplex); returns (t, value)."""
    v = check_a(v, p.Q.shape[0])
    s = v @ bh - penalties(p, v).sum() - (p.tb * v.sum() if p.mode == "population" else 0.0)
    q = v @ p.Q @ v + (p.tq * v.sum() ** 2 if p.mode == "population" else 0.0)
    if q > 0:
        t = float(np.clip(s / q, 0.0, 1.0))
    else:
        t = 1.0 if s > 0 else 0.0
    return t, 2 * t * s - t * t * q


def certify(p, yV, gamma=0.0, tol=NUM_TOL, solver="cvx"):
    _nonneg(gamma, "gamma")
    _nonneg(tol, "tol")
    K = p.Q.shape[0]
    if p.status == "INVALID_UNKNOWN":
        return dict(a=np.zeros(K), lcb=0.0, status="ABSTAIN_ASSUMPTION", decision="NO_UPDATE")
    bh = b_hat(p, yV)
    from .optimizer import propose
    props = propose(p, bh, solver=solver)
    best, score = np.zeros(K), 0.0
    for x in props:
        a = project_capped_simplex(x)
        try:
            val = lcb(p, bh, a)
        except ValueError:
            continue
        if val > score:
            best, score = a, val
    out = dict(b_hat=bh, proposed_lcb=score, n_proposals=len(props))
    if score <= gamma + tol:
        out.update(a=np.zeros(K), lcb=0.0, status="NO_UPDATE", decision="NO_UPDATE")
        return out
    out.update(a=best, lcb=score, penalties=penalties(p, best), decision="UPDATE",
               status="CERTIFIED_KNOWN_MODEL" if p.status == "KNOWN_VALID" else "ASSUMPTION_CONDITIONAL")
    return out


def union_kinds(r, ray_ok):
    """Registered 'union' geometry set: two events, each at alpha/2, chosen from structure only (never labels).
    r == 1 (exact outer product): {ray (same-sign) or ray2, coord}; otherwise {ball_opt, coord}."""
    if r == 1:
        return ("ray" if ray_ok else "ray2", "coord")
    return ("ball_opt", "coord")


def prepare_union(PhiV, PhiT, fT, candT, m0V, m0T, *, alpha=0.05, **kw):
    """Union-bound geometry (A.1'): prepare one certificate per geometry at alpha/G; on the intersection event
    (probability >= 1 - alpha) every bound holds, so the max over geometries of the max LCB is valid."""
    if kw.get("geometry", "select") != "select":
        raise ValueError("prepare_union fixes its own geometries")
    kw.pop("geometry", None)
    base = prepare(PhiV, PhiT, fT, candT, m0V, m0T, alpha=alpha, geometry="select", **kw)
    kinds = union_kinds(base.info["r"], base.info["ray_ok"])
    return [prepare(PhiV, PhiT, fT, candT, m0V, m0T, alpha=alpha / len(kinds), geometry=k, **kw) for k in kinds]


def certify_union(ps, yV, gamma=0.0, tol=NUM_TOL, solver="cvx"):
    best = None
    for p in ps:
        res = certify(p, yV, gamma=gamma, tol=tol, solver=solver)
        res["geometry"] = p.noise.kind
        if best is None or res["lcb"] > best["lcb"]:
            best = res
    return best
