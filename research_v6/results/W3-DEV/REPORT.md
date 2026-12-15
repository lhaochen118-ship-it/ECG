# W3-DEV full — report (R3-01..R3-06; 8 V5 development tasks, 10 seeds = 100 units)

**Run.** Locked after amendment W3-A1 (relative round-off tolerance; see protocol.md and D-030). 4 local workers, about 4.5 h, 0 failed units.
Raw data: `raw/full/W3-DEV.jsonl`. Summary and verdict: `summary_full.json` and `verdict_full.json`. Screening (5 seeds, before A1, 9 failed units) is kept in
`raw/screening/` and `summary_screening.json` / `verdict_screening.json`.

## Verdicts
| Test | Verdict | Content |
|---|---|---|
| R3-01 E3 replay | PASS | No inactive bin was patched (0). No certified update with negative gain (there were no certified updates at all) |
| R3-02 E3b replay | REPORTED | SABER NO_UPDATE 20/20 (bike, wind) |
| R3-03 6 IID tasks | REPORTED | SABER NO_UPDATE 60/60 |
| R3-04 fair retrain baselines | PASS | recent-only and recency-weighted arms are present in every temporal unit |
| R3-05 L_w curve | REPORTED | Certification rate at L_w = 0 / .25 / .5 / 1: temporal 1.0 / 0 / 0 / 0; california .2, diamonds .1, others 0 at L_w=0, 0 above |
| R3-06 leakage audit | PASS | The plan does not change after V labels are used; a rebuild from S is identical |
| **W3 gate** | **FAIL** | positive tasks 0/8 (need ≥ 3); SABER cert rate 0 < S_pointwise .20; no temporal win; no_failed_units and no-harm PASS |

→ **W4 (C4-01..04) NOT_RUN**: the W3 gate (and the W2 gate) FAIL under the locked rules. The temporal claim is dropped, as the spec requires.

## Mean target gain on T_eval (Huber loss of F − loss of arm; positive = better; (n+/n−) over 10 seeds)

| Task | SABER (L_w=.25) | SABER L_w=0 | SABER_local_no_cert (lesion) | WLTT / LTT_global | CRB_global_cert | retrain_HSV | recency_w_HSV | recent_only_SV | tuned_HS | ScoreStop |
|---|---|---|---|---|---|---|---|---|---|---|
| E3 bike | 0 | 4090 (10/0) | 4200 | 4160 | 5000 | 579 | 745 | 4360 | −117 | **5220** |
| E3 wind | 0 | .722 | 1.21 | 1.21 | 1.16 | 1.28 | **1.67** | 1.62 | .93 | 1.22 |
| E3b bike | 0 | 4390 | 4430 | 4350 | 5300 | 3160 | 4370 | **5960** | 20.9 | 5570 |
| E3b wind | 0 | .702 | 1.27 | 1.26 | 1.29 | 1.45 | 1.74 | **1.86** | .948 | 1.21 |
| california | 0 | 1.66e6 (2/0) | 9.18e6 (9/1) | 7.29e6 (7/0) | 1.12e6 | **8.02e7** | – | −6.1e7 | 3.99e7 | 1.08e6 |
| diamonds | 0 | 110 (1/0) | 977 (8/2) | 330 (2/0) | 0 | **1.02e4** | – | −7520 | 5200 | 412 |
| employee_salaries | 0 | 0 | 8.0e5 (7/3) | 2.6e5 / 3.2e5 | 2.85e5 | **9.27e6** | – | −8.65e6 | 6.42e6 | 1.21e5 |
| house_prices_ames | 0 | 0 | 1.59e7 (7/3) | 0 | 0 | **6.23e7** | – | 1.13e7 | 4.8e7 | 1.15e7 |
| moneyball | 0 | 0 | 18.5 (8/1) | 0 | 0 | **32** | – | −24.6 | 16.7 | 2.39 |
| qsar_tid_11 | 0 | 0 | .013 | .009 | .0047 | **.051** | – | −.051 | .0315 | .0046 |

(Recency arms are temporal-only. The IID "recent_only_SV" = S+V only, without H.)

## Interpretation
1. **SABER is safe but has no power on real data:** 0 certificates in 100 units at the primary L_w = .25, so 0 harm.
   - The SABER_local_no_cert lesion has a positive mean gain on all 10 task-designs. The patch itself is useful; **the certificate is too conservative**.
2. **The cause is κ, not the CS.** With L_w = 0 (κ = 0), the temporal tasks certify 100%.
   - κ = B/2·(e^{L_w h_j} − 1) with h_j = bin width in standardised F-score units. The edge bins are wide, so κ exceeds L.
3. **On IID tasks, even L_w = 0 rarely certifies** (california 2/10, diamonds 1/10). α is split over 4 bins × 4 scales, and n_V per bin is small.
   The single-hypothesis global LTT deploys 7/10 on california and qsar.
4. **Simple retraining on H+S+V dominates every certified method on IID tasks** (×5–50 the gain). On temporal tasks, recent_only_SV, recency-weighted
   and ScoreStop beat or match SABER L_w=0 and CRB_global.
   - This repeats the V5 E3b conclusion: certified updating of a frozen base has no practical advantage over retraining when labels are not scarce.
5. Hypotheses and next steps: `../../NEXT_BATCH_IDEAS.md` I-01, I-02, I-04, I-12, I-13 (κ in rank units, data-driven L_w, hierarchical α).
