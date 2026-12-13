# A5-REAL-GROUPED dev tables

Rows 160, implementation failures 0

| task | scen | seeds | GV | SR agrapa | FS agrapa | promote (SR&FS) | FS grid | FS participant (grid) | inc-only promote | median gainC_anc rel | lossC inc/cand/anc | lossP inc/cand/anc | worst inc/cand/anc | rho(size, loss_cand) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| corporate_credit_rating | real | 20 | 297 | 20/20 | 11/20 | 11/20 | 10/20 | 7/20 | 20/20 | 0.234 | 0.3745/0.2045/0.2516 | 0.3656/0.1942/0.2466 | 1/0.9976/0.3333 | 0.07 |
| corporate_credit_rating | xnull | 20 | 297 | 20/20 | 0/20 | 0/20 | 0/20 | 0/20 | 20/20 | nan | 0.4979/0.3389/0.2509 | 0.4938/0.3331/0.2458 | 1/0.9714/0.3339 | 0.02 |
| nba_shot_logs | real | 20 | 141 | 20/20 | 0/20 | 0/20 | 0/20 | 0/20 | 20/20 | nan | 0.459/0.2316/0.2477 | 0.4607/0.2328/0.2477 | 0.5429/0.2616/0.2693 | 0.21 |
| nba_shot_logs | xnull | 20 | 141 | 20/20 | 0/20 | 0/20 | 0/20 | 0/20 | 20/20 | nan | 0.4953/0.2528/0.2477 | 0.4955/0.2529/0.2478 | 0.5763/0.2778/0.2689 | 0.08 |
| parkinsons_telemonitoring | real | 20 | 21 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | nan | 69.6/69.41/55.7 | 69.97/69.71/55.57 | 120.9/129.1/127.8 | 0.09 |
| parkinsons_telemonitoring | xnull | 20 | 21 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | nan | 70.11/58.24/56.11 | 70.13/58.11/55.95 | 99.04/120.5/125.7 | -0.08 |
| us_crime_state | real | 20 | 23 | 0/20 | 3/20 | 0/20 | 0/20 | 0/20 | 0/20 | nan | 0.02807/0.01798/0.0338 | 0.02789/0.01825/0.03365 | 0.06617/0.05391/0.08362 | 0.25 |
| us_crime_state | xnull | 20 | 23 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | nan | 0.04813/0.0388/0.03336 | 0.04659/0.03968/0.03397 | 0.09591/0.08163/0.08022 | 0.19 |

Gate: {"evaluable": ["corporate_credit_rating", "nba_shot_logs", "parkinsons_telemonitoring", "us_crime_state"], "g1": true, "xnull_FS_agrapa": "0/80", "xnull_FS_grid": "0/80", "g2": true, "harm_flagged": [], "g3": true, "effect_tasks": ["corporate_credit_rating"], "g4": false, "xnull_incumbent_only_promote": "40/80"}

**Verdict: INCONCLUSIVE**
