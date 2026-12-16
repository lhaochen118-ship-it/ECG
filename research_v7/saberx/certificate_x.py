"""SABER-X certificate: the V6 SABER certificate with the Gruss penalty kappa replaced by the sharp Gamma-expectile
lower CS (Theorems X1/X2). Everything else (scale grid incl. 0, alpha/(n_active * n_pos), CP target-mass set, robust LP,
states, deploy rule, certificate/deployment identity) is the V6 contract.

Validity (T5-X): on the event E1 (all expectile CSs cover, prob >= 1-alpha) and E2 (q in Q, prob >= 1-delta), for every
active bin j with selected a_j > 0 and every target law whose within-bin (x,y) density ratio to the V law has
ess sup / ess inf <= Gamma_j: E_T[D_{j,a_j} | bin j] >= e_{Gamma_j} >= L_j = l_j (Theorem X1); inactive bins and a = 0 give
D = 0 exactly; so E_T[D] = sum_j q_j E_T[D|j] >= min_{q in Q} sum_j q_j l_j = LCB.  Gamma_j = exp(L_w h_j) contains the
V6 T1 class (x-only weights, L_w-Lipschitz log ratio on a bin of diameter h_j).
"""
from __future__ import annotations

import numpy as np

from research_v6.common.target_mass import InvalidConfidenceSet, build_target_mass_set, robust_mass_min
from research_v6.saber.certificate import SCALES, check_budget
from research_v6.saber.local_patch import huber
from research_v7.common.xcs import expectile_lower_cs_batch


def certify_x(y_V, F_V, G_V, bin_V, active, caps, huber_delta, mass_counts, Gamma_bins, alpha=0.025, delta=0.025,
              gamma=0.0, scales=SCALES, tie_tol=1e-12):
    check_budget(alpha, delta, 0.0)
    sc = np.asarray(scales, float)
    pos = sc[sc > 0]
    J = len(caps)
    active = np.asarray(active, bool)
    caps = np.asarray(caps, float)
    Gb = np.broadcast_to(np.asarray(Gamma_bins, float), (J,)).copy()
    out = dict(J=J, n_active=int(active.sum()))
    try:
        Q = build_target_mass_set(mass_counts, delta)
    except (ValueError, RuntimeError) as e:
        return dict(out, state="ABSTAIN", reason=f"mass_set:{e}", a=np.zeros(J), LCB=None, deploy=False)
    nA = int(active.sum())
    a_jk = alpha / max(nA * len(pos), 1)
    L = np.zeros((J, len(sc)))
    lossF = huber(y_V, F_V, huber_delta)
    streams, Bs, Gs, keys = [], [], [], []
    for j in range(J):
        if not active[j]:
            continue
        m = bin_V == j
        for k, a in enumerate(sc):
            if a == 0:
                continue
            u = F_V[m] + a * np.clip(G_V[m], -caps[j], caps[j])
            D = lossF[m] - huber(y_V[m], u, huber_delta)
            if not np.all(np.isfinite(D)):
                return dict(out, state="ABSTAIN", reason="nonfinite_D", a=np.zeros(J), LCB=None, deploy=False)
            streams.append(D)
            Bs.append(float(huber_delta * a * caps[j]))
            Gs.append(Gb[j] if np.isfinite(Gb[j]) else 1e12)
            keys.append((j, k))
    if streams:
        for (j, k), v in zip(keys, expectile_lower_cs_batch(streams, Bs, Gs, a_jk)):
            L[j, k] = v
    a_sel, l = np.zeros(J), np.zeros(J)
    for j in range(J):
        if not active[j]:
            continue
        score = L[j].copy()
        score[sc == 0] = 0.0
        best = score.max()
        cand = np.flatnonzero(score >= best - tie_tol)
        kk = cand[np.argmin(sc[cand])]
        a_sel[j], l[j] = sc[kk], score[kk]
    try:
        LCB, qstar = robust_mass_min(l, Q.q_low, Q.q_high)
    except InvalidConfidenceSet as e:
        return dict(out, state="ABSTAIN", reason=f"empty_Q:{e}", a=np.zeros(J), LCB=None, deploy=False)
    if np.all(a_sel == 0):
        state = "NO_UPDATE"
    elif LCB > gamma:
        state = "CERTIFIED_IMPROVEMENT"
    else:
        state = "CERTIFIED_NONINFERIOR"
    out.update(state=state, a=a_sel, l=l, L=L, LCB=float(LCB), q_low=Q.q_low, q_high=Q.q_high, alpha_each=a_jk,
               deploy=state == "CERTIFIED_IMPROVEMENT")
    return out


def gamma_star(y_V, F_V, G_V, bin_V, active, caps, huber_delta, mass_counts, grid, alpha=0.025, delta=0.025):
    """Breakdown radius: largest Gamma on the registered grid (same Gamma in every active bin) at which SABER-X is
    CERTIFIED_IMPROVEMENT, each grid point at alpha/|grid| (Bonferroni => simultaneous over the grid). 1.0 if none
    (Gamma=1 is itself a grid point: then Gamma* = 1 means 'certified only without shift'); 0.0 if not even Gamma=1."""
    best = 0.0
    for g in sorted(grid):
        c = certify_x(y_V, F_V, G_V, bin_V, active, caps, huber_delta, mass_counts, g, alpha=alpha / len(grid),
                      delta=delta)
        if c.get("deploy"):
            best = g
        else:
            break
    return best
