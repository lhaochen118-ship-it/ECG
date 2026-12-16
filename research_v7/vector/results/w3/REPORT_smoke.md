# VECTOR W3 — smoke (DEVELOPMENT replay, frozen analysis)

**GATE_W3: FAIL**

| test | result |
|---|---|
| R3-01 | PASS |
| R3-02 | PASS |
| R3-03 | NEG |
| R3-04 | PASS |
| R3-05 | NEG |
| R3-06 | REPORTED |
| R3-07 | REPORTED |
| R3-08 | PASS |

## Median TE gain (primary loss) over seeds; deploys/harmful for the primary

| design/task | vec_R2.0_e0.02 | vec_batch | vec_ball | vec_const_phi | scalar_V5 | cand_retrain_HS | CMM | oracle cand | primary dep/harm |
|---|---|---|---|---|---|---|---|---|---|
| E3|bike_sharing_dc | 0.00000 | 0.00397 | 0.00000 | 0.00000 | 0.01074 | -0.00045 | 0.01074 | 0.01074 | 0/0 |
| E3b|wind_ireland | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00071 | 0.00129 | 0.00184 | 0.00190 | 0/0 |
| IID|moneyball | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00008 | 0.00000 | 0.00008 | 0/0 |

## R3-06 sensitivity (deploys over all real units)

- vec_R0.5_e0.0: deploys 0, harmful 0
- vec_R0.5_e0.02: deploys 0, harmful 0
- vec_R0.5_e0.05: deploys 0, harmful 0
- vec_R1.0_e0.0: deploys 0, harmful 0
- vec_R1.0_e0.02: deploys 0, harmful 0
- vec_R1.0_e0.05: deploys 0, harmful 0
- vec_R2.0_e0.0: deploys 0, harmful 0
- vec_R2.0_e0.02: deploys 0, harmful 0
- vec_R2.0_e0.05: deploys 0, harmful 0
- vec_R4.0_e0.0: deploys 0, harmful 0
- vec_R4.0_e0.02: deploys 0, harmful 0
- vec_R4.0_e0.05: deploys 0, harmful 0

## R3-04 semi-synthetic

```
{
 "none": {
  "harmful": 0,
  "n": 60,
  "harmful_cpu": 0.05962949228616691,
  "power_500": 1.0,
  "power_500_all": {
   "direct_target": 1.0,
   "saber_gruss": 1.0,
   "saber_sharp": 1.0,
   "scalar_V5": 1.0,
   "vec": 1.0,
   "vec_sel": 1.0,
   "vec_t3": 1.0,
   "vec_union": 1.0,
   "wltt": 1.0
  },
  "ok": true
 },
 "select": {
  "harmful": 0,
  "n": 60,
  "harmful_cpu": 0.05962949228616691,
  "power_500": 0.75,
  "power_500_all": {
   "direct_target": 1.0,
   "saber_gruss": 0.05,
   "saber_sharp": 0.05,
   "scalar_V5": 1.0,
   "vec": 0.75,
   "vec_sel": 0.4,
   "vec_t3": 0.3,
   "vec_union": 0.75,
   "wltt": 0.0
  },
  "ok": true
 },
 "gap": {
  "harmful": 0,
  "n": 60,
  "harmful_cpu": 0.05962949228616691,
  "power_500": 1.0,
  "power_500_all": {
   "direct_target": 1.0,
   "saber_gruss": 0.0,
   "saber_sharp": 0.0,
   "scalar_V5": 1.0,
   "vec": 1.0,
   "vec_sel": 1.0,
   "vec_t3": 1.0,
   "vec_union": 1.0,
   "wltt": 0.0
  },
  "ok": true
 },
 "null_shift": {
  "harmful": 0,
  "n": 60,
  "harmful_cpu": 0.05962949228616691,
  "power_500": 0.0,
  "power_500_all": {
   "direct_target": 0.0,
   "saber_gruss": 0.0,
   "saber_sharp": 0.0,
   "scalar_V5": 0.0,
   "vec": 0.0,
   "vec_sel": 0.0,
   "vec_t3": 0.0,
   "vec_union": 0.0,
   "wltt": 0.0
  },
  "ok": true
 }
}
```

R3-08 X3 CMM match: 3/3
