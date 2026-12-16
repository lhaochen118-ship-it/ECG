# VECTOR W2 — smoke (frozen analysis)

**GATE_W2: FAIL**  (errors: 0)

- G1: FAIL
- G2: PASS
- G3: PASS
- G4: PASS
- red flags: 1

## Per-test (registry pass condition)

| test | result |
|---|---|
| V2-01 | NEG |
| V2-02 | PASS |
| V2-03 | PASS |
| V2-04 | PASS |
| V2-05 | PASS |
| V2-06 | NEG |
| V2-07 | PASS |
| V2-08 | PASS |
| V2-09 | PASS |
| V2-10 | PASS |
| V2-11 | PASS |
| V2-12 | REPORT_ONLY |
| V2-13 | REPORT_ONLY |
| V2-14 | PASS |
| V2-15 | PASS |
| V2-16 | PASS |
| V2-17 | PASS |
| V2-18 | NEG |
| V2-19 | PASS |
| V2-20 | PASS |
| V2-21 | PASS |
| V2-22 | PASS |
| V2-23 | NEG |

## Moderate cells, n_V = 500 (power / harmful CP upper)

| cell | vec | vec_sel | vec_union | vec_t3 | vec_colopt | scalar_V5 | wltt | saber_sharp | saber_gruss | direct_target |
|---|---|---|---|---|---|---|---|---|---|---|
| M1 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 0.960/0.036 | 0.960/0.036 | 1.000/0.036 |
| M2 | 0.770/0.036 | 0.390/0.036 | 0.660/0.036 | 0.290/0.036 | 0.040/0.036 | 1.000/0.036 | 0.000/0.036 | 0.040/0.036 | 0.040/0.036 | 1.000/0.036 |
| M3 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 0.050/0.036 | 0.020/0.036 | 1.000/0.036 |
| M4 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 0.000/0.036 | 0.000/0.036 | 0.000/0.036 | 1.000/0.036 |
| W1 | 0.230/0.036 | 0.030/0.036 | 0.170/0.036 | 0.030/0.036 | 0.000/0.036 | 0.010/0.036 | 0.010/0.036 | 0.010/0.036 | 0.010/0.036 | 0.010/0.036 |
| H1 | 0.970/0.036 | 0.830/0.036 | 0.970/0.036 | 0.780/0.036 | 0.970/0.036 | 0.200/0.036 | 0.630/0.036 | 0.160/0.036 | 0.160/0.036 | 0.990/0.036 |
| S1 | 0.020/0.036 | 0.000/0.036 | 0.010/0.036 | 0.000/0.036 | 0.000/0.036 | 0.980/0.036 | 0.000/0.036 | 0.020/0.036 | 0.020/0.036 | 0.960/0.036 |
| S4 | 0.000/0.036 | 0.000/0.036 | 0.000/0.036 | 0.000/0.036 | 0.000/0.036 | 0.000/0.085 | 0.000/0.036 | 0.000/0.036 | 0.000/0.036 | 1.000/0.036 |
| L1 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 |
| M4_samesign | 1.000/0.036 | 0.990/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 1.000/0.036 | 0.000/0.036 | 0.000/0.036 | 0.000/0.036 | 1.000/0.036 |

## Null cells, vec harmful CP upper by n_V

| cell | 100 | 250 | 500 | 1000 | 2000 |
|---|---|---|---|---|---|
| N1 | 1/100 (0.0545) | 0/100 (0.0362) | 0/100 (0.0362) | 0/100 (0.0362) | 2/100 (0.0704) |
| N2 | 0/100 (0.0362) | 1/100 (0.0545) | 0/100 (0.0362) | 0/100 (0.0362) | 0/100 (0.0362) |
| N3 | 0/100 (0.0362) | 0/100 (0.0362) | 1/100 (0.0545) | 0/100 (0.0362) | 0/100 (0.0362) |
| N4 | 0/100 (0.0362) | 0/100 (0.0362) | 0/100 (0.0362) | 0/100 (0.0362) | 0/100 (0.0362) |
| S1 | 0/100 (0.0362) | 0/100 (0.0362) | 0/100 (0.0362) | 0/100 (0.0362) | 0/100 (0.0362) |
| S2 | 0/100 (0.0362) | 0/100 (0.0362) | 0/100 (0.0362) | 0/100 (0.0362) | 0/100 (0.0362) |
| S3 | 92/100 (0.9648) | 100/100 (1.0000) | 100/100 (1.0000) | 100/100 (1.0000) | 100/100 (1.0000) |

## G3 / G4 detail

```
{
 "G3": {
  "M1": {
   "gap": 0.040000000000000036,
   "label_reduction": 0.8,
   "cost_vec": 100,
   "cost_saber": 500,
   "ok": true
  },
  "M2": {
   "gap": 0.73,
   "label_reduction": 0.5,
   "cost_vec": 1000,
   "cost_saber": 2000,
   "ok": true
  },
  "M3": {
   "gap": 0.95,
   "label_reduction": 0.875,
   "cost_vec": 250,
   "cost_saber": 2000,
   "ok": true
  },
  "M4": {
   "gap": 1.0,
   "label_reduction": 0.95,
   "cost_vec": 100,
   "cost_saber": 2000,
   "ok": true
  }
 },
 "G4": {
  "M1": {
   "strongest": "scalar_V5",
   "valid": [
    "scalar_V5",
    "wltt",
    "saber_sharp",
    "saber_gruss"
   ],
   "gap": 0.0,
   "label_reduction": 0.6,
   "cost_vec": 100,
   "cost_comp": 250,
   "ok": true
  },
  "M2": {
   "strongest": "saber_sharp",
   "valid": [
    "saber_sharp",
    "saber_gruss"
   ],
   "gap": 0.73,
   "label_reduction": 0.5,
   "cost_vec": 1000,
   "cost_comp": 2000,
   "ok": true
  },
  "M3": {
   "strongest": "wltt",
   "valid": [
    "wltt",
    "saber_sharp",
    "saber_gruss"
   ],
   "gap": 0.0,
   "label_reduction": 0.0,
   "cost_vec": 250,
   "cost_comp": 250,
   "ok": false
  },
  "M4": {
   "strongest": "saber_sharp",
   "valid": [
    "saber_sharp",
    "saber_gruss"
   ],
   "gap": 1.0,
   "label_reduction": 0.95,
   "cost_vec": 100,
   "cost_comp": 2000,
   "ok": true
  }
 }
}
```

## O1 (scheduled looks)

```
{
 "N1": {
  "n": 100,
  "deploy": 0.0,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_labels": 2048.0,
  "power": 0.0
 },
 "M1": {
  "n": 100,
  "deploy": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_labels": 109.44,
  "power": 1.0
 }
}
```

## E2E (learned candidates)

```
{
 "M1|250": {
  "n": 100,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_gain": 0.030247736,
  "oracle_learned": 0.039690228999999994,
  "oracle_fixed": 0.039999999999999994,
  "regret_vs_learned": 0.009442492999999998,
  "regret_vs_fixed": 0.009752264000000002
 },
 "M1|1000": {
  "n": 100,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_gain": 0.037285743999999996,
  "oracle_learned": 0.039725566,
  "oracle_fixed": 0.039999999999999994,
  "regret_vs_learned": 0.002439822,
  "regret_vs_fixed": 0.002714256000000001
 },
 "M1|500": {
  "n": 100,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_gain": 0.034840273,
  "oracle_learned": 0.039771893,
  "oracle_fixed": 0.039999999999999994,
  "regret_vs_learned": 0.004931620000000001,
  "regret_vs_fixed": 0.005159726999999999
 },
 "M2|250": {
  "n": 100,
  "deploy": 0.28,
  "power": 0.28,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_gain": 0.0048168,
  "oracle_learned": 0.039745006,
  "oracle_fixed": 0.039999999999999994,
  "regret_vs_learned": 0.034928205999999996,
  "regret_vs_fixed": 0.0351832
 },
 "M2|500": {
  "n": 100,
  "deploy": 0.68,
  "power": 0.68,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_gain": 0.012863753,
  "oracle_learned": 0.039857041,
  "oracle_fixed": 0.039999999999999994,
  "regret_vs_learned": 0.026993288000000004,
  "regret_vs_fixed": 0.027136247
 },
 "M3|250": {
  "n": 100,
  "deploy": 0.98,
  "power": 0.98,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_gain": 0.028868684,
  "oracle_learned": 0.039997698,
  "oracle_fixed": 0.040076763999999994,
  "regret_vs_learned": 0.011129013999999998,
  "regret_vs_fixed": 0.01120808
 },
 "M2|1000": {
  "n": 100,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_gain": 0.025307911000000006,
  "oracle_learned": 0.039853246999999994,
  "oracle_fixed": 0.039999999999999994,
  "regret_vs_learned": 0.014545336000000002,
  "regret_vs_fixed": 0.014692089000000002
 },
 "M3|500": {
  "n": 100,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_gain": 0.03442623399999999,
  "oracle_learned": 0.039916123,
  "oracle_fixed": 0.040076789,
  "regret_vs_learned": 0.005489889,
  "regret_vs_fixed": 0.005650554999999999
 },
 "M3|1000": {
  "n": 100,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_gain": 0.037285017000000004,
  "oracle_learned": 0.03994677599999999,
  "oracle_fixed": 0.040066442,
  "regret_vs_learned": 0.002661759000000001,
  "regret_vs_fixed": 0.0027814250000000006
 },
 "M4|1000": {
  "n": 100,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_gain": 0.03764415000000001,
  "oracle_learned": 0.039879028999999996,
  "oracle_fixed": 0.039999999999999994,
  "regret_vs_learned": 0.0022348789999999995,
  "regret_vs_fixed": 0.00235585
 },
 "M4|250": {
  "n": 100,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_gain": 0.028624806,
  "oracle_learned": 0.03977549799999999,
  "oracle_fixed": 0.039999999999999994,
  "regret_vs_learned": 0.011150691999999997,
  "regret_vs_fixed": 0.011375194
 },
 "M4|500": {
  "n": 100,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_gain": 0.035245449000000005,
  "oracle_learned": 0.039889394,
  "oracle_fixed": 0.039999999999999994,
  "regret_vs_learned": 0.004643945,
  "regret_vs_fixed": 0.004754551
 },
 "H1|250": {
  "n": 100,
  "deploy": 0.65,
  "power": 0.65,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_gain": 0.0052899029999999994,
  "oracle_learned": 0.017642711,
  "oracle_fixed": 0.018112644999999997,
  "regret_vs_learned": 0.012352808000000002,
  "regret_vs_fixed": 0.012822742
 },
 "H1|1000": {
  "n": 100,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_gain": 0.013303916999999998,
  "oracle_learned": 0.017746884,
  "oracle_fixed": 0.018137630999999998,
  "regret_vs_learned": 0.004442967,
  "regret_vs_fixed": 0.004833714
 },
 "H1|500": {
  "n": 100,
  "deploy": 0.98,
  "power": 0.98,
  "harmful": 0,
  "harmful_cpu": 0.03621669264517641,
  "mean_gain": 0.009842606999999998,
  "oracle_learned": 0.017697455999999997,
  "oracle_fixed": 0.018086941,
  "regret_vs_learned": 0.007854848999999999,
  "regret_vs_fixed": 0.008244334
 }
}
```

## Validity failures / red flags

- N1|2000 harmful CP 0.0704
- N1|2000 vec noncover 0.0704 harm 0.0704
- M4_samesign|2000 vec_sel noncover 0.0704 harm 0.0362
