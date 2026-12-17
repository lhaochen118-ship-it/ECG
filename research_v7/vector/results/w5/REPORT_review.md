# W5 review (after smoke and screening, before the lock)

## Smoke (3 design-tasks × 1 seed, 100 lemma reps)
- No errors.
- W5-07 found a 3e-7 difference vs the stored W3 value: cvxpy's warm start made solutions depend on solve history.
  - Fixed: `warm_start=False`.
  - Re-locked W0–W3.
  - Re-ran W3 full (`results/w3/RECHECK_FINAL_CODE.md`): 0 decision changes, |Δ gain| ≤ 2.4e-7.
  - Amendment W5-A1.
- W5-01 cannot pass at 100 reps: 0 misses still gives CP upper .0295, which is expected.

## Screening (3 seeds, 500 lemma reps per task)
GATE_W5_VALID PASS, GATE_W5_UTILITY FAIL.
- **T5-EB lemma:** 0 misses in 4000 draws on 8 tasks (CP upper .006 per task).
  - EB t_b is 6–10× smaller than the range constant: bike .107 → .017, wind .174 → .016, diamonds .059 → .0017.
- **PRIMARY vec5_eb_pop:** 0 deployments.
  - Diagnostic m_needed (target rows for the EB population term to allow deployment): ~1.0–1.5·10⁵ on bike vs m = 1296.
  - On wind and IID the batch margin itself is ≤ 0.
- **Batch arms deploy on bike (3/3 per design, 0 harm):**
  - bins-φ .0068–.0071, the largest; ≈ 70% of the best candidate's .0103;
  - union .0031–.0037;
  - clip .0034–.0040.
- **Reproduction:** exact vs the W3 recheck 30/30; vs stored W3 30/30.

## Decision
- No change to arms or thresholds.
- m_needed formula corrected before the lock (ray margin b̂_k − pen_k, not the t = 1 value); diagnostic only.
- Lock, then full (10 seeds, 2000 lemma reps), locally (< 10 min on 4 cores).
