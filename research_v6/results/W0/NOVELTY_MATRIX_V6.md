# C0-06 — Prior-art kill audit (V6.0, 2026-12-15)

**How it was done:** two web-reading passes over the full-text HTML on arXiv. About the first 40k characters of each paper were
read verbatim; the rest of each paper was read only as an automatic summary. Almeida et al. was extracted from the PMLR PDF (9.4k words) and read directly.
This is **not** a complete read of all appendices. Proofs in the appendices of Liu et al. (Certify or Refuse) and Hultberg et al. after §4.2 were
only covered by the summary. → C0-06 verdict: **PARTIAL PASS** (no duplicate found in the parts that were read; appendices still need reading before submission).

Check items (V6 kill criteria):
- (a) binwise conditional-mean transfer under bounded within-bin ratio oscillation (Grüss/Lipschitz log-ratio)
- (b) target-mass CP set + LP min over box∩simplex
- (c) simultaneous CS over (bin, scale) to choose per-bin shrinkage of a learned residual on a frozen base
- (d) certifying risk IMPROVEMENT of an updated predictor over a frozen base

| Paper | Read | Guarantee / assumptions | (a) | (b) | (c) | (d) | Consequence for SABER |
|---|---|---|---|---|---|---|---|
| ScoreStop (Hines & Hines, arXiv 2606.02740) | §1–4 verbatim | Functional score test T_n=n·E[s]²/E[s²] → χ²₁ (asymptotic); tests stationarity of f under the validation distribution; not anytime | no | no | no | no (tests stationarity, not improvement) | Baseline "ScoreStop" = stopping the S-path with the score test on V (implemented in R3-04: asymptotic, no guarantee) |
| Adaptive LTT (Zecchin et al., arXiv 2409.15844) | §1–4.2 verbatim | e-process E=∏(1+μ(α−R)) for each hyperparameter, FWER/FDR, finite-sample, anytime; loss in [0,1] | no | no | no | no | aLTT over the global scale grid {.25..1} = the "global scale-selection" baseline (no bins, no shift) |
| AV Conformal Risk Control (Hultberg et al., arXiv 2602.04364) | §1–4.1 verbatim | Anytime risk control of a set predictor; shift with **known** weights (Thm 4.8) | no | no | no | no | Different estimand (set risk) → not run as a baseline; cited |
| Almeida et al. 2025 (PMLR 266:133–152) | PDF text | Weighted LTT: test E_S[w·L]>α with a WSR p-value (Thm 7); weights are estimated and **assumed accurate** (no estimation-error guarantee); B = max estimated w | no | no | no | no | Baseline WLTT = weighted betting test on plug-in ŵ_j·D (histogram over the same bins), without accounting for weight error |
| Choi 2608.08174 (prespecified corrections) | §1–3.5 verbatim | Log-score e-process of a fixed tilt h vs p0; finite-sample anytime | no | no | no | partial (log-score advantage of a **prespecified** correction) | SABER learns G on S and certifies a bounded loss on the target; needs a predictive density → not implemented as a Huber baseline |
| Choi 2606.14028 (label shift) | §1–3.2 verbatim | Tests a fixed label-shift weight w(y) | no | no | no | partial | Label shift ≠ covariate shift; cited |
| Certify or Refuse (Liu et al., arXiv 2608.10893) | intro+§2 verbatim, rest summary | Selective risk + coverage floor under covariate shift; Model B′: w **constant** on a K-cell partition, histogram ŵ; two-resource map (n,m) with a lower bound | **partial** (piecewise-constant w on a pre-registered partition — exactly the special case T2 of SABER; no oscillation L_w) | no (Bernstein LCB, no CP+LP) | no | no | **T8/T9 (two-resource frontier) overlaps strongly** → V6 drops the minimax claim unless we prove something stronger; T2 is not new |
| Waudby-Smith & Ramdas 2024 | known | Betting CS for bounded means | — | — | building block | — | Not claimed |

**Conclusion C0-06:** No paper in the part that was read contains (b)+(c)+(d) together, or (a) with L_w oscillation. Kill criteria 1–3: not triggered.
Kill criterion 4 (two-resource lower bound already in Certify-or-Refuse): **triggered in part** → T8/T9 are removed from the
contribution claims (only the upper bound is reported, if one exists). Kill criterion 5 (gain only against weak retraining): to be checked in W3/W4.
