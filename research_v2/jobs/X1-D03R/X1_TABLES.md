# X1-D03R dev tables

failures 0

| cell | reps | B0 | M1 | M2 | LGB | gap closed M2 | M2 < B0 | M2 < M1 |
|---|---|---|---|---|---|---|---|---|
| bike_sharing_dc n=500 | 3 | 191 | 125.3 | 122.4 | 137.3 | 128 % | True | True |
| bike_sharing_dc n=5000 | 3 | 181.6 | 123.5 | 123.3 | 129.1 | 111 % | True | True |
| diamonds n=500 | 3 | 965.1 | 1017 | 957.5 | 1025 | no gap | True | True |
| diamonds n=5000 | 3 | 658.4 | 631.6 | 632.1 | 671.3 | no gap | True | False |
| moneyball n=500 | 3 | 28.21 | 24.02 | 24.08 | 27.39 | 504 % | True | False |
| moneyball n=5000 | 3 | 26.98 | 23.8 | 23.57 | 26.53 | 761 % | True | True |
| wind_ireland n=500 | 3 | 3.381 | 3.2 | 3.209 | 3.534 | no gap | True | False |
| wind_ireland n=5000 | 3 | 3.08 | 3.133 | 3.095 | 3.134 | no gap | False | True |

Gate {"cells": 8, "M2_beats_B0": 7, "mean_gap_closed": 3.760018545893815, "runtime_ratio": 3.2646585480018926, "M2_peak_mb": 1077.353928565979}

**Verdict: FAIL**
