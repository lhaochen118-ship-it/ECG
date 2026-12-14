# D2-ARD-STABILITY — protocol (locked before run)
Question: is M2's gain over B0 stable across GP budget and GP-subsample seed, and is M2 Pareto-justified vs M1?
Units (S1): 4 screen tasks × n {500,5000} × reps 0–2 (registered splits; NEW train/test subsample seeds 73,000,000+,
disjoint from X1b's 72,000,000+). Arms per unit: B0, M1, M2_400_25, M2_800_50, M2_1200_75, LGB (GP subsample seed
99,000,000+rep, torch seed 0). Seed dispersion: M2_800_50 with GP subsample seeds s=1,2,3 (99,000,000+rep+1000s) on
bike_sharing_dc (largest X1b gain) and wind_ireland (smallest) × n × reps = 36 extra fits. Only these three budgets;
no learning-rate/steps sweep. Code `research_v3/jobs/D-ARD/sim_d.py d2`; untimed warm-up per unit; one process/unit.
Metrics: RMSE per unit; log-ratio vs B0/M1/LGB per unit; time (pooled total and per-n median ratio); tracemalloc peak
per arm and process RSS peak; length-scale dispersion across seeds (median relative SD of log length scales, Spearman
rank correlation of length scales between seeds); RMSE CV across the 4 seeds (s=0..3); non-finite predictions.
Gate per budget b (all must hold): (1) M2_b < B0 in ≥ 6/8 task×n cells (cell = mean RMSE over 3 reps);
(2) paired 95% bootstrap CI (10,000 resamples, seed 0) of mean log(RMSE_M2b/RMSE_B0) over 24 units has upper bound < 0;
(3) pooled time ratio M2_b/B0 ≤ 1.5; (4) max RSS peak ≤ 2 GB; (5) Pareto vs M1: pooled time M2_b ≤ 0.67 × M1 OR
mean log(RMSE_M2b/RMSE_M1) ≤ log(1.02) with its CI upper bound ≤ log(1.05); (6) 0 non-finite / failures.
Budget chosen for D3–D5: the cheapest passing budget whose mean log-RMSE is within 1% of the best passing budget.
Verdict: PASS if ≥ 1 budget passes; FAIL if none passes (1)–(2); INCONCLUSIVE otherwise (e.g. only runtime/Pareto fail).
Stability flag (descriptive, not gated): RMSE CV across seeds ≤ 2% in every seed cell.
Platform: Kaggle CPU (record package versions); all comparisons are within-unit paired. Cap: 2 kernels × 2 h.
