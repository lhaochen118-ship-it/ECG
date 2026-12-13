# X1b-D03R-CHEAP dev tables

failures 0

| cell | reps | B0 | M1 | M2 | LGB | gap closed M2 | M2 < B0 | M2 < M1 |
|---|---|---|---|---|---|---|---|---|
| bike_sharing_dc n=500 | 3 | 193.4 | 135.3 | 151.1 | 144.7 | 87 % | True | False |
| bike_sharing_dc n=5000 | 3 | 181.2 | 123.5 | 148.8 | 130.1 | 63 % | True | False |
| diamonds n=500 | 3 | 978.7 | 906.4 | 816.6 | 1071 | no gap | True | True |
| diamonds n=5000 | 3 | 652.1 | 609 | 563.2 | 624 | 317 % | True | True |
| moneyball n=500 | 3 | 28.73 | 23.99 | 24.02 | 28.14 | 800 % | True | False |
| moneyball n=5000 | 3 | 26.98 | 23.8 | 23.82 | 26.53 | 706 % | True | False |
| wind_ireland n=500 | 3 | 3.381 | 3.202 | 3.176 | 3.473 | no gap | True | True |
| wind_ireland n=5000 | 3 | 3.085 | 3.046 | 3.075 | 3.16 | no gap | True | False |

Gate {"cells": 8, "M2_beats_B0": 8, "mean_gap_closed": 3.945499392727224, "runtime_ratio": 1.0996517654474207, "M2_peak_mb": 1077.2485694885254}

**Verdict: PASS**
