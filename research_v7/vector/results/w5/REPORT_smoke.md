# VECTOR W5 — smoke (DEVELOPMENT, frozen analysis)

**GATE_W5_VALID: FAIL · GATE_W5_UTILITY: FAIL** (errors: 0)

| test | result |
|---|---|
| W5-01 | NEG |
| W5-02 | PASS |
| W5-03 | NEG |
| W5-04 | NEG |
| W5-05 | PASS |
| W5-06 | REPORTED |
| W5-07 | PASS |

## D-033 class per arm

- vec5_eb_pop: **NEG**
- vec5_eb_pop_sigS: **NEG**
- vec5_bins_eb_pop: **NEG**
- vec5_bins_batch: **POS**
- vec5_union_batch: **POS**
- vec5_clip_batch: **POS**

## Median TE gain (deploys/harmful) per design-task

| arm | E3b|wind_ireland | E3|bike_sharing_dc | IID|moneyball |
|---|---|---|---|
| vec5_eb_pop | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) |
| vec5_eb_pop_sigS | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) |
| vec5_bins_eb_pop | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) |
| vec5_bins_batch | 0.00000 (0/0) | 0.00682 (1/0) | 0.00000 (0/0) |
| vec5_union_batch | 0.00000 (0/0) | 0.00366 (1/0) | 0.00000 (0/0) |
| vec5_clip_batch | 0.00000 (0/0) | 0.00396 (1/0) | 0.00000 (0/0) |

## W5-01 lemma coverage

| task | m | reps | miss (b/Q) | CP upper | t_b EB (median max) | t_b range | sd(d) | M_k |
|---|---|---|---|---|---|---|---|---|
| E3b|wind_ireland | 488 | 100 | 0 (0/0) | 0.0295 | 0.0181 | 0.1739 | [0.029, 0.029, 0.052, 0.035] | [0.118, 0.129, 0.187, 0.142] |
| E3|bike_sharing_dc | 1296 | 100 | 0 (0/0) | 0.0295 | 0.0184 | 0.1067 | [0.074, 0.05, 0.077, 0.056] | [0.35, 0.362, 0.389, 0.382] |
| IID|moneyball | 44 | 100 | 0 (0/0) | 0.0295 | 0.0612 | 0.5677 | [0.014, 0.019, 0.039] | [0.042, 0.077, 0.115] |

## W5-06 diagnostics (medians over seeds)

| design-task | sd(d) | M_k | t_b range | t_b EB (max k) | best plug-in (t=1) | min 2·pen (t=1) |
|---|---|---|---|---|---|---|
| E3|bike_sharing_dc | 0.0437 | 0.372 | 0.1067 | 0.0174 | 0.00930 | 0.00140 |
| E3b|wind_ireland | 0.0333 | 0.136 | 0.1739 | 0.0176 | 0.00062 | 0.00574 |
| IID|moneyball | 0.0198 | 0.077 | 0.5677 | 0.0622 | -0.00010 | 0.00183 |

W5-07: exact vs W3 recheck (final code) 3/3; vs stored W3 full (deploy same, |d gain| <= 1e-6) 3/3
