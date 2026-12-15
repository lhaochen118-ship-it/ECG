# E1-E2E — end-to-end FrozenBaseCRB null calibration (E1-06 permutation null, E1-07 oracle-base null)

Track E, wave W2. Registered 2026-12-14 before any E1 result. Code: `experiments/e_jobs.py::crb_unit`,
`track_e/frozen_base_crb.py` (alpha = .05, gamma = 0, 3 folds, max 32 steps, families CONST/LIN/SHAPE/PAIR,
top-6 pair features, H/M quantile .995, Huber delta = 1.345 * 1.4826 * MAD(y_S), geometric checkpoints with
Bonferroni alpha/|cps|, selection = lowest V Huber loss among certified checkpoints, none -> F).

Data per replicate (fresh): d = 7 features (x0..x5 ~ U[0,1], x6 ~ Bernoulli(.3)); n_H = 5,000; n_update = 2,000
(S 60% = 1,200, V 40% = 800); sealed T.
* E1-06 permutation null: X and Y independent (Y = f0(X') + N(0,1), X' independent of X) in H, S, V and T.
  F = LightGBM (2000 trees max, lr .05, 31 leaves, early stopping 100 on an inner 15% split of H, 1 thread,
  deterministic) trained on H only. n_T = 50,000.
  False certificate := certified AND population gain <= 0, where the population gain is the mean Huber gain on T
  (50,000 fresh rows). Note: a patch CAN genuinely improve an imperfect F here (e.g. undo F's fit to noise), so the
  raw certification rate is reported separately and is not itself the error event.
* E1-07 oracle-base null: F = f0 exactly; Y = f0(X) + eps, eps ~ N(0,1) (half of reps) or t3/sqrt(3) (half).
  Symmetric unimodal noise => F is Huber-risk optimal, so EVERY certificate is false. n_T = 50,000.

Replicates: smoke 20, screening 100, full 1,000 per test (E1-07: 500 Gaussian + 500 t3).
Gate (full only): one-sided exact CP 95% upper bound of the false-certificate rate <= .06 per test
(failed units count as false certificates). Any failure triggers an audit of split, Z bound and multiplicity.
