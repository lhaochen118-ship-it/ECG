# E1-DIRECT — direct e-process null calibration (E1-01..05, E1-08, E1-09) + drift control (E1-10)

Track E, wave W2. Registered 2026-12-14 before any E1 result. Code: `experiments/e_jobs.py::direct_task`,
e-process = `common/eproc.first_crossing` (vectorised; equal to `ecl.evalue.MixtureBettingEProcess` by E0-10),
grid = `ecl.evalue.DEFAULT_GRID` (fixed), alpha = .05, threshold log(1/alpha).

| ID | Z law (null unless stated) | n per stream |
|---|---|---|
| E1-01 | Rademacher {-1,+1} | 1,000 |
| E1-02 | skewed two-point {-1, +4}, P(+4) = .2 (mean 0) | 1,000 |
| E1-03 | N(0, .1^2), floored at -1 | 1,000 |
| E1-04 | -1 + Lomax(1.5)/2 (mean 0, lower bound -1, infinite variance) | 1,000 |
| E1-05 | U(0,1) x Rademacher (heteroscedastic symmetric) | 1,000 |
| E1-08 | U(-1,1), crossing checked at every prefix (optional stopping) | 10,000 |
| E1-09 | T ~ U{1..32} drawn independently of V (S-side path length), geometric checkpoints, each at alpha/|cps|; checkpoint streams correlated (w_j = min(.9, .2+.1 j) shared component), each mean 0 in [-1,1]; event = any checkpoint crosses | 1,000 |
| E1-10 | Rademacher with mean mu in {.05, .10} (power control) | 1,000 |

Replicates: smoke 100, screening 1,000, full 5,000 per law (independent streams from
`make_rng(51000000, 'E', test_id, rep, level|design)`).

Gate (full only): for E1-01..05, 08, 09, one-sided exact CP 95% upper bound of the crossing rate <= .06.
Failed units count as crossings. E1-10: power and median stopping n reported, no threshold tuning (verdict REPORTED).
