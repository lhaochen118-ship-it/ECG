"""Track S synthetic shift simulator (S0-05, S1-01..S1-10).

Covariate = (bin j, within-bin position u ~ U(0,1) under the source). Paired gain D in [-1, 1] (B_S = 1) is
two-point with conditional mean m_j(u). Source bin probs p, target bin probs q (piecewise-constant ratio
w_j = q_j / p_j), except the registered out-of-theorem stresses:
  * within_bin (S1-08): in the last bin the target within-bin density is 2u and m(u) decreases in u;
  * concept (S1-09): target conditional mean in the last bin is lower by `concept_drop` (P_T(Y|X) != P_S(Y|X)).
target_gain is the TRUE target-risk gain E_T[D] (null if <= gamma).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from research_v5.common.core import hash_array
from research_v5.common.eproc import first_crossing
from research_v5.track_s.ratio_set import (UncertifiableSupport, build_hist_ratio_set, check_error_budget,
                                           robust_lower_gain, robust_z)

A_BAD = 0.3          # mean gain -A_BAD in the high-ratio bin (patch hurts where the target concentrates)
KAPPA = 0.6          # within-bin slope of m(u) in the last bin (S1-08)


@dataclass
class ShiftDesign:
    p: np.ndarray
    q: np.ndarray
    m: np.ndarray            # source conditional mean per bin (bin-average)
    target_gain: float
    within_bin: bool = False
    concept_drop: float = 0.0
    noise_scale: float | None = None   # None: D two-point {-1,+1}; s: D = m + s*Rademacher (amendment A1, low-noise)

    @staticmethod
    def make(J, ratio, target_gain, q_last=0.3, within_bin=False, concept_drop=0.0, p_last=None,
             noise_scale=None):
        if ratio == 1.0 and p_last is None:
            p = np.full(J, 1.0 / J)
            q = p.copy()
        else:
            s = q_last / ratio if p_last is None else p_last
            p = np.r_[np.full(J - 1, (1 - s) / (J - 1)), s]
            ql = q_last if p_last is None else min(q_last, ratio * p_last)
            q = np.r_[np.full(J - 1, (1 - ql) / (J - 1)), ql]
        qJ = q[-1]
        # target-side mean in last bin (what the TRUE target gain uses)
        m_last_src = -A_BAD
        m_last_tgt = m_last_src - (KAPPA / 3.0 if within_bin else 0.0) - concept_drop
        b = (target_gain - qJ * m_last_tgt) / (1 - qJ)
        if abs(b) > 1 or abs(m_last_tgt) > 1:
            raise ValueError("infeasible design")
        m = np.r_[np.full(J - 1, b), m_last_src]
        if noise_scale is not None and (np.max(np.abs(m)) + noise_scale > 1 + 1e-12 or within_bin):
            raise ValueError("low-noise design needs |m| + s <= 1 (B_S = 1) and no within-bin variation")
        return ShiftDesign(p, q, m, float(target_gain), within_bin, concept_drop, noise_scale)

    @property
    def w_true(self):
        return self.q / self.p

    @property
    def source_gain(self):
        return float(np.dot(self.p, self.m))

    def mean_D(self, bins, u, target=False):
        J = len(self.p)
        mu = self.m[bins].copy()
        last = bins == J - 1
        if self.within_bin:
            mu[last] = self.m[-1] - KAPPA * 2 * (u[last] - 0.5)       # source average over u~U(0,1) is m[-1]
        if target and self.concept_drop:
            mu[last] -= self.concept_drop
        return np.clip(mu, -1, 1)


def _draw_D(rng, mu, noise_scale=None):
    if noise_scale is None:
        return np.where(rng.uniform(size=len(mu)) < (1 + mu) / 2, 1.0, -1.0)
    return mu + noise_scale * np.where(rng.uniform(size=len(mu)) < 0.5, 1.0, -1.0)


def replicate(des: ShiftDesign, rng, n_U, n_V, n_T, alpha=0.025, delta=0.025, gamma=0.0, keep_W=False,
              mutate_V_labels=False, comparator_alpha=0.05):
    check_error_budget(alpha, delta, comparator_alpha)
    J = len(des.p)
    # 1) independent unlabeled samples -> ratio set (never touches V)
    src = rng.multinomial(n_U, des.p)
    tgt = rng.multinomial(n_U, des.q)
    out = dict(J=J, n_U=n_U, n_V=n_V, n_T=n_T, target_gain_true=des.target_gain, source_gain_true=des.source_gain,
               min_src_count=int(src.min()))
    # 2) labelled source V
    vb = rng.choice(J, size=n_V, p=des.p)
    vu = rng.uniform(size=n_V)
    D = _draw_D(rng, des.mean_D(vb, vu), des.noise_scale)
    if mutate_V_labels:
        D = -D[::-1]
    # robust
    try:
        rs = build_hist_ratio_set(src, tgt, delta)
        wt = des.w_true
        out["covered"] = bool(np.all(rs.w_lo <= wt) and np.all(wt <= rs.w_hi))
        out["w_max"] = rs.w_max
        if keep_W:
            out["W_hash"] = hash_array(np.r_[rs.w_lo, rs.w_hi])
        z = robust_z(robust_lower_gain(D, vb, rs), gamma, 1.0, rs.w_max)
        c, n_used, lw = first_crossing(z[None, :], alpha)
        out.update(robust_status="CERTIFIED" if c[0] else "NOT_CERTIFIED", robust_cert=bool(c[0]),
                   robust_n_used=int(n_used[0]), robust_mean_Dlower=float(np.mean(z) * rs.w_max + gamma))
    except UncertifiableSupport:
        out.update(robust_status="ABSTAIN_UNBOUNDED_RATIO", robust_cert=False, covered=None, w_max=None,
                   robust_n_used=0, W_hash=None if keep_W else None)
    # comparators at equal total error budget alpha + delta (= comparator_alpha)
    out["unweighted_cert"] = bool(first_crossing(np.maximum(D, -1)[None, :], comparator_alpha)[0][0])
    if np.all(src > 0):
        wh = (tgt / tgt.sum()) / (src / src.sum())
        zp = (wh[vb] * D) / wh.max()
        out["plugin_cert"] = bool(first_crossing(zp[None, :], comparator_alpha)[0][0])
    else:
        out["plugin_cert"] = None                                    # plug-in undefined -> abstain
    wt = des.w_true
    zo = (wt[vb] * D) / wt.max()
    out["oracle_cert"] = bool(first_crossing(zo[None, :], comparator_alpha)[0][0])
    # 3) sealed target test, opened only after all certificate decisions above are fixed
    tb = rng.choice(J, size=n_T, p=des.q)
    if des.within_bin:
        tu = rng.uniform(size=n_T)
        last = tb == J - 1
        tu[last] = np.sqrt(rng.uniform(size=int(last.sum())))        # target within-bin density 2u
    else:
        tu = rng.uniform(size=n_T)
    DT = _draw_D(rng, des.mean_D(tb, tu, target=True), des.noise_scale)
    out["target_test_gain"] = float(DT.mean())
    return out
