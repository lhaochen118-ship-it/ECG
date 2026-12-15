# SABER Prior-Art and Novelty Matrix V6.0

**Scope:** targeted audit based on the V4 novelty matrix, V5 handoff and public papers available through 15 December 2026. This is not yet a complete full-text systematic review. Before submission, read the complete papers and appendices for every high-overlap item.

| Prior art | Established result | SABER must not claim | Candidate distinction to test |
|---|---|---|---|
| Learn then Test (Angelopoulos et al.) | Finite-sample risk control by calibration-set hypothesis tests | Risk control itself is new | Improvement over a frozen base with locally selected residual scales |
| Adaptive Learn-then-Test (Zecchin et al., 2024) | Sequential data-dependent multiple testing with e-processes | Adaptive e-process model selection is new | Target-mass robust binwise objective and ratio-oscillation transfer bound |
| High Probability Risk Control Under Covariate Shift (Almeida et al., COPA/PMLR 2025) | Weighted LTT under covariate shift | Covariate-shift risk control is new | Avoid pointwise weights via conditional bin means, q confidence set and LP |
| Estimating Means of Bounded Random Variables by Betting (Waudby-Smith & Ramdas, JRSS-B 2024) | Betting CIs/CSs for bounded means, variance adaptation | Betting confidence sequences are new | Use as a building block for simultaneous local patch selection |
| ScoreStop (Hines & Hines, 2026) | Functional score-test early stopping for boosting; asymptotic null | Statistical boosting stopping is new | Finite-sample target-risk improvement certificate for learned local patches; compare directly |
| Anytime-Valid Evidence for Prespecified Predictive Corrections (Choi, 2026) | Anytime-valid evidence for prespecified predictive corrections and predictable tilts | Anytime-valid correction evidence is new | SABER learns G on S and selects per-bin scales using simultaneous validation CS |
| Anytime-Valid Confirmation of Label-Shift Corrections (Choi, 2026) | Sequential confirmation of specified label-shift correction | Sequential label-shift confirmation is new | Covariate-shift target-risk improvement under explicit ratio regularity |
| Anytime-Valid Conformal Risk Control (Hultberg et al., NeurIPS 2026) | Anytime-valid conformal risk control; distribution-shift extension | Anytime-valid risk control under shift is new | Different estimand: improvement of learned residual predictor over frozen base |
| Certify or Refuse (Liu et al., 2026) | Selective risk with coverage floor under covariate shift; two-resource sample-complexity map | Selective certification under shift or two-resource maps are new | Risk-improvement estimand and local residual-scale policy; compare theorem-by-theorem |
| Weighted conformal prediction under covariate shift | Weighted calibration using density ratios | Importance weighting under shift is new | Uncertain target bin masses and bounded within-bin ratio oscillation |
| Residual prediction tests (Shah & Bühlmann; Janková et al.) | Residual-based model misspecification tests | Residual diagnostics are new | Actionable patch construction plus target-risk certificate |
| E-BH / e-value merging | Multiple testing and e-value aggregation | E-value aggregation is new | Not a claimed contribution |

## Novelty kill criteria

Stop or redesign if:
1. A paper already proves the same binwise conditional-mean transfer bound with the same uncertainty set and target-mass LP.
2. A paper already provides simultaneous post-selection confidence sequences for local patch scales under covariate shift.
3. SABER reduces algebraically to weighted LTT/aLTT with no stronger guarantee or efficiency gain.
4. The two-resource lower bound is already implied by Certify or Refuse or another paper.
5. The only empirical gain comes from weak retraining baselines.

## Required full-text baseline papers

- ScoreStop / SCST: arXiv:2606.02740.
- Adaptive LTT: arXiv:2409.15844.
- High Probability Risk Control Under Covariate Shift: PMLR 266, 2025.
- Waudby-Smith & Ramdas, JRSS-B 86(1), 2024.
- Choi: arXiv:2608.08174 and arXiv:2606.14028.
- Hultberg et al.: arXiv:2602.04364, NeurIPS 2026.
- Liu et al.: arXiv:2608.10893.
