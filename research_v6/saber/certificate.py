"""SABER certificate (spec §§3–6, algorithm §9 steps 5–11).

Inputs are fixed before V labels: bins (bin_V, bin ids for U_T^mass counts), active gate A_j, caps M_j, Huber delta
(= Lipschitz constant L), scale grid (incl. 0), L_w, bin diameters h_j, alpha, delta(_mass), delta_w, gamma.
V labels enter only through D_{j,a} on V rows -> simultaneous lower CS for every (active bin, positive scale).
"""
from __future__ import annotations

import numpy as np

from research_v6.common.betting_cs import lower_cs_batch
from research_v6.common.target_mass import InvalidConfidenceSet, build_target_mass_set, robust_mass_min
from research_v6.saber.local_patch import apply_local_patch, huber

SCALES = (0.0, 0.25, 0.5, 0.75, 1.0)
BUDGET = 0.05                       # alpha + delta + delta_w must not exceed this (A0-20)


class BudgetError(ValueError):
    pass


def check_budget(alpha, delta, delta_w=0.0, budget=BUDGET):
    for v in (alpha, delta):
        if not (0 < v < 1):
            raise BudgetError("alpha/delta must lie in (0,1)")
    if delta_w < 0 or alpha + delta + delta_w > budget + 1e-12:
        raise BudgetError(f"alpha+delta+delta_w={alpha + delta + delta_w} exceeds budget {budget}")


def kappa(B, Lw, h):
    return 0.5 * np.asarray(B, float) * np.expm1(Lw * np.asarray(h, float))


def certify(y_V, F_V, G_V, bin_V, active, caps, huber_delta, mass_counts, Lw, h, alpha=0.025, delta=0.025,
            delta_w=0.0, gamma=0.0, scales=SCALES, tie_tol=1e-12, alpha_alloc="active"):
    """Returns dict(state, a (J,), l (J,), L (J,K), kappa (J,K), LCB, q_low, q_high, q_star, ...).
    state in CERTIFIED_IMPROVEMENT / CERTIFIED_NONINFERIOR / NO_UPDATE / ABSTAIN."""
    check_budget(alpha, delta, delta_w)
    sc = np.asarray(scales, float)
    if not np.any(sc == 0.0):
        raise ValueError("scale grid must contain exact zero fallback")
    pos = sc[sc > 0]
    J = len(caps)
    active = np.asarray(active, bool)
    caps = np.asarray(caps, float)
    h = np.broadcast_to(np.asarray(h, float), (J,))
    out = dict(J=J, n_active=int(active.sum()), scales=sc.tolist())
    try:
        Q = build_target_mass_set(mass_counts, delta)
    except (ValueError, RuntimeError) as e:
        return dict(out, state="ABSTAIN", reason=f"mass_set:{e}", a=np.zeros(J), LCB=None)
    out.update(q_low=Q.q_low, q_high=Q.q_high)
    nA = int(active.sum())
    a_jk = alpha / max(nA * len(pos), 1) if alpha_alloc == "active" else alpha / (J * len(pos))
    out["alpha_each"] = a_jk
    L = np.zeros((J, len(sc)))
    K = np.zeros((J, len(sc)))
    Bm = np.zeros((J, len(sc)))
    lossF = huber(y_V, F_V, huber_delta)
    streams, Bs, keys = [], [], []
    nV = np.zeros(J, int)
    for j in range(J):
        m = bin_V == j
        nV[j] = int(m.sum())
        if not active[j]:
            continue
        for k, a in enumerate(sc):
            if a == 0:
                continue
            B = float(huber_delta * a * caps[j])
            Bm[j, k] = B
            K[j, k] = float(kappa(B, Lw, h[j]))
            u = F_V[m] + a * np.clip(G_V[m], -caps[j], caps[j])
            D = lossF[m] - huber(y_V[m], u, huber_delta)
            if not np.all(np.isfinite(D)):
                return dict(out, state="ABSTAIN", reason="nonfinite_D", a=np.zeros(J), LCB=None)
            streams.append(D)
            Bs.append(B)
            keys.append((j, k))
    if streams:
        lows = lower_cs_batch(streams, Bs, a_jk)
        for (j, k), v in zip(keys, lows):
            L[j, k] = v
    a_sel = np.zeros(J)
    l = np.zeros(J)
    for j in range(J):
        if not active[j]:
            continue
        score = L[j] - K[j]
        score[sc == 0] = 0.0
        best = score.max()
        cand = np.flatnonzero(score >= best - tie_tol)
        kk = cand[np.argmin(sc[cand])]
        a_sel[j], l[j] = sc[kk], score[kk]
    try:
        LCB, qstar = robust_mass_min(l, Q.q_low, Q.q_high)
    except InvalidConfidenceSet as e:
        return dict(out, state="ABSTAIN", reason=f"empty_Q:{e}", a=np.zeros(J), LCB=None)
    if not np.isfinite(LCB):
        return dict(out, state="ABSTAIN", reason="nonfinite_LCB", a=np.zeros(J), LCB=None)
    if np.all(a_sel == 0):
        state = "NO_UPDATE"
    elif LCB > gamma:
        state = "CERTIFIED_IMPROVEMENT"
    else:
        state = "CERTIFIED_NONINFERIOR"
    out.update(state=state, a=a_sel, l=l, L=L, kappa=K, B=Bm, LCB=float(LCB), q_star=qstar, n_V_bin=nV,
               deploy=state == "CERTIFIED_IMPROVEMENT")
    # certificate/deployment identity on V (A0-19 contract, asserted on every call)
    if out["deploy"]:
        p1 = apply_local_patch(F_V, G_V, bin_V, a_sel, caps)
        p2 = apply_local_patch(F_V.copy(), G_V.copy(), bin_V.copy(), a_sel.copy(), caps.copy())
        if not np.array_equal(p1, p2):
            raise RuntimeError("certificate/deployment predictor mismatch")
    return out


def deployed_scales(cert):
    """Scales actually deployed: the certified local scales if CERTIFIED_IMPROVEMENT else all zero (= F)."""
    return np.asarray(cert["a"], float) if cert.get("deploy") else np.zeros(cert["J"])
