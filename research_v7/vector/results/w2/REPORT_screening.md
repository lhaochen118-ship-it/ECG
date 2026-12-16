# VECTOR W2 — screening (frozen analysis)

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
| M1 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 0.954/0.007 | 0.954/0.007 | 1.000/0.007 |
| M2 | 0.766/0.007 | 0.350/0.007 | 0.682/0.007 | 0.244/0.007 | 0.048/0.007 | 1.000/0.007 | 0.000/0.007 | 0.098/0.007 | 0.098/0.007 | 1.000/0.007 |
| M3 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 0.998/0.007 | 1.000/0.007 | 1.000/0.007 | 0.036/0.007 | 0.010/0.007 | 1.000/0.007 |
| M4 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 0.000/0.007 | 0.000/0.007 | 0.000/0.007 | 1.000/0.007 |
| W1 | 0.210/0.014 | 0.054/0.007 | 0.170/0.007 | 0.036/0.007 | 0.000/0.007 | 0.008/0.007 | 0.008/0.007 | 0.000/0.007 | 0.000/0.007 | 0.010/0.007 |
| H1 | 0.972/0.007 | 0.796/0.007 | 0.960/0.007 | 0.714/0.007 | 0.976/0.007 | 0.232/0.007 | 0.654/0.007 | 0.124/0.007 | 0.124/0.007 | 0.930/0.007 |
| S1 | 0.042/0.007 | 0.006/0.007 | 0.028/0.007 | 0.002/0.007 | 0.000/0.007 | 0.994/0.007 | 0.000/0.007 | 0.014/0.007 | 0.014/0.007 | 0.978/0.007 |
| S4 | 0.000/0.007 | 0.000/0.007 | 0.000/0.007 | 0.000/0.007 | 0.000/0.007 | 0.000/0.039 | 0.000/0.007 | 0.000/0.007 | 0.000/0.007 | 0.988/0.007 |
| L1 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 | 1.000/0.007 |
| M4_samesign | 0.998/0.007 | 0.994/0.007 | 0.998/0.007 | 1.000/0.007 | 0.998/0.007 | 1.000/0.007 | 0.000/0.007 | 0.000/0.007 | 0.000/0.007 | 1.000/0.007 |

## Null cells, vec harmful CP upper by n_V

| cell | 100 | 250 | 500 | 1000 | 2000 |
|---|---|---|---|---|---|
| N1 | 5/500 (0.0232) | 3/500 (0.0174) | 2/500 (0.0144) | 2/500 (0.0144) | 0/500 (0.0074) |
| N2 | 2/500 (0.0144) | 1/500 (0.0111) | 2/500 (0.0144) | 2/500 (0.0144) | 0/500 (0.0074) |
| N3 | 2/500 (0.0144) | 0/500 (0.0074) | 2/500 (0.0144) | 3/500 (0.0174) | 2/500 (0.0144) |
| N4 | 0/500 (0.0074) | 0/500 (0.0074) | 4/500 (0.0204) | 2/500 (0.0144) | 0/500 (0.0074) |
| S1 | 0/500 (0.0074) | 0/500 (0.0074) | 0/500 (0.0074) | 0/500 (0.0074) | 0/500 (0.0074) |
| S2 | 0/500 (0.0074) | 0/500 (0.0074) | 0/500 (0.0074) | 0/500 (0.0074) | 0/500 (0.0074) |
| S3 | 427/500 (0.8838) | 499/500 (0.9999) | 500/500 (1.0000) | 500/500 (1.0000) | 500/500 (1.0000) |

## G3 / G4 detail

```
{
 "G3": {
  "M1": {
   "gap": 0.04600000000000004,
   "label_reduction": 0.8,
   "cost_vec": 100,
   "cost_saber": 500,
   "ok": true
  },
  "M2": {
   "gap": 0.668,
   "label_reduction": 0.5,
   "cost_vec": 1000,
   "cost_saber": 2000,
   "ok": true
  },
  "M3": {
   "gap": 0.964,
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
   "gap": 0.668,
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
  "n": 500,
  "deploy": 0.006,
  "harmful": 3,
  "harmful_cpu": 0.017433673725913514,
  "mean_labels": 2036.48,
  "power": 0.0
 },
 "M1": {
  "n": 500,
  "deploy": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_labels": 116.096,
  "power": 1.0
 }
}
```

## E2E (learned candidates)

```
{
 "H1|1000": {
  "n": 500,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_gain": 0.013855949000000001,
  "oracle_learned": 0.017685608199999998,
  "oracle_fixed": 0.0181023538,
  "regret_vs_learned": 0.0038296592,
  "regret_vs_fixed": 0.004246404800000001
 },
 "M1|250": {
  "n": 500,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_gain": 0.0297903656,
  "oracle_learned": 0.039788301400000003,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.0099979358,
  "regret_vs_fixed": 0.010209634400000002
 },
 "M3|1000": {
  "n": 500,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_gain": 0.0371818192,
  "oracle_learned": 0.0399285822,
  "oracle_fixed": 0.0400763728,
  "regret_vs_learned": 0.0027467630000000006,
  "regret_vs_fixed": 0.0028945536
 },
 "M4|500": {
  "n": 500,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_gain": 0.035152751600000004,
  "oracle_learned": 0.03989138560000001,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.004738634,
  "regret_vs_fixed": 0.004847248400000001
 },
 "M1|500": {
  "n": 500,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_gain": 0.0349769646,
  "oracle_learned": 0.039778583,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.0048016184,
  "regret_vs_fixed": 0.005023035400000001
 },
 "M3|250": {
  "n": 500,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_gain": 0.029025409199999998,
  "oracle_learned": 0.0399264224,
  "oracle_fixed": 0.040067609399999995,
  "regret_vs_learned": 0.010901013200000002,
  "regret_vs_fixed": 0.0110422002
 },
 "H1|500": {
  "n": 500,
  "deploy": 0.962,
  "power": 0.962,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_gain": 0.010140067199999998,
  "oracle_learned": 0.017627933,
  "oracle_fixed": 0.018105043600000002,
  "regret_vs_learned": 0.0074878658,
  "regret_vs_fixed": 0.007964976399999999
 },
 "M2|250": {
  "n": 500,
  "deploy": 0.33,
  "power": 0.33,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_gain": 0.004966168400000001,
  "oracle_learned": 0.0398853074,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.034919139,
  "regret_vs_fixed": 0.0350338316
 },
 "M4|1000": {
  "n": 500,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_gain": 0.03746705040000001,
  "oracle_learned": 0.0398787508,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.0024117004,
  "regret_vs_fixed": 0.0025329496000000003
 },
 "M1|1000": {
  "n": 500,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_gain": 0.037329056,
  "oracle_learned": 0.039742862600000005,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.0024138066,
  "regret_vs_fixed": 0.0026709440000000006
 },
 "M2|500": {
  "n": 500,
  "deploy": 0.792,
  "power": 0.792,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_gain": 0.0140296296,
  "oracle_learned": 0.039879205200000004,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.0258495756,
  "regret_vs_fixed": 0.0259703704
 },
 "M4|250": {
  "n": 500,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_gain": 0.0306651634,
  "oracle_learned": 0.03986945179999999,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.0092042884,
  "regret_vs_fixed": 0.0093348366
 },
 "H1|250": {
  "n": 500,
  "deploy": 0.688,
  "power": 0.688,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_gain": 0.005528624199999999,
  "oracle_learned": 0.0175918932,
  "oracle_fixed": 0.0181158814,
  "regret_vs_learned": 0.012063269,
  "regret_vs_fixed": 0.0125872572
 },
 "M2|1000": {
  "n": 500,
  "deploy": 0.988,
  "power": 0.988,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_gain": 0.0242420424,
  "oracle_learned": 0.0398810366,
  "oracle_fixed": 0.04,
  "regret_vs_learned": 0.0156389942,
  "regret_vs_fixed": 0.0157579576
 },
 "M3|500": {
  "n": 500,
  "deploy": 1.0,
  "power": 1.0,
  "harmful": 0,
  "harmful_cpu": 0.007350610051907784,
  "mean_gain": 0.034223826400000004,
  "oracle_learned": 0.0399690428,
  "oracle_fixed": 0.040075212,
  "regret_vs_learned": 0.0057452164,
  "regret_vs_fixed": 0.005851385600000001
 }
}
```
