# G0-C baseline panel (screen partition, 23 tasks x 3 seeds)

Source: Kaggle RTX PRO 6000 run (e10, v2); 620 rows, 565 ROW. Primary metric per task (lower is better: logloss / rmse / mae); mean over 3 seeds.

| task | regime | metric | egc | egc_refit | memory | tabicl | tabpfn35 | catboost | lightgbm | xgboost | realmlp |
|---|---|---|---|---|---|---|---|---|---|---|---|
| credit_approval | iid_mixed | logloss | 0.3843 | 0.3734 | 0.344 | 0.3131 | 0.3134 | 0.3329 | 0.3421 | 0.3666 | 0.3651 |
| horse_colic | iid_mixed | logloss | 0.4396 | 0.4135 | 0.4127 | 0.3501 | 0.3311 | 0.3564 | 0.4198 | 0.3491 | 0.5249 |
| sick_thyroid | iid_mixed | logloss | 0.1005 | 0.09616 | 0.1118 | 0.02883 | 0.02247 | 0.02947 | 0.03467 | 0.03162 | 0.07654 |
| bank_customer_churn | iid_mixed | logloss | 0.357 | 0.3496 | 0.3772 | 0.3252 | 0.3192 | 0.3259 | 0.3333 | 0.3356 | 0.345 |
| pbcseq | grouped | logloss | 0.7409 | 0.722 | 0.7543 | 0.6747 | 0.6061 | 0.7553 | 0.778 | 0.6798 | 0.7134 |
| eucalyptus | grouped | logloss | 0.5883 | 0.5812 | 0.5639 | 0.4962 | 0.4713 | 0.4954 | 0.517 | 0.5589 | 0.7087 |
| moneyball | grouped | rmse | 31.48 | 29.96 | 26.98 | 23.47 | 23.5 | 25.12 | 26.42 | 26.54 | 23.45 |
| electricity_nsw | temporal | logloss | 0.6511 | 0.6745 | 0.909 | 0.7478 | 0.707 | 0.7836 | 0.8284 | 0.8596 | 0.8576 |
| online_news | temporal | mae | 2952 | 2873 | 2986 | 3103 | 2851 | 3161 | 3340 | 3336 | 2929 |
| bike_sharing_dc | temporal | rmse | 143.5 | 140.4 | 181.4 | 130.6 | 130.3 | 128 | 128.4 | 127.9 | 132 |
| wind_ireland | temporal | rmse | 3.593 | 3.54 | 3.236 | 3.007 | 2.978 | 3.092 | 3.133 | 3.19 | 3.104 |
| bioresponse | high_dim | logloss | n/a | n/a | n/a | 0.456 | 0.4247 | 0.4435 | 0.4518 | 0.4422 | 0.5207 |
| hiva_agnostic | high_dim | logloss | n/a | n/a | n/a | 0.1931 | 0.1743 | 0.1751 | 0.1738 | 0.1739 | 0.1972 |
| ova_breast | high_dim | logloss | n/a | n/a | n/a | 0.1113 | 0.1052 | 0.1123 | 0.1501 | 0.1333 | 0.1471 |
| santander_value | high_dim | mae | n/a | n/a | n/a | 4.744e+06 | 4.521e+06 | 4.884e+06 | 4.758e+06 | 4.919e+06 | 5.197e+06 |
| click_prediction | highcard_rare | logloss | 0.4487 | 0.4466 | 0.4405 | 0.4708 | 0.4209 | 0.4201 | 0.4242 | 0.4462 | 0.467 |
| satellite | highcard_rare | logloss | 0.06555 | 0.06625 | 0.02507 | 0.01394 | 0.01472 | 0.0235 | 0.02394 | 0.02283 | 0.06676 |
| kick | highcard_rare | logloss | 0.3289 | 0.3239 | 0.3453 | 0.2955 | 0.2854 | 0.3006 | 0.3201 | 0.3296 | 0.3289 |
| creditcard_fraud | highcard_rare | logloss | n/a | n/a | 0.01024 | 0.003757 | 0.003322 | 0.004655 | 0.007307 | 0.003684 | 0.05248 |
| aps_failure | large_missing | logloss | n/a | n/a | n/a | 0.02079 | 0.02138 | 0.02512 | 0.0274 | 0.02642 | 0.07596 |
| diamonds | large_missing | rmse | 925.1 | 873.1 | 763.2 | 539.3 | 531 | 590.7 | 614.8 | 587.2 | 582.3 |
| porto_seguro | large_missing | logloss | 0.1593 | 0.1594 | 0.1592 | 0.1557 | 0.1538 | 0.1545 | 0.1574 | 0.1567 | 0.1677 |
| kdd98 | large_missing | logloss | n/a | n/a | n/a | 0.3543 | 0.3521 | 0.3535 | 0.36 | 0.3631 | 0.3677 |

## Mean rank over 23 tasks (models available on all tasks; 1 = best)

| model | mean rank | wins |
|---|---|---|
| tabpfn35 | 1.48 | 16 |
| tabicl | 2.70 | 3 |
| catboost | 3.22 | 1 |
| xgboost | 4.09 | 1 |
| lightgbm | 4.43 | 1 |
| realmlp | 5.09 | 1 |

## EGC on its envelope (n_train capped 2,000, d<=300)

| task | egc | egc_refit | memory | best other | best other model |
|---|---|---|---|---|---|
| credit_approval | 0.3843 | 0.3734 | 0.344 | 0.3131 | tabicl |
| horse_colic | 0.4396 | 0.4135 | 0.4127 | 0.3311 | tabpfn35 |
| sick_thyroid | 0.1005 | 0.09616 | 0.1118 | 0.02247 | tabpfn35 |
| bank_customer_churn | 0.357 | 0.3496 | 0.3772 | 0.3192 | tabpfn35 |
| pbcseq | 0.7409 | 0.722 | 0.7543 | 0.6061 | tabpfn35 |
| eucalyptus | 0.5883 | 0.5812 | 0.5639 | 0.4713 | tabpfn35 |
| moneyball | 31.48 | 29.96 | 26.98 | 23.45 | realmlp |
| electricity_nsw | 0.6511 | 0.6745 | 0.909 | 0.707 | tabpfn35 |
| online_news | 2952 | 2873 | 2986 | 2851 | tabpfn35 |
| bike_sharing_dc | 143.5 | 140.4 | 181.4 | 127.9 | xgboost |
| wind_ireland | 3.593 | 3.54 | 3.236 | 2.978 | tabpfn35 |
| click_prediction | 0.4487 | 0.4466 | 0.4405 | 0.4201 | catboost |
| satellite | 0.06555 | 0.06625 | 0.02507 | 0.01394 | tabicl |
| kick | 0.3289 | 0.3239 | 0.3453 | 0.2854 | tabpfn35 |
| diamonds | 925.1 | 873.1 | 763.2 | 531 | tabpfn35 |
| porto_seguro | 0.1593 | 0.1594 | 0.1592 | 0.1538 | tabpfn35 |

## Not run / failures (not silently dropped)

| model | task | seed | status | reason |
|---|---|---|---|---|
| memory | bioresponse | 0 | NOT_RUN | 1776 prepared features > EGC_MAX_D=300 |
| memory | bioresponse | 1 | NOT_RUN | 1776 prepared features > EGC_MAX_D=300 |
| memory | bioresponse | 2 | NOT_RUN | 1776 prepared features > EGC_MAX_D=300 |
| egc | bioresponse | 0 | NOT_RUN | 1776 prepared features > EGC_MAX_D=300 |
| egc_refit | bioresponse | 0 | NOT_RUN | 1776 prepared features > EGC_MAX_D=300 |
| egc | bioresponse | 1 | NOT_RUN | 1776 prepared features > EGC_MAX_D=300 |
| egc_refit | bioresponse | 1 | NOT_RUN | 1776 prepared features > EGC_MAX_D=300 |
| egc | bioresponse | 2 | NOT_RUN | 1776 prepared features > EGC_MAX_D=300 |
| egc_refit | bioresponse | 2 | NOT_RUN | 1776 prepared features > EGC_MAX_D=300 |
| memory | hiva_agnostic | 0 | NOT_RUN | memory baseline is binary/regression only |
| memory | hiva_agnostic | 1 | NOT_RUN | memory baseline is binary/regression only |
| memory | hiva_agnostic | 2 | NOT_RUN | memory baseline is binary/regression only |
| egc | hiva_agnostic | 0 | NOT_RUN | EGC is binary/regression only |
| egc_refit | hiva_agnostic | 0 | NOT_RUN | EGC is binary/regression only |
| egc | hiva_agnostic | 2 | NOT_RUN | EGC is binary/regression only |
| egc_refit | hiva_agnostic | 2 | NOT_RUN | EGC is binary/regression only |
| egc | hiva_agnostic | 1 | NOT_RUN | EGC is binary/regression only |
| egc_refit | hiva_agnostic | 1 | NOT_RUN | EGC is binary/regression only |
| memory | ova_breast | 0 | NOT_RUN | 10935 prepared features > EGC_MAX_D=300 |
| memory | ova_breast | 1 | NOT_RUN | 10935 prepared features > EGC_MAX_D=300 |
| egc | ova_breast | 1 | NOT_RUN | 10935 prepared features > EGC_MAX_D=300 |
| egc_refit | ova_breast | 1 | NOT_RUN | 10935 prepared features > EGC_MAX_D=300 |
| egc | ova_breast | 0 | NOT_RUN | 10935 prepared features > EGC_MAX_D=300 |
| egc_refit | ova_breast | 0 | NOT_RUN | 10935 prepared features > EGC_MAX_D=300 |
| memory | ova_breast | 2 | NOT_RUN | 10935 prepared features > EGC_MAX_D=300 |
| egc | ova_breast | 2 | NOT_RUN | 10935 prepared features > EGC_MAX_D=300 |
| egc_refit | ova_breast | 2 | NOT_RUN | 10935 prepared features > EGC_MAX_D=300 |
| memory | santander_value | 0 | NOT_RUN | 4991 prepared features > EGC_MAX_D=300 |
| memory | santander_value | 1 | NOT_RUN | 4991 prepared features > EGC_MAX_D=300 |
| memory | santander_value | 2 | NOT_RUN | 4991 prepared features > EGC_MAX_D=300 |
| egc | santander_value | 0 | NOT_RUN | 4991 prepared features > EGC_MAX_D=300 |
| egc_refit | santander_value | 0 | NOT_RUN | 4991 prepared features > EGC_MAX_D=300 |
| egc | santander_value | 2 | NOT_RUN | 4991 prepared features > EGC_MAX_D=300 |
| egc_refit | santander_value | 2 | NOT_RUN | 4991 prepared features > EGC_MAX_D=300 |
| egc | santander_value | 1 | NOT_RUN | 4991 prepared features > EGC_MAX_D=300 |
| egc_refit | santander_value | 1 | NOT_RUN | 4991 prepared features > EGC_MAX_D=300 |
| egc | creditcard_fraud | 1 | IMPLEMENTATION_FAILURE | ValueError: EGCClassifier: class counts {0: 1999, 1: 1} too small for the stratified S/V split (val_frac=0.4) and 3-fold |
| memory | aps_failure | 1 | NOT_RUN | 339 prepared features > EGC_MAX_D=300 |
| memory | aps_failure | 0 | NOT_RUN | 339 prepared features > EGC_MAX_D=300 |
| memory | aps_failure | 2 | NOT_RUN | 339 prepared features > EGC_MAX_D=300 |
| egc | aps_failure | 1 | NOT_RUN | 339 prepared features > EGC_MAX_D=300 |
| egc_refit | aps_failure | 1 | NOT_RUN | 339 prepared features > EGC_MAX_D=300 |
| egc | aps_failure | 0 | NOT_RUN | 339 prepared features > EGC_MAX_D=300 |
| egc_refit | aps_failure | 0 | NOT_RUN | 339 prepared features > EGC_MAX_D=300 |
| egc | aps_failure | 2 | NOT_RUN | 339 prepared features > EGC_MAX_D=300 |
| egc_refit | aps_failure | 2 | NOT_RUN | 339 prepared features > EGC_MAX_D=300 |
| memory | kdd98 | 0 | NOT_RUN | 1701 prepared features > EGC_MAX_D=300 |
| memory | kdd98 | 1 | NOT_RUN | 1705 prepared features > EGC_MAX_D=300 |
| memory | kdd98 | 2 | NOT_RUN | 1713 prepared features > EGC_MAX_D=300 |
| egc | kdd98 | 0 | NOT_RUN | 1701 prepared features > EGC_MAX_D=300 |
| egc_refit | kdd98 | 0 | NOT_RUN | 1701 prepared features > EGC_MAX_D=300 |
| egc | kdd98 | 1 | NOT_RUN | 1705 prepared features > EGC_MAX_D=300 |
| egc_refit | kdd98 | 1 | NOT_RUN | 1705 prepared features > EGC_MAX_D=300 |
| egc | kdd98 | 2 | NOT_RUN | 1713 prepared features > EGC_MAX_D=300 |
| egc_refit | kdd98 | 2 | NOT_RUN | 1713 prepared features > EGC_MAX_D=300 |

## Resources (G0-C-06), median / max over 69 units

| model | fit s med | fit s max | predict s med | peak RAM MB max | peak VRAM MB max |
|---|---|---|---|---|---|
| egc | 759.2 | 1688.7 | 0.69 | 7301 | 0 |
| egc_refit | 759.2 | 1688.7 | 0.69 | 7301 | 0 |
| memory | 226.6 | 322.2 | 1.54 | 7059 | 0 |
| tabicl | 18.9 | 53.1 | 5.21 | 4285 | 87236 |
| tabpfn35 | 1.1 | 267.2 | 1.79 | 4136 | 9035 |
| catboost | 71.7 | 2401.7 | 0.20 | 4357 | 0 |
| lightgbm | 26.2 | 1462.1 | 0.59 | 2799 | 0 |
| xgboost | 18.3 | 1022.8 | 0.41 | 3001 | 0 |
| realmlp | 14.2 | 72.2 | 0.04 | 2898 | 1177 |

## Coverage of G0-C tests

{'iid_clf': 14, 'mixed_missing': 9, 'group': 3, 'temporal': 4, 'highdim': 6, 'iid_reg': 2}

## Cross-machine check (local 4-vCPU vs Kaggle), relative |diff| of primary metric

| model | n | median | max |
|---|---|---|---|
| catboost | 69 | 0.00e+00 | 1.93e-16 |
| egc | 50 | 5.14e-15 | 1.93e-01 |
| egc_refit | 50 | 1.07e-14 | 8.68e-02 |
| lightgbm | 69 | 0.00e+00 | 3.55e-16 |
| memory | 51 | 4.48e-14 | 5.77e-03 |
| realmlp | 69 | 2.98e-02 | 6.43e-01 |
| xgboost | 69 | 0.00e+00 | 3.55e-16 |
