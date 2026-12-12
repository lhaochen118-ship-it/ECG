# D03-S protocol — typed / ARD memory geometry (LOCKED before the full run)
Runbook §6. Code: `sim_d03.py` (this commit). Question: does the isotropic RBF KernelMemory fail because of the wrong
geometry on mixed tabular data? All arms are memory-only regressors (kernel ridge on y, LOO-selected λ from the
same grid {1e-3,…,10} as KernelMemory); binary targets are regressed as 0/1 and scored with the Brier score
(proper scoring rule; logloss would need clipping of an unconstrained smoother). Regression: RMSE.

## Cases (3 seeds / registered reps 0–2)
- T01 10 numeric features with scales 10^U(−2,2), 2 relevant; T02 3 numeric + nominal (8 levels) + ordinal (5);
  T03_mnar / T03_mcar x2 missing only when x2 > 0 (target-informative) vs 30 % MCAR; T04 500-level Zipf category;
  T05_d50 / T05_d200 2 relevant + noise dims. Synthetic n_train = 2,000, n_test = 2,000, noise sd 0.3.
- T06 real mixed-type: moneyball, bike_sharing_dc, diamonds (regression), kick (binary); n_train ∈ {500, 5000}
  (moneyball capped by its size), ≤ 2,000 test rows from the registered split.

## Arms
- **B0** current KernelMemory (isotropic RBF, median heuristic, familiarity off) on the current NumericPrep matrix.
- **B1** Gower mixed-type distance kernel exp(−γ·D), γ = 1/median(D).
- **M1** ARD-RBF on the NumericPrep matrix (numeric + missingness indicators + one-hot categoricals); length scales
  from GP marginal likelihood on a 400-row train subsample (sklearn GPR, one optimiser start); then exact KRR.
- Ablations: **M1-num** (numeric only), **M1-numcat** (no missingness indicators), **M1-iso** (one learned global
  length scale = adaptive global bandwidth vs B0's fixed heuristic); **M1-nys** (1,000 Nyström landmarks, diamonds
  n = 5000 only). M2 (local/adaptive) is not run unless M1 shows a signal (runbook).
- Best baseline for the gap: **LGB** (LightGBM defaults, n_jobs = 1).

## Gate (target regime T06, predeclared)
Gap closed per task × n cell = (L_B0 − L_M1)/(L_B0 − L_LGB) on 3-rep mean losses; cells with L_B0 ≤ L_LGB have no gap
and are reported separately.
- **PASS:** mean gap closed ≥ 25 % over T06 cells with a gap, M1 better than B0 in ≥ 6/8 T06 cells, total M1 runtime
  over T06 units ≤ 3× total B0 runtime, and M1 peak traced memory ≤ 2 GB per unit.
- **FAIL:** M1 not better than B0 in ≥ 6/8 cells, or runtime/memory limit exceeded, or the gain needs tuning beyond
  the fixed protocol.
- Otherwise INCONCLUSIVE. T01–T05 are diagnostics (which geometry failure exists), not gated.
Seeds: synthetic 97,000,000+, real subsample 98,000,000+, GP subsample 99,000,000+. Platform: one local machine,
1 BLAS thread per worker, all arms of a unit in the same process.
