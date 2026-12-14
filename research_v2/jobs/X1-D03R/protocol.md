# X1-D03R — protocol (locked before the dev run; side track from research_v1 §7.3)

Origin: research_v1 D03-S FAIL (5/8) but ARD geometry beat the isotropic KernelMemory and LightGBM on regression
(bike_sharing, diamonds n=5000, moneyball). Failures were binary (kick) and diamonds n=500; GP fit on 400 rows was
the bottleneck. Owner request 13-12: run the proposed directions.

Hypothesis: for regression with d_prep <= ~30, ARD length scales fitted by gradient-based GP marginal likelihood on a
larger subsample (M2: 1,500 rows, Adam 100 steps, float64) give a memory-only kernel ridge regressor that beats the
current isotropic KernelMemory (B0) and closes the gap to LightGBM, at bounded cost.

Arms (memory-only regressors, kernel ridge with LOO lambda from the KernelMemory grid; code sim_x1.py):
B0 current KernelMemory; M1 D03-S ARD (sklearn GP on 400 rows, unchanged code); M2 new gradient ARD; LGB defaults.
Dev tasks (screen partition only, regression): moneyball, bike_sharing_dc, diamonds, wind_ireland (new vs D03-S);
n_train {500, 5000} (moneyball capped by size); 3 reps (registered splits 0–2); <= 2,000 test rows of the registered
split's test fold. Metric RMSE (registered primary metric for these four). No confirm-partition data is touched.

Gate (dev, 8 task x n cells, 3-rep mean RMSE):
- PASS: M2 < B0 in >= 6/8 cells; mean gap closed (B0 − M2)/(B0 − LGB) >= 25% over cells where B0 > LGB; total M2
  runtime <= 3x total B0 runtime; M2 peak traced memory <= 2 GB per unit.
- FAIL: M2 < B0 in <= 5/8 cells, or runtime/memory limit exceeded.
- Otherwise INCONCLUSIVE. M2 vs M1 reported descriptively.
If PASS, a confirmation protocol (confirm-partition regression tasks with d_prep <= 30, n = 5,000, 5 reps, plus an
EGC-with-ARD-memory arm) is written and locked before any confirm data is opened. No ecl/ default changes here.
Seeds: subsample 71,000,000+; GP subsample 99,000,000+rep (as D03-S); torch seed 0. 1 thread per worker.
