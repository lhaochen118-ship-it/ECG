# A5b-TIGHT-BOUND dev tables

Rows 160, implementation failures 0

| task | scen | seeds | GV | SR agrapa | FS agrapa | promote (SR&FS) | FS grid | FS participant (grid) | inc-only promote | median gainC_anc rel | lossC inc/cand/anc | lossP inc/cand/anc | worst inc/cand/anc | rho(size, loss_cand) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| corporate_credit_rating | real | 20 | 297 | 11/20 | 20/20 | 11/20 | 20/20 | 20/20 | 11/20 | 0.609 | 0.1249/0.09843/0.25 | 0.1225/0.09338/0.2455 | 0.3301/0.3301/0.3301 | 0.02 |
| corporate_credit_rating | xnull | 20 | 297 | 0/20 | 20/20 | 0/20 | 20/20 | 20/20 | 0/20 | nan | 0.1625/0.1966/0.2505 | 0.161/0.1929/0.2461 | 0.328/0.328/0.328 | -0.12 |
| nba_shot_logs | real | 20 | 141 | 0/20 | 20/20 | 0/20 | 20/20 | 20/20 | 0/20 | nan | 0.1372/0.1967/0.2477 | 0.1377/0.1979/0.2477 | 0.1617/0.2183/0.2684 | 0.25 |
| nba_shot_logs | xnull | 20 | 141 | 0/20 | 20/20 | 0/20 | 0/20 | 0/20 | 0/20 | nan | 0.1484/0.2361/0.2476 | 0.1484/0.2362/0.2477 | 0.1732/0.2533/0.2705 | 0.05 |
| parkinsons_telemonitoring | real | 20 | 21 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | nan | 96.12/91.46/66.08 | 96.89/92.54/65.81 | 214.3/248.4/226.9 | 0.11 |
| parkinsons_telemonitoring | xnull | 20 | 21 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | nan | 103.3/74.48/69.65 | 103.1/74.28/69.44 | 175.5/209.9/222.9 | -0.07 |
| us_crime_state | real | 20 | 23 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | nan | 0.04218/0.02253/0.06169 | 0.04501/0.02445/0.05608 | 0.155/0.1013/0.3945 | 0.39 |
| us_crime_state | xnull | 20 | 23 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | nan | 0.1015/0.06549/0.06054 | 0.1006/0.06253/0.05553 | 0.338/0.3294/0.3559 | 0.33 |

Gate: {"evaluable": ["corporate_credit_rating", "nba_shot_logs", "parkinsons_telemonitoring", "us_crime_state"], "g1": true, "xnull_FS_agrapa": "40/80", "xnull_FS_grid": "20/80", "g2": false, "harm_flagged": [], "g3": true, "effect_tasks": ["corporate_credit_rating"], "g4": false, "xnull_incumbent_only_promote": "0/80"}

**Verdict: FAIL**
