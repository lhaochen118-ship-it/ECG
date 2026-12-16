# VECTOR W3 — full (DEVELOPMENT replay, frozen analysis)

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
| E3|bike_sharing_dc | 0.00000 | 0.00359 | 0.00000 | 0.00000 | 0.01025 | -0.00044 | 0.01032 | 0.01031 | 0/0 |
| E3|wind_ireland | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00073 | 0.00115 | 0.00122 | 0.00153 | 0/0 |
| E3b|bike_sharing_dc | 0.00000 | 0.00325 | 0.00000 | 0.00000 | 0.01030 | 0.00002 | 0.01039 | 0.01052 | 0/0 |
| E3b|wind_ireland | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00077 | 0.00114 | 0.00138 | 0.00158 | 0/0 |
| IID|california_housing | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00036 | 0.00038 | 0.00015 | 0.00038 | 0/0 |
| IID|diamonds | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00003 | 0.00000 | 0.00003 | 0/0 |
| IID|employee_salaries | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00019 | 0.00000 | 0.00019 | 0/0 |
| IID|house_prices_ames | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00018 | 0.00000 | 0.00027 | 0/0 |
| IID|moneyball | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00005 | 0.00000 | 0.00006 | 0/0 |
| IID|qsar_tid_11 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00026 | 0.00002 | 0.00026 | 0/0 |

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
  "n": 1500,
  "harmful_cpu": 0.002456231484198528,
  "power_500": 1.0,
  "power_500_all": {
   "direct_target": 1.0,
   "saber_gruss": 0.956,
   "saber_sharp": 0.956,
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
  "n": 1500,
  "harmful_cpu": 0.002456231484198528,
  "power_500": 0.782,
  "power_500_all": {
   "direct_target": 1.0,
   "saber_gruss": 0.11,
   "saber_sharp": 0.11,
   "scalar_V5": 1.0,
   "vec": 0.782,
   "vec_sel": 0.35,
   "vec_t3": 0.256,
   "vec_union": 0.706,
   "wltt": 0.0
  },
  "ok": true
 },
 "gap": {
  "harmful": 0,
  "n": 1500,
  "harmful_cpu": 0.002456231484198528,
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
  "harmful": 4,
  "n": 1500,
  "harmful_cpu": 0.006813531732916779,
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

R3-08 X3 CMM match: 100/100

## W3b variants (D-033 follow-up, DEVELOPMENT)

| variant | positive medians /8 | deploys | harmful |
|---|---|---|---|
| vecb_clip_batch | 1 | 20 | 0 |
| vecb_clip_pop | 0 | 0 | 0 |
| vecb_sig_clip_batch | 1 | 20 | 0 |
| vecb_sig_clip_pop | 0 | 0 | 0 |

| variant | E3b|bike_sharing_dc | E3b|wind_ireland | E3|bike_sharing_dc | E3|wind_ireland | IID|california_housing | IID|diamonds | IID|employee_salaries | IID|house_prices_ames | IID|moneyball | IID|qsar_tid_11 |
|---|---|---|---|---|---|---|---|---|---|---|
| vecb_clip_batch | 0.00323 (10/0) | 0.00000 (0/0) | 0.00358 (10/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) |
| vecb_clip_pop | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) |
| vecb_sig_clip_batch | 0.00589 (10/0) | 0.00000 (0/0) | 0.00595 (10/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) |
| vecb_sig_clip_pop | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) | 0.00000 (0/0) |
