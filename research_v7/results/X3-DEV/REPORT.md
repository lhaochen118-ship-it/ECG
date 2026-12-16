# X3-DEV — full result (DEVELOPMENT tasks; locked protocol + amendment X3-A1; GATE_X3 = PASS)

100/100 units ok (2 temporal tasks × {E3, E3b} × 10 seeds + 6 IID tasks × 10 seeds), identical splits/F/plan as V6 W3.

## Gate
| Item | Verdict | Evidence |
|---|---|---|
| X3-a_harm_regimeA (CMM-betting harmful deployments, E3b + IID) | PASS | 0/80 (CP upper .037 ≤ .10) |
| X3-b_captured_E3b (mean captured oracle fraction) | PASS | .925 over 20 units (bike 1.000, wind .849) |
| X3-c_P-X2 (SABER-X L_w=.25 certifies ≥ 8/10 E3b) | PASS | bike 10/10, wind 10/10 (V6 SABER L_w=.25: 0/10 and 0/10) |
| X3-d_units | PASS | 100 ok, 0 failed |
| P-X3_IID | REPORTED | below |
| E1_prpl_ttest | REPORTED | below |
| E2_cv | REPORTED | below |
| E3_probe | REPORTED | below |

## Main numbers (mean T_eval Huber gain vs F; deploy = /10 seeds; harm = deployed & gain < 0)
| design/task | oracle | SABER-X L_w .25 cert (harm) gain | CMM-betting deploy (harm) gain | V6 SABER .25 cert |
|---|---|---|---|---|
| E3b bike | 4726 | 10 (0) 4358 | 10 (0) 4726 | 0 |
| E3b wind | 1.443 | 10 (0) .442 | 10 (0) 1.228 | 0 |
| E3 bike (regime B) | 4458 | 10 (0) 4077 | 10 (0) 4448 | 0 |
| E3 wind (regime B) | 1.347 | 10 (0) .377 | 10 (0) 1.165 | 0 |
| IID california | 4.88e7 | 0 | 5 (0) 3.14e7 | 0 |
| IID diamonds | 4510 | 0 | 1 (0) 384 | 0 |
| IID employee_salaries | 6.75e6 | 0 | 1 (0) 1.20e6 | 0 |
| IID house_prices_ames | 5.56e7 | 0 | 0 | 0 |
| IID moneyball | 19.3 | 0 | 0 | 0 |
| IID qsar_tid_11 | .032 | 0 | 5 (0) .009 | 0 |

SABER-X L_w curve (certified /10): E3b bike 10/10/10/2, E3b wind 10/10/10/0, E3 bike 10/10/10/0, E3 wind 10/10/5/0 for
L_w = 0/.25/.5/1. IID: certified only at L_w = 0 (california 2, diamonds 1). Γ*: E3b bike 10 (9/10), wind 1.25–1.5;
E3 bike 10, wind 1–1.25; IID 0 (not even Γ=1) except california 2/10 at Γ*=1.

## Reported comparisons
- **P-X3 (IID, regime A):** CMM-betting deploys 12/60 IID units, 0 harmful, capturing part of the oracle (retrain_HS
  is the oracle on most units). Still low power: house_prices and moneyball 0/10 though retrain_HS improved 8/10 and 7/10.
- **E1 (CS choice):** PrPl-EB ≤ betting everywhere (IID 0/60 deployments; wind E3b 8/10 vs 10/10). The t-test reference
  (not anytime-valid) deploys more (IID 23/60) and has **1 harmful deployment** (employee_salaries) — the only harm in X3.
- **E2 (control variate):** var ratio Var(D−g)/Var(D) median ≈ .9–1.0 on most tasks (only saber_global on bike ≈ .5);
  splitting α between two CS costs more than the variance reduction gains → cv deploys less than betting (IID 0/60,
  wind E3b 7/10). Negative for the CV idea in this form.
- **E3 probe (regime B):** 100 labelled target rows are too few: probe-CMM deploys 2/10 bike, 0/10 wind (betting without
  probe: 10/10 each, 0 harm). In this replay regime B did not cause harm, but N1 says that is not guaranteed.
- **Naive (uncertified) harm:** recent_only_S harmful 60/60 IID units; recency_weighted_HS harmful 18/20 bike units;
  retrain_HS harmful 13/20 bike units — CMM never selected a harmful one.
