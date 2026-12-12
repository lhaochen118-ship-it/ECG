# D09-S tables

Rows 384; implementation failures 0 []

## Budget 10 %: relative degradation vs B0 (mean of 3 reps)

| task | B1 | B2 | B3 | M1 | M1-noDiv |
|---|---|---|---|---|---|
| bank_customer_churn | +6.91 % | +9.01 % | +6.44 % | +19.58 % | +7.21 % |
| diamonds | +12.12 % | +7.26 % | +9.92 % | +7.26 % | +15.09 % |
| kick | +10.01 % | +7.14 % | +10.69 % | +11.39 % | +10.21 % |
| click_prediction | +4.09 % | +4.97 % | +4.25 % | +6.75 % | +3.52 % |
| pbcseq | +6.12 % | +1.21 % | +4.93 % | -0.19 % | +2.06 % |
| moneyball | +6.48 % | +3.93 % | +6.58 % | +3.20 % | +10.17 % |
| electricity_nsw | -11.04 % | -15.15 % | -10.80 % | -14.17 % | -9.69 % |
| online_news | +8.28 % | +8.78 % | +5.52 % | +8.78 % | +7.67 % |

## Budget 25 %: relative degradation vs B0 (mean of 3 reps)

| task | B1 | B2 | B3 | M1 | M1-noDiv |
|---|---|---|---|---|---|
| bank_customer_churn | +2.59 % | +1.14 % | +1.82 % | +7.48 % | +3.08 % |
| diamonds | +8.96 % | +2.35 % | +2.41 % | +2.35 % | +8.52 % |
| kick | +5.94 % | +3.52 % | +6.03 % | +6.58 % | +5.51 % |
| click_prediction | +2.27 % | +2.49 % | +2.79 % | +3.10 % | +1.73 % |
| pbcseq | +4.22 % | +2.21 % | -0.88 % | +0.15 % | +2.91 % |
| moneyball | +3.96 % | +0.52 % | +3.03 % | -0.50 % | +2.44 % |
| electricity_nsw | -7.65 % | -7.50 % | -8.60 % | -6.96 % | -11.22 % |
| online_news | +0.19 % | +3.41 % | +0.49 % | +3.41 % | +4.47 % |

## Budget 50 %: relative degradation vs B0 (mean of 3 reps)

| task | B1 | B2 | B3 | M1 | M1-noDiv |
|---|---|---|---|---|---|
| bank_customer_churn | +1.45 % | +0.54 % | +0.76 % | +2.32 % | +0.92 % |
| diamonds | +2.82 % | +0.71 % | +2.15 % | +0.71 % | +3.99 % |
| kick | +2.14 % | +1.94 % | +2.07 % | +2.87 % | +2.95 % |
| click_prediction | +1.23 % | +1.42 % | +1.54 % | +1.45 % | +1.38 % |
| pbcseq | +0.33 % | +0.14 % | -1.05 % | -1.42 % | +1.71 % |
| moneyball | +0.30 % | -0.06 % | +0.93 % | +0.67 % | +2.15 % |
| electricity_nsw | -6.68 % | -3.51 % | -1.61 % | -3.58 % | -0.24 % |
| online_news | +1.25 % | +0.98 % | +0.93 % | +0.98 % | +0.63 % |

## Budget 25 %: diagnostics (mean over reps)

| task | arm | minority recall | worst-group loss | select s | infer s | B0 infer s |
|---|---|---|---|---|---|---|
| bank_customer_churn | B0 | 0.769 | — | 5.007e-06 | 1.58 | 1.58 |
| bank_customer_churn | B1 | 0.7761 | — | 6.652e-05 | 0.3678 | 1.58 |
| bank_customer_churn | B2 | 0.7936 | — | 0.5068 | 0.3686 | 1.58 |
| bank_customer_churn | B3 | 0.7895 | — | 0.001532 | 0.4064 | 1.58 |
| bank_customer_churn | M1 | 0.6388 | — | 0.7019 | 0.3682 | 1.58 |
| bank_customer_churn | M1-noDiv | 0.7715 | — | 0.0009913 | 0.4063 | 1.58 |
| diamonds | B0 | — | — | 5.722e-06 | 1.109 | 1.11 |
| diamonds | B1 | — | — | 8.721e-05 | 0.4143 | 1.11 |
| diamonds | B2 | — | — | 0.9541 | 0.4153 | 1.11 |
| diamonds | B3 | — | — | 0.002604 | 0.4146 | 1.11 |
| diamonds | M1 | — | — | 0.9523 | 0.4134 | 1.11 |
| diamonds | M1-noDiv | — | — | 0.0005155 | 0.4145 | 1.11 |
| kick | B0 | 0.6807 | — | 1.057e-05 | 1.542 | 1.54 |
| kick | B1 | 0.6379 | — | 8.302e-05 | 0.6072 | 1.54 |
| kick | B2 | 0.6495 | — | 6.207 | 0.5975 | 1.54 |
| kick | B3 | 0.6254 | — | 0.02317 | 0.5956 | 1.54 |
| kick | M1 | 0.4818 | — | 6.727 | 0.5955 | 1.54 |
| kick | M1-noDiv | 0.6396 | — | 0.001202 | 0.5911 | 1.54 |
| click_prediction | B0 | 0.6275 | — | 8.663e-06 | 1.254 | 1.25 |
| click_prediction | B1 | 0.6326 | — | 8.101e-05 | 0.4587 | 1.25 |
| click_prediction | B2 | 0.6617 | — | 2.433 | 0.4574 | 1.25 |
| click_prediction | B3 | 0.6836 | — | 0.01074 | 0.4492 | 1.25 |
| click_prediction | M1 | 0.555 | — | 2.806 | 0.4566 | 1.25 |
| click_prediction | M1-noDiv | 0.6071 | — | 0.00123 | 0.4565 | 1.25 |
| pbcseq | B0 | 0.6517 | 1.525 | 3.894e-06 | 0.273 | 0.273 |
| pbcseq | B1 | 0.5989 | 1.249 | 4.384e-05 | 0.1883 | 0.273 |
| pbcseq | B2 | 0.5769 | 1.337 | 0.03287 | 0.188 | 0.273 |
| pbcseq | B3 | 0.5925 | 0.9836 | 0.0009704 | 0.228 | 0.273 |
| pbcseq | M1 | 0.5258 | 1.122 | 0.04577 | 0.1882 | 0.273 |
| pbcseq | M1-noDiv | 0.6177 | 1.107 | 0.0004878 | 0.2271 | 0.273 |
| moneyball | B0 | — | 27.77 | 3.497e-06 | 0.214 | 0.214 |
| moneyball | B1 | — | 29.23 | 4.22e-05 | 0.1854 | 0.214 |
| moneyball | B2 | — | 27.45 | 0.008089 | 0.1729 | 0.214 |
| moneyball | B3 | — | 29.05 | 0.0004166 | 0.173 | 0.214 |
| moneyball | M1 | — | 27.23 | 0.008849 | 0.1726 | 0.214 |
| moneyball | M1-noDiv | — | 29.82 | 0.0006227 | 0.1727 | 0.214 |
| electricity_nsw | B0 | 0.7031 | — | 5.563e-06 | 1.021 | 1.02 |
| electricity_nsw | B1 | 0.7221 | — | 7.945e-05 | 0.4005 | 1.02 |
| electricity_nsw | B2 | 0.698 | — | 0.7173 | 0.3764 | 1.02 |
| electricity_nsw | B3 | 0.7039 | — | 0.001619 | 0.3754 | 1.02 |
| electricity_nsw | M1 | 0.6943 | — | 0.9644 | 0.3763 | 1.02 |
| electricity_nsw | M1-noDiv | 0.7212 | — | 0.001197 | 0.3755 | 1.02 |
| online_news | B0 | — | — | 8.821e-06 | 1.852 | 1.85 |
| online_news | B1 | — | — | 8.745e-05 | 0.7336 | 1.85 |
| online_news | B2 | — | — | 1.36 | 0.7334 | 1.85 |
| online_news | B3 | — | — | 0.005036 | 0.7335 | 1.85 |
| online_news | M1 | — | — | 1.367 | 0.7318 | 1.85 |
| online_news | M1-noDiv | — | — | 0.000513 | 0.7325 | 1.85 |

M1 ≤ 1 % degradation at 25 %: ['pbcseq', 'moneyball', 'electricity_nsw']; with selection+inference < B0 inference: ['pbcseq', 'moneyball']
Minority recall drop (B0 − M1, points): {'kick': 19.89, 'click_prediction': 7.24} ok=False
Worst-group loss increase vs B0: {'pbcseq': -26.43, 'moneyball': -1.96} % ok=True
Attribution: B1 (random) also ≤ 1 % on [] → no credit to M1 there.
**Verdict: FAIL**
