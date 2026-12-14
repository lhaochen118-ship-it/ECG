# D04-S — decision report (runbook §18)

Protocol locked at aaaaa08. Synthetic part: one Kaggle RTX kernel (CPU), 495 + 33 stress units, 0 failures. Real
part: local 4 vCPU, 132 units (93 ROW, 39 NOT_RUN as registered, 0 failures). Tables: `D04_TABLES.md`; raw:
`raw/{synth,stress,real}.jsonl`. Effects are relative risk reductions (positive = M1 better), mean of 3 seeds with
t-intervals (2 df).

1. **Hypothesis.** A sparse multi-index learner f(x) = g(Bᵀx) (learned projection + MLP head, group-lasso rows)
   recovers low-dimensional rotated mechanisms that axis-aligned candidate libraries (EGC) and trees miss, with a
   predictive advantage in high-dimensional regimes and genuine subspace recovery.
2. **Cases run.** G01–G05 × n ∈ {256, 1,024, 4,096} × 3 seeds × 11 arms; stress G05 d = 500 n = 1,024; real:
   bioresponse, ova_breast (d > n), santander_value (sparse), hiva_agnostic (multiclass: only LightGBM ran; others
   NOT_RUN as registered). EGC (B0) NOT_RUN on all real tasks (d > 300). B0 on synthetic used ≤ 2,000 rows.
3. **Identical splits.** Yes: same generated data and test sets per (generator, n, seed) for all arms on one
   platform; real tasks use the registered splits on one platform.
4. **Primary effect (gated regimes).** G01 n = 4,096: +56.2 % vs RFM; G05 n = 4,096: +27.5 % vs LightGBM (+70.5 % vs RFM).
   G01 n = 1,024: +61.8 % vs RFM but seeds vary (+13.9, +85.7, +85.8). Small n fails: G01 n = 256 −9.9 %; G05
   n = 256 −108 %, n = 1,024 −332 % vs LightGBM.
5. **Intervals.** G01/4,096 +56.2 % [+49.2, +63.2]; G05/4,096 +27.5 % [+10.6, +44.3]; all 3 seeds positive in both.
   Subspace capture 0.998 (G01) and 0.987 (G05) vs chance 0.02; RFM 0.968 / 0.870. No multiplicity correction
   beyond the predeclared "all seeds agree + ≥ 5 %" rule over 6 gated cells.
6. **Stress.** d = 500 at n = 1,024: M1 fails (capture 0.006, worse than LightGBM by > 4×), consistent with the
   small-n failure. Real data: M1 is worse than LightGBM on bioresponse (0.563 vs 0.453 logloss) and ova_breast
   (0.140 vs 0.131), and **diverges on santander_value** (RMSE 5.7e10 vs 6.8e6): heavy-tailed sparse features
   make the unbounded projection extrapolate. No real-data advantage.
7. **Mechanism (ablations, G01/G05 at 4,096).** The learned projection is the mechanism: random projection is 91.1 %
   [90.1, 92.1] and 92.8 % [92.4, 93.2] worse. A nonlinear head is required (linear head 90.8 % worse). Sparsity
   (group lasso) is not needed: M1 vs M1-dense is +0.6 % [−0.5, 1.6] and +4.1 % [−10.0, 18.2]. Rank selection
   picks the true rank at large n.
8. **Strongest negative.** Sample inefficiency and fragility: below n ≈ 1,000 (d = 100–500) the learner fails to
   find the subspace and is far worse than trees. It also breaks on real heavy-tailed sparse data. Most of the
   gain is against RFM/MLP on smooth rotated mechanisms with Gaussian inputs.
9. **Failure type.** Scientific result (no implementation failures). The santander divergence is a robustness
   failure of the method (no input clipping), not a code error.
10. **Registered gate.** PASS (G01 and G05 at n = 4,096: ≥ 5 % vs the strongest baseline in all seeds, capture
    ≥ max(0.5, 5 × chance), above random projection in all seeds). This is screening evidence only: no novelty or
    SOTA claim.
11. **Next experiment (D04-D, launched, locked 5390af7).** A sample-efficiency and identifiability analysis against
    the strongest subspace estimators (SIR, SAVE, MLP-OPG, RFM) over n = 512…8,192, with 5 seeds, plus restarts
    (M1-ms). It tests whether the small-n failure is an optimisation failure (restarts fix it) or a statistical
    one, and checks a radially symmetric case where SIR is known to fail.
12. (not a fail) — nothing stopped.
