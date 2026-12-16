# NOVELTY MATRIX V7 (X0-06) — 2026-12-16, web search (abstract level; full texts not read → PARTIAL)

| V7 claim | Closest prior art | Overlap | Status |
|---|---|---|---|
| X1: sharp lower bound of E_T[D] over a density ratio class with sup/inf ≤ Γ = the 1/(1+Γ)-expectile | Delbaen (2013), "A Remark on the Structure of Expectiles", arXiv:1307.5881: expectiles are coherent risk measures with an explicit scenario set; Bellini et al. (2014); marginal sensitivity model (Tan 2006; Dorn & Guo 2022) | **The mathematical identity is known** (dual representation of expectiles). V7 uses it as a sharp distribution-shift penalty | NOT NEW (identity); new use |
| X2: anytime-valid betting CS for expectiles | Casgrain, Larsson & Ziegel (2022), arXiv:2204.05680: supermartingale tests for elicitable/identifiable functionals (incl. expectiles) | **Known in principle** (identification function → test supermartingale). V7: concrete betting mixture + bisection, batched | NOT NEW (principle) |
| X3: report the breakdown radius Γ* instead of a fixed L_w | Sensitivity analysis Γ (Rosenbaum; MSM) | Known concept in causal inference; applying it to certified model updates is not found in the search | PARTIAL |
| M1: certified menu of candidates vs incumbent, max-LCB selection, anytime | Choe & Ramdas (2021) arXiv:2110.00115 (CS for forecaster score differences); Sequential model confidence sets (arXiv:2404.18678); "Certifying declared change envelopes" (arXiv:2611.04192, leakage of changes outside a declared region — a different problem) | Paired score-difference CS is known; Bonferroni simultaneous selection is standard | NOT NEW (pieces) |
| Composition: support-gated binwise SABER + expectile (joint (x,y) shift incl. concept shift) + target mass set + robust LP + Γ* + menu of V-free retrain candidates | Certify-or-Refuse (arXiv:2608.10893): bounded density ratio, selective risk control; V6 matrix | No duplicate found at abstract level | PARTIAL (composition only) |
| N1: impossibility without target labels | Folklore (non-identifiability of P(y|x) shift) | Known | NOT NEW |

**Verdict X0-06: PARTIAL_PASS.**
- The contributions that may be new are only the **composition** and the **empirical evaluation**: safety of retraining, D2/X3.
- Do NOT claim X1, X2 or M1 as new theorems. Cite Delbaen 2013, Casgrain–Larsson–Ziegel 2022 and Choe–Ramdas 2021.
