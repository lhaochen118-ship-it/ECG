# VECTOR W3 — screening (DEVELOPMENT replay, frozen analysis)

**GATE_W3: FAIL**

| test | result |
|---|---|
| R3-01 | PASS |
| R3-02 | PASS |
| R3-03 | NEG |
| R3-04 | PASS |
| R3-05 | PASS |
| R3-06 | REPORTED |
| R3-07 | REPORTED |
| R3-08 | PASS |

## Median TE gain (primary loss) over seeds; deploys/harmful for the primary

| design/task | vec_R2.0_e0.02 | vec_batch | vec_ball | vec_const_phi | scalar_V5 | cand_retrain_HS | CMM | oracle cand | primary dep/harm |
|---|---|---|---|---|---|---|---|---|---|
| E3|bike_sharing_dc | 0.00000 | 0.00397 | 0.00000 | 0.00000 | 0.01060 | -0.00045 | 0.01074 | 0.01074 | 0/0 |
| E3|wind_ireland | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00074 | 0.00101 | 0.00100 | 0.00140 | 0/0 |
| E3b|bike_sharing_dc | 0.00000 | 0.00340 | 0.00000 | 0.00000 | 0.00953 | -0.00023 | 0.00953 | 0.00953 | 0/0 |
| E3b|wind_ireland | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00076 | 0.00112 | 0.00162 | 0.00174 | 0/0 |
| IID|california_housing | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00042 | 0.00050 | 0.00000 | 0.00050 | 0/0 |
| IID|diamonds | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00003 | 0.00000 | 0.00003 | 0/0 |
| IID|employee_salaries | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00030 | 0.00000 | 0.00030 | 0/0 |
| IID|house_prices_ames | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | -0.00031 | 0.00000 | 0.00000 | 0/0 |
| IID|moneyball | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00018 | 0.00000 | 0.00018 | 0/0 |
| IID|qsar_tid_11 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00017 | 0.00000 | 0.00017 | 0/0 |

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
  "n": 300,
  "harmful_cpu": 0.01222097469429355,
  "power_500": 1.0,
  "power_500_all": {
   "direct_target": 1.0,
   "saber_gruss": 0.96,
   "saber_sharp": 0.96,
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
  "n": 300,
  "harmful_cpu": 0.01222097469429355,
  "power_500": 0.82,
  "power_500_all": {
   "direct_target": 1.0,
   "saber_gruss": 0.07,
   "saber_sharp": 0.07,
   "scalar_V5": 1.0,
   "vec": 0.82,
   "vec_sel": 0.36,
   "vec_t3": 0.28,
   "vec_union": 0.71,
   "wltt": 0.0
  },
  "ok": true
 },
 "gap": {
  "harmful": 0,
  "n": 300,
  "harmful_cpu": 0.01222097469429355,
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
  "n": 300,
  "harmful_cpu": 0.01222097469429355,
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

R3-08 X3 CMM match: 30/30

## W3b variants (D-033 follow-up, DEVELOPMENT)

| variant | positive medians /8 | deploys | harmful |
|---|---|---|---|
| vecb_clip_batch | 1 | 6 | 0 |
| vecb_clip_pop | 0 | 0 | 0 |
| vecb_sig_clip_batch | 1 | 6 | 0 |
| vecb_sig_clip_pop | 0 | 0 | 0 |

| variant | E3b|bike_sharing_dc | E3b|wind_ireland | E3|bike_sharing_dc | E3|wind_ireland | IID|california_housing | IID|diamonds | IID|employee_salaries | IID|house_prices_ames | IID|moneyball | IID|qsar_tid_11 |
|---|---|---|---|---|---|---|---|---|---|---|
| vecb_clip_batch | 0.00339 (3/0) | 0.00000 (0/0) | 0.00396 (3/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) |
| vecb_clip_pop | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) |
| vecb_sig_clip_batch | 0.00590 (3/0) | 0.00000 (0/0) | 0.00648 (3/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) |
| vecb_sig_clip_pop | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) |
