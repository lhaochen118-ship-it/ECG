"""Matched comparators on the SAME clipped squared-loss contrast, same alpha (spec §9). All use betting lower CSs
(research_v6 lower_cs_batch, WSR-type, |Z| <= B) with Bonferroni over every (bin, candidate, scale) stream.
Contrast for a fixed patch t d_k:  z = (y-f)^2 - (y-f-t d_k)^2 = 2 t d_k (y-f) - t^2 d_k^2,  |z| <= 2t|d_k| + t^2 d_k^2.
Information each comparator uses is recorded in INFO (never compared to VECTOR as if identical).
"""
from __future__ import annotations

import numpy as np

from research_v6.common.betting_cs import LAMBDAS, _log_e, lower_cs_batch

SCALES = (0.25, 0.5, 1.0)
INFO = {
    "scalar_V5": "source labels only; valid only without any shift (P_S = P_T)",
    "wltt": "known density ratio w = dP_T/dP_S (bounded, overlap required); weighted LTT on the contrast",
    "saber_sharp": "known within-bin ratio oscillation kappa_j; sharp TV penalty 2 B TV(kappa); binwise patch",
    "saber_gruss": "same as saber_sharp with V6 Gruss penalty B (kappa-1)/2",
    "local_bins": "binwise without shift penalty (valid only when within-bin ratio is constant)",
    "direct_target": "SEPARATE INFORMATION: n labelled target points; scalar certificate on target contrast",
}


def screened_lower(streams, B, alpha):
    """Exactly the decision-relevant part of lower_cs_batch, faster. log E(theta) is decreasing in theta, so a
    stream whose log E(0) < log(1/alpha) has a lower bound < 0 and can never be selected (every comparator acts only
    on L > 0): it is reported as -B without bisection. Surviving streams are inverted by the frozen V6
    lower_cs_batch, grouped by length (no padding). Equivalence with the unscreened call (same selected stream and
    deploy decision) is test A0-26b in W1."""
    S = len(streams)
    B = np.asarray(B, float).reshape(S)
    alpha = np.full(S, float(alpha)) if np.ndim(alpha) == 0 else np.asarray(alpha, float).reshape(S)
    out = np.where(B > 0, -B, 0.0)
    lam = np.asarray(LAMBDAS, float)
    logpi = np.full(len(lam), -np.log(len(lam)))
    groups = {}
    for i, d in enumerate(streams):
        if B[i] > 0 and len(d) > 0:
            groups.setdefault(len(d), []).append(i)
    for n, idx in groups.items():
        D = np.vstack([np.asarray(streams[i], float) for i in idx])
        Bi = B[idx]
        tol = 1e-10 + 1e-9 * np.maximum(1.0, Bi)
        if not np.all(np.isfinite(D)) or np.any(D.min(1) < -Bi - tol) or np.any(D.max(1) > Bi + tol):
            raise ValueError("observed D violates [-B,B]")
        D = np.clip(D, -Bi[:, None], Bi[:, None])
        le0 = _log_e(D, np.ones(D.shape, bool), Bi, np.zeros(len(idx)), lam, logpi)
        keep = [i for i, v, a in zip(idx, le0, alpha[idx]) if v >= np.log(1.0 / a)]
        if keep:
            out[keep] = lower_cs_batch([streams[i] for i in keep], B[keep], alpha[keep])
    return out


def _zb(y, f, d, t):
    z = 2 * t * d * (y - f) - (t * d) ** 2
    B = float(np.max(2 * t * np.abs(d) + (t * d) ** 2)) if len(d) else 0.0
    return z, B


def scalar_select(y, f, DV, alpha, weights=None, wmax=1.0):
    """Max-LCB over (k, t) with Bonferroni alpha/(K*T); optional known importance weights (weighted LTT)."""
    K = DV.shape[1]
    streams, Bs, keys = [], [], []
    for k in range(K):
        for t in SCALES:
            z, B = _zb(y, f, DV[:, k], t)
            if weights is not None:
                z, B = weights * z, wmax * B
            streams.append(z)
            Bs.append(B)
            keys.append((k, t))
    if not streams or len(y) == 0:
        return None, 0.0
    L = screened_lower(streams, np.array(Bs), alpha / len(streams))
    j = int(np.argmax(L))
    if L[j] <= 0:
        return None, 0.0
    return keys[j], float(L[j])


def a_from_key(key, K):
    a = np.zeros(K)
    if key is not None:
        a[key[0]] = key[1]
    return a


def support(spec):
    """Known support interval of the x1 marginal (None for a point mass)."""
    if spec.startswith("x1="):
        return None
    if spec.startswith("uniform[") and spec != "uniform[0,1]":
        lo, hi = (float(v) for v in spec[len("uniform["):-1].split(","))
        return lo, hi
    return 0.0, 1.0


def kappa_bins(src, tgt, density, J, grid=2001):
    """Comparator-favourable bins: J equal-width bins on the KNOWN support overlap [lo, hi] of the two x1 marginals
    (so no bin straddles a support edge). kappa_j = sup r / inf r of r = p_T/p_S over the open bin (inf if the
    ratio vanishes or the source density vanishes where the target has mass). Target points outside the overlap
    cannot be certified by any source-only binwise method and get no patch. Returns (edges, kappa) or (None, None)
    when the supports do not overlap."""
    sS, sT = support(src), support(tgt)
    if sS is None or sT is None:
        return None, None
    lo, hi = max(sS[0], sT[0]), min(sS[1], sT[1])
    if hi <= lo:
        return None, None
    edges = np.linspace(lo, hi, J + 1)
    kap = np.empty(J)
    for j in range(J):
        x = np.linspace(edges[j], edges[j + 1], grid)[1:-1]
        ps, pt = density(src, x), density(tgt, x)
        if np.any(ps <= 0) or np.any(pt <= 0):
            kap[j] = np.inf
            continue
        rr = pt / ps
        kap[j] = rr.max() / rr.min()
    return edges, kap


def _bin(x, edges):
    J = len(edges) - 1
    inside = (x >= edges[0]) & (x <= edges[-1])
    b = np.clip(np.searchsorted(edges, x, side="right") - 1, 0, J - 1)
    return np.where(inside, b, -1)


def binwise(yV, fV, DV, x1V, fT, DT, x1T, alpha, edges, kappa, penalty):
    """SABER-style local patch: per bin choose (k,t) with max LCB - shift penalty > 0. Returns per-target-point patch
    (m,) and number of active bins. penalty in {'sharp','gruss','none'} or a tuple of them (then a dict
    penalty -> (patch, n_active); the betting LCBs are computed once and shared). Bonferroni over all J*K*T streams."""
    pens = penalty if isinstance(penalty, tuple) else (penalty,)
    res = _binwise(yV, fV, DV, x1V, fT, DT, x1T, alpha, edges, kappa, pens)
    return res if isinstance(penalty, tuple) else res[penalty]


def _binwise(yV, fV, DV, x1V, fT, DT, x1T, alpha, edges, kappa, pens):
    if edges is None:
        return {p: (np.zeros(len(fT)), 0) for p in pens}
    J = len(edges) - 1
    K = DV.shape[1]
    binV, binT = _bin(x1V, edges), _bin(x1T, edges)
    streams, Bs, keys = [], [], []
    for j in range(J):
        if not np.isfinite(kappa[j]):
            continue
        idx = binV == j
        if idx.sum() == 0:
            continue
        for k in range(K):
            for t in SCALES:
                z, B = _zb(yV[idx], fV[idx], DV[idx, k], t)
                streams.append(z)
                Bs.append(B)
                keys.append((j, k, t))
    if not streams:
        return {p: (np.zeros(len(fT)), 0) for p in pens}
    Bs = np.array(Bs)
    L = screened_lower(streams, Bs, alpha / (J * K * len(SCALES)))
    out = {}
    for penalty in pens:
        best = {}
        for (j, k, t), l, B in zip(keys, L, Bs):
            kj = kappa[j]
            if penalty == "sharp":
                s = np.sqrt(kj)
                pen = 2 * B * (s - 1) / (s + 1)
            elif penalty == "gruss":
                pen = B * (kj - 1) / 2
            elif penalty == "none":
                pen = 0.0
            else:
                raise ValueError(penalty)
            v = l - pen
            if v > 0 and v > best.get(j, (0, None))[0]:
                best[j] = (v, (k, t))
        patch = np.zeros(len(fT))
        for j, (_, (k, t)) in best.items():
            sel = binT == j
            patch[sel] = t * DT[sel, k]
        out[penalty] = (patch, len(best))
    return out


def gain_of_patch(patch, fT, mT):
    return float(np.mean(2 * patch * (mT - fT) - patch ** 2))
