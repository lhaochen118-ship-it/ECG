# D04-C protocol — fresh confirmation of the multi-index learner (LOCKED before any run)
Runbook §16 (Wave 3). Selected by the owner (2026-12-13) after D04-S PASS and D04-D PASS. Claim under test
(EXECUTION_PLAN D04): predictive gain plus latent-subspace recovery on known low-dimensional mechanisms.

## Frozen method (no further selection)
**M1-ms** exactly as D04-D: D04-S `fit_m1` (learned projection + MLP head, group lasso, rank from {1, 2, 4} by inner
validation), 5 random starts with a common inner-validation split, best inner loss. Code: `sim_d04c.py` imports the
locked D04-S / D04-D modules unchanged.

## Fresh mechanisms (never used in screening or development; new seeds 85,000,000+)
| ID | d | r | inputs | y (ε ~ N(0, 0.3²)) |
|---|---|---|---|---|
| H01 | 150 | 2 | N(0, I) | cos(2u1) + 0.5 tanh(2u2) |
| H02 | 100 | 3 | N(0, I) | u1·u2 + sin(u3) |
| H03 | 200 | 2 | iid Uniform(±√3) (non-Gaussian) | sin(2u1)·exp(−u2²/4) |
| H04 | 120 | 1 | N(0, Toeplitz 0.5) (correlated) | softplus(3u1)/3 |
B random orthonormal; n ∈ {4,096, 8,192} (the claim region from D04-D: n ≥ 4,096, d ≤ 200); 10 seeds per cell; fresh
10,000-row test set per unit.

## Baselines (strongest relevant, all from locked code)
B1 LightGBM, B2 MLP, B3 RFM, SIR + head, SAVE + head, MLP-OPG + head; M1-oracleB (true B, risk floor, reference only).
Subspace baselines get the true rank r; M1-ms does not.

## Gate
Per generator × n cell (8 cells): M1-ms passes if (i) its mean test MSE is lower than every non-oracle baseline, (ii) the
paired difference vs the best non-oracle comparator has a lower confidence bound > 0 (t, 9 df, two-sided level
1 − 0.05/8, Bonferroni over cells), and (iii) mean capture ≥ 0.9.
- **CONFIRMED:** ≥ 6/8 cells pass and every generator has at least one passing cell.
- **PARTIALLY CONFIRMED:** 3–5 cells pass (report which mechanisms).
- **NOT CONFIRMED:** ≤ 2 cells pass.
Implementation failures are reported; a cell with a failed unit is evaluated on the remaining seeds and flagged.

## Real data (descriptive only, outside the claim)
Confirmation-partition regression tasks avocado_sales, beijing_pm25, mip2016_runtime (registered splits, reps 0–2):
M1-ms vs B1, B2, B3 with D04-S preprocessing. D04-S showed no real-task advantage; no claim is made either way.
Synthetic part on one Kaggle RTX kernel (CPU, 1 thread per worker); real part locally (all arms on one machine).
