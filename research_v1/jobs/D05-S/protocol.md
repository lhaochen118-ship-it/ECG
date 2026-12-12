# D05-S protocol — cross-environment invariant mechanism learning (LOCKED before the full run)

Runbook §8. Code: `sim_d05.py` (same commit). Everything runs on the local 4-vCPU machine (one platform).

## Cases (seeds 80,000,000 + 100·case + s, s = 0, 1, 2; real tasks use registered splits reps 0–2)
| ID | data | environments |
|---|---|---|
| T01 | synthetic binary: x_c ~ N(0, I_5), y = 1[x1 + x2 − x3 + 0.5 x4x5 + N(0, 0.5²) > 0]; spurious x_s = (2y − 1)·s_e + N(0,1); 4 noise features | train s_e = 1.5, 1.2, 0.9 (2,000 rows each); test s = 0.6 (5,000 rows) |
| T02 | as T01 | test s = −1.5 (spurious sign reversed) |
| T03 | no spurious feature; y = 1[x1 + β_e x2 + N(0, 0.5²) > 0] | train β_e = 1, 0.5, 0; test β = −1 (no invariant predictor: failure boundary) |
| T04a | eucalyptus (binary, 16 sites) | env = site; registered group split; worst over held-out sites with ≥ 20 rows |
| T04b | moneyball (regression, 39 teams) | env = team; same rules |
| T05 | wind_ireland (regression, daily) | env = consecutive 365-day blocks of the time order (≈ year; the loader drops the year column); registered temporal split; worst over test blocks with ≥ 60 rows |

## Methods (fixed hyperparameters; no tuning on test)
- **B0 ERM**: MLP d→64→64→1 (SiLU), Adam lr 1e-3, wd 1e-4, full batch, ≤ 1,500 steps, early stop on 15 % inner
  validation (no stop before step 500).
- **B1** LightGBM (≤ 2,000 trees, lr 0.05, 31 leaves, early stopping on 15 % inner validation).
- **B2 Group-DRO**: same MLP, Sagawa et al. online group weights (η = 0.01) over training environments.
- **B3 IRMv1**: same MLP, penalty λ = 100 after 300 warm-up steps (Arjovsky et al.).
- **M1 invariance-screened learner**: for each feature j, an OLS F-test of heterogeneity of the slope of y on x_j across
  training environments (y ~ x_j + env + x_j:env), Bonferroni α = 0.05/d; features with heterogeneous slopes are
  removed; LightGBM (as B1) on the rest (all features kept if every feature is removed).
- Ablations: **M1-noEnv** (environment labels randomly permuted before screening), **M1-oneEnv** (LightGBM trained on
  the largest training environment only); "no invariance penalty" = B1 (screening off); average vs worst reported
  separately for every arm.

## Metrics
Primary: worst-environment loss over the test environments (logloss for binary, RMSE for regression; synthetic cases
have one test environment). Secondary: average test loss, variance across test environments, ECE (binary), number
of features removed by M1 (and whether x_s was among them on T01/T02).

## Gate
- **PASS:** M1 worst-environment loss ≥ 5 % below the best of B0–B3 (mean of 3 seeds/reps, all in the same direction)
  on at least two independent datasets among {T01/T02 (one synthetic family), T04a, T04b, T05}, including at least
  one real dataset, with average-loss degradation ≤ 2 % on each of them.
- **FAIL:** improvement on one dataset only, or it relies on leaked environment/target information, or average risk
  collapses (> 2 % worse on every dataset where worst-environment loss improves).
- Otherwise **INCONCLUSIVE**. T03 is a failure-boundary case and is reported, not gated.
