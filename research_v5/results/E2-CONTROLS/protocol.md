# E2-CONTROLS — positive and negative controls for FrozenBaseCRB (E2-01..E2-09)

Track E, wave W2. Registered 2026-12-14 before any E2 result. Same FrozenBaseCRB configuration and base model as
E1-E2E. Historical regime: Y = f0(X) + N(0,1), f0 = Friedman-1 on x0..x4. Update regime: Y = f0(X) + g*(X) + N(0,1).
F trained on H only (n_H = 5,000); patch on S (60% of n_update), certificate on V (40%), score on fresh T
(n_T = 20,000). g* is scaled to a registered RMS under the update X law: moderate .5, weak .2, low-SNR .1
(noise sd 1).

| ID | g*(x) | expected first block | signals | n_update |
|---|---|---|---|---|
| E2-01 | constant | CONST | moderate, weak | 500, 2k, 5k |
| E2-02 | x5 (linear, uncentred) | LIN | moderate, weak | 500, 2k, 5k |
| E2-03 | sin(2 pi x5) | SHAPE(5) | moderate, weak | 500, 2k, 5k |
| E2-04 | (x4-.5)(x5-.5) | PAIR(4,5) | moderate, weak | 500, 2k, 5k |
| E2-05 | binary group x6 offset | SHAPE(6) | moderate, weak | 500, 2k, 5k |
| E2-06 | (x0-.5)(x1-.5)(x5-.5), outside library | none | moderate, weak | 500, 2k, 5k |
| E2-07 | 0 | none | - | 500, 2k, 5k |
| E2-08 | 0, but H has x3 in [0,.6] only (support extrapolation of F) | LIN/SHAPE if learnable | - | 500, 2k, 5k |
| E2-09 | x5 linear at low SNR (.1) | LIN or abstain | low | 200, 500, 1k |

Replicates: smoke 50 per design with oracle F at n = 2,000 (E2-09: 500) — mechanics only; screening and full
100 per design with LightGBM F (independent seeds per level).

Metrics: T Huber gain (primary; the certified predictor's gain, 0 when abstaining), relative to F's T Huber risk;
certification, abstention and harmful-certificate (certified AND T gain < 0) rates with exact CP; recovery of the
expected first block; CRB_uncert gain (lesion); RMSE/MAE on T (secondary, not certified); V labels used; runtime;
peak memory.

Gate (full only, n_update = 2,000, moderate signal): at least 3 of 4 core structures (E2-01..04) have positive
median certified T Huber gain, AND the median over those passing structures of their median relative gain >= .05,
AND the harmful-certificate CP upper <= .06 for E2-06 (moderate) and E2-07 at n = 2,000. E2-05, E2-08, E2-09 are
reported, not gated. Huber gain is NOT an RMSE claim.
