# V6 post-hoc diagnostics (EXPLORATORY — only the 8 V5 development tasks; NOT confirmation; no locked rule was changed)

Purpose: find the cause of W3's negative result before proposing V7. Untouched W4 tasks were NOT used.
Seeds and splits are the same as W3 full (`make_rng(test_id, seed, "full|design|task")`).

## D1 — anatomy of the shift penalty (`d1_penalty_anatomy.py` → `results/d1_penalty_anatomy.json`)
5 units: bike E3b s0, wind E3b s0, california, diamonds, moneyball (IID s0). For each active bin × scale, compute:
- L: betting CS at α/16, as in SABER.
- Three penalties at the registered Γ_j = e^{.25 h_j}:
  - κ_Grüss: SABER's current penalty.
  - κ_CS = (Γ−1)/(2√Γ)·sd(D).
  - κ_MSM: the sharp penalty = μ − Γ-expectile, plug-in.
- Breakdown radius Γ* for each penalty.

Results:
- **κ_Grüss is 10–140× larger than κ_CS, and κ_MSM is a further 1.3–2.2× smaller than κ_CS.**
  - bike bin 4 (a=.25): κ = 17,500 / 1,720 / 1,160 against L = 2,900. Γ* = 1.27 / 4.68 / **23.7**.
  - wind bin 2 (a=.25): Γ* = 1.04 / 1.42 / 1.68. At the registered Γ = 1.18, κ_MSM = .071 < L = .209.
  - Implication: at the same registered L_w = .25, the sharp penalty would certify bike and wind (plug-in; the finite-sample version is slightly weaker). The test is falsifiable, see I-14.
- **The IID tasks are different: L < 0 even when κ = 0**, in every bin and scale. The problem there is the low SNR of D (sd/μ ≈ 9–30), not the shift penalty.
- **Propensity classifier (U_S^design vs U_T^mass):**
  - bike: AUC = **1.000** (S and T separate perfectly by time) → the density ratio is unbounded, and any guarantee based on covariate shift from S to T is void.
  - IID: AUC ≈ .50 (no shift), yet the plug-in within-bin Γ̂ is **3–10**, which is pure estimation noise.
  - ⇒ estimating Γ/L_w from the spread of the classifier logit (I-04) is wrong in principle. I-04 is rejected.

## D2 — certified menu of retrain candidates built without V (`d2_certify_menu.py` → `results/d2_certify_menu.json`)
27 units = 9 task-designs × 3 seeds. Candidates built on H+S only:
- SABER global patch (a=1)
- retrain_HS
- recent_only_S
- recency_weighted_HS (temporal only)

Each candidate is a clipped residual vs F. Certification: betting CS on V at α/K, with no shift penalty. Selection = max LCB among the certified candidates.

Results:
- **Certified candidates: 38/93. Certified but harmful on T: 1/38**, in E3 where V comes before T, i.e. outside the design assumption V ~ T.
- **Uncertified candidates that are harmful on T: 34/55.** Naive retraining is often harmful:
  - recent_only_S on IID: 15/15 harmful.
  - retrain_HS on bike: 6/6 harmful.
- **Temporal: deployed 12/12, capturing 68–100% of the oracle gain** (bike −50…−64% loss, wind −12…−25%).
- **IID: deployed only 1/15**, although retrain_HS truly improved 14/15 (by 2–24%). Cause: heavy-tailed loss differences, because δ is large and Huber ≈ squared loss → I-17/I-18.
