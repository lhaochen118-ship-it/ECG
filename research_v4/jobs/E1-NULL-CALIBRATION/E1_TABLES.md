# E1-NULL-CALIBRATION tables

rows 608; ROW 608; failures 0

| kind | task | n | units | any step | harmful | uncert. harmful | mean steps | CRB/base | CRB/LGB_full |
|---|---|---|---|---|---|---|---|---|---|
| perm | bike_sharing_dc | 500 | 25 | 0 | 0 | 25 | 0.00 | 1.0000 | 1.0032 |
| perm | bike_sharing_dc | 2000 | 25 | 3 | 2 | 25 | 1.08 | 1.0004 | 1.0001 |
| perm | california_housing | 500 | 25 | 0 | 0 | 25 | 0.00 | 1.0000 | 1.0095 |
| perm | california_housing | 2000 | 25 | 4 | 4 | 24 | 0.76 | 1.0011 | 1.0000 |
| perm | diamonds | 500 | 25 | 3 | 3 | 25 | 0.20 | 1.0011 | 1.0014 |
| perm | diamonds | 2000 | 25 | 21 | 21 | 25 | 4.96 | 1.0139 | 1.0168 |
| perm | employee_salaries | 500 | 25 | 0 | 0 | 25 | 0.00 | 1.0000 | 1.0046 |
| perm | employee_salaries | 2000 | 25 | 0 | 0 | 22 | 0.00 | 1.0000 | 1.0010 |
| perm | house_prices_ames | 500 | 25 | 0 | 0 | 25 | 0.00 | 1.0000 | 0.9998 |
| perm | house_prices_ames | 2000 | 25 | 2 | 2 | 23 | 0.24 | 1.0009 | 1.0036 |
| perm | moneyball | 500 | 25 | 0 | 0 | 22 | 0.00 | 1.0000 | 1.0032 |
| perm | moneyball | 2000 | 25 | 0 | 0 | 22 | 0.00 | 1.0000 | 1.0065 |
| perm | qsar_tid_11 | 500 | 25 | 0 | 0 | 25 | 0.00 | 1.0000 | 1.0027 |
| perm | qsar_tid_11 | 2000 | 25 | 0 | 0 | 25 | 0.00 | 1.0000 | 1.0015 |
| perm | wind_ireland | 500 | 25 | 0 | 0 | 25 | 0.00 | 1.0000 | 1.0051 |
| perm | wind_ireland | 2000 | 25 | 0 | 0 | 24 | 0.00 | 1.0000 | 1.0013 |
| teach | bike_sharing_dc | 500 | 13 | 0 | 0 | 4 | 0.00 | 1.0000 | 1.0802 |
| teach | bike_sharing_dc | 2000 | 13 | 1 | 0 | 4 | 0.08 | 0.9980 | 1.0453 |
| teach | california_housing | 500 | 13 | 0 | 0 | 5 | 0.00 | 1.0000 | 1.0551 |
| teach | california_housing | 2000 | 13 | 4 | 0 | 4 | 0.92 | 0.9956 | 1.0418 |
| teach | diamonds | 500 | 13 | 0 | 0 | 8 | 0.00 | 1.0000 | 1.0429 |
| teach | diamonds | 2000 | 13 | 3 | 0 | 4 | 3.15 | 0.9873 | 1.0395 |
| teach | employee_salaries | 500 | 13 | 1 | 0 | 3 | 0.62 | 0.9864 | 1.0203 |
| teach | employee_salaries | 2000 | 13 | 6 | 0 | 2 | 4.46 | 0.9542 | 1.0812 |
| teach | house_prices_ames | 500 | 13 | 0 | 0 | 11 | 0.00 | 1.0000 | 1.0331 |
| teach | house_prices_ames | 2000 | 13 | 0 | 0 | 13 | 0.00 | 1.0000 | 1.0200 |
| teach | moneyball | 500 | 13 | 0 | 0 | 9 | 0.00 | 1.0000 | 1.0302 |
| teach | moneyball | 2000 | 13 | 1 | 0 | 8 | 0.31 | 0.9999 | 1.0173 |
| teach | qsar_tid_11 | 500 | 13 | 0 | 0 | 12 | 0.00 | 1.0000 | 1.0922 |
| teach | qsar_tid_11 | 2000 | 13 | 0 | 0 | 12 | 0.00 | 1.0000 | 1.0738 |
| teach | wind_ireland | 500 | 13 | 0 | 0 | 11 | 0.00 | 1.0000 | 1.0334 |
| teach | wind_ireland | 2000 | 13 | 1 | 0 | 7 | 0.08 | 0.9996 | 1.0222 |

## Gate

```
{
 "perm_units": 400,
 "perm_any_step": 33,
 "perm_any_wilson": [
  0.05934587622971528,
  0.1135968895394223
 ],
 "c1": false,
 "perm_harmful": 32,
 "perm_harm_wilson": [
  0.05723575041013351,
  0.11075457683067555
 ],
 "c2": false,
 "teach_units": 208,
 "teach_harmful": 0,
 "teach_harm_wilson": [
  0.0,
  0.018133649768460082
 ],
 "c3": true,
 "failures": 0,
 "noop_ok": true,
 "c4": true
}
```

## Extra

```
{
 "uncert_harmful_perm": 387,
 "uncert_harmful_teach": 117,
 "teach_any_step": 17,
 "teach_log_crb_vs_base": [
  -0.005211041687514085,
  -0.008636337490208566,
  -0.0023560401133042317
 ],
 "log_crb_vs_full_all": [
  0.017344883124809446,
  0.014678297928786173,
  0.019927359746615064
 ],
 "step_kinds": {
  "CONST": 44,
  "SHAPE": 122,
  "PAIR": 116,
  "LIN": 24
 },
 "fit_s_median": 10.53312063217163,
 "fit_s_max": 324.24723052978516
}
```

**Verdict: FAIL**
