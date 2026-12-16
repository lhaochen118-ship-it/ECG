# VECTOR W3 protocol — development replay (R3-01..R3-08). DEVELOPMENT ONLY, never confirmation.

Runs only if GATE_W2 = PASS. Code `experiments/w3_replay.py` (docstring = method), analysis `results/w3/analysis.py`.
Locked before the full run. Runs locally (same environment as V7 X3, so the recomputed CMM can be compared bit-for-bit
with the stored X3 rows).

## Real tasks (R3-01/02/03/05/06/07/08)
Same tasks, designs, seeds (10), splits, base F and H+S candidates as V7 X3 (rng stream identical). VECTOR on the
transformed clipped squared loss with DECLARED structural assumptions (no theorem on real data):
phi = [1, d_1..d_K]/sqrt(K+1), m0 = f, R = R_MULT·||theta_S|| (ridge on S residuals), eps = EPS.
PRIMARY (fixed now): population mode alpha .04 + delta .01, coord geometry, R_MULT = 2, EPS = .02, U = M (unlabeled
target mass), outcome on TE labels (opened last). Sensitivity grid R_MULT in {.5,1,2,4} x EPS in {0,.02,.05}
(R3-06, all reported). Ablations (R3-07): batch mode, ball_opt geometry, intercept-only phi. Comparators on the SAME
loss: scalar_V5 (source betting over candidates x scales), V7 CMM-betting selection (clipped candidate), and every
candidate deployed unconditionally (R3-05 strong retraining arm = retrain_HS).

## Semi-synthetic (R3-04)
Real covariates (california_housing; 6 features rank-transformed, features only), Y from the frozen W2 law;
types none (M1 law), select (M2 supports), gap (M4 supports, r = 1), null_shift (N2): n_V in {250,500,1000},
500 reps each (full). Full W2 method set.

## Pass conditions (registered now)
- R3-01 / R3-02: per temporal task, VECTOR primary harmful deployments (deploy and TE gain < 0) <= 1 of 10 seeds.
- R3-03: >= 5 of 8 task medians (over 10 seeds) of the primary TE gain > 0 (6 IID tasks + 2 E3b tasks).
- R3-04: >= 3 of 4 types with harmful CP upper <= .06 (all n_V pooled) and, for alternative types, power >= .5 at
  n_V = 500.
- R3-05: >= 2 of 8 tasks where the primary's median TE gain exceeds the median of unconditional retrain_HS.
- R3-06 / R3-07: reported in full (no selection).
- R3-08: no error; split isolation asserted in every unit; CMM-betting selection and Huber TE gain equal to the
  stored V7 X3 rows in >= 95% of units.
- GATE_W3 = R3-03 and R3-04 and R3-05 and R3-08. W4 additionally needs >= 12 fresh families (C0-05: unavailable).
