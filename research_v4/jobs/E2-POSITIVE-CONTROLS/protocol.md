# E2-POSITIVE-CONTROLS — protocol (S1, locked before run)
Question: does CRB certify and gain when the LightGBM base misses structure that trees fit poorly?
Code: research_v4/jobs/E-CRB/sim_e.py phase e2 (seed base 80,000,000 + 2,000,000). Synthetic, d = 8, x ~ N(0, I),
noise σ = .5, test 2,000 rows, n ∈ {500, 2000, 5000} × 10 reps × 4 structures = 120 units:
 lin:    2x1 + 1.5x2 + .5 sin x3                 (expected family LIN)
 pair:   2 x1·x2                                  (PAIR)
 extrap: 2x1 + sin x2; train x1 ~ U(−1.5, 1.5); 10% of test rows |x1| ∈ (1.5, 3)   (LIN)
 sin:    sin(3x1) + .5 x2                         (SHAPE)
Gate (all required):
 (1) at n = 2000: mean over reps of RMSE(CRB)/RMSE(base) ≤ .95 for ≥ 3/4 structures;
 (2) at n = 2000: ≥ 70% of all certified steps belong to the structure's expected family;
 (3) 0 implementation failures; no-op bit-identity holds.
PASS: all. FAIL: (1) → CRB cannot recover structure the base misses (stop E before E3).
Reported: n = 500 / 5000; CRB vs LGB_full; uncertified path; steps per structure.
Platform: Kaggle CPU, 2 kernels.
