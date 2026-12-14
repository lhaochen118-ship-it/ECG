# B1-ROBUST-SMOKE — protocol (S0+S1, locked before run)

Question: does one single-change variant of M1-ms (R1 median/MAD+clip, R2 Huber loss, R3 robust whitening,
R4 Stiefel retraction + spectral norm; research_v2/lib/mim.py) remove divergence and improve heavy-tail risk vs R0
without hurting Gaussian inliers? Prior art (R0-PRIOR): the architecture is identical to Kapla-Fertl-Bura 2022 and
the robust tools are standard -> engineering result only, no novelty claim.
Data (research_v2/jobs/B1-ROBUST-SMOKE/bdata.py): y = cos(2 u1) + .5 tanh(2 u2) + .3 eps, u = x B, B random
orthonormal d x 2 (k = 2). Regimes: gauss x ~ N(0, I); t3 x ~ t(3)/sqrt(3) (train and test); contam Gaussian x,
1% of TRAINING rows replaced by gross outliers (x ~ N(0, 25 I), y = y + 10 sd(y) * random sign), clean test;
corr x ~ N(0, Toeplitz(.8)). Test: 10,000 fresh clean draws. n in {512, 1024}, d in {20, 50}, seeds {0, 1, 2}
(data seed 95e6 + 1e5*regime + 1e3*d + 10*n_index + seed; learner seed = seed). 4 x 2 x 2 x 3 = 48 cells x 5 arms.
Training: full batch, CPU, 1 thread, float64, batch-size fallback active (records batch_size; fallback only on OOM).
Time cap: a unit taking > 600 s is recorded as TIMEOUT (counted as failure).
Metrics: test MSE (primary), MAE, Huber(delta=.3*1.345); subspace capture ||Q^T B||_F^2/k; divergence = NaN/inf
prediction or test MSE > 10 var(y_test); fit time; peak RSS (ru_maxrss of the worker, approximate).
Gate (PASS): at least one variant with 0 divergences/failures over its 48 units AND paired mean MSE ratio
(variant/R0, geometric mean over the 12 cells of a regime) <= .90 in >= 2 of the 3 stress regimes (t3, contam,
corr) AND <= 1.05 in gauss. Top 2 variants advance (rank: # stress regimes passed, then mean stress ratio).
FAIL: no variant passes -> stop B1 (B3/B4 pruned). S2 (n 2048/4096, d 50/200, t(5), 5% contamination, skewed,
elliptical, correlated blocks; 5 seeds; <= 2 variants) only after PASS.

S0 (13-12, before lock; correctness only): one smoke cell (contam, n=512, d=20, seed 0) per arm. R4 as first coded
(torch spectral_norm, every head layer normalised to ||W||_2 = 1) had test MSE 3.47 and capture .17: a 1-Lipschitz
head on an orthonormal B cannot represent cos(2u) (Lipschitz 2) — an implementation/design error, not a result.
Changed to spectral-norm CONTROL: project each head weight onto ||W||_2 <= 4 after every step (retraction kept);
smoke R4 MSE .156, capture .98. Other arms unchanged (R0 .113, R1 .184, R2 .113, R3 .130). R0 remains bit-identical
to D04-C M1-ms (research_v2/tests/test_mim.py).
