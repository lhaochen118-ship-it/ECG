# B3-SEMISYNTH-REAL — protocol (S1, locked before run)
Question: does the B1/B2 finding (Huber M1-ms = R2 resists response outliers) hold with real covariates and targets,
against a fair robust-loss baseline?
Data: 3 real regression sets never used by track B or track D: california_housing (5,000 × 8), abalone (4,177 × 10),
wine_quality (4,898 × 11) — frozen npz in assets/data, sha256-verified by bench.datasets.load. Per rep (5 reps,
seeds 98,000,000+1000·data+rep): random 1,024 training rows, test = next ≤ 2,000 rows (clean, real targets);
X standardised with training mean/SD. Contamination on TRAINING TARGETS ONLY: clean; Y-only η 1% and 5%
(y += 10·SD(y_train)·±1; η 1% rows ⊂ η 5% rows at the same rep; X untouched — checked before lock).
Arms (zero tuning): R0 (MSE M1-ms), R2 (Huber M1-ms, δ = 1.345·MAD(y)), RMAVE, SMAVE (r = 2 fixed, D04-D head),
LGB (squared loss), LGB_HUBER (LightGBM objective huber, same δ rule, same early stopping) — the robust-loss baseline
missing in B1. 3 data × 3 contamination × 5 reps × 6 arms = 270 fits.
Metric: clean-test MSE (primary), MAE.
Gate: for R2, per data set under Y-only η 5%: geometric-mean MSE ratio R2 / strongest baseline (lowest geo-mean among
RMAVE, SMAVE, LGB, LGB_HUBER) < 1 with paired 95% t-interval over 5 reps < 1 → "win".
PASS: R2 wins on ≥ 2/3 data sets AND clean degradation of R2 vs the strongest clean baseline ≤ 5% (geo-mean ratio
≤ 1.05) AND 0 divergences. FAIL otherwise (in particular if LGB_HUBER matches R2: robustness is the loss, not M1-ms).
Reported: η 1%, R0, per-arm fit time, rank chosen. Platform: Kaggle CPU, 2 kernels.
