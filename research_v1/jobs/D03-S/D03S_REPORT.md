# D03-S report — typed / ARD memory geometry (screen)
Protocol locked 8aa7f37; local run (4 vCPU, 1 BLAS thread per worker; all arms of a unit in one process); 45/45
units, 0 implementation failures. One restart mid-run (resume; three T05_d200 units recomputed). Tables:
`D03_TABLES.md`; verdict: `verdict.json`.

1. **Question.** Is the isotropic RBF KernelMemory (B0) losing because of the wrong geometry on mixed tabular data?
2. **Verdict: FAIL (by the 6/8 rule).** M1 (ARD-RBF, GP-learned length scales) beats B0 in 5/8 T06 cells; the rule
   needs 6. It loses on diamonds n = 500 (953.8 vs 917.1 RMSE) and on kick at both n (Brier 0.1235 vs 0.1031;
   0.0972 vs 0.0905). Runtime (2.76× B0) and memory (≤ 979 MB) are within limits.
3. **The geometry failure is real for regression.** In the 5 cells where M1 wins, it closes more than the whole
   memory-to-LightGBM gap. M1 beats LightGBM on bike_sharing (126.9 vs 139.1; 125.2 vs 130.5), diamonds n = 5000
   (648 vs 706) and moneyball (24.3 vs 27.4; 23.8 vs 26.5). So the gap-closure numbers (111–710 %) are capped by
   the definition, not by M1.
4. **Synthetic diagnostics.** ARD fixes irrelevant-dimension and scale failures: T01 loss falls from 0.78 to 0.30,
   below LightGBM. M1-iso (a learned global bandwidth) does not help (0.77): the gain comes from per-feature scales.
   Mixed-type T02 is fixed by ARD over one-hot columns (M1-num without the categoricals fails). For missingness,
   T03_mnar needs the indicators (M1 0.35 vs M1-numcat 0.52). In noise-heavy d = 50/200 (T05), the GP fit on 400 rows
   fails to find the 2 relevant dimensions (0.64/0.79 vs LightGBM 0.35). In this regime Gower (B1) is better than
   ARD, and both are worse than trees.
5. **Binary target (kick).** Regressing 0/1 with an ARD kernel is worse than B0 and LightGBM. It is unclear whether
   this is the Brier/0-1 regression set-up or the geometry; it is not resolved here.
6. **Cost.** The GP length-scale fit dominates. It is cheap at d ≤ 30, but takes 600 s at d = 200 and 59 s on kick
   (one-hot width) at n = 500. Nyström (1,000 landmarks) halves the time at +5.7 % RMSE on diamonds.
7. **Gower (B1).** Good on synthetic T02/T04/T05, but it fails when missingness carries signal (T03) and on moneyball.
8. **Limits.** 4 real tasks × 2 n × 3 reps. M1's single GP restart on a 400-row subsample is the source of both the
   T05 failures and the variance. No dense tuning was used.
9. **Platform.** All arms ran on one machine.
10. **No novelty claim.** ARD / multi-kernel GP geometry is standard.
11. **Decision.** Do not advance D03-D under this gate. The diagnostic signal is strong enough to record: ARD
    geometry closes the whole memory gap on regression tasks with d ≤ ~30. If the owner wants a follow-up, it
    should be a new protocol restricted to regression, with a scalable length-scale fit (e.g. more subsample rows
    or a gradient-based fit), registered before any further runs. M2 (local scale) is not run, because the gate
    failed.
12. **Artifacts.** `raw/{smoke,full}.jsonl`, `sim_d03.py`, `analyse_d03.py`.
