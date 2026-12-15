# E3-REAL — eight-task real development screen (E3-01)

Track E, wave W3. Registered 2026-12-14 after the E1/E2 full gates and BEFORE any E3 run. Code:
`research_v5/experiments/e3_real.py` (+ `track_e/frozen_base_crb.py`, whose hashes are fixed by the W2 E locks and
the commit containing this file). Development tasks only (used in V1–V4; NOT confirmation evidence):
moneyball (grouped by Team), bike_sharing_dc (temporal), diamonds, wind_ireland (temporal), house_prices_ames,
employee_salaries, qsar_tid_11 (1,024 features), california_housing (OpenML 44977, parquet sha256
6a7707ea…c0, Public licence). Data hashes are recorded per row.

Entry condition: E2 gate = 3/4 core structures (spec §4.3). The registry also lists E2-04 as a dependency of E3-01;
E2-04 alone does not pass at n = 2,000 (pair/XOR structure, see E2 report). We run E3 under the spec's gate rule and
flag this explicitly; the owner may treat E3 as provisional.

Splits: H 50 / S 20 / V 15 / T 15 by `common/splits.split_hsvt` (whole groups for grouped tasks; time order H < S < V
< T for temporal tasks, no shuffling across time). n_update in {500, 2,000, 5,000, full available}; n_S : n_V = 20 : 15
drawn from the S / V pools (temporal: the most recent rows of each pool); sizes above the pool are skipped and
recorded. Seeds: 5 per (task, size); screening and full use independent seeds.
Features: categoricals as integer codes (NaN kept), same matrix for all arms.

Arms: F_frozen = LightGBM on H (2,000 trees max, lr .05, 31 leaves, early stopping 100 on an inner 15% split);
CRB_cert = FrozenBaseCRB (alpha .05, gamma 0, 3 folds, 32 steps, CONST/LIN/SHAPE/PAIR, SHAPE restricted to F's top-20
gain features when d > 20 — H-only information); CRB_uncert = full S path without certification (lesion);
LGB_retrain_HS (H u S, same config); LGB_retrain_HSV (H u S u V; upper reference, more labels);
LGB_tuned_HS (6 configs num_leaves {15,31,63} x lr {.03,.1}, chosen by inner validation on H u S).
ScoreStop / LTT / RP: not run (no valid implementation matching the estimand in the repository).
Metric: Huber loss on T with delta from y_S (the certified estimand); gain = loss(F) - loss(arm), relative to loss(F).
RMSE/MAE secondary (not certified). Runtimes per arm.

Gate (full level, primary size = full available): per task, the median over seeds of CRB_cert relative Huber gain.
(a) median over tasks > 0; (b) >= 6/8 tasks with positive median; (c) no task median < -5%.
Comparison (reported, decides the practical-advantage statement, not the gate): CRB_cert vs LGB_retrain_HS and
LGB_tuned_HS at matched labels; if retraining has the larger task median gain in >= 6/8 tasks at similar or lower
update time, the report states "no practical advantage". Task-level paired bootstrap (tasks resampled, 10,000 draws,
seed 0) for the mean of task medians. Failed units are listed and counted as gain 0.
