# E1-NULL-CALIBRATION — protocol (S1, locked before run)
Question: does CRB (research_v4/lib/crb.py; LightGBM base; EGC defaults α=.05, γ=0, val_frac .4, 3 folds, max 32 steps,
additive family CONST/LIN/SHAPE/PAIR, Huber loss, baseline-mode Bonferroni over geometric checkpoints) keep its
certification error ≤ α when there is nothing to learn on top of the base?
Code: research_v4/jobs/E-CRB/sim_e.py phase e1 (seed base 80,000,000); 8 dev tasks: moneyball, bike_sharing_dc,
diamonds, wind_ireland, house_prices_ames, employee_salaries, qsar_tid_11, california_housing.
Units: perm — y permuted over the whole task before splitting; test = 20% of rows (≤ 2,000), train subsample
n ∈ {500, 2000} (capped at available rows); 25 reps → 400 units.
teach — y = f_T(x) + N(0, (.5·SD f_T)²), f_T = deep LightGBM teacher (500 trees, 63 leaves) fit on all rows with the
real target; same split rule; 13 reps → 208 units. (Not a strict null: a finite-n base can still miss part of f_T, so
only HARMFUL consolidation is gated.)
Per unit: RMSE of CRB, base on S (reference), uncertified proposed path (lesion), LGB_full; steps, kinds, certificate.
Gate (all required):
 (1) perm any certified step: Wilson 95% upper ≤ .05 over 400 units (passes iff ≤ 11/400);
 (2) perm harmful (≥ 1 step AND RMSE CRB > RMSE base): Wilson upper ≤ .03 (≤ 5/400);
 (3) teach harmful: Wilson upper ≤ .05 over 208 units;
 (4) 0 implementation failures; every 0-step unit has CRB bit-identical to base.
PASS: all. FAIL: any → stop track E (certification does not hold on a tree base); report.
Reported, not gated: per-task step counts; uncertified path harmful rate (value of certification); CRB vs LGB_full.
Platform: Kaggle CPU, 4 kernels (e14 ×2, e15 ×2), 4 workers each; cap 3 h.
