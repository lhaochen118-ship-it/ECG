"""Certified Model Menu (CMM, Theorem M1; research_v6/RESEARCH_DIRECTIONS_V7.md §2).

Candidates c_k are built WITHOUT V (H+S only). Each is deployed as a clipped residual vs the incumbent F:
c~_k = F + clip(c_k - F, +-M_k), M_k = .995 quantile of |c_k - F| on S rows (fixed before V labels).
D_k = huber(y, F) - huber(y, c~_k) in [-delta M_k, delta M_k] (T3). K lower CSs at alpha/K (Bonferroni) are simultaneous;
selecting argmax LCB among LCB > 0 is therefore safe whatever the selection rule (M1).

Variants (same alpha budget alpha/K per candidate):
  betting  : V6 mixture betting CS (PRIMARY; Gamma = 1)
  prpl     : predictable plug-in empirical-Bernstein CS (I-17)
  cv       : control variate (I-18): g_k(x) = huber(c~_k(x), F(x)) (the gain if y = c~_k), known on unlabeled target X;
             E_T D = E_T g + E_T[D - g]; LCB = LCB_{U_T}(g, alpha/2K) + LCB_V(D - g, alpha/2K); g in [0, dM], D - g in [-2dM, dM].
             Valid when V and U_T^mass come from the target law (regime A).
  ttest    : fixed-n Student t (reference; NOT valid anytime / finite-sample)
  probe    : E3 sentinel: betting CS on a small labelled probe from T (alpha/K) AND betting on V; deploy iff both > 0.
"""
from __future__ import annotations

import numpy as np

from research_v6.common.betting_cs import lower_cs_batch
from research_v6.saber.local_patch import huber
from research_v7.common.xcs import prpl_eb_lower, t_lower


def clip_cand(F_x, c_x, M):
    return F_x + np.clip(c_x - F_x, -M, M)


def cmm(cands, F, y_V, X_V, X_S, X_M, delta, alpha=0.025, probe=None):
    """cands: dict name -> predict(X). probe: optional (X_P, y_P). Returns dict variant -> dict(selected, LCB per cand)."""
    K = len(cands)
    FS, FV, FM = F.predict(X_S), F.predict(X_V), F.predict(X_M)
    lossF = huber(y_V, FV, delta)
    per = {}
    for nm, f in cands.items():
        M = float(np.quantile(np.abs(f(X_S) - FS), 0.995))
        cV = clip_cand(FV, f(X_V), M)
        D = lossF - huber(y_V, cV, delta)
        B = delta * M
        r = dict(M=M, B=B, muV=float(D.mean()), sdV=float(D.std(ddof=1)) if len(D) > 1 else 0.0)
        if B <= 0:
            r.update(betting=0.0, prpl=0.0, cv=0.0, ttest=0.0, probe=0.0)
            per[nm] = r
            continue
        r["betting"] = float(lower_cs_batch([D], [B], [alpha / K])[0])
        r["prpl"] = prpl_eb_lower(D, B, alpha / K)
        r["ttest"] = t_lower(D, alpha / K)
        gV = huber(cV, FV, delta)
        gM = huber(clip_cand(FM, f(X_M), M), FM, delta)
        Lg = float(lower_cs_batch([gM - B / 2], [B / 2], [alpha / (2 * K)])[0]) + B / 2   # g in [0,B] -> centre
        Lr = float(lower_cs_batch([D - gV + B / 2], [1.5 * B], [alpha / (2 * K)])[0]) - B / 2  # D-g in [-2B,B]
        r["cv"] = Lg + Lr
        r["var_ratio_cv"] = float(np.var(D - gV) / max(np.var(D), 1e-300))
        if probe is not None:
            XP, yP = probe
            FP = F.predict(XP)
            DP = huber(yP, FP, delta) - huber(yP, clip_cand(FP, f(XP), M), delta)
            r["probe_L"] = float(lower_cs_batch([DP], [B], [alpha / K])[0])
            r["probe"] = min(r["betting"], r["probe_L"]) if r["probe_L"] > 0 else -B
        per[nm] = r
    out = dict(cands=per)
    for v in ("betting", "prpl", "cv", "ttest") + (("probe",) if probe is not None else ()):
        ok = {k: per[k][v] for k in per if per[k].get(v, -1) > 0}
        out[v] = max(ok, key=ok.get) if ok else "F"
    return out
