# VECTOR W2 — full (frozen analysis)

**GATE_W2: PASS**  (errors: 0)

- G1: PASS
- G2: PASS
- G3: PASS
- G4: PASS
- red flags: 0

## Per-test (registry pass condition)

| test | result |
|---|---|
| V2-01 | PASS |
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
| V2-18 | PASS |
| V2-19 | PASS |
| V2-20 | PASS |
| V2-21 | PASS |
| V2-22 | PASS |
| V2-23 | PASS |

## Moderate cells, n_V = 500 (power / harmful CP upper)

| cell | vec | vec_sel | vec_union | vec_t3 | vec_colopt | scalar_V5 | wltt | saber_sharp | saber_gruss | direct_target |
|---|---|---|---|---|---|---|---|---|---|---|
| M1 | 1.000/0.002 | 1.000/0.002 | 1.000/0.002 | 1.000/0.002 | 0.999/0.002 | 1.000/0.002 | 1.000/0.002 | 0.947/0.002 | 0.947/0.002 | 1.000/0.002 |
| M2 | 0.708/0.002 | 0.344/0.002 | 0.616/0.002 | 0.242/0.002 | 0.072/0.002 | 1.000/0.002 | 0.000/0.002 | 0.089/0.002 | 0.089/0.002 | 1.000/0.002 |
| M3 | 0.999/0.002 | 1.000/0.002 | 1.000/0.002 | 1.000/0.002 | 0.999/0.002 | 1.000/0.002 | 1.000/0.002 | 0.038/0.002 | 0.018/0.002 | 1.000/0.002 |
| M4 | 0.999/0.002 | 0.998/0.002 | 0.999/0.002 | 1.000/0.002 | 0.999/0.002 | 1.000/0.002 | 0.000/0.002 | 0.000/0.002 | 0.000/0.002 | 1.000/0.002 |
| W1 | 0.194/0.006 | 0.044/0.002 | 0.138/0.002 | 0.023/0.002 | 0.000/0.002 | 0.007/0.002 | 0.007/0.002 | 0.002/0.002 | 0.002/0.002 | 0.003/0.002 |
| H1 | 0.971/0.002 | 0.821/0.002 | 0.953/0.002 | 0.741/0.002 | 0.973/0.002 | 0.237/0.002 | 0.663/0.002 | 0.141/0.002 | 0.141/0.002 | 0.936/0.002 |
| S1 | 0.040/0.002 | 0.004/0.002 | 0.025/0.002 | 0.003/0.002 | 0.000/0.002 | 0.982/0.002 | 0.000/0.002 | 0.020/0.002 | 0.020/0.002 | 0.988/0.002 |
| S4 | 0.000/0.002 | 0.000/0.002 | 0.000/0.002 | 0.000/0.002 | 0.000/0.002 | 0.000/0.023 | 0.000/0.002 | 0.000/0.002 | 0.000/0.002 | 0.985/0.002 |
| L1 | 1.000/0.002 | 1.000/0.002 | 1.000/0.002 | 1.000/0.002 | 1.000/0.002 | 1.000/0.002 | 1.000/0.002 | 1.000/0.002 | 1.000/0.002 | 1.000/0.002 |
| M4_samesign | 0.999/0.002 | 0.995/0.002 | 0.999/0.002 | 1.000/0.002 | 0.999/0.002 | 1.000/0.002 | 0.000/0.002 | 0.000/0.002 | 0.000/0.002 | 1.000/0.002 |

## Null cells, vec harmful CP upper by n_V

| cell | 100 | 250 | 500 | 1000 | 2000 |
|---|---|---|---|---|---|
| N1 | 20/5000 (0.0062) | 21/5000 (0.0064) | 25/5000 (0.0074) | 13/5000 (0.0044) | 24/5000 (0.0071) |
| N2 | 10/5000 (0.0037) | 15/5000 (0.0049) | 15/5000 (0.0049) | 9/5000 (0.0034) | 8/5000 (0.0032) |
| N3 | 16/5000 (0.0052) | 10/5000 (0.0037) | 24/5000 (0.0071) | 8/5000 (0.0032) | 16/5000 (0.0052) |
| N4 | 17/5000 (0.0054) | 26/5000 (0.0076) | 26/5000 (0.0076) | 24/5000 (0.0071) | 14/5000 (0.0047) |
| S1 | 0/2000 (0.0018) | 0/2000 (0.0018) | 0/2000 (0.0018) | 0/2000 (0.0018) | 0/2000 (0.0018) |
| S2 | 0/2000 (0.0018) | 0/2000 (0.0018) | 0/2000 (0.0018) | 0/2000 (0.0018) | 0/2000 (0.0018) |
| S3 | 1731/2000 (0.8802) | 2000/2000 (1.0000) | 2000/2000 (1.0000) | 2000/2000 (1.0000) | 2000/2000 (1.0000) |

## G3 / G4 detail

```
{
 "G3": {
  "M1": {
   "gap": 0.05300000000000005,
   "label_reduction": 0.8,
   "cost_vec": 100,
   "cost_saber": 500,
   "ok": true
  },
  "M2": {
   "gap": 0.6184999999999999,
   "label_reduction": 0.5,
   "cost_vec": 1000,
   "cost_saber": 2000,
   "ok": true
  },
  "M3": {
   "gap": 0.961,
   "label_reduction": 0.875,
   "cost_vec": 250,
   "cost_saber": 2000,
   "ok": true
  },
  "M4": {
   "gap": 0.999,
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
   "gap": 0.6184999999999999,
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
   "gap": -0.0010000000000000009,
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
   "gap": 0.999,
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
 "M1": {
  "n": 2000,
  "deploy": 1.0,
  "harmful": 1,
  "harmful_cpu": 0.0027826398346589465,
  "mean_labels": 112.416,
  "power": 0.9995
 },
 "N1": {
  "n": 5000,
  "deploy": 0.004,
  "harmful": 20,
  "harmful_cpu": 0.006170947655532314,
  "mean_labels": 2040.5376,
  "power": 0.0
 }
}
```

## E2E (learned candidates)

```
{
 "H1|250": {
  "n": 2000,
  "deploy": 0.658,
  "power": 0.658,
  "harmful": 0,
  "harmful_cpu": 0.0018427397934059364,
  "mean_gain": 0.00515716575,
  "oracle_learned": 0.01761863055,
  "oracle_fixed": 0.01810755305,
  "regret_vs_learned": 0.012461464800000002,
  "regret_vs_fixed": 0.0129503873
 },
 "H1|500": {
  "n": 2000,
  "deploy": 0.9645,
  "power": 0.9645,
  "harmful": 0,
  "harmful_cpu": 0.0018427397934059364,
  "mean_gain": 0.010044472450000001,
  "oracle_learned": 0.01767207845,
  "oracle_fixed": 0.018118035249999997,
  "regret_vs_learned": 0.0076276059999999994,
  "regret_vs_fixed": 0.008073562800000001
 },
 "M1|250": {
  "n": 2000,
  "deploy": 0.9995,
  "power": 0.9995,
  "harmful": 0,
  "harmful_cpu": 0.0018427397934059364,
  "mean_gain": 0.029985455950000003,
  "oracle_learned": 0.0397944156,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.009808959650000003,
  "regret_vs_fixed": 0.010014544050000001
 },
 "M2|1000": {
  "n": 2000,
  "deploy": 0.9875,
  "power": 0.9875,
  "harmful": 0,
  "harmful_cpu": 0.0018427397934059364,
  "mean_gain": 0.023792742000000002,
  "oracle_learned": 0.03986281030000001,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.0160700683,
  "regret_vs_fixed": 0.016207258000000002
 },
 "M2|500": {
  "n": 2000,
  "deploy": 0.7735,
  "power": 0.7735,
  "harmful": 0,
  "harmful_cpu": 0.0018427397934059364,
  "mean_gain": 0.0133597288,
  "oracle_learned": 0.03985181325,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.02649208445,
  "regret_vs_fixed": 0.0266402712
 },
 "M3|1000": {
  "n": 2000,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.0018427397934059364,
  "mean_gain": 0.0371429433,
  "oracle_learned": 0.039964061450000005,
  "oracle_fixed": 0.04007149374999999,
  "regret_vs_learned": 0.0028211181500000003,
  "regret_vs_fixed": 0.0029285504499999998
 },
 "M3|500": {
  "n": 2000,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.0018427397934059364,
  "mean_gain": 0.034387048,
  "oracle_learned": 0.03996156455,
  "oracle_fixed": 0.04007352685,
  "regret_vs_learned": 0.00557451655,
  "regret_vs_fixed": 0.005686478849999999
 },
 "M4|250": {
  "n": 2000,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.0018427397934059364,
  "mean_gain": 0.030313736850000002,
  "oracle_learned": 0.039871032150000006,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.0095572953,
  "regret_vs_fixed": 0.00968626315
 },
 "M1|1000": {
  "n": 2000,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.0018427397934059364,
  "mean_gain": 0.0373912639,
  "oracle_learned": 0.03977729605,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.00238603215,
  "regret_vs_fixed": 0.002608736100000001
 },
 "M1|500": {
  "n": 2000,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.0018427397934059364,
  "mean_gain": 0.0350813416,
  "oracle_learned": 0.0397551203,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.004673778700000001,
  "regret_vs_fixed": 0.004918658400000001
 },
 "M3|250": {
  "n": 2000,
  "deploy": 0.999,
  "power": 0.999,
  "harmful": 0,
  "harmful_cpu": 0.0018427397934059364,
  "mean_gain": 0.02921349545,
  "oracle_learned": 0.03993822015,
  "oracle_fixed": 0.04007096185,
  "regret_vs_learned": 0.010724724699999999,
  "regret_vs_fixed": 0.0108574664
 },
 "M4|1000": {
  "n": 2000,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.0018427397934059364,
  "mean_gain": 0.037530989300000005,
  "oracle_learned": 0.0398810369,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.0023500476,
  "regret_vs_fixed": 0.0024690107
 },
 "M2|250": {
  "n": 2000,
  "deploy": 0.3455,
  "power": 0.3455,
  "harmful": 0,
  "harmful_cpu": 0.0018427397934059364,
  "mean_gain": 0.0050494333,
  "oracle_learned": 0.039867338,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.0348179047,
  "regret_vs_fixed": 0.0349505667
 },
 "M4|500": {
  "n": 2000,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.0018427397934059364,
  "mean_gain": 0.035033067099999995,
  "oracle_learned": 0.03987345345,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.00484038635,
  "regret_vs_fixed": 0.004966932900000002
 },
 "H1|1000": {
  "n": 2000,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.0018427397934059364,
  "mean_gain": 0.013892880199999999,
  "oracle_learned": 0.0176447165,
  "oracle_fixed": 0.01811447675,
  "regret_vs_learned": 0.0037518363,
  "regret_vs_fixed": 0.004221596549999999
 }
}
```
