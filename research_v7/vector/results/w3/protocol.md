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

## Addendum (registered after W3 screening, BEFORE any full-level read) — W3b variants (D-033 MILD_NEG follow-up)
Screening finding: the PRIMARY (population mode, coord) deployed 0 times on every real task across the whole R/eps grid;
vec_batch deployed on bike_sharing only. Per D-033 (MILD_NEG -> must try variants), four SECONDARY arms are added.
They do NOT change the gate (GATE_W3 and R3-03 remain on the PRIMARY `vec_R2.0_e0.02`) and are reported as development:
- `vecb_clip_batch`: candidate directions clipped to |d_k| <= M_k (M_k = 99.5% quantile of |D| on S; H+S information only),
  batch mode, coord geometry, sigma 0.5.
- `vecb_clip_pop`: same clipping, population terms from range-scaled Hoeffding (T5': |b-b_pop| <= M t0, |Q-Q_pop| <= M M t1,
  holds for all a at once; alpha .04 + delta .01), proposals = batch optimum, vertices, centroid with T13 ray.
- `vecb_sig_clip_batch` / `vecb_sig_clip_pop`: as above with a DECLARED sigma = min(.5, 1.5 sd(residual on S))
  (DECLARED_SENSITIVITY: not a certified sigma; reported as sensitivity only).
Outcome for clipped arms is evaluated with the clipped candidate on TE (the deployed predictor is the clipped one).
Screening values of these arms were seen (development); the full run (10 seeds) is the confirmatory read for them.
